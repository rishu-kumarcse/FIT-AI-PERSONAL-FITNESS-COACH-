import math
import time
from core.base_exercise import BaseExercise


class JumpingJacksDetector(BaseExercise):
    MIN_VISIBILITY = 0.55

    LEFT_SHOULDER = 11
    RIGHT_SHOULDER = 12
    LEFT_HIP = 23
    RIGHT_HIP = 24
    LEFT_WRIST = 15
    RIGHT_WRIST = 16
    LEFT_ANKLE = 27
    RIGHT_ANKLE = 28

    def __init__(self):
        super().__init__()

    def reset(self):
        self.reps = 0
        self.stage = None

    def process(self, landmarks):
        ls = self.get_point(landmarks, self.LEFT_SHOULDER)
        rs = self.get_point(landmarks, self.RIGHT_SHOULDER)
        lh = self.get_point(landmarks, self.LEFT_HIP)
        rh = self.get_point(landmarks, self.RIGHT_HIP)
        lw = self.get_point(landmarks, self.LEFT_WRIST)
        rw = self.get_point(landmarks, self.RIGHT_WRIST)
        la = self.get_point(landmarks, self.LEFT_ANKLE)
        ra = self.get_point(landmarks, self.RIGHT_ANKLE)

        left_arm_angle = self.calculate_angle(lh, ls, lw)
        right_arm_angle = self.calculate_angle(rh, rs, rw)
        arm_angle = (left_arm_angle + right_arm_angle) / 2.0

        shoulder_width = max(0.05, abs(ls[0] - rs[0]))
        ankle_dist = abs(la[0] - ra[0])
        leg_ratio = ankle_dist / shoulder_width

        visible = (
            landmarks[self.LEFT_SHOULDER].visibility >= self.MIN_VISIBILITY
            and landmarks[self.RIGHT_SHOULDER].visibility >= self.MIN_VISIBILITY
            and landmarks[self.LEFT_ANKLE].visibility >= self.MIN_VISIBILITY
            and landmarks[self.RIGHT_ANKLE].visibility >= self.MIN_VISIBILITY
        )

        if visible:
            if arm_angle >= 120 and leg_ratio >= 1.45:
                self.stage = "open"
            elif arm_angle <= 55 and leg_ratio <= 1.15 and self.stage == "open":
                self.stage = "closed"
                self.reps += 1

        if arm_angle >= 120 and leg_ratio >= 1.45:
            jack_status = "FULL OPEN"
        elif self.stage == "open":
            jack_status = "RETURN IN"
        elif arm_angle < 120 and leg_ratio >= 1.45:
            jack_status = "RAISE ARMS"
        elif arm_angle >= 120 and leg_ratio < 1.45:
            jack_status = "WIDEN FEET"
        else:
            jack_status = "READY" if visible else "N/A"

        return {
            "reps": self.reps,
            "arm_angle": int(arm_angle),
            "leg_spread": round(leg_ratio, 1),
            "jack_status": jack_status,
        }


