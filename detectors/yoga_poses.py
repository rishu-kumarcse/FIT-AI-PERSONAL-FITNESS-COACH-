import time
from core.base_exercise import BaseExercise


class _HoldPoseBase(BaseExercise):
    """Shared smooth hold timer for static Yoga asanas."""

    def __init__(self):
        super().__init__()
        self.hold_seconds = 0.0
        self._last_ts = None

    def reset(self):
        self.reps = 0
        self.stage = None
        self.hold_seconds = 0.0
        self._last_ts = None

    def _tick_hold(self, active: bool) -> int:
        now = time.time()
        dt = 0.0 if self._last_ts is None else min(0.5, now - self._last_ts)
        self._last_ts = now
        if active:
            self.hold_seconds += dt
            self.reps = int(self.hold_seconds)
        return int(self.hold_seconds)


class TreePoseDetector(_HoldPoseBase):
    """Vrikshasana — standing leg straight, opposite knee bent & foot lifted."""
    MIN_VISIBILITY = 0.55

    LEFT_HIP, RIGHT_HIP = 23, 24
    LEFT_KNEE, RIGHT_KNEE = 25, 26
    LEFT_ANKLE, RIGHT_ANKLE = 27, 28
    LEFT_SHOULDER, RIGHT_SHOULDER = 11, 12

    def process(self, landmarks):
        l_knee = self.calculate_angle(
            self.get_point(landmarks, self.LEFT_HIP),
            self.get_point(landmarks, self.LEFT_KNEE),
            self.get_point(landmarks, self.LEFT_ANKLE),
        )
        r_knee = self.calculate_angle(
            self.get_point(landmarks, self.RIGHT_HIP),
            self.get_point(landmarks, self.RIGHT_KNEE),
            self.get_point(landmarks, self.RIGHT_ANKLE),
        )

        standing_angle = max(l_knee, r_knee)
        bent_angle = min(l_knee, r_knee)

        ankle_diff = abs(landmarks[self.LEFT_ANKLE].y - landmarks[self.RIGHT_ANKLE].y)
        shoulder_diff = abs(landmarks[self.LEFT_SHOULDER].y - landmarks[self.RIGHT_SHOULDER].y)

        visible = (
            landmarks[self.LEFT_KNEE].visibility >= self.MIN_VISIBILITY
            and landmarks[self.RIGHT_KNEE].visibility >= self.MIN_VISIBILITY
            and landmarks[self.LEFT_ANKLE].visibility >= self.MIN_VISIBILITY
            and landmarks[self.RIGHT_ANKLE].visibility >= self.MIN_VISIBILITY
        )

        aligned = (
            visible
            and standing_angle >= 158
            and 45 <= bent_angle <= 135
            and ankle_diff >= 0.06
        )

        if not visible:
            pose_status = "N/A"
        elif aligned and shoulder_diff <= 0.055:
            pose_status = "BALANCED TREE"
        elif aligned:
            pose_status = "LEVEL SHOULDERS"
        elif standing_angle < 158:
            pose_status = "STRAIGHTEN LEG"
        else:
            pose_status = "LIFT FOOT"

        hold_s = self._tick_hold(aligned)

        return {
            "reps": self.reps,
            "hold_seconds": hold_s,
            "standing_angle": int(standing_angle),
            "bent_knee_angle": int(bent_angle),
            "pose_status": pose_status,
        }


class WarriorIIDetector(_HoldPoseBase):
    """Virabhadrasana II — front knee ~90°, back leg straight, arms outstretched level."""
    MIN_VISIBILITY = 0.55

    LEFT_SHOULDER, RIGHT_SHOULDER = 11, 12
    LEFT_ELBOW, RIGHT_ELBOW = 13, 14
    LEFT_WRIST, RIGHT_WRIST = 15, 16
    LEFT_HIP, RIGHT_HIP = 23, 24
    LEFT_KNEE, RIGHT_KNEE = 25, 26
    LEFT_ANKLE, RIGHT_ANKLE = 27, 28

    def process(self, landmarks):
        l_knee = self.calculate_angle(
            self.get_point(landmarks, self.LEFT_HIP),
            self.get_point(landmarks, self.LEFT_KNEE),
            self.get_point(landmarks, self.LEFT_ANKLE),
        )
        r_knee = self.calculate_angle(
            self.get_point(landmarks, self.RIGHT_HIP),
            self.get_point(landmarks, self.RIGHT_KNEE),
            self.get_point(landmarks, self.RIGHT_ANKLE),
        )
        l_arm = self.calculate_angle(
            self.get_point(landmarks, self.LEFT_HIP),
            self.get_point(landmarks, self.LEFT_SHOULDER),
            self.get_point(landmarks, self.LEFT_WRIST),
        )
        r_arm = self.calculate_angle(
            self.get_point(landmarks, self.RIGHT_HIP),
            self.get_point(landmarks, self.RIGHT_SHOULDER),
            self.get_point(landmarks, self.RIGHT_WRIST),
        )

        front_knee = min(l_knee, r_knee)
        back_knee = max(l_knee, r_knee)
        arm_span_angle = (l_arm + r_arm) / 2.0

        visible = (
            landmarks[self.LEFT_KNEE].visibility >= self.MIN_VISIBILITY
            and landmarks[self.RIGHT_KNEE].visibility >= self.MIN_VISIBILITY
            and landmarks[self.LEFT_WRIST].visibility >= self.MIN_VISIBILITY
            and landmarks[self.RIGHT_WRIST].visibility >= self.MIN_VISIBILITY
        )

        aligned = (
            visible
            and 75 <= front_knee <= 125
            and back_knee >= 150
            and 65 <= arm_span_angle <= 120
        )

        if not visible:
            pose_status = "N/A"
        elif aligned:
            pose_status = "STRONG WARRIOR"
        elif front_knee > 125:
            pose_status = "BEND FRONT KNEE"
        elif back_knee < 150:
            pose_status = "STRAIGHTEN BACK"
        else:
            pose_status = "LEVEL ARMS"

        hold_s = self._tick_hold(aligned)

        return {
            "reps": self.reps,
            "hold_seconds": hold_s,
            "front_knee_angle": int(front_knee),
            "arm_angle": int(arm_span_angle),
            "pose_status": pose_status,
        }


