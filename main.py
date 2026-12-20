import html
import os
import time
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import Groq
from streamlit_webrtc import webrtc_streamer, WebRtcMode

load_dotenv()

from services.auth.login_wall import render_login_wall
from services.coaching.llm import LLMCoach
from services.coaching.tts import TextToSpeech
from services.coaching.voice_pipeline import VoicePipeline, autoplay_audio
from services.config.workout_config import (
    EXERCISE_OPTIONS,
    FITNESS_EXERCISES,
    HOLD_EXERCISES,
    YOGA_POSES,
)
from services.persistence.exercise_repository import get_users_exercises, init_db
from services.state.session_defaults import initial_session_defaults
from services.tracking.metrics import sync_metrics_update
from services.ui.exercise_guide import render_exercise_guide
from services.ui.nutrition_view import render_nutrition_chatbot
from services.ui.style_loader import inject_local_font, inject_webrtc_styles, load_css
from services.ui.yoga_view import render_yoga_studio
from services.vision.exercise_video_processor import (
    VideoProcessorClass,
    analyze_snapshot_bytes,
)
from services.vision.webrtc_patch import get_rtc_configuration, patch_webrtc_shutdown

patch_webrtc_shutdown()


APP_NAME = "FIT-AI-PERSONAL-FITNESS-COACH"

EXERCISE_META = {
    "Squats": {
        "code": "EX-01",
        "focus": "Quads · Glutes · Core",
        "checks": ["Knee Angle", "Back Angle", "Depth Status"],
        "tip": "Position camera at a 45° side angle so hips, knees, and shoulders stay in frame.",
    },
    "Push-ups": {
        "code": "EX-02",
        "focus": "Chest · Triceps · Core",
        "checks": ["Elbow Angle", "Body Alignment", "Hip Position"],
        "tip": "Place camera low and to the side to capture a full horizontal plank line.",
    },
    "Biceps Curls (Dumbbell)": {
        "code": "EX-03",
        "focus": "Biceps · Forearms",
        "checks": ["Elbow Angle", "Shoulder Stability", "Swing Detection"],
        "tip": "Stand sideways to the lens with your upper arm pinned near your torso.",
    },
    "Shoulder Press": {
        "code": "EX-04",
        "focus": "Deltoids · Triceps",
        "checks": ["Elbow Angle", "Arm Extension", "Back Arch"],
        "tip": "Step back far enough that overhead lockout remains inside the frame.",
    },
    "Lunges": {
        "code": "EX-05",
        "focus": "Quads · Glutes · Balance",
        "checks": ["Front Knee Angle", "Torso Angle", "Balance Status"],
        "tip": "Frame your entire body from head to ankle for accurate front-knee tracking.",
    },
    "Jumping Jacks": {
        "code": "EX-06",
        "focus": "Full-Body Cardio · Calves",
        "checks": ["Arm Angle", "Leg Spread", "Jack Status"],
        "tip": "Face the camera straight on with room overhead for both hands.",
    },
    "High Knees": {
        "code": "EX-07",
        "focus": "Hip Flexors · Cardio · Core",
        "checks": ["Knee Drive Angle", "Torso Angle", "Knee Status"],
        "tip": "Stand at a 45° angle so both knees lifting toward hip height stay visible.",
    },
    "Plank Hold": {
        "code": "EX-08",
        "focus": "Deep Core · Glutes · Shoulders",
        "checks": ["Hold Timer", "Body Angle", "Plank Status"],
        "tip": "Place camera low and to the side so shoulders, hips, and ankles align cleanly.",
    },
    "Yoga: Tree Pose": {
        "code": "YG-01",
        "focus": "Balance · Ankles · Focus",
        "checks": ["Hold Timer", "Standing Leg", "Pose Status"],
        "tip": "Face the camera with full headroom and keep your gaze steady on one spot.",
    },
    "Yoga: Warrior II": {
        "code": "YG-02",
        "focus": "Quads · Hip Openers · Stamina",
        "checks": ["Hold Timer", "Front Knee", "Arm Span"],
        "tip": "Stand back far enough so both outstretched hands and feet stay in frame.",
    },
    "Yoga: Downward Dog": {
        "code": "YG-03",
        "focus": "Hamstrings · Spine · Shoulders",
        "checks": ["Hold Timer", "Hip V-Apex", "Leg Angle"],
        "tip": "Use a wide side-profile view capturing your hands, hips, and heels.",
    },
    "Yoga: Cobra Pose": {
        "code": "YG-04",
        "focus": "Spine · Chest Opener · Posture",
        "checks": ["Hold Timer", "Back Arch", "Pose Status"],
        "tip": "Position camera low and sideways to clearly capture chest lift and elbows.",
    },
}

