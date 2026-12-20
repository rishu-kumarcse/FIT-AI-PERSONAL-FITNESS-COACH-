import base64
import json
import logging
import os
import threading
import urllib.request
import streamlit as st
from streamlit_webrtc.shutdown import SessionShutdownObserver

logger = logging.getLogger(__name__)

_PATCHED = False
_PATCH_LOCK = threading.Lock()


def patch_webrtc_shutdown() -> None:
    """
    Fix thread-safety race condition in streamlit-webrtc==0.64.5:
    SessionShutdownObserver.stop() sets self._polling_thread = None without holding
    a local reference or lock, causing:
      AttributeError: 'NoneType' object has no attribute 'is_alive'
    when two threads invoke stop() concurrently (e.g. ICE disconnect + session stop).
    """
    global _PATCHED
    with _PATCH_LOCK:
        if _PATCHED:
            return

        def _safe_stop(self, timeout: float = 1.0) -> None:
            lock = getattr(self, "_safe_stop_lock", None)
            if lock is None:
                lock = threading.Lock()
                self._safe_stop_lock = lock

            with lock:
                thread = self._polling_thread
                if thread is None:
                    return
                self._polling_thread = None

            self._polling_thread_stop_event.set()

            if threading.current_thread() is not thread:
                thread.join(timeout=timeout)
                if thread.is_alive():
                    logger.warning("ShutdownPolling thread did not exit cleanly")
                else:
                    logger.debug("ShutdownPolling thread stopped cleanly")
            else:
                logger.debug("Stop called from polling thread itself, skipping join.")

        SessionShutdownObserver.stop = _safe_stop
        _PATCHED = True


def _get_env_or_secret(name: str) -> str:
    val = (os.environ.get(name) or "").strip()
    if val:
        return val
    try:
        if hasattr(st, "secrets") and name in st.secrets:
            return str(st.secrets[name]).strip()
    except Exception:
        pass
    return ""


def _get_turn_table() -> dict:
    try:
        if hasattr(st, "secrets") and "turn_credentials" in st.secrets:
            tbl = st.secrets["turn_credentials"]
            return {
                "url": str(tbl.get("url", "")).strip(),
                "username": str(tbl.get("username", "")).strip(),
                "password": str(tbl.get("password", "")).strip(),
            }
    except Exception:
        pass
    return {"url": "", "username": "", "password": ""}


@st.cache_data(ttl=3600, show_spinner=False)
def _fetch_metered_ice_servers(app_name: str, api_key: str) -> list[dict]:
    host = app_name if "." in app_name else f"{app_name}.metered.live"
    url = f"https://{host}/api/v1/turn/credentials?apiKey={api_key}"
    try:
        with urllib.request.urlopen(url, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if isinstance(data, list) and data:
                return data
    except Exception as exc:
        logger.warning("Failed to fetch Metered TURN credentials: %s", exc)
    return []


@st.cache_data(ttl=3600, show_spinner=False)
def _fetch_twilio_ice_servers(account_sid: str, auth_token: str) -> list[dict]:
    url = f"https://api.twilio.com/2010-04-01/Accounts/{account_sid}/Tokens.json"
    token = base64.b64encode(f"{account_sid}:{auth_token}".encode("utf-8")).decode("ascii")
    req = urllib.request.Request(
        url,
        data=b"",
        headers={"Authorization": f"Basic {token}"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            servers = data.get("ice_servers")
            if isinstance(servers, list) and servers:
                return servers
    except Exception as exc:
        logger.warning("Failed to fetch Twilio TURN credentials: %s", exc)
    return []


def get_rtc_configuration() -> tuple[dict, bool]:
    """
    Build WebRTC rtc_configuration from environment / Streamlit secrets.
    Supports:
      1. Metered.ca TURN API: METERED_APP_NAME + METERED_API_KEY
      2. Twilio NTS API:      TWILIO_ACCOUNT_SID + TWILIO_AUTH_TOKEN
      3. Direct TURN vars:    TURN_URL (comma-separated allowed) + TURN_USER + TURN_PASSWORD
      4. TOML table:          [turn_credentials] with url, username, password
    Returns (rtc_config_dict, has_turn_relay).
    """
    ice_servers: list[dict] = [
        {
            "urls": [
                "stun:stun.l.google.com:19302",
                "stun:stun1.l.google.com:19302",
                "stun:stun.cloudflare.com:3478",
            ]
        }
    ]
    has_turn = False

    # 1. Metered.ca dynamic TURN
    m_app = _get_env_or_secret("METERED_APP_NAME")
    m_key = _get_env_or_secret("METERED_API_KEY")
    if m_app and m_key:
        fetched = _fetch_metered_ice_servers(m_app, m_key)
        if fetched:
            ice_servers.extend(fetched)
            has_turn = True

    # 2. Twilio Network Traversal Service
    t_sid = _get_env_or_secret("TWILIO_ACCOUNT_SID")
    t_tok = _get_env_or_secret("TWILIO_AUTH_TOKEN")
    if not has_turn and t_sid and t_tok:
        fetched = _fetch_twilio_ice_servers(t_sid, t_tok)
        if fetched:
            ice_servers.extend(fetched)
            has_turn = True

    # 3. Manual TURN_URL / TURN_USER / TURN_PASSWORD
    turn_url = _get_env_or_secret("TURN_URL")
    turn_user = _get_env_or_secret("TURN_USER")
    turn_pass = _get_env_or_secret("TURN_PASSWORD")
    if not turn_url:
        tbl = _get_turn_table()
        turn_url = tbl["url"]
        turn_user = turn_user or tbl["username"]
        turn_pass = turn_pass or tbl["password"]

    if turn_url:
        urls = [u.strip() for u in turn_url.split(",") if u.strip()]
        if urls:
            entry: dict = {"urls": urls}
            if turn_user:
                entry["username"] = turn_user
            if turn_pass:
                entry["credential"] = turn_pass
            ice_servers.append(entry)
            has_turn = True

    return {"iceServers": ice_servers}, has_turn
