import html
import time
import pandas as pd
import streamlit as st
from streamlit_webrtc import WebRtcMode, webrtc_streamer

from services.config.workout_config import YOGA_POSES
from services.persistence.exercise_repository import get_users_exercises
from services.tracking.metrics import sync_metrics_update
from services.ui.exercise_guide import EXERCISE_GUIDES
from services.ui.style_loader import inject_webrtc_styles
from services.vision.exercise_video_processor import (
    VideoProcessorClass,
    analyze_snapshot_bytes,
)
from services.vision.webrtc_patch import get_rtc_configuration, patch_webrtc_shutdown

patch_webrtc_shutdown()


SANSKRIT_NAMES = {
    "Yoga: Tree Pose": "Vrikshasana",
    "Yoga: Warrior II": "Virabhadrasana II",
    "Yoga: Downward Dog": "Adho Mukha Svanasana",
    "Yoga: Cobra Pose": "Bhujangasana",
}

_YOGA_BAD = {"STRAIGHTEN LEG", "LIFT HIPS HIGH", "LIFT CHEST"}
_YOGA_WARN = {
    "LEVEL SHOULDERS", "LIFT FOOT", "BEND FRONT KNEE", "STRAIGHTEN BACK",
    "LEVEL ARMS", "LENGTHEN LEGS", "PRESS CHEST BACK", "SOFTEN ARCH", "PRESS UP GENTLY",
}


def _yoga_badge_cls(status: str) -> str:
    if status in _YOGA_BAD:
        return "bad"
    if status in _YOGA_WARN:
        return "warn"
    if status == "N/A":
        return ""
    return "good"


def _format_duration(seconds: float) -> str:
    sec = int(max(0, round(seconds or 0)))
    if sec < 60:
        return f"{sec}s"
    mins, rem = divmod(sec, 60)
    return f"{mins}m {rem:02d}s"