class HighKneesDetector(BaseExercise):
    MIN_VISIBILITY = 0.55

    LEFT_SHOULDER = 11
    RIGHT_SHOULDER = 12
    LEFT_HIP = 23
    RIGHT_HIP = 24
    LEFT_KNEE = 25
    RIGHT_KNEE = 26

    def __init__(self):
        super().__init__()
        self._last_leg = None

    def reset(self):
        self.reps = 0
        self.stage = None
        self._last_leg = None

    def process(self, landmarks):
        l_hip_angle = self.calculate_angle(
            self.get_point(landmarks, self.LEFT_SHOULDER),
            self.get_point(landmarks, self.LEFT_HIP),
            self.get_point(landmarks, self.LEFT_KNEE),
        )
        r_hip_angle = self.calculate_angle(
            self.get_point(landmarks, self.RIGHT_SHOULDER),
            self.get_point(landmarks, self.RIGHT_HIP),
            self.get_point(landmarks, self.RIGHT_KNEE),
        )

        # Lower angle means knee driven higher toward chest
        active_leg = "left" if l_hip_angle < r_hip_angle else "right"
        drive_angle = min(l_hip_angle, r_hip_angle)

        sh_mid_x = (landmarks[self.LEFT_SHOULDER].x + landmarks[self.RIGHT_SHOULDER].x) / 2
        sh_mid_y = (landmarks[self.LEFT_SHOULDER].y + landmarks[self.RIGHT_SHOULDER].y) / 2
        hp_mid_x = (landmarks[self.LEFT_HIP].x + landmarks[self.RIGHT_HIP].x) / 2
        hp_mid_y = (landmarks[self.LEFT_HIP].y + landmarks[self.RIGHT_HIP].y) / 2
        torso_tilt = abs(math.degrees(math.atan2(sh_mid_x - hp_mid_x, hp_mid_y - sh_mid_y)))

        visible = (
            landmarks[self.LEFT_HIP].visibility >= self.MIN_VISIBILITY
            and landmarks[self.RIGHT_HIP].visibility >= self.MIN_VISIBILITY
            and landmarks[self.LEFT_KNEE].visibility >= self.MIN_VISIBILITY
            and landmarks[self.RIGHT_KNEE].visibility >= self.MIN_VISIBILITY
        )

        if visible:
            if drive_angle <= 112 and self._last_leg != active_leg:
                self.reps += 1
                self._last_leg = active_leg
                self.stage = "up"
            elif l_hip_angle > 145 and r_hip_angle > 145:
                self.stage = "down"

        if not visible:
            knee_status = "N/A"
        elif torso_tilt > 22:
            knee_status = "STAND TALL"
        elif drive_angle <= 112:
            knee_status = "GOOD DRIVE"
        else:
            knee_status = "DRIVE HIGHER"

        return {
            "reps": self.reps,
            "knee_drive_angle": int(drive_angle),
            "torso_angle": int(torso_tilt),
            "knee_status": knee_status,
        }


class PlankHoldDetector(BaseExercise):
    MIN_VISIBILITY = 0.55

    LEFT_SHOULDER = 11
    RIGHT_SHOULDER = 12
    LEFT_HIP = 23
    RIGHT_HIP = 24
    LEFT_ANKLE = 27
    RIGHT_ANKLE = 28

    def __init__(self):
        super().__init__()
        self.hold_seconds = 0.0
        self._last_ts = None

    def reset(self):
        self.reps = 0
        self.stage = None
        self.hold_seconds = 0.0
        self._last_ts = None

    def process(self, landmarks):
        l_vis = landmarks[self.LEFT_HIP].visibility
        r_vis = landmarks[self.RIGHT_HIP].visibility
        if l_vis >= r_vis:
            sh, hp, ak = self.LEFT_SHOULDER, self.LEFT_HIP, self.LEFT_ANKLE
        else:
            sh, hp, ak = self.RIGHT_SHOULDER, self.RIGHT_HIP, self.RIGHT_ANKLE

        p_sh = self.get_point(landmarks, sh)
        p_hp = self.get_point(landmarks, hp)
        p_ak = self.get_point(landmarks, ak)

        body_angle = self.calculate_angle(p_sh, p_hp, p_ak)
        line_y = (p_sh[1] + p_ak[1]) / 2.0
        hip_dev = p_hp[1] - line_y

        visible = (
            landmarks[sh].visibility >= self.MIN_VISIBILITY
            and landmarks[hp].visibility >= self.MIN_VISIBILITY
            and landmarks[ak].visibility >= self.MIN_VISIBILITY
        )

        now = time.time()
        dt = 0.0 if self._last_ts is None else min(0.5, now - self._last_ts)
        self._last_ts = now

        if visible and body_angle >= 158 and abs(hip_dev) <= 0.075:
            plank_status = "SOLID PLANK"
            self.hold_seconds += dt
            self.reps = int(self.hold_seconds)
        elif not visible:
            plank_status = "N/A"
        elif hip_dev > 0.075:
            plank_status = "SAGGING"
        elif hip_dev < -0.075:
            plank_status = "PIKED UP"
        else:
            plank_status = "ADJUST LINE"

        return {
            "reps": self.reps,
            "hold_seconds": int(self.hold_seconds),
            "body_angle": int(body_angle),
            "plank_status": plank_status,
        }
