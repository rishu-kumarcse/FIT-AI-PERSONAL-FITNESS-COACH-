import hashlib
import hmac
import secrets
import sqlite3
import streamlit as st
from pathlib import Path

_DB_PATH = str(Path(__file__).parent.parent.parent / "data.db")
_PBKDF2_ITERATIONS = 100_000


@st.cache_resource
def _get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(_DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def _hash_secret(value: str, salt: str | None = None) -> tuple[str, str]:
    use_salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        value.encode("utf-8"),
        use_salt.encode("utf-8"),
        _PBKDF2_ITERATIONS,
    ).hex()
    return digest, use_salt


def _verify_secret(value: str, stored_hash: str, salt: str) -> bool:
    if not stored_hash or not salt:
        return False
    candidate, _ = _hash_secret(value, salt)
    return hmac.compare_digest(candidate, stored_hash)


def init_db() -> None:
    conn = _get_connection()

    with conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                username   TEXT UNIQUE NOT NULL,
                pin_hash   TEXT,
                pin_salt   TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        # Safe migration for existing databases (preserves all workout history)
        existing_cols = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(users)").fetchall()
        }
        for col, col_type in {"pin_hash": "TEXT", "pin_salt": "TEXT"}.items():
            if col not in existing_cols:
                conn.execute(f"ALTER TABLE users ADD COLUMN {col} {col_type}")

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS exercises (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id       INTEGER NOT NULL REFERENCES users(id),
                exercise_name TEXT    NOT NULL,
                reps          INTEGER NOT NULL DEFAULT 0,
                sets          INTEGER NOT NULL DEFAULT 0,
                time          INTEGER NOT NULL DEFAULT 0,
                created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def get_user(username: str):
    clean = (username or "").strip()
    if not clean:
        return None
    conn = _get_connection()
    return conn.execute(
        "SELECT * FROM users WHERE LOWER(username) = LOWER(?)", (clean,)
    ).fetchone()


def create_user(username: str):
    conn = _get_connection()
    with conn:
        conn.execute(
            "INSERT INTO users (username) VALUES (?)", ((username or "").strip(),)
        )
    return get_user(username)


def get_or_create_user(username: str):
    user = get_user(username)
    if user is None:
        user = create_user(username)
    return user


def register_user(username: str, pin: str):
    clean_user = (username or "").strip()
    pin_hash, pin_salt = _hash_secret(pin)

    conn = _get_connection()
    with conn:
        conn.execute(
            "INSERT INTO users (username, pin_hash, pin_salt) VALUES (?, ?, ?)",
            (clean_user, pin_hash, pin_salt),
        )
    return get_user(clean_user)


def set_user_pin(user_id: int, pin: str) -> None:
    pin_hash, pin_salt = _hash_secret(pin)
    conn = _get_connection()
    with conn:
        conn.execute(
            "UPDATE users SET pin_hash = ?, pin_salt = ? WHERE id = ?",
            (pin_hash, pin_salt, user_id),
        )


def verify_user_pin(username: str, pin: str) -> bool:
    user = get_user(username)
    if user is None or not user["pin_hash"] or not user["pin_salt"]:
        return False
    return _verify_secret(pin, user["pin_hash"], user["pin_salt"])


def reset_user_pin(username: str, new_pin: str) -> tuple[bool, str]:
    user = get_user(username)
    if user is None:
        return False, "User ID not found."
    set_user_pin(user["id"], new_pin)
    return True, "PIN updated."


def add_exercise(user_id, exercise_name, reps, sets, time):
    conn = _get_connection()

    with conn:
        existing = conn.execute(
            """
            SELECT * FROM exercises
            WHERE user_id = ? AND exercise_name = ? AND Date(created_at) = Date('now')
            """,
            (user_id, exercise_name),
        ).fetchone()

        if existing:
            conn.execute(
                """
                UPDATE exercises
                SET reps = reps + ?, sets = sets + ?, time = time + ?
                WHERE id = ?
                """,
                (reps, sets, time, existing["id"]),
            )
        else:
            conn.execute(
                """
                INSERT INTO exercises (user_id, exercise_name, sets, reps, time)
                VALUES (?, ?, ?, ?, ?)
                """,
                (user_id, exercise_name, sets, reps, time),
            )


def get_users_exercises(user_id):
    conn = _get_connection()
    return conn.execute(
        """
        SELECT * FROM exercises
        WHERE user_id = ?
        """,
        (user_id,),
    ).fetchall()