def _render_yoga_telemetry(pose_name: str) -> None:
    hold_s = int(st.session_state.get("hold_seconds", 0) or 0)
    total_reps = int(st.session_state.get("reps", 0) or 0)
    current_set_reps = int(st.session_state.get("current_set_reps", 0) or 0)
    target_sets = int(st.session_state.get("target_sets", 0) or 0)
    secs_per_set = int(st.session_state.get("reps_per_set", 0) or 0)
    sets_completed = int(st.session_state.get("sets_completed", 0) or 0)

    total_target = max(1, target_sets * secs_per_set) if (target_sets > 0 and secs_per_set > 0) else 0
    progress_pct = min(100, int((total_reps / total_target) * 100)) if total_target > 0 else 0
    denom_txt = f"/ {secs_per_set}s" if secs_per_set > 0 else "SEC"

    pose_status = str(st.session_state.get("pose_status", "N/A") or "N/A")
    badge_cls = _yoga_badge_cls(pose_status)

    if pose_name == "Yoga: Tree Pose":
        angle_lbl, angle_val = "Standing Leg Angle", int(st.session_state.get("standing_angle", 0) or 0)
    elif pose_name == "Yoga: Warrior II":
        angle_lbl, angle_val = "Front Knee Angle", int(st.session_state.get("front_knee_angle", 0) or 0)
    elif pose_name == "Yoga: Downward Dog":
        angle_lbl, angle_val = "Hip V-Apex Angle", int(st.session_state.get("hip_apex_angle", 0) or 0)
    else:
        angle_lbl, angle_val = "Spinal Arch Angle", int(st.session_state.get("back_angle", 0) or 0)

    pct = max(0, min(100, int((angle_val / 180.0) * 100)))

    st.markdown(
        f'<div class="tele-hero" style="border-color:rgba(245,166,35,0.45);">'
        f'<div class="tele-kicker"><span>CURRENT HOLD</span><span>{progress_pct}% TOTAL</span></div>'
        f'<div class="tele-rep-row">'
        f'<span class="tele-rep-big" style="color:#f5a623;">{current_set_reps:02d}s</span>'
        f'<span class="tele-rep-denom">{denom_txt}</span>'
        f'</div>'
        f'<div class="tele-bar-track"><div class="tele-bar-fill" style="width:{progress_pct}%;background:linear-gradient(90deg,#f5a623,#ff6b4a);"></div></div>'
        f'<div class="tele-mini-grid">'
        f'<div class="tele-mini"><div class="tele-mini-lbl">ALIGNED TIME</div><div class="tele-mini-val">{hold_s}s</div></div>'
        f'<div class="tele-mini"><div class="tele-mini-lbl">ROUNDS DONE</div><div class="tele-mini-val">{sets_completed} / {target_sets}</div></div>'
        f'</div>'
        f'</div>'
        f'<div class="tele-card">'
        f'<div class="tele-card-top">'
        f'<span class="tele-card-lbl">{html.escape(angle_lbl)}</span>'
        f'<span class="tele-angle-val">{angle_val}°</span>'
        f'</div>'
        f'<div class="angle-track"><div class="angle-fill" style="width:{pct}%;"></div></div>'
        f'</div>'
        f'<div class="tele-card">'
        f'<div class="tele-card-top">'
        f'<span class="tele-card-lbl">Alignment</span>'
        f'<span class="form-badge {badge_cls}">{html.escape(pose_status)}</span>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def _render_yoga_log() -> None:
    st.markdown(
        '<div class="sec-header">'
        '<div class="sec-title">Yoga Practice Log</div>'
        '<div class="sec-meta">MINDFULNESS &amp; HOLD HISTORY</div>'
        '</div>',
        unsafe_allow_html=True,
    )
    user_id = st.session_state.get("user_id", 0)
    if not isinstance(user_id, int):
        return

    rows = [r for r in get_users_exercises(user_id) if str(r["exercise_name"]).startswith("Yoga: ")]
    if not rows:
        st.markdown(
            '<div class="empty-history">'
            '<div class="empty-history-title">No yoga sessions logged yet</div>'
            '<div class="empty-history-sub">Hold an aligned pose to finish your first round and track your progress here.</div>'
            '</div>',
            unsafe_allow_html=True,
        )
        return

    df = pd.DataFrame([
        {
            "Asana": r["exercise_name"].replace("Yoga: ", ""),
            "Hold (s)": r["reps"],
            "Rounds": r["sets"],
            "Time (sec)": r["time"],
            "Date": r["created_at"],
        }
        for r in rows
    ])
    df["Date"] = pd.to_datetime(df["Date"]).dt.date
    agg_df = (
        df.groupby(["Asana", "Date"])
        .agg({"Hold (s)": "sum", "Rounds": "sum", "Time (sec)": "sum"})
        .reset_index()
        .sort_values(by="Date", ascending=False)
    )

    total_hold = int(agg_df["Hold (s)"].sum())
    total_rounds = int(agg_df["Rounds"].sum())
    total_time = float(agg_df["Time (sec)"].sum())
    total_days = int(agg_df["Date"].nunique())

    st.markdown(
        f'<div class="kpi-grid">'
        f'<div class="kpi-card accent"><div class="kpi-lbl">Aligned Hold</div><div class="kpi-val">{_format_duration(total_hold)}</div></div>'
        f'<div class="kpi-card"><div class="kpi-lbl">Total Rounds</div><div class="kpi-val">{total_rounds:,}</div></div>'
        f'<div class="kpi-card cyan"><div class="kpi-lbl">Mat Time</div><div class="kpi-val">{_format_duration(total_time)}</div></div>'
        f'<div class="kpi-card"><div class="kpi-lbl">Practice Days</div><div class="kpi-val">{total_days}</div></div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    rows_html = "".join(
        f'<tr>'
        f'<td class="hist-num">{idx:02d}</td>'
        f'<td><span class="hist-ex-pill">{html.escape(str(rec["Asana"]))}</span></td>'
        f'<td class="hist-num">{int(rec["Hold (s)"])}s</td>'
        f'<td class="hist-num">{int(rec["Rounds"])}</td>'
        f'<td class="hist-num">{_format_duration(rec["Time (sec)"])}</td>'
        f'<td class="hist-num">{html.escape(str(rec["Date"]))}</td>'
        f'</tr>'
        for idx, rec in enumerate(agg_df.to_dict("records"), start=1)
    )
    st.markdown(
        f'<div class="hist-wrap"><table class="hist-table">'
        f'<thead><tr><th>#</th><th>Asana</th><th>Aligned Hold</th><th>Rounds</th><th>Duration</th><th>Date</th></tr></thead>'
        f'<tbody>{rows_html}</tbody>'
        f'</table></div>',
        unsafe_allow_html=True,
    )


def render_yoga_studio():
    if "yoga_subview" not in st.session_state:
        st.session_state.yoga_subview = "practice"
    if "yoga_selected_pose" not in st.session_state or st.session_state.yoga_selected_pose not in YOGA_POSES:
        st.session_state.yoga_selected_pose = YOGA_POSES[0]
    if "yoga_session_active" not in st.session_state:
        st.session_state.yoga_session_active = False

    st.markdown(
        '<div class="sec-header" style="margin-top:0.2rem;">'
        '<div class="sec-title">Yoga Studio · Alignment &amp; Breathwork</div>'
        '<div class="sec-meta">DEDICATED MINDFULNESS SPACE</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    sv1, sv2 = st.columns(2, gap="small")
    with sv1:
        if st.button(
            "Live Yoga Session",
            key="yoga_sub_practice",
            width="stretch",
            type="primary" if st.session_state.yoga_subview == "practice" else "secondary",
        ):
            st.session_state.yoga_subview = "practice"
            st.rerun()
    with sv2:
        if st.button(
            "Asana Library (Learn Poses)",
            key="yoga_sub_library",
            width="stretch",
            type="primary" if st.session_state.yoga_subview == "library" else "secondary",
        ):
            st.session_state.yoga_subview = "library"
            st.rerun()

    st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)

    # Pose Selector Row
    p_cols = st.columns(len(YOGA_POSES), gap="small")
    for idx, pose in enumerate(YOGA_POSES):
        short_lbl = pose.replace("Yoga: ", "")
        is_sel = st.session_state.yoga_selected_pose == pose
        with p_cols[idx]:
            if st.button(
                short_lbl,
                key=f"yoga_pick_{idx}",
                width="stretch",
                type="primary" if is_sel else "secondary",
            ):
                st.session_state.yoga_selected_pose = pose
                if st.session_state.yoga_session_active:
                    st.session_state.exercise_type = pose
                st.rerun()

    selected_pose = st.session_state.yoga_selected_pose
    g = EXERCISE_GUIDES[selected_pose]
    sanskrit = SANSKRIT_NAMES.get(selected_pose, "")

    # ── SUBVIEW 1: ASANA LIBRARY ────────────────────────────────────
    if st.session_state.yoga_subview == "library":
        col_info, col_action = st.columns([2.35, 1], gap="medium")
        with col_info:
            st.markdown(
                f'<div class="guide-hero" style="border-top-color:#f5a623;">'
                f'<div class="mission-tag">// {html.escape(g["code"])} · {html.escape(sanskrit.upper())}</div>'
                f'<div class="guide-title">{html.escape(selected_pose.replace("Yoga: ", ""))}</div>'
                f'<p class="mission-desc" style="max-width:none;">{html.escape(g["summary"])}</p>'
                f'<div class="guide-meta-strip">'
                f'<span class="checkpoint-chip">FOCUS: {html.escape(g["primary"])}</span>'
                f'<span class="checkpoint-chip">LEVEL: {html.escape(g["difficulty"])}</span>'
                f'<span class="checkpoint-chip">GEAR: {html.escape(g["equipment"])}</span>'
                f'</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
        with col_action:
            st.markdown(
                f'<div class="guide-cam-box">'
                f'<div class="tele-kicker"><span>BREATHWORK</span></div>'
                f'<p class="guide-cam-txt">{html.escape(g["breathing"])}</p>'
                f'<div class="tele-kicker" style="margin-top:0.7rem;"><span>CAMERA ANGLE</span></div>'
                f'<p class="guide-cam-txt">{html.escape(g["camera_angle"])}</p>'
                f'</div>',
                unsafe_allow_html=True,
            )
            if st.button(f"Practice {selected_pose.replace('Yoga: ', '')} →", key="yoga_lib_practice_btn", type="primary", width="stretch"):
                st.session_state.yoga_subview = "practice"
                st.rerun()

        st.markdown(
            '<div class="sec-header"><div class="sec-title">4-Phase Alignment Flow</div><div class="sec-meta">VISUAL POSTURE GUIDE</div></div>',
            unsafe_allow_html=True,
        )
        phase_cards = "".join(
            f'<div class="phase-card">'
            f'<div class="phase-step" style="color:#f5a623;">{html.escape(p["step"])}</div>'
            f'<div class="phase-svg-wrap">{p["svg"]}</div>'
            f'<div class="phase-title">{html.escape(p["title"])}</div>'
            f'<div class="phase-desc">{html.escape(p["desc"])}</div>'
            f'</div>'
            for p in g["phases"]
        )
        st.markdown(f'<div class="phase-grid">{phase_cards}</div>', unsafe_allow_html=True)

        col_s, col_m = st.columns([1.05, 1], gap="large")
        with col_s:
            st.markdown('<div class="sec-header"><div class="sec-title">Step-by-Step Cues</div><div class="sec-meta">ENTERING THE ASANA</div></div>', unsafe_allow_html=True)
            st.markdown(
                "".join(
                    f'<div class="guide-step-row"><div class="guide-step-num" style="background:#f5a623;">{i:02d}</div><div class="guide-step-txt">{html.escape(s)}</div></div>'
                    for i, s in enumerate(g["steps"], start=1)
                ),
                unsafe_allow_html=True,
            )
        with col_m:
            st.markdown('<div class="sec-header"><div class="sec-title">Alignment Mistakes &amp; Fixes</div><div class="sec-meta">MIND &amp; BODY SAFETY</div></div>', unsafe_allow_html=True)
            st.markdown(
                "".join(
                    f'<div class="mistake-card"><div class="mistake-bad">✕ {html.escape(m)}</div><div class="mistake-fix">✓ {html.escape(f)}</div></div>'
                    for m, f in g["mistakes"]
                ),
                unsafe_allow_html=True,
            )

        st.markdown(
            f'<div class="guide-extra-grid">'
            f'<div class="tele-card"><div class="tele-card-lbl" style="color:#f5a623;margin-bottom:0.3rem;">WARM-UP PREP</div><div class="guide-cam-txt">{html.escape(g["warmup"])}</div></div>'
            f'<div class="tele-card"><div class="tele-card-lbl" style="color:#ff6b4a;margin-bottom:0.3rem;">PROGRESSION PATH</div><div class="guide-cam-txt">{html.escape(g["progressions"])}</div></div>'
            f'</div>',
            unsafe_allow_html=True,
        )
        return

    # ── SUBVIEW 2: LIVE YOGA PRACTICE ───────────────────────────────
    if not st.session_state.yoga_session_active:
        c_left, c_right = st.columns([1.45, 1], gap="medium")
        with c_left:
            st.markdown(
                f'<div class="mission-hero" style="border-top:2px solid #f5a623;">'
                f'<div class="mission-tag">// {html.escape(g["code"])} · {html.escape(sanskrit.upper())}</div>'
                f'<div class="mission-title">Practice <em>{html.escape(selected_pose.replace("Yoga: ", ""))}</em></div>'
                f'<p class="mission-desc">{html.escape(g["camera_angle"])}</p>'
                f'<div class="guide-meta-strip">'
                f'<span class="checkpoint-chip">INHALE 4s</span>'
                f'<span class="checkpoint-chip">HOLD 4s</span>'
                f'<span class="checkpoint-chip">EXHALE 4s</span>'
                f'<span class="checkpoint-chip">REST 4s</span>'
                f'</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
        with c_right:
            st.markdown('<div class="sb-section-label">Session Setup</div>', unsafe_allow_html=True)
            y_sets = st.number_input("Rounds", min_value=1, max_value=20, value=3, step=1, key="yoga_plan_sets")
            y_secs = st.number_input("Hold Seconds / Round", min_value=5, max_value=180, value=30, step=5, key="yoga_plan_secs")
            if st.button(f"Start {selected_pose.replace('Yoga: ', '')} Session →", key="yoga_start_btn", type="primary", width="stretch"):
                st.session_state.exercise_type = selected_pose
                st.session_state.target_sets = int(y_sets)
                st.session_state.reps_per_set = int(y_secs)
                st.session_state.reps = 0
                st.session_state.hold_seconds = 0
                st.session_state.sets_completed = 0
                st.session_state.current_set_reps = 0
                st.session_state.workout_completed = False
                st.session_state.last_saved_sets_completed = 0
                st.session_state.set_cycle_started_at = time.time()
                st.session_state.yoga_session_active = True
                if st.session_state.get("voice_pipeline"):
                    res = st.session_state.voice_pipeline.process_event(
                        event="workout_started",
                        exercise=selected_pose,
                        metrics={},
                    )
                    if res:
                        st.session_state.audio_to_play, st.session_state.coach_feedback = res
                st.rerun()
    else:
        active_pose = st.session_state.get("exercise_type", selected_pose)
        target_sets = int(st.session_state.get("target_sets", 3) or 3)
        secs_per_set = int(st.session_state.get("reps_per_set", 30) or 30)

        col_cam, col_tele = st.columns([1.68, 1], gap="medium")
        with col_cam:
            st.markdown(
                f'<div class="cam-header">'
                f'<span>YOGA CAMERA · <strong style="color:#f5a623;">{html.escape(active_pose.replace("Yoga: ", "")).upper()}</strong></span>'
                f'<span>GOAL: {target_sets} × {secs_per_set}s</span>'
                f'</div>',
                unsafe_allow_html=True,
            )
            rtc_cfg, has_turn = get_rtc_configuration()
            if not has_turn:
                with st.expander("Cloud camera taking long? Enable free TURN relay or use Snapshot Mode", expanded=False):
                    st.caption(
                        "On **Streamlit Community Cloud**, WebRTC needs a **TURN relay** secret (`METERED_APP_NAME` + "
                        "`METERED_API_KEY`, `TWILIO_ACCOUNT_SID` + `TWILIO_AUTH_TOKEN`, or `TURN_URL`). "
                        "You can also use **Snapshot Mode** below without TURN."
                    )

            context = webrtc_streamer(
                key="yoga-analysis",
                mode=WebRtcMode.SENDRECV,
                video_processor_factory=VideoProcessorClass,
                rtc_configuration=rtc_cfg,
                media_stream_constraints={"video": True, "audio": False},
                async_processing=True,
            )
            st.markdown('<div class="cam-footer-bar" style="background:linear-gradient(90deg,#f5a623,#ff6b4a,transparent);"></div>', unsafe_allow_html=True)
            sync_metrics_update(context)
            inject_webrtc_styles()

            with st.expander("Instant Alignment Check — Snapshot Mode (Works Without TURN/WebRTC)", expanded=False):
                ysnap = st.camera_input("Take an asana snapshot", key="yoga_snap_input")
                if ysnap is not None:
                    rgb_img, snap_metrics = analyze_snapshot_bytes(ysnap.getvalue(), active_pose)
                    if rgb_img is not None:
                        st.image(rgb_img, caption=f"{active_pose.replace('Yoga: ', '')} — Alignment Analysis", width="stretch")
                        if snap_metrics.get("pose_detected"):
                            for mk, mv in snap_metrics.items():
                                if mk not in ("reps", "pose_detected"):
                                    st.session_state[mk] = mv
                        else:
                            st.warning("No full pose detected — step back slightly so your full body fits in frame.")

        with col_tele:
            _render_yoga_telemetry(active_pose)
            if st.button("■ End Yoga Session", key="yoga_end_btn", width="stretch"):
                st.session_state.yoga_session_active = False
                st.rerun()

        if context.state.playing:
            time.sleep(0.25)
            st.rerun()

    # Quick Asana Overview Strip (4 SVG thumbnails)
    st.markdown(
        '<div class="sec-header"><div class="sec-title">Studio Sequence</div><div class="sec-meta">ALL 4 ASANAS</div></div>',
        unsafe_allow_html=True,
    )
    seq_cards = []
    for pose in YOGA_POSES:
        pg = EXERCISE_GUIDES[pose]
        peak_svg = pg["phases"][2]["svg"]
        armed_cls = " armed" if pose == selected_pose else ""
        seq_cards.append(
            f'<div class="phase-card{armed_cls}" style="border-color:{"#f5a623" if pose == selected_pose else "rgba(246,243,237,0.11)"};">'
            f'<div class="phase-step" style="color:#f5a623;">{html.escape(pg["code"])} · {html.escape(SANSKRIT_NAMES.get(pose, ""))}</div>'
            f'<div class="phase-svg-wrap">{peak_svg}</div>'
            f'<div class="phase-title">{html.escape(pose.replace("Yoga: ", ""))}</div>'
            f'<div class="phase-desc">{html.escape(pg["primary"])}</div>'
            f'</div>'
        )
    st.markdown(f'<div class="phase-grid">{"".join(seq_cards)}</div>', unsafe_allow_html=True)

    _render_yoga_log()
