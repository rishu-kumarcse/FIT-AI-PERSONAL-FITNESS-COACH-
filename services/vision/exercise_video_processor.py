import os
from pathlib import Path
import cv2
import av
import numpy as np
import mediapipe as mp
import streamlit as st
import threading
from streamlit_webrtc import VideoProcessorBase
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from detectors.squat import SquatDetector
from detectors.pushup import PushUpDetector
from detectors.biceps_curl import BicepsCurlDetector
from detectors.shoulder_press import ShoulderPressDetector
from detectors.lunges import LungesDetector
from detectors.fitness_extras import (
    HighKneesDetector,
    JumpingJacksDetector,
    PlankHoldDetector,
)
from detectors.yoga_poses import (
    CobraPoseDetector,
    DownwardDogDetector,
    TreePoseDetector,
    WarriorIIDetector,
)
from services.config.workout_config import POSE_CONNECTIONS


# Obsidian Charcoal & Coral Telemetry Palette (BGR for OpenCV)
_BGR_VOLT = (74, 107, 255)     # #FF6B4A Coral Orange
_BGR_CYAN = (35, 166, 245)     # #F5A623 Warm Amber
_BGR_AMBER = (66, 185, 245)    # #F5B942 Amber
_BGR_EMBER = (95, 90, 255)     # #FF5A5F Coral Red
_BGR_OBSIDIAN = (13, 11, 11)   # #0B0B0D Charcoal
_BGR_WHITE = (237, 243, 246)   # #F6F3ED Warm Ivory
_BGR_MUTED = (144, 150, 155)   # #9B9690 Stone Gray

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


def _status_color(value):
    if value in _BAD_STATUSES:
        return _BGR_EMBER
    if value in _WARN_STATUSES:
        return _BGR_AMBER
    if value == "N/A":
        return _BGR_MUTED
    return _BGR_VOLT


_MODEL_PATH = str(
    Path(__file__).resolve().parent.parent.parent / "ml_models" / "pose_landmarker_full.task"
)


def _build_detectors():
    return {
        "Squats": SquatDetector(),
        "Push-ups": PushUpDetector(),
        "Biceps Curls (Dumbbell)": BicepsCurlDetector(),
        "Shoulder Press": ShoulderPressDetector(),
        "Lunges": LungesDetector(),
        "Jumping Jacks": JumpingJacksDetector(),
        "High Knees": HighKneesDetector(),
        "Plank Hold": PlankHoldDetector(),
        "Yoga: Tree Pose": TreePoseDetector(),
        "Yoga: Warrior II": WarriorIIDetector(),
        "Yoga: Downward Dog": DownwardDogDetector(),
        "Yoga: Cobra Pose": CobraPoseDetector(),
    }


@st.cache_resource
def _get_image_landmarker():
    base_option = python.BaseOptions(
        model_asset_path=_MODEL_PATH,
        delegate=python.BaseOptions.Delegate.CPU,
    )
    options = vision.PoseLandmarkerOptions(
        base_options=base_option,
        running_mode=vision.RunningMode.IMAGE,
        min_pose_detection_confidence=0.6,
        min_pose_presence_confidence=0.6,
        min_tracking_confidence=0.6,
        output_segmentation_masks=False,
    )
    return vision.PoseLandmarker.create_from_options(options)


def analyze_snapshot_frame(rgb_image: np.ndarray, exercise_type: str) -> tuple[np.ndarray, dict]:
    """
    Run MediaPipe PoseLandmarker on a single RGB image (from st.camera_input).
    Works over pure HTTPS on Streamlit Community Cloud with zero WebRTC/TURN needed.
    Returns (annotated_rgb_image, metrics_dict).
    """
    image_bgr = cv2.cvtColor(np.asarray(rgb_image, dtype=np.uint8), cv2.COLOR_RGB2BGR)
    landmarker = _get_image_landmarker()
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.asarray(rgb_image, dtype=np.uint8))
    result = landmarker.detect(mp_image)

    helper = VideoProcessorClass.__new__(VideoProcessorClass)
    detectors = _build_detectors()

    if result.pose_landmarks:
        landmarks = result.pose_landmarks[0]
        helper._draw_skeleton(image_bgr, landmarks)
        detector = detectors.get(exercise_type)
        if detector:
            metrics = detector.process(landmarks)
            metrics["pose_detected"] = True
            helper._draw_overlays(image_bgr, metrics, exercise_type)
        else:
            metrics = {"pose_detected": True}
    else:
        helper._draw_no_pose_warnings(image_bgr)
        metrics = {"pose_detected": False}

    annotated_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
    return annotated_rgb, metrics