_BAD_STATUSES = {
    "TOO HIGH", "Poor Form", "SAGGING", "PIKED UP",
    "ELBOW DRIFTING", "SWINGING", "Excessive Arch", "OFF BALANCE",
    "STAND TALL", "LIFT HIPS HIGH", "STRAIGHTEN LEG", "LIFT CHEST",
}
_WARN_STATUSES = {
    "Slight Bend", "NEARLY EXTENDED", "PRESSING", "START POSITION", "Slight Arch",
    "RAISE ARMS", "WIDEN FEET", "RETURN IN", "DRIVE HIGHER", "ADJUST LINE",
    "LEVEL SHOULDERS", "LIFT FOOT", "BEND FRONT KNEE", "STRAIGHTEN BACK",
    "LEVEL ARMS", "LENGTHEN LEGS", "PRESS CHEST BACK", "SOFTEN ARCH", "PRESS UP GENTLY",
}


def _badge_cls(value: str) -> str:
    if value in _BAD_STATUSES:
        return "bad"
    if value in _WARN_STATUSES:
        return "warn"
    if value == "N/A":
        return ""
    return "good"


def _angle_card(label: str, angle) -> str:
    val = int(round(float(angle or 0)))
    pct = max(0, min(100, int((val / 180.0) * 100)))
    return (
        f'<div class="tele-card">'
        f'<div class="tele-card-top">'
        f'<span class="tele-card-lbl">{html.escape(label)}</span>'
        f'<span class="tele-angle-val">{val}°</span>'
        f'</div>'
        f'<div class="angle-track"><div class="angle-fill" style="width:{pct}%;"></div></div>'
        f'</div>'
    )


def _status_card(label: str, value) -> str:
    val_str = str(value if value is not None else "N/A")
    cls = _badge_cls(val_str)
    return (
        f'<div class="tele-card">'
        f'<div class="tele-card-top">'
        f'<span class="tele-card-lbl">{html.escape(label)}</span>'
        f'<span class="form-badge {cls}">{html.escape(val_str)}</span>'
        f'</div>'
        f'</div>'
    )


