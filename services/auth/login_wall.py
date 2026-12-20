import html
import re
import streamlit as st
from services.persistence.exercise_repository import (
    get_user,
    register_user,
    reset_user_pin,
    set_user_pin,
    verify_user_pin,
)


def _is_valid_pin(pin: str) -> bool:
    return bool(re.fullmatch(r"\d{4}", (pin or "").strip()))


def _complete_login(user) -> None:
    st.session_state["user_id"] = user["id"]
    st.session_state["username"] = user["username"]
    for key in [
        "auth_step", "auth_pending_user", "auth_mode",
        "forgot_user", "auth_flash",
    ]:
        st.session_state.pop(key, None)
    st.rerun()


def render_login_wall():
    if st.session_state.get("user_id") is not None:
        return True

    if "auth_mode" not in st.session_state:
        st.session_state.auth_mode = "login"
    if "auth_step" not in st.session_state:
        st.session_state.auth_step = "userid"

    st.markdown("<div style='height: 1.8rem;'></div>", unsafe_allow_html=True)

    col_hero, col_form = st.columns([1.22, 0.98], gap="large")

    with col_hero:
        st.markdown(
            """
<div class="login-hero">
<div>
<div class="login-badge"><span class="pulse-dot"></span>SIMPLE 4-DIGIT PIN ACCESS</div>
<div class="login-title" style="font-size:2.35rem;line-height:1.08;letter-spacing:-0.03em;">FIT-AI-<span>PERSONAL</span><br>FITNESS-COACH</div>
<p class="login-sub">Real-time computer vision rep tracking, a dedicated Yoga Studio, interactive form tutorials, and an AI nutrition &amp; supplement coach — with simple User ID &amp; 4-digit PIN access.</p>
</div>
<div class="login-specs">
<div class="login-spec"><strong>12</strong><span>Live &amp; Yoga</span></div>
<div class="login-spec"><strong>PIN</strong><span>4-Digit Auth</span></div>
<div class="login-spec"><strong>AI CHAT</strong><span>Food &amp; Supps</span></div>
</div>
</div>
""",
            unsafe_allow_html=True,
        )

    with col_form:
        m1, m2, m3 = st.columns(3, gap="small")
        with m1:
            if st.button("Login", key="auth_tab_login", width="stretch", type="primary" if st.session_state.auth_mode == "login" else "secondary"):
                st.session_state.auth_mode = "login"
                st.session_state.auth_step = "userid"
                st.session_state.pop("auth_pending_user", None)
                st.rerun()
        with m2:
            if st.button("Register", key="auth_tab_register", width="stretch", type="primary" if st.session_state.auth_mode == "register" else "secondary"):
                st.session_state.auth_mode = "register"
                st.rerun()
        with m3:
            if st.button("Forgot PIN", key="auth_tab_forgot", width="stretch", type="primary" if st.session_state.auth_mode == "forgot" else "secondary"):
                st.session_state.auth_mode = "forgot"
                st.session_state.pop("forgot_user", None)
                st.rerun()

        if st.session_state.get("auth_flash"):
            st.success(st.session_state.pop("auth_flash"))

        mode = st.session_state.auth_mode

        # ── LOGIN FLOW (Step 1: User ID -> Step 2: 4-Digit PIN) ──
        if mode == "login":
            if st.session_state.auth_step == "userid":
                with st.form("login_userid_form", clear_on_submit=False):
                    st.markdown(
                        """
<div class="login-card-hdr">// STEP 01 OF 02 · IDENTIFY</div>
<div class="login-card-title">Athlete Login</div>
<div class="login-card-sub">Enter your User ID to continue to 4-digit PIN verification.</div>
""",
                        unsafe_allow_html=True,
                    )
                    username = st.text_input("USER ID / ATHLETE HANDLE", placeholder="e.g. rishurajput_07")
                    submit_id = st.form_submit_button("Continue →", type="primary", width="stretch")

                if submit_id:
                    clean_name = (username or "").strip()
                    if not clean_name:
                        st.error("Please enter your User ID.")
                        return False

                    user = get_user(clean_name)
                    if user is None:
                        st.error("User ID not found. Click Register above to create an account.")
                        return False

                    st.session_state.auth_pending_user = user["username"]
                    if not user["pin_hash"]:
                        st.session_state.auth_step = "setup_pin"
                    else:
                        st.session_state.auth_step = "pin"
                    st.rerun()

            elif st.session_state.auth_step == "pin":
                pending_user = st.session_state.get("auth_pending_user", "")
                with st.form("login_pin_form", clear_on_submit=True):
                    st.markdown(
                        f'<div class="login-card-hdr">// STEP 02 OF 02 · VERIFY PIN</div>'
                        f'<div class="login-card-title">Welcome back</div>'
                        f'<div class="login-card-sub">User ID: <strong style="color:#ff6b4a;">{html.escape(pending_user)}</strong> — enter your 4-digit PIN.</div>',
                        unsafe_allow_html=True,
                    )
                    pin_input = st.text_input("4-DIGIT PIN", type="password", max_chars=4, placeholder="••••")
                    submit_pin = st.form_submit_button("Unlock & Start →", type="primary", width="stretch")

                b1, b2 = st.columns(2, gap="small")
                with b1:
                    if st.button("← Change User ID", key="login_change_user", width="stretch"):
                        st.session_state.auth_step = "userid"
                        st.session_state.pop("auth_pending_user", None)
                        st.rerun()
                with b2:
                    if st.button("Forgot PIN?", key="login_goto_forgot", width="stretch"):
                        st.session_state.auth_mode = "forgot"
                        st.session_state.forgot_user = pending_user
                        st.rerun()

                if submit_pin:
                    if not _is_valid_pin(pin_input):
                        st.error("PIN must be exactly 4 numeric digits (0–9).")
                        return False
                    if not verify_user_pin(pending_user, pin_input.strip()):
                        st.error("Incorrect 4-digit PIN. Please try again or use Forgot PIN.")
                        return False
                    _complete_login(get_user(pending_user))

            elif st.session_state.auth_step == "setup_pin":
                pending_user = st.session_state.get("auth_pending_user", "")
                user = get_user(pending_user)
                with st.form("legacy_pin_setup_form", clear_on_submit=False):
                    st.markdown(
                        f'<div class="login-card-hdr">// SET PIN</div>'
                        f'<div class="login-card-title">Create 4-Digit PIN</div>'
                        f'<div class="login-card-sub">Hi <strong style="color:#ff6b4a;">{html.escape(pending_user)}</strong> — set a 4-digit PIN for your account.</div>',
                        unsafe_allow_html=True,
                    )
                    p1, p2 = st.columns(2, gap="small")
                    with p1:
                        new_pin = st.text_input("4-DIGIT PIN", type="password", max_chars=4, placeholder="••••")
                    with p2:
                        confirm_pin = st.text_input("CONFIRM PIN", type="password", max_chars=4, placeholder="••••")
                    save_btn = st.form_submit_button("Save & Enter →", type="primary", width="stretch")

                if save_btn:
                    if not _is_valid_pin(new_pin):
                        st.error("PIN must be exactly 4 numeric digits (0–9).")
                        return False
                    if new_pin.strip() != confirm_pin.strip():
                        st.error("PINs do not match.")
                        return False
                    set_user_pin(user["id"], new_pin.strip())
                    _complete_login(get_user(pending_user))

        # ── REGISTER FLOW (USER ID + 4-DIGIT PIN) ─────────────────
        elif mode == "register":
            with st.form("register_form", clear_on_submit=False):
                st.markdown(
                    """
<div class="login-card-hdr">// NEW ATHLETE</div>
<div class="login-card-title">Create Account</div>
<div class="login-card-sub">Choose a unique User ID and a 4-digit PIN to get started immediately.</div>
""",
                    unsafe_allow_html=True,
                )
                reg_user = st.text_input("USER ID / ATHLETE HANDLE", placeholder="e.g. alex_trains_01")
                p1, p2 = st.columns(2, gap="small")
                with p1:
                    reg_pin = st.text_input("4-DIGIT PIN", type="password", max_chars=4, placeholder="••••")
                with p2:
                    reg_confirm = st.text_input("CONFIRM PIN", type="password", max_chars=4, placeholder="••••")
                submit_reg = st.form_submit_button("Create Account & Start →", type="primary", width="stretch")

            if submit_reg:
                clean_user = (reg_user or "").strip()
                if len(clean_user) < 2:
                    st.error("User ID must be at least 2 characters.")
                    return False
                if get_user(clean_user) is not None:
                    st.error("That User ID is already registered. Please log in or choose another.")
                    return False
                if not _is_valid_pin(reg_pin):
                    st.error("PIN must be exactly 4 numeric digits (0–9).")
                    return False
                if reg_pin.strip() != reg_confirm.strip():
                    st.error("PIN and Confirm PIN do not match.")
                    return False

                new_user = register_user(clean_user, reg_pin.strip())
                _complete_login(new_user)

        # ── FORGOT PIN FLOW (USER ID + NEW 4-DIGIT PIN) ───────────
        elif mode == "forgot":
            prefill = st.session_state.get("forgot_user", "")
            with st.form("forgot_pin_form", clear_on_submit=False):
                st.markdown(
                    """
<div class="login-card-hdr">// RESET PIN</div>
<div class="login-card-title">Forgot 4-Digit PIN</div>
<div class="login-card-sub">Enter your User ID and choose a new 4-digit PIN.</div>
""",
                    unsafe_allow_html=True,
                )
                f_user = st.text_input("USER ID", value=prefill, placeholder="e.g. alex_trains_01")
                r1, r2 = st.columns(2, gap="small")
                with r1:
                    new_pin = st.text_input("NEW 4-DIGIT PIN", type="password", max_chars=4, placeholder="••••")
                with r2:
                    confirm_new = st.text_input("CONFIRM PIN", type="password", max_chars=4, placeholder="••••")
                submit_reset = st.form_submit_button("Reset PIN →", type="primary", width="stretch")

            if st.button("← Back to Login", key="forgot_back_login", width="stretch"):
                st.session_state.auth_mode = "login"
                st.session_state.auth_step = "userid"
                st.session_state.pop("forgot_user", None)
                st.rerun()

            if submit_reset:
                clean_user = (f_user or "").strip()
                if not clean_user:
                    st.error("Please enter your User ID.")
                    return False
                if not _is_valid_pin(new_pin):
                    st.error("New PIN must be exactly 4 numeric digits (0–9).")
                    return False
                if new_pin.strip() != confirm_new.strip():
                    st.error("New PIN and confirmation do not match.")
                    return False

                ok, msg = reset_user_pin(clean_user, new_pin.strip())
                if not ok:
                    st.error(msg)
                    return False

                st.session_state.auth_flash = f"PIN updated for {clean_user}! Log in with your new 4-digit PIN."
                st.session_state.auth_mode = "login"
                st.session_state.auth_pending_user = clean_user
                st.session_state.auth_step = "pin"
                st.session_state.pop("forgot_user", None)
                st.rerun()

    return False