class DownwardDogDetector(_HoldPoseBase):
    """Adho Mukha Svanasana — inverted V-shape apex at hips."""
    MIN_VISIBILITY = 0.55

    LEFT_SHOULDER, RIGHT_SHOULDER = 11, 12
    LEFT_WRIST, RIGHT_WRIST = 15, 16
    LEFT_HIP, RIGHT_HIP = 23, 24
    LEFT_KNEE, RIGHT_KNEE = 25, 26
    LEFT_ANKLE, RIGHT_ANKLE = 27, 28

    def process(self, landmarks):
        if landmarks[self.LEFT_HIP].visibility >= landmarks[self.RIGHT_HIP].visibility:
            sh, hp, kn, ak, wr = (
                self.LEFT_SHOULDER, self.LEFT_HIP, self.LEFT_KNEE,
                self.LEFT_ANKLE, self.LEFT_WRIST,
            )
        else:
            sh, hp, kn, ak, wr = (
                self.RIGHT_SHOULDER, self.RIGHT_HIP, self.RIGHT_KNEE,
                self.RIGHT_ANKLE, self.RIGHT_WRIST,
            )

        hip_apex = self.calculate_angle(
            self.get_point(landmarks, sh),
            self.get_point(landmarks, hp),
            self.get_point(landmarks, ak),
        )
        knee_angle = self.calculate_angle(
            self.get_point(landmarks, hp),
            self.get_point(landmarks, kn),
            self.get_point(landmarks, ak),
        )

        # In Downward Dog hips are higher (smaller Y) than shoulders & ankles
        hips_elevated = (
            landmarks[hp].y < landmarks[sh].y - 0.05
            and landmarks[hp].y < landmarks[ak].y - 0.05
        )

        visible = (
            landmarks[sh].visibility >= self.MIN_VISIBILITY
            and landmarks[hp].visibility >= self.MIN_VISIBILITY
            and landmarks[ak].visibility >= self.MIN_VISIBILITY
            and landmarks[wr].visibility >= self.MIN_VISIBILITY
        )

        aligned = visible and hips_elevated and 55 <= hip_apex <= 115 and knee_angle >= 145

        if not visible:
            pose_status = "N/A"
        elif aligned:
            pose_status = "CLEAN V-SHAPE"
        elif not hips_elevated:
            pose_status = "LIFT HIPS HIGH"
        elif knee_angle < 145:
            pose_status = "LENGTHEN LEGS"
        else:
            pose_status = "PRESS CHEST BACK"

        hold_s = self._tick_hold(aligned)

        return {
            "reps": self.reps,
            "hold_seconds": hold_s,
            "hip_apex_angle": int(hip_apex),
            "leg_angle": int(knee_angle),
            "pose_status": pose_status,
        }


class CobraPoseDetector(_HoldPoseBase):
    """Bhujangasana — prone chest lift with hips grounded & gentle spinal extension."""
    MIN_VISIBILITY = 0.55

    LEFT_SHOULDER, RIGHT_SHOULDER = 11, 12
    LEFT_ELBOW, RIGHT_ELBOW = 13, 14
    LEFT_WRIST, RIGHT_WRIST = 15, 16
    LEFT_HIP, RIGHT_HIP = 23, 24
    LEFT_KNEE, RIGHT_KNEE = 25, 26

    def process(self, landmarks):
        if landmarks[self.LEFT_HIP].visibility >= landmarks[self.RIGHT_HIP].visibility:
            sh, el, wr, hp, kn = (
                self.LEFT_SHOULDER, self.LEFT_ELBOW, self.LEFT_WRIST,
                self.LEFT_HIP, self.LEFT_KNEE,
            )
        else:
            sh, el, wr, hp, kn = (
                self.RIGHT_SHOULDER, self.RIGHT_ELBOW, self.RIGHT_WRIST,
                self.RIGHT_HIP, self.RIGHT_KNEE,
            )

        back_arch = self.calculate_angle(
            self.get_point(landmarks, sh),
            self.get_point(landmarks, hp),
            self.get_point(landmarks, kn),
        )
        elbow_angle = self.calculate_angle(
            self.get_point(landmarks, sh),
            self.get_point(landmarks, el),
            self.get_point(landmarks, wr),
        )
        chest_lifted = landmarks[sh].y < landmarks[hp].y - 0.06

        visible = (
            landmarks[sh].visibility >= self.MIN_VISIBILITY
            and landmarks[hp].visibility >= self.MIN_VISIBILITY
            and landmarks[kn].visibility >= self.MIN_VISIBILITY
        )

        aligned = visible and chest_lifted and 105 <= back_arch <= 165

        if not visible:
            pose_status = "N/A"
        elif aligned:
            pose_status = "OPEN COBRA"
        elif not chest_lifted:
            pose_status = "LIFT CHEST"
        elif back_arch < 105:
            pose_status = "SOFTEN ARCH"
        else:
            pose_status = "PRESS UP GENTLY"

        hold_s = self._tick_hold(aligned)

        return {
            "reps": self.reps,
            "hold_seconds": hold_s,
            "back_angle": int(back_arch),
            "elbow_angle": int(elbow_angle),
            "pose_status": pose_status,
        }
