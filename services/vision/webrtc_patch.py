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


def _default_stun_servers() -> list[dict]:
    return [
        {
            "urls": [
                "stun:stun.l.google.com:19302",
                "stun:stun1.l.google.com:19302",
                "stun:stun2.l.google.com:19302",
                "stun:stun.relay.metered.ca:80",
            ]
        }
    ]


@st.cache_data(ttl=3600, show_spinner=False)
def _fetch_metered_ice_servers(domain: str, api_key: str) -> list[dict]:
    url = f"https://{domain.strip().rstrip('/')}/api/v1/turn/credentials?apiKey={api_key}"
    with urllib.request.urlopen(url, timeout=8) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data if isinstance(data, list) else []


@st.cache_data(ttl=3600, show_spinner=False)
def _fetch_twilio_ice_servers(account_sid: str, auth_token: str) -> list[dict]:
    url = f"https://api.twilio.com/2010-04-01/Accounts/{account_sid}/Tokens.json"
    creds = base64.b64encode(f"{account_sid}:{auth_token}".encode("utf-8")).decode("ascii")
    req = urllib.request.Request(
        url,
        data=b"",
        headers={"Authorization": f"Basic {creds}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=8) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        servers = data.get("ice_servers", [])
        return servers if isinstance(servers, list) else []


@st.cache_data(ttl=3600, show_spinner=False)
def _fetch_cloudflare_ice_servers(key_id: str, api_token: str) -> list[dict]:
    url = f"https://rtc.live.cloudflare.com/v1/turn/keys/{key_id}/credentials/generate"
    req = urllib.request.Request(
        url,
        data=json.dumps({"ttl": 86400}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=8) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        server = data.get("iceServers")
        if isinstance(server, list):
            return server
        if isinstance(server, dict):
            return [server]
        return []


def has_turn_configured() -> bool:
    return bool(
        _get_env_or_secret("TURN_URL")
        or (_get_env_or_secret("METERED_DOMAIN") and _get_env_or_secret("METERED_API_KEY"))
        or (_get_env_or_secret("TWILIO_ACCOUNT_SID") and _get_env_or_secret("TWILIO_AUTH_TOKEN"))
        or (_get_env_or_secret("CLOUDFLARE_TURN_KEY_ID") and _get_env_or_secret("CLOUDFLARE_TURN_API_TOKEN"))
    )


def get_turn_provider_label() -> str:
    if _get_env_or_secret("TURN_URL"):
        return "CUSTOM TURN"
    if _get_env_or_secret("METERED_DOMAIN") and _get_env_or_secret("METERED_API_KEY"):
        return "METERED TURN"
    if _get_env_or_secret("TWILIO_ACCOUNT_SID") and _get_env_or_secret("TWILIO_AUTH_TOKEN"):
        return "TWILIO TURN"
    if _get_env_or_secret("CLOUDFLARE_TURN_KEY_ID") and _get_env_or_secret("CLOUDFLARE_TURN_API_TOKEN"):
        return "CLOUDFLARE TURN"
    return "STUN ONLY"


def get_rtc_configuration() -> dict:
    """
    Build WebRTC iceServers configuration for both localhost and Streamlit Community Cloud.
    Automatically loads TURN relay credentials when configured via env/secrets.
    """
    ice_servers = _default_stun_servers()

    # 1. Explicit custom TURN server
    turn_url = _get_env_or_secret("TURN_URL")
    if turn_url:
        server = {"urls": [u.strip() for u in turn_url.split(",") if u.strip()]}
        turn_user = _get_env_or_secret("TURN_USER")
        turn_pass = _get_env_or_secret("TURN_PASSWORD")
        if turn_user:
            server["username"] = turn_user
        if turn_pass:
            server["credential"] = turn_pass
        ice_servers.append(server)
        return {"iceServers": ice_servers}

    # 2. Metered.ca TURN (free tier friendly)
    metered_domain = _get_env_or_secret("METERED_DOMAIN")
    metered_key = _get_env_or_secret("METERED_API_KEY")
    if metered_domain and metered_key:
        try:
            fetched = _fetch_metered_ice_servers(metered_domain, metered_key)
            if fetched:
                return {"iceServers": fetched}
        except Exception as exc:
            logger.warning("Metered TURN lookup failed: %s", exc)

    # 3. Twilio Network Traversal Service
    twilio_sid = _get_env_or_secret("TWILIO_ACCOUNT_SID")
    twilio_token = _get_env_or_secret("TWILIO_AUTH_TOKEN")
    if twilio_sid and twilio_token:
        try:
            fetched = _fetch_twilio_ice_servers(twilio_sid, twilio_token)
            if fetched:
                return {"iceServers": fetched}
        except Exception as exc:
            logger.warning("Twilio TURN lookup failed: %s", exc)

    # 4. Cloudflare Calls TURN
    cf_id = _get_env_or_secret("CLOUDFLARE_TURN_KEY_ID")
    cf_token = _get_env_or_secret("CLOUDFLARE_TURN_API_TOKEN")
    if cf_id and cf_token:
        try:
            fetched = _fetch_cloudflare_ice_servers(cf_id, cf_token)
            if fetched:
                return {"iceServers": ice_servers + fetched}
        except Exception as exc:
            logger.warning("Cloudflare TURN lookup failed: %s", exc)

    return {"iceServers": ice_servers}


def get_media_constraints() -> dict:
    """Lighter video profile that stays smooth on Streamlit Community Cloud CPUs."""
    return {
        "video": {
            "width": {"ideal": 640},
            "height": {"ideal": 480},
            "frameRate": {"ideal": 15, "max": 24},
        },
        "audio": False,
    }


def render_cloud_camera_help() -> None:
    """Show a concise diagnostic expander when WebRTC is running on STUN only."""
    if has_turn_configured():
        st.caption(f"WebRTC Relay: **{get_turn_provider_label()}** active")
        return

    with st.expander("Camera not connecting on Streamlit Cloud? (Fix with TURN or Snapshot Mode)", expanded=False):
        st.markdown(
            "Streamlit Cloud runs behind a strict firewall where **STUN alone often fails** "
            "(even though it works on `localhost`). You have two instant options:\n\n"
            "1. **Switch above to `Snapshot Mode (Cloud Safe)`** — works immediately over HTTPS on every device and network.\n"
            "2. **Enable Live Stream on Cloud with a free TURN relay** — add **one** of these to Streamlit Cloud **App Settings → Secrets**:"
        )
        st.code(
            "# Option A: Metered.ca (free 20 GB/mo)\n"
            'METERED_DOMAIN = "yourapp.metered.live"\n'
            'METERED_API_KEY = "your_api_key"\n\n'
            "# Option B: Twilio NTS\n"
            'TWILIO_ACCOUNT_SID = "ACxxxxxxxx"\n'
            'TWILIO_AUTH_TOKEN = "your_auth_token"\n\n'
            "# Option C: Custom TURN\n"
            'TURN_URL = "turn:global.relay.metered.ca:80"\n'
            'TURN_USER = "username"\n'
            'TURN_PASSWORD = "password"',
            language="toml",
        )