class VideoProcessorClass(VideoProcessorBase):
    def __init__(self):
        self._lock = threading.Lock()
        self._latest_metrics = None
        self._exercise_type = "Squats"

        base_option = python.BaseOptions(
            model_asset_path=_MODEL_PATH,
            delegate=python.BaseOptions.Delegate.CPU,
        )

        options = vision.PoseLandmarkerOptions(
            base_options=base_option,
            running_mode=vision.RunningMode.VIDEO,
            min_pose_detection_confidence=0.7,
            min_pose_presence_confidence=0.7,
            min_tracking_confidence=0.7,
            output_segmentation_masks=False
        )

        self._landmarker = vision.PoseLandmarker.create_from_options(options)
        self._detectors = _build_detectors()

        self._frame_timestamps_ms = 0

    def set_latest_metrics(self, metrics):
        with self._lock:
            self._latest_metrics = metrics.copy()

    def get_latest_metrics(self):
        with self._lock:
            return None if self._latest_metrics is None else self._latest_metrics.copy()

    def set_exercise(self, exercise_type):
        with self._lock:
            self._exercise_type = exercise_type

    def get_exercise(self):
        with self._lock:
            return self._exercise_type

    def _draw_hud_corners(self, img, color=_BGR_VOLT):
        h, w = img.shape[:2]
        arm = max(18, min(w, h) // 18)
        m = 14
        t = 2
        # Top-left
        cv2.line(img, (m, m), (m + arm, m), color, t, cv2.LINE_AA)
        cv2.line(img, (m, m), (m, m + arm), color, t, cv2.LINE_AA)
        # Top-right
        cv2.line(img, (w - m, m), (w - m - arm, m), color, t, cv2.LINE_AA)
        cv2.line(img, (w - m, m), (w - m, m + arm), color, t, cv2.LINE_AA)
        # Bottom-left
        cv2.line(img, (m, h - m), (m + arm, h - m), color, t, cv2.LINE_AA)
        cv2.line(img, (m, h - m), (m, h - m - arm), color, t, cv2.LINE_AA)
        # Bottom-right
        cv2.line(img, (w - m, h - m), (w - m - arm, h - m), color, t, cv2.LINE_AA)
        cv2.line(img, (w - m, h - m), (w - m, h - m - arm), color, t, cv2.LINE_AA)

    def _draw_translucent_bar(self, img, x1, y1, x2, y2, alpha=0.72, accent=_BGR_VOLT):
        overlay = img.copy()
        cv2.rectangle(overlay, (x1, y1), (x2, y2), _BGR_OBSIDIAN, -1)
        cv2.addWeighted(overlay, alpha, img, 1 - alpha, 0, img)
        cv2.rectangle(img, (x1, y1), (x1 + 4, y2), accent, -1)

    def _draw_skeleton(self, img, landmarks):
        h, w = img.shape[:2]

        # Draw crisp glowing volt skeleton lines
        for start_idx, end_idx in POSE_CONNECTIONS:
            p1 = landmarks[start_idx]
            p2 = landmarks[end_idx]

            if p1.visibility > 0.7 and p2.visibility > 0.7:
                pt1 = (int(p1.x * w), int(p1.y * h))
                pt2 = (int(p2.x * w), int(p2.y * h))
                cv2.line(img, pt1, pt2, (35, 48, 120), 6, cv2.LINE_AA)
                cv2.line(img, pt1, pt2, _BGR_VOLT, 2, cv2.LINE_AA)

        # Draw crisp cyan-ringed white joint nodes
        for lm in landmarks:
            if lm.visibility > 0.7:
                pt = (int(lm.x * w), int(lm.y * h))
                cv2.circle(img, pt, 6, _BGR_CYAN, -1, cv2.LINE_AA)
                cv2.circle(img, pt, 3, _BGR_WHITE, -1, cv2.LINE_AA)

    def _draw_no_pose_warnings(self, img):
        h, w = img.shape[:2]
        self._draw_hud_corners(img, _BGR_EMBER)
        bar_w = min(w - 40, 400)
        x1 = (w - bar_w) // 2
        y1 = h // 2 - 36
        self._draw_translucent_bar(img, x1, y1, x1 + bar_w, y1 + 72, alpha=0.82, accent=_BGR_EMBER)

        cv2.putText(
            img,
            "NO POSE DETECTED",
            (x1 + 20, y1 + 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.72,
            _BGR_EMBER,
            2,
            cv2.LINE_AA,
        )
        cv2.putText(
            img,
            "STEP FULLY INTO CAMERA FRAME",
            (x1 + 20, y1 + 56),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.48,
            _BGR_WHITE,
            1,
            cv2.LINE_AA,
        )

    def _draw_hud_banner(self, img, segments):
        """segments: list of (label, value, color)"""
        h, w = img.shape[:2]
        y2 = h - 18
        y1 = y2 - 42
        accent = segments[0][2] if segments else _BGR_VOLT
        self._draw_translucent_bar(img, 18, y1, w - 18, y2, alpha=0.78, accent=accent)

        x = 34
        for idx, (label, value, color) in enumerate(segments):
            txt = f"{label}: {value}"
            cv2.putText(
                img,
                txt,
                (x, y1 + 27),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                color,
                2,
                cv2.LINE_AA,
            )
            (tw, _), _ = cv2.getTextSize(txt, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 2)
            x += tw + 26
            if idx < len(segments) - 1:
                cv2.line(img, (x - 14, y1 + 10), (x - 14, y2 - 10), _BGR_MUTED, 1)

    def _draw_overlays(self, img, metrics, ex_type):
        self._draw_hud_corners(img, _BGR_VOLT)
        if ex_type == "Squats":
            self._draw_squats_overlays(img, metrics)
        elif ex_type == "Push-ups":
            self._draw_pushup_overlays(img, metrics)
        elif ex_type == "Biceps Curls (Dumbbell)":
            self._draw_curl_overlays(img, metrics)
        elif ex_type == "Shoulder Press":
            self._draw_press_overlays(img, metrics)
        elif ex_type == "Lunges":
            self._draw_lunge_overlays(img, metrics)
        elif ex_type == "Jumping Jacks":
            self._draw_hud_banner(img, [
                ("JACK", metrics["jack_status"], _status_color(metrics["jack_status"])),
                ("ARMS", f"{metrics['arm_angle']}d", _BGR_CYAN),
            ])
        elif ex_type == "High Knees":
            self._draw_hud_banner(img, [
                ("KNEE", metrics["knee_status"], _status_color(metrics["knee_status"])),
                ("DRIVE", f"{metrics['knee_drive_angle']}d", _BGR_CYAN),
            ])
        elif ex_type == "Plank Hold":
            self._draw_hud_banner(img, [
                ("PLANK", metrics["plank_status"], _status_color(metrics["plank_status"])),
                ("HOLD", f"{metrics['hold_seconds']}s", _BGR_CYAN),
            ])
        elif ex_type.startswith("Yoga: "):
            self._draw_hud_banner(img, [
                ("POSE", metrics["pose_status"], _status_color(metrics["pose_status"])),
                ("HOLD", f"{metrics['hold_seconds']}s", _BGR_CYAN),
            ])

    def _draw_squats_overlays(self, img, metrics):
        depth = metrics["depth_status"]
        self._draw_hud_banner(img, [
            ("DEPTH", depth, _status_color(depth)),
            ("KNEE", f"{metrics['knee_angle']}d", _BGR_CYAN),
        ])

    def _draw_pushup_overlays(self, img, metrics):
        body = metrics["body_alignment"]
        hip = metrics["hip_status"]
        self._draw_hud_banner(img, [
            ("BODY", body, _status_color(body)),
            ("HIP", hip, _status_color(hip)),
        ])

    def _draw_curl_overlays(self, img, metrics):
        swing = metrics["swing_status"]
        shld = metrics["shoulder_status"]
        self._draw_hud_banner(img, [
            ("SWING", swing, _status_color(swing)),
            ("SHOULDER", shld, _status_color(shld)),
        ])

    def _draw_press_overlays(self, img, metrics):
        ext = metrics["extension_status"]
        back = metrics["back_arch_status"]
        self._draw_hud_banner(img, [
            ("EXT", ext, _status_color(ext)),
            ("BACK", back, _status_color(back)),
        ])

    def _draw_lunge_overlays(self, img, metrics):
        bal = metrics["balance_status"]
        self._draw_hud_banner(img, [
            ("BALANCE", bal, _status_color(bal)),
            ("KNEE", f"{metrics['front_knee_angle']}d", _BGR_CYAN),
        ])

    def recv(self, frame):
        image = np.asarray(
            cv2.flip(frame.to_ndarray(format="bgr24"), 1),
            dtype=np.uint8
        )

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        )

        self._frame_timestamps_ms += 30
        result = self._landmarker.detect_for_video(mp_image, self._frame_timestamps_ms)

        if result.pose_landmarks:
            landmarks = result.pose_landmarks[0]

            self._draw_skeleton(image, landmarks)

            ex_type = self.get_exercise()

            detector = self._detectors.get(ex_type)

            if detector:
                metrics = detector.process(landmarks)

                metrics["pose_detected"] = True

                self._draw_overlays(image, metrics, ex_type)

                self.set_latest_metrics(metrics)
        else:
            self._draw_no_pose_warnings(image)

            with self._lock:
                if self._latest_metrics is not None:
                    self._latest_metrics["pose_detected"] = False
                else:
                    self._latest_metrics = {"pose_detected": False}

        return av.VideoFrame.from_ndarray(image, format="bgr24")