def _render_telemetry_panel(exercise: str) -> None:
    total_reps = int(st.session_state.get("reps", 0) or 0)
    current_set_reps = int(st.session_state.get("current_set_reps", 0) or 0)
    reps_per_set = int(st.session_state.get("reps_per_set", 0) or 0)
    sets_completed = int(st.session_state.get("sets_completed", 0) or 0)
    target_sets = int(st.session_state.get("target_sets", 0) or 0)

    is_hold = exercise in HOLD_EXERCISES
    unit_lbl = "HOLD (s)" if is_hold else "REPS"
    total_target = max(1, target_sets * reps_per_set) if (target_sets > 0 and reps_per_set > 0) else 0
    progress_pct = min(100, int((total_reps / total_target) * 100)) if total_target > 0 else 0
    denom_txt = f"/ {reps_per_set}{'s' if is_hold else ''}" if reps_per_set > 0 else unit_lbl

    hero_html = (
        f'<div class="tele-hero">'
        f'<div class="tele-kicker"><span>{"CURRENT HOLD" if is_hold else "CURRENT SET"}</span><span>{progress_pct}% TOTAL</span></div>'
        f'<div class="tele-rep-row">'
        f'<span class="tele-rep-big">{current_set_reps:02d}</span>'
        f'<span class="tele-rep-denom">{denom_txt}</span>'
        f'</div>'
        f'<div class="tele-bar-track"><div class="tele-bar-fill" style="width:{progress_pct}%;"></div></div>'
        f'<div class="tele-mini-grid">'
        f'<div class="tele-mini"><div class="tele-mini-lbl">{"TOTAL HOLD" if is_hold else "TOTAL REPS"}</div><div class="tele-mini-val">{total_reps}{"s" if is_hold else ""}</div></div>'
        f'<div class="tele-mini"><div class="tele-mini-lbl">SETS DONE</div><div class="tele-mini-val">{sets_completed} / {target_sets}</div></div>'
        f'</div>'
        f'</div>'
    )

    cards = []
    if exercise == "Squats":
        cards.append(_angle_card("Knee Angle", st.session_state.knee_angle))
        cards.append(_angle_card("Back Angle", st.session_state.back_angle))
        cards.append(_status_card("Depth Status", st.session_state.depth_status))
    elif exercise == "Push-ups":
        cards.append(_angle_card("Elbow Angle", st.session_state.elbow_angle))
        cards.append(_status_card("Body Alignment", st.session_state.body_alignment))
        cards.append(_status_card("Hip Position", st.session_state.hip_status))
    elif exercise == "Biceps Curls (Dumbbell)":
        cards.append(_angle_card("Elbow Angle", st.session_state.elbow_angle))
        cards.append(_status_card("Shoulder Stability", st.session_state.shoulder_status))
        cards.append(_status_card("Swing Detection", st.session_state.swing_status))
    elif exercise == "Shoulder Press":
        cards.append(_angle_card("Elbow Angle", st.session_state.elbow_angle))
        cards.append(_status_card("Arm Extension", st.session_state.extension_status))
        cards.append(_status_card("Back Arch", st.session_state.back_arch_status))
    elif exercise == "Lunges":
        cards.append(_angle_card("Front Knee Angle", st.session_state.front_knee_angle))
        cards.append(_angle_card("Torso Angle", st.session_state.torso_angle))
        cards.append(_status_card("Balance Status", st.session_state.balance_status))
    elif exercise == "Jumping Jacks":
        cards.append(_angle_card("Arm Angle", st.session_state.arm_angle))
        cards.append(_status_card("Leg Spread", f"{st.session_state.leg_spread}×"))
        cards.append(_status_card("Jack Status", st.session_state.jack_status))
    elif exercise == "High Knees":
        cards.append(_angle_card("Knee Drive Angle", st.session_state.knee_drive_angle))
        cards.append(_angle_card("Torso Tilt", st.session_state.torso_angle))
        cards.append(_status_card("Knee Status", st.session_state.knee_status))
    elif exercise == "Plank Hold":
        cards.append(_status_card("Aligned Hold", f"{int(st.session_state.hold_seconds)}s"))
        cards.append(_angle_card("Body Line Angle", st.session_state.body_angle))
        cards.append(_status_card("Plank Status", st.session_state.plank_status))
    elif exercise == "Yoga: Tree Pose":
        cards.append(_status_card("Aligned Hold", f"{int(st.session_state.hold_seconds)}s"))
        cards.append(_angle_card("Standing Leg", st.session_state.standing_angle))
        cards.append(_status_card("Pose Status", st.session_state.pose_status))
    elif exercise == "Yoga: Warrior II":
        cards.append(_status_card("Aligned Hold", f"{int(st.session_state.hold_seconds)}s"))
        cards.append(_angle_card("Front Knee", st.session_state.front_knee_angle))
        cards.append(_status_card("Pose Status", st.session_state.pose_status))
    elif exercise == "Yoga: Downward Dog":
        cards.append(_status_card("Aligned Hold", f"{int(st.session_state.hold_seconds)}s"))
        cards.append(_angle_card("Hip V-Apex", st.session_state.hip_apex_angle))
        cards.append(_status_card("Pose Status", st.session_state.pose_status))
    elif exercise == "Yoga: Cobra Pose":
        cards.append(_status_card("Aligned Hold", f"{int(st.session_state.hold_seconds)}s"))
        cards.append(_angle_card("Spinal Arch", st.session_state.back_angle))
        cards.append(_status_card("Pose Status", st.session_state.pose_status))

    st.markdown(hero_html + "".join(cards), unsafe_allow_html=True)


