import logging
import os
import threading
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


def get_rtc_configuration() -> dict:
    """Return redundant public STUN servers plus optional TURN relay from env/secrets."""
    ice_servers = [
        {
            "urls": [
                "stun:stun.l.google.com:19302",
                "stun:stun1.l.google.com:19302",
                "stun:stun2.l.google.com:19302",
            ]
        }
    ]
    turn_url = _get_env_or_secret("TURN_URL")
    turn_user = _get_env_or_secret("TURN_USER")
    turn_pass = _get_env_or_secret("TURN_PASSWORD")
    if turn_url:
        server = {"urls": [turn_url]}
        if turn_user:
            server["username"] = turn_user
        if turn_pass:
            server["credential"] = turn_pass
        ice_servers.append(server)
    return {"iceServers": ice_servers}