def _format_duration(seconds: float) -> str:
    sec = int(max(0, round(seconds or 0)))
    if sec < 60:
        return f"{sec}s"
    mins, rem = divmod(sec, 60)
    return f"{mins}m {rem:02d}s"


def _render_session_log() -> None:
    st.markdown(
        '<div class="sec-header">'
        '<div class="sec-title">Session Log</div>'
        '<div class="sec-meta">PERSONAL TELEMETRY</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    user_id = st.session_state.get("user_id", 0)
    if not isinstance(user_id, int):
        return

    history_rows = [
        r for r in get_users_exercises(user_id)
        if not str(r["exercise_name"]).startswith("Yoga: ")
    ]
    arr = [
        {
            "Exercise": row["exercise_name"],
            "Reps": row["reps"],
            "Sets": row["sets"],
            "Time (sec)": row["time"],
            "Date": row["created_at"],
        }
        for row in history_rows
    ]
    df = pd.DataFrame(arr)

    if not df.empty:
        df["Date"] = pd.to_datetime(df["Date"]).dt.date
        agg_df = (
            df.groupby(["Exercise", "Date"])
            .agg({"Reps": "sum", "Sets": "sum", "Time (sec)": "sum"})
            .reset_index()
            .sort_values(by="Date", ascending=False)
        )

        total_hist_reps = int(agg_df["Reps"].sum())
        total_hist_sets = int(agg_df["Sets"].sum())
        total_hist_time = float(agg_df["Time (sec)"].sum())
        total_days = int(agg_df["Date"].nunique())

        st.markdown(
            f'<div class="kpi-grid">'
            f'<div class="kpi-card accent"><div class="kpi-lbl">Total Reps</div><div class="kpi-val">{total_hist_reps:,}</div></div>'
            f'<div class="kpi-card"><div class="kpi-lbl">Total Sets</div><div class="kpi-val">{total_hist_sets:,}</div></div>'
            f'<div class="kpi-card cyan"><div class="kpi-lbl">Active Time</div><div class="kpi-val">{_format_duration(total_hist_time)}</div></div>'
            f'<div class="kpi-card"><div class="kpi-lbl">Training Days</div><div class="kpi-val">{total_days}</div></div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        rows_html = []
        for idx, r in enumerate(agg_df.to_dict("records"), start=1):
            rows_html.append(
                f'<tr>'
                f'<td class="hist-num">{idx:02d}</td>'
                f'<td><span class="hist-ex-pill">{html.escape(str(r["Exercise"]))}</span></td>'
                f'<td class="hist-num">{int(r["Reps"])}</td>'
                f'<td class="hist-num">{int(r["Sets"])}</td>'
                f'<td class="hist-num">{_format_duration(r["Time (sec)"])}</td>'
                f'<td class="hist-num">{html.escape(str(r["Date"]))}</td>'
                f'</tr>'
            )

        st.markdown(
            f'<div class="hist-wrap"><table class="hist-table">'
            f'<thead><tr><th>#</th><th>Exercise</th><th>Reps</th><th>Sets</th><th>Duration</th><th>Date</th></tr></thead>'
            f'<tbody>{"".join(rows_html)}</tbody>'
            f'</table></div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div class="empty-history">'
            '<div class="empty-history-title">No sessions logged yet</div>'
            '<div class="empty-history-sub">Complete a set during a live workout and your telemetry will appear here automatically.</div>'
            '</div>',
            unsafe_allow_html=True,
        )


def main():
    st.set_page_config(
        page_icon="⚡",
        page_title=APP_NAME,
        initial_sidebar_state="expanded",
        layout="wide",
    )

    load_css(os.path.join(os.getcwd(), "static", "style.css"))
    inject_local_font(os.path.join(os.getcwd(), "static", "AdobeClean.otf"), "AdobeClean")

    init_db()

    if not render_login_wall():
        return

    initial_session_defaults()

    if "pending_plan_exercise" in st.session_state:
        st.session_state.plan_exercise = st.session_state.pop("pending_plan_exercise")

    if st.session_state.get("plan_exercise") not in FITNESS_EXERCISES:
        st.session_state.plan_exercise = FITNESS_EXERCISES[0]

    if "active_view" not in st.session_state:
        st.session_state.active_view = "coach"

    if "voice_pipeline" not in st.session_state:
        try:
            api_key = os.environ.get("GROQ_API_KEY", "")

            if not api_key and hasattr(st, "secrets") and "GROQ_API_KEY" in st.secrets:
                api_key = st.secrets["GROQ_API_KEY"]

            if api_key:
                groq_client = Groq(api_key=api_key)
                llm_coach = LLMCoach(groq_client)
                tts = TextToSpeech()
                st.session_state.voice_pipeline = VoicePipeline(llm_coach, tts)
            else:
                st.session_state.voice_pipeline = None
        except Exception:
            st.session_state.voice_pipeline = None

    workout_started = st.session_state.get("workout_started", False)
    username = st.session_state.get("username") or "Athlete"
    safe_username = html.escape(username)
    avatar_char = html.escape(username[0].upper())

    # ── SIDEBAR CONTROL DECK ────────────────────────────────────────
    with st.sidebar:
        st.markdown(
            '<div class="sb-brand">'
            '<div class="sb-mark">FA</div>'
            '<div><div class="sb-title" style="font-size:0.86rem;letter-spacing:0.02em;">FIT-AI-PERSONAL</div>'
            '<div class="sb-sub">FITNESS-COACH</div></div>'
            '</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            f'<div class="sb-athlete">'
            f'<div class="sb-avatar">{avatar_char}</div>'
            f'<div class="sb-athlete-meta">'
            f'<div class="sb-athlete-label">Active Athlete</div>'
            f'<div class="sb-athlete-name">{safe_username}</div>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        st.divider()
        st.markdown('<div class="sb-section-label">Workout Plan</div>', unsafe_allow_html=True)

        if not workout_started:
            plan_exercise = st.selectbox("Exercise", options=FITNESS_EXERCISES, key="plan_exercise")
            meta = EXERCISE_META.get(plan_exercise, {"focus": "", "tip": ""})

            st.markdown(
                f'<div class="sb-focus-chip"><strong>{html.escape(meta["focus"])}</strong><br>{html.escape(meta["tip"])}</div>',
                unsafe_allow_html=True,
            )

            col_s, col_r = st.columns(2)
            with col_s:
                plan_sets = st.number_input("Sets", min_value=0, max_value=50, key="plan_sets", step=1)
            with col_r:
                rep_lbl = "Hold Sec / Set" if plan_exercise in HOLD_EXERCISES else "Reps / Set"
                plan_reps = st.number_input(rep_lbl, min_value=0, max_value=300, key="plan_reps", step=1)

            st.markdown("<div style='height: 0.45rem;'></div>", unsafe_allow_html=True)

            start_session_button = st.button("Start Workout →", width="stretch", key="start_session_button", type="primary")

            if start_session_button:
                st.session_state.exercise_type = plan_exercise
                st.session_state.target_sets = int(plan_sets)
                st.session_state.reps_per_set = int(plan_reps)
                st.session_state.reps = 0
                st.session_state.sets_completed = 0
                st.session_state.current_set_reps = 0
                st.session_state.workout_completed = False
                st.session_state.workout_started = True
                st.session_state.active_view = "coach"
                st.session_state.set_cycle_started_at = time.time()
                st.session_state.last_saved_sets_completed = 0

                if st.session_state.voice_pipeline:
                    result = st.session_state.voice_pipeline.process_event(
                        event="workout_started",
                        exercise=plan_exercise,
                        metrics={},
                    )
                    if result:
                        st.session_state.audio_to_play, st.session_state.coach_feedback = result

                st.session_state.last_notified_sets_completed = 0
                st.session_state.last_notified_workout_complete = False
                st.rerun()
        else:
            exercise = st.session_state.get("exercise_type")
            sets = st.session_state.get("target_sets")
            reps = st.session_state.get("reps_per_set")
            total_reps = st.session_state.get("reps", 0)
            sets_completed = st.session_state.get("sets_completed", 0)

            st.markdown(
                f'<div class="sb-plan-card">'
                f'<div class="sb-plan-name">{html.escape(str(exercise))}</div>'
                f'<div class="sb-plan-meta">{sets} Sets × {reps} Reps · {sets_completed}/{sets} Done · {total_reps} Total</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

            end_session_button = st.button("■ End Workout", key="end_session_button", width="stretch")

            if end_session_button:
                st.session_state.workout_started = False

                if st.session_state.voice_pipeline:
                    result = st.session_state.voice_pipeline.process_event(
                        event="workout_completed",
                        exercise=exercise,
                        metrics={},
                    )
                    if result:
                        st.session_state.audio_to_play, st.session_state.coach_feedback = result

                st.rerun()

        st.divider()
        voice_state = "ONLINE" if st.session_state.get("voice_pipeline") else "OFFLINE"
        st.markdown(
            f'<div class="sb-focus-chip" style="display:flex;justify-content:space-between;align-items:center;">'
            f'<span>Voice Coach</span><strong style="color:{"#ff6b4a" if voice_state == "ONLINE" else "#9b9690"};">{voice_state}</strong>'
            f'</div>',
            unsafe_allow_html=True,
        )

        if st.button("Switch Athlete", key="sign_out_btn", width="stretch"):
            for k in [
                "user_id", "username", "coach_feedback", "audio_to_play",
                "nutrition_messages", "auth_mode", "auth_step",
                "auth_pending_user", "forgot_step", "forgot_user",
            ]:
                st.session_state.pop(k, None)
            st.session_state.workout_started = False
            st.session_state.active_view = "coach"
            st.rerun()

    # ── TOP COMMAND MASTHEAD ────────────────────────────────────────
    if workout_started:
        if st.session_state.get("workout_completed"):
            pill_cls, pill_txt = "complete", "TARGET COMPLETE"
        else:
            pill_cls, pill_txt = "live", "LIVE TRACKING"
    else:
        pill_cls, pill_txt = "", "STANDBY"

    voice_pill = "VOICE ON" if st.session_state.get("voice_pipeline") else "VOICE OFF"

    st.markdown(
        f'<div class="hud-topbar">'
        f'<div class="hud-brand-group">'
        f'<div class="hud-kicker">COMPUTER VISION · FORM ACADEMY · NUTRITION AI</div>'
        f'<div class="hud-wordmark" style="font-size:1.38rem;">{APP_NAME}</div>'
        f'</div>'
        f'<div class="hud-status-cluster">'
        f'<div class="status-pill">{voice_pill}</div>'
        f'<div class="status-pill {pill_cls}"><span class="pulse-dot"></span>{pill_txt}</div>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # ── MODE NAVIGATION BAR ─────────────────────────────────────────
    active_view = st.session_state.active_view
    nav1, nav2, nav3, nav4 = st.columns(4, gap="small")
    with nav1:
        if st.button("Live Coach", key="nav_coach", width="stretch", type="primary" if active_view == "coach" else "secondary"):
            st.session_state.active_view = "coach"
            st.rerun()
    with nav2:
        if st.button("Yoga Studio", key="nav_yoga", width="stretch", type="primary" if active_view == "yoga" else "secondary"):
            st.session_state.active_view = "yoga"
            st.rerun()
    with nav3:
        if st.button("Learn Exercises", key="nav_learn", width="stretch", type="primary" if active_view == "learn" else "secondary"):
            st.session_state.active_view = "learn"
            st.rerun()
    with nav4:
        if st.button("Food & Supplements AI", key="nav_nutrition", width="stretch", type="primary" if active_view == "nutrition" else "secondary"):
            st.session_state.active_view = "nutrition"
            st.rerun()

    st.markdown("<div style='height: 0.65rem;'></div>", unsafe_allow_html=True)

    # ── VIEW ROUTING ────────────────────────────────────────────────
    if active_view == "yoga":
        render_yoga_studio()
        return

    if active_view == "learn":
        render_exercise_guide()
        return

    if active_view == "nutrition":
        render_nutrition_chatbot()
        return

    # ── LIVE COACH VIEW ─────────────────────────────────────────────
    if st.session_state.get("audio_to_play"):
        autoplay_audio(st.session_state.audio_to_play)

    if st.session_state.get("coach_feedback"):
        safe_fb = html.escape(str(st.session_state.coach_feedback))
        st.markdown(
            f'<div class="coach-banner">'
            f'<div class="eq-bars"><span></span><span></span><span></span><span></span></div>'
            f'<div><div class="coach-label">AI Coach Cue</div><div class="coach-text">{safe_fb}</div></div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    if not workout_started:
        armed_ex = st.session_state.get("plan_exercise", EXERCISE_OPTIONS[0])
        armed_sets = int(st.session_state.get("plan_sets", 3) or 0)
        armed_reps = int(st.session_state.get("plan_reps", 10) or 0)
        armed_is_hold = armed_ex in HOLD_EXERCISES
        armed_meta = EXERCISE_META.get(armed_ex, {"code": "EX-00", "focus": "", "checks": [], "tip": ""})

        chips_html = "".join(
            f'<span class="checkpoint-chip">{html.escape(c)}</span>' for c in armed_meta["checks"]
        )

        st.markdown(
            f'<div class="mission-hero">'
            f'<div class="mission-grid">'
            f'<div>'
            f'<div class="mission-tag">// {html.escape(armed_meta["code"])} · ARMED &amp; READY</div>'
            f'<div class="mission-title">Lock In Your <em>{html.escape(armed_ex)}</em></div>'
            f'<p class="mission-desc">{html.escape(armed_meta["tip"])} Adjust sets and {"hold seconds" if armed_is_hold else "reps"} in the sidebar, then launch the live camera stream.</p>'
            f'</div>'
            f'<div>'
            f'<div class="mission-stats">'
            f'<div class="mission-stat-box"><div class="mission-stat-val">{armed_sets}</div><div class="mission-stat-lbl">Sets</div></div>'
            f'<div class="mission-stat-box"><div class="mission-stat-val">{armed_reps}{"s" if armed_is_hold else ""}</div><div class="mission-stat-lbl">{"Hold" if armed_is_hold else "Reps"}</div></div>'
            f'<div class="mission-stat-box"><div class="mission-stat-val">{armed_sets * armed_reps}{"s" if armed_is_hold else ""}</div><div class="mission-stat-lbl">{"Total" if armed_is_hold else "Volume"}</div></div>'
            f'</div>'
            f'<div class="checkpoint-strip">{chips_html}</div>'
            f'</div>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            f'<div class="sec-header" style="margin-top:0.2rem;">'
            f'<div class="sec-title">Strength &amp; Cardio ({len(FITNESS_EXERCISES)})</div>'
            f'<div class="sec-meta">LIVE REP &amp; HOLD TRACKING</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
        fit_cards = []
        for ex_name in FITNESS_EXERCISES:
            m = EXERCISE_META.get(ex_name, {"code": "EX", "focus": ""})
            armed_cls = " armed" if ex_name == armed_ex else ""
            status_tag = "ARMED" if ex_name == armed_ex else "READY"
            fit_cards.append(
                f'<div class="arsenal-card{armed_cls}">'
                f'<div class="arsenal-idx"><span>{html.escape(m["code"])}</span><span>{status_tag}</span></div>'
                f'<div class="arsenal-name">{html.escape(ex_name)}</div>'
                f'<div class="arsenal-focus">{html.escape(m["focus"])}</div>'
                f'</div>'
            )
        st.markdown(f'<div class="arsenal-grid">{"".join(fit_cards)}</div>', unsafe_allow_html=True)

        q1, q2, q3 = st.columns(3, gap="small")
        with q1:
            if st.button("Open Yoga Studio →", key="home_open_yoga", width="stretch"):
                st.session_state.active_view = "yoga"
                st.rerun()
        with q2:
            if st.button(f"Learn {armed_ex.replace(' (Dumbbell)', '')} →", key="home_open_guide", width="stretch"):
                st.session_state.guide_selected_ex = armed_ex
                st.session_state.active_view = "learn"
                st.rerun()
        with q3:
            if st.button("Food & Supplement AI →", key="home_open_nut", width="stretch"):
                st.session_state.active_view = "nutrition"
                st.rerun()
    else:
        exercise = st.session_state.get("exercise_type", "Squats")
        target_sets = int(st.session_state.get("target_sets", 0) or 0)
        reps_per_set = int(st.session_state.get("reps_per_set", 0) or 0)

        col_cam, col_tele = st.columns([1.68, 1], gap="medium")

        with col_cam:
            st.markdown(
                f'<div class="cam-header">'
                f'<span>OPTICAL FEED · <strong>{html.escape(str(exercise)).upper()}</strong></span>'
                f'<span>TARGET: {target_sets} × {reps_per_set}</span>'
                f'</div>',
                unsafe_allow_html=True,
            )

            rtc_cfg, has_turn = get_rtc_configuration()
            if not has_turn:
                with st.expander("Cloud camera taking long? Enable free TURN relay or use Snapshot Mode", expanded=False):
                    st.caption(
                        "On **Streamlit Community Cloud**, direct WebRTC needs a **TURN relay** to pass cloud NAT/firewalls. "
                        "Add a free **Metered.ca** (or Twilio / Coturn) key under **App Settings → Secrets**:"
                    )
                    st.code(
                        'METERED_APP_NAME = "your-app-name"\n'
                        'METERED_API_KEY  = "your-metered-api-key"\n\n'
                        '# OR Twilio:\n'
                        '# TWILIO_ACCOUNT_SID = "AC..."\n'
                        '# TWILIO_AUTH_TOKEN  = "..."\n\n'
                        '# OR manual TURN:\n'
                        '# TURN_URL      = "turn:host:3478"\n'
                        '# TURN_USER     = "user"\n'
                        '# TURN_PASSWORD = "pass"',
                        language="toml",
                    )

            context = webrtc_streamer(
                key="exercise-analysis",
                mode=WebRtcMode.SENDRECV,
                video_processor_factory=VideoProcessorClass,
                rtc_configuration=rtc_cfg,
                media_stream_constraints={"video": True, "audio": False},
                async_processing=True,
            )

            st.markdown('<div class="cam-footer-bar"></div>', unsafe_allow_html=True)

            sync_metrics_update(context)
            inject_webrtc_styles()

            with st.expander("Instant Form Check — Snapshot Mode (Works Without TURN/WebRTC)", expanded=False):
                snap = st.camera_input("Take a pose snapshot", key="coach_snap_input")
                if snap is not None:
                    rgb_img, snap_metrics = analyze_snapshot_bytes(snap.getvalue(), exercise)
                    if rgb_img is not None:
                        st.image(rgb_img, caption=f"{exercise} — Pose Analysis", width="stretch")
                        if snap_metrics.get("pose_detected"):
                            for mk, mv in snap_metrics.items():
                                if mk not in ("reps", "pose_detected"):
                                    st.session_state[mk] = mv
                        else:
                            st.warning("No full pose detected — step back slightly and face the camera.")

        with col_tele:
            _render_telemetry_panel(exercise)

        if context.state.playing:
            time.sleep(0.25)
            st.rerun()

    _render_session_log()


if __name__ == "__main__":
    main()
