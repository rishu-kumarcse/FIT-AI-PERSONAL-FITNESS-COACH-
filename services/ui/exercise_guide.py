import html
import streamlit as st
from services.config.workout_config import (
    EXERCISE_OPTIONS,
    FITNESS_EXERCISES,
    YOGA_POSES,
)


def _svg_pose(lines, joints, label=""):
    """Generate a crisp minimal biomechanical SVG stick figure on obsidian grid."""
    line_svg = "".join(
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#ff6b4a" stroke-width="3.5" stroke-linecap="round"/>'
        for x1, y1, x2, y2 in lines
    )
    joint_svg = "".join(
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{col}"/>'
        for cx, cy, r, col in joints
    )
    return (
        f'<svg viewBox="0 0 120 120" width="100%" height="118" xmlns="http://www.w3.org/2000/svg">'
        f'<line x1="12" y1="104" x2="108" y2="104" stroke="rgba(255,255,255,0.16)" stroke-width="1.5" stroke-dasharray="3 3"/>'
        f'{line_svg}{joint_svg}'
        f'</svg>'
    )


EXERCISE_GUIDES = {
    "Squats": {
        "code": "EX-01",
        "difficulty": "Beginner – Intermediate",
        "equipment": "Bodyweight / Barbell / Goblet",
        "primary": "Quadriceps · Glutes",
        "secondary": "Hamstrings · Core · Lower Back",
        "tempo": "3s down · 1s pause · 1s up",
        "breathing": "Inhale & brace core before descending · Exhale strongly past the sticking point",
        "camera_angle": "45° front-side angle, full body from head to feet inside the frame.",
        "summary": "The foundational lower-body compound movement. Build leg strength, hip mobility, and core stability by keeping your chest proud and driving evenly through your midfoot.",
        "phases": [
            {
                "step": "01 SETUP",
                "title": "Athletic Stance",
                "desc": "Feet shoulder-width apart, toes turned out 15–30°, chest tall, eyes forward.",
                "svg": _svg_pose(
                    [(60, 26, 60, 58), (60, 58, 52, 81), (52, 81, 50, 102), (60, 58, 68, 81), (68, 81, 70, 102), (60, 34, 48, 46), (60, 34, 72, 46)],
                    [(60, 20, 7, "#f5a623"), (60, 34, 3.5, "#f3f6ef"), (60, 58, 3.5, "#f3f6ef"), (52, 81, 3.5, "#f5a623"), (68, 81, 3.5, "#f5a623")],
                ),
            },
            {
                "step": "02 DESCENT",
                "title": "Hips Back & Down",
                "desc": "Break simultaneously at hips and knees. Track knees cleanly in line with toes.",
                "svg": _svg_pose(
                    [(54, 36, 46, 64), (46, 64, 68, 76), (68, 76, 62, 102), (54, 42, 74, 46)],
                    [(57, 29, 7, "#f5a623"), (54, 42, 3.5, "#f3f6ef"), (46, 64, 3.5, "#f5a623"), (68, 76, 3.5, "#ff6b4a"), (62, 102, 3, "#f3f6ef")],
                ),
            },
            {
                "step": "03 BOTTOM",
                "title": "Hit Parallel Depth",
                "desc": "Hip crease reaches at or below knee level while keeping heels flat and spine neutral.",
                "svg": _svg_pose(
                    [(52, 46, 36, 76), (36, 76, 69, 76), (69, 76, 62, 102), (52, 50, 74, 50)],
                    [(56, 38, 7, "#f5a623"), (52, 50, 3.5, "#f3f6ef"), (36, 76, 4, "#ff6b4a"), (69, 76, 4, "#ff6b4a"), (62, 102, 3, "#f3f6ef")],
                ),
            },
            {
                "step": "04 DRIVE",
                "title": "Stand & Lock Out",
                "desc": "Push the floor away evenly, squeeze glutes at the top without hyperextending lower back.",
                "svg": _svg_pose(
                    [(60, 26, 60, 58), (60, 58, 56, 81), (56, 81, 56, 102), (60, 58, 64, 81), (64, 81, 64, 102), (60, 34, 48, 42), (60, 34, 72, 42)],
                    [(60, 20, 7, "#ff6b4a"), (60, 34, 3.5, "#f3f6ef"), (60, 58, 4, "#ff6b4a"), (56, 81, 3.5, "#f5a623"), (64, 81, 3.5, "#f5a623")],
                ),
            },
        ],
        "steps": [
            "Stand with feet slightly wider than shoulder-width and grip the floor with your toes.",
            "Take a deep breath into your belly and brace your core like preparing for a gentle punch.",
            "Sit your hips down and back while keeping your chest lifted and heels grounded.",
            "Pause briefly at parallel (or deeper if mobile) — our AI tracks your Knee Angle for depth.",
            "Drive straight up through the middle of your feet until hips and knees extend fully.",
        ],
        "mistakes": [
            ("Stopping Too High (Half Reps)", "Widen stance slightly, elevate heels on thin plates if ankles are tight, and focus on hip crease reaching knee line."),
            ("Forward Chest Collapse", "Keep gaze slightly forward, brace abs harder before descending, and slow down the eccentric tempo."),
            ("Knees Caving Inward", "Actively cue 'screw your feet into the floor' and push knees gently outward throughout the rep."),
        ],
        "warmup": "10 bodyweight hip hinges · 10 ankle rockers per side · 8 slow goblet hold squats.",
        "progressions": "Air Squat → Goblet Squat → Tempo Pause Squat (3s bottom) → Barbell Back Squat.",
    },
    "Push-ups": {
        "code": "EX-02",
        "difficulty": "Beginner – Intermediate",
        "equipment": "Bodyweight",
        "primary": "Pectorals · Triceps",
        "secondary": "Front Delts · Core · Serratus",
        "tempo": "2s down · 1s bottom · 1s press",
        "breathing": "Inhale on the way down · Exhale as you press back to plank",
        "camera_angle": "Low side-profile angle capturing shoulders, hips, and ankles in one straight line.",
        "summary": "The gold-standard upper-body pushing drill. It trains chest, arms, and full-body core rigidity simultaneously when executed as a moving plank.",
        "phases": [
            {
                "step": "01 PLANK",
                "title": "Rigid High Plank",
                "desc": "Hands just wider than shoulders, wrists stacked under elbows, glutes & abs tight.",
                "svg": _svg_pose(
                    [(28, 86, 62, 74), (62, 74, 92, 62), (92, 62, 92, 102)],
                    [(98, 56, 6.5, "#f5a623"), (92, 62, 3.5, "#f3f6ef"), (62, 74, 3.5, "#ff6b4a"), (28, 86, 3, "#f3f6ef"), (92, 102, 3.5, "#f5a623")],
                ),
            },
            {
                "step": "02 LOWER",
                "title": "Elbows at 45°",
                "desc": "Tuck elbows roughly 45° from your torso — avoid flaring straight out to 90°.",
                "svg": _svg_pose(
                    [(26, 94, 60, 84), (60, 84, 90, 74), (90, 74, 80, 86), (80, 86, 92, 102)],
                    [(98, 69, 6.5, "#f5a623"), (90, 74, 3.5, "#f3f6ef"), (80, 86, 4, "#ff6b4a"), (60, 84, 3.5, "#f5a623")],
                ),
            },
            {
                "step": "03 BOTTOM",
                "title": "Chest Near Floor",
                "desc": "Stop 1–2 inches above ground with hips level — zero sagging or piking.",
                "svg": _svg_pose(
                    [(24, 96, 58, 92), (58, 92, 90, 88), (90, 88, 76, 90), (76, 90, 90, 102)],
                    [(98, 84, 6.5, "#ff6b4a"), (90, 88, 3.5, "#f3f6ef"), (76, 90, 4, "#ff6b4a"), (58, 92, 3.5, "#ff6b4a")],
                ),
            },
            {
                "step": "04 PRESS",
                "title": "Full Protraction",
                "desc": "Drive floor away, keep body moving as one plank, and finish with strong shoulder blades.",
                "svg": _svg_pose(
                    [(28, 86, 62, 74), (62, 74, 92, 62), (92, 62, 92, 102)],
                    [(98, 56, 6.5, "#ff6b4a"), (92, 62, 4, "#ff6b4a"), (62, 74, 3.5, "#ff6b4a"), (28, 86, 3, "#f3f6ef")],
                ),
            },
        ],
        "steps": [
            "Place hands slightly wider than shoulder-width with fingers spread wide for stability.",
            "Squeeze your glutes and brace your abs so ears, shoulders, hips, and ankles form a straight line.",
            "Lower your chest smoothly while tucking elbows at roughly 45 degrees.",
            "Reach roughly 90° elbow bend (or lower) while keeping hips perfectly level.",
            "Press firmly until elbows extend cleanly without dropping your head or shrugging.",
        ],
        "mistakes": [
            ("Hips Sagging Down", "Squeeze glutes hard and gently tuck your pelvis under ('posterior pelvic tilt') before starting each rep."),
            ("Hips Piked Up High", "Shift weight slightly forward over your palms and engage lower abs — AI flags this as 'PIKED UP'."),
            ("Flared Elbows / Neck Craning", "Rotate inner elbows slightly forward and keep eyes fixed 1 foot ahead of your fingertips."),
        ],
        "warmup": "30s wrist circles · 10 scapular push-ups · 30s forearm plank hold.",
        "progressions": "Incline Push-up → Standard Push-up → Tempo Deficit Push-up → Archer / Weighted Push-up.",
    },
    "Biceps Curls (Dumbbell)": {
        "code": "EX-03",
        "difficulty": "Beginner",
        "equipment": "Dumbbells",
        "primary": "Biceps Brachii",
        "secondary": "Brachialis · Forearms",
        "tempo": "2s up · 1s squeeze · 3s down",
        "breathing": "Exhale while curling up · Inhale on the controlled lowering phase",
        "camera_angle": "Side view standing tall so shoulder, elbow, hip, and wrist are clearly visible.",
        "summary": "An isolation arm builder that rewards strict control. Keeping your upper arm pinned and eliminating momentum doubles biceps tension per rep.",
        "phases": [
            {
                "step": "01 HANG",
                "title": "Full Extension",
                "desc": "Stand tall, shoulders packed down, arms straight beside your hips with palms forward.",
                "svg": _svg_pose(
                    [(60, 26, 60, 62), (60, 62, 60, 102), (60, 34, 62, 58), (62, 58, 63, 78)],
                    [(60, 20, 7, "#f5a623"), (60, 34, 3.5, "#f3f6ef"), (62, 58, 3.5, "#f5a623"), (63, 78, 4.5, "#ff6b4a")],
                ),
            },
            {
                "step": "02 CURL",
                "title": "Hinge at Elbow Only",
                "desc": "Sweep dumbbells up in a smooth arc while keeping elbows glued near ribs.",
                "svg": _svg_pose(
                    [(60, 26, 60, 62), (60, 62, 60, 102), (60, 34, 62, 58), (62, 58, 82, 54)],
                    [(60, 20, 7, "#f5a623"), (60, 34, 3.5, "#f3f6ef"), (62, 58, 4, "#ff6b4a"), (82, 54, 4.5, "#ff6b4a")],
                ),
            },
            {
                "step": "03 PEAK",
                "title": "Hard Peak Squeeze",
                "desc": "Rotate pinkies gently upward and squeeze the biceps hard for 1 full second.",
                "svg": _svg_pose(
                    [(60, 26, 60, 62), (60, 62, 60, 102), (60, 34, 63, 58), (63, 58, 72, 34)],
                    [(60, 20, 7, "#ff6b4a"), (60, 34, 3.5, "#f3f6ef"), (63, 58, 4, "#ff6b4a"), (72, 34, 5, "#ff6b4a")],
                ),
            },
            {
                "step": "04 LOWER",
                "title": "3s Eccentric",
                "desc": "Resist gravity slowly back to full extension — this is where growth happens.",
                "svg": _svg_pose(
                    [(60, 26, 60, 62), (60, 62, 60, 102), (60, 34, 62, 58), (62, 58, 76, 68)],
                    [(60, 20, 7, "#f5a623"), (60, 34, 3.5, "#f3f6ef"), (62, 58, 3.5, "#f5a623"), (76, 68, 4.5, "#ff6b4a")],
                ),
            },
        ],
        "steps": [
            "Hold dumbbells at your sides with a neutral or supinated (palms forward) grip.",
            "Stand tall with knees softly bent, glutes tight, and shoulder blades gently pulled back.",
            "Keep your elbows locked near your ribcage — only your forearms should move.",
            "Curl upward until your forearm approaches your bicep, squeezing tightly at the top.",
            "Lower under full control over 2–3 seconds until the elbow straightens smoothly.",
        ],
        "mistakes": [
            ("Swinging Torso for Momentum", "Drop the weight 20%, brace your abs, or stand with your back lightly against a wall."),
            ("Elbow Drifting Forward", "Pin your elbow beside your shirt seam; curling weight too heavy pulls front delts into play."),
            ("Cutting the Bottom Half", "Extend all the way down between reps to recruit the full muscle length."),
        ],
        "warmup": "15 light band curls · 10 wrist flexions/extensions · 1 light feeder set of 12.",
        "progressions": "Alternating Curl → Strict Dual Curl → Incline Dumbbell Curl → Slow-Eccentric Preacher Curl.",
    },
    "Shoulder Press": {
        "code": "EX-04",
        "difficulty": "Intermediate",
        "equipment": "Dumbbells / Barbell",
        "primary": "Anterior & Lateral Deltoids",
        "secondary": "Triceps · Upper Traps · Core",
        "tempo": "1s drive · 1s lockout · 2s lower",
        "breathing": "Brace & hold brief breath at start · Exhale through lockout · Inhale on descent",
        "camera_angle": "Front-45° angle with extra headroom so overhead lockout stays visible.",
        "summary": "The premier vertical pressing strength builder. True overhead pressing demands rock-solid ribcage bracing so your shoulders — not your lower back — do the work.",
        "phases": [
            {
                "step": "01 RACK",
                "title": "Solid Rack Position",
                "desc": "Weights at ear/chin height, wrists neutral over elbows, ribs tucked down.",
                "svg": _svg_pose(
                    [(60, 34, 60, 66), (60, 66, 54, 102), (60, 66, 66, 102), (40, 44, 60, 40), (60, 40, 80, 44), (40, 44, 38, 28), (80, 44, 82, 28)],
                    [(60, 26, 7, "#f5a623"), (40, 44, 3.5, "#f3f6ef"), (80, 44, 3.5, "#f3f6ef"), (38, 28, 4.5, "#ff6b4a"), (82, 28, 4.5, "#ff6b4a")],
                ),
            },
            {
                "step": "02 DRIVE",
                "title": "Press Straight Up",
                "desc": "Drive weights slightly back over the midfoot keeping glutes squeezed.",
                "svg": _svg_pose(
                    [(60, 34, 60, 66), (60, 66, 54, 102), (60, 66, 66, 102), (42, 34, 60, 40), (60, 40, 78, 34), (42, 34, 44, 16), (78, 34, 76, 16)],
                    [(60, 26, 7, "#f5a623"), (42, 34, 3.5, "#f3f6ef"), (78, 34, 3.5, "#f3f6ef"), (44, 16, 4.5, "#ff6b4a"), (76, 16, 4.5, "#ff6b4a")],
                ),
            },
            {
                "step": "03 LOCKOUT",
                "title": "Full Extension",
                "desc": "Stack wrists, elbows, shoulders, and hips in one vertical line without leaning back.",
                "svg": _svg_pose(
                    [(60, 34, 60, 66), (60, 66, 54, 102), (60, 66, 66, 102), (48, 38, 60, 40), (60, 40, 72, 38), (48, 38, 48, 12), (72, 38, 72, 12)],
                    [(60, 26, 7, "#ff6b4a"), (48, 38, 3.5, "#f3f6ef"), (72, 38, 3.5, "#f3f6ef"), (48, 12, 5, "#ff6b4a"), (72, 12, 5, "#ff6b4a")],
                ),
            },
            {
                "step": "04 RETURN",
                "title": "Controlled Lower",
                "desc": "Pull weights down smoothly to ear height before initiating the next rep.",
                "svg": _svg_pose(
                    [(60, 34, 60, 66), (60, 66, 54, 102), (60, 66, 66, 102), (40, 44, 60, 40), (60, 40, 80, 44), (40, 44, 38, 28), (80, 44, 82, 28)],
                    [(60, 26, 7, "#f5a623"), (40, 44, 3.5, "#f3f6ef"), (80, 44, 3.5, "#f3f6ef"), (38, 28, 4.5, "#f5a623"), (82, 28, 4.5, "#f5a623")],
                ),
            },
        ],
        "steps": [
            "Stand with feet hip-width apart (or sit upright with firm back support) and squeeze your glutes.",
            "Bring dumbbells to shoulder/ear height with elbows slightly angled forward (~30° scapular plane).",
            "Keep ribs pulled down so your lower back stays neutral — avoid overarching.",
            "Press firmly overhead until elbows achieve full, strong lockout directly over your shoulders.",
            "Lower under control back to ear height before starting the next rep.",
        ],
        "mistakes": [
            ("Excessive Lower-Back Arch", "Tighten glutes and abs first; switch to lighter weights or seated pressing while building overhead mobility."),
            ("Partial Overhead Lockout", "Finish with biceps next to ears and arms fully stacked over shoulders."),
            ("Elbows Flared Purely Sideways", "Angle elbows slightly forward (~30°) to keep shoulder joints comfortable and strong."),
        ],
        "warmup": "12 band pull-aparts · 10 wall slides · 10 arm circles each direction.",
        "progressions": "Seated Dumbbell Press → Standing Strict Press → Arnold Press → Single-Arm Overhead Press.",
    },
    "Lunges": {
        "code": "EX-05",
        "difficulty": "Beginner – Intermediate",
        "equipment": "Bodyweight / Dumbbells",
        "primary": "Quads · Glutes",
        "secondary": "Hamstrings · Hip Flexors · Stabilizers",
        "tempo": "2s down · 1s hold · 1s drive",
        "breathing": "Inhale stepping down · Exhale driving through the front heel",
        "camera_angle": "Wide side-angle capturing your full stride, torso, and both knees.",
        "summary": "Unilateral strength and balance builder. Lunges fix left-right asymmetries, sculpt glutes and quads, and challenge real-world athletic coordination.",
        "phases": [
            {
                "step": "01 TALL",
                "title": "Hip-Width Base",
                "desc": "Stand tall on 'train tracks' (hip-width), NOT a tightrope, for natural balance.",
                "svg": _svg_pose(
                    [(60, 26, 60, 58), (60, 58, 56, 80), (56, 80, 56, 102), (60, 58, 64, 80), (64, 80, 64, 102)],
                    [(60, 20, 7, "#f5a623"), (60, 34, 3.5, "#f3f6ef"), (60, 58, 3.5, "#f3f6ef"), (56, 80, 3.5, "#f5a623"), (64, 80, 3.5, "#f5a623")],
                ),
            },
            {
                "step": "02 STRIDE",
                "title": "Split & Lower",
                "desc": "Drop straight down vertically with torso tall until both knees bend near 90°.",
                "svg": _svg_pose(
                    [(54, 34, 54, 62), (54, 62, 82, 66), (82, 66, 82, 102), (54, 62, 34, 84), (34, 84, 18, 96)],
                    [(54, 27, 7, "#f5a623"), (54, 62, 3.5, "#f3f6ef"), (82, 66, 4, "#ff6b4a"), (34, 84, 3.5, "#f5a623"), (82, 102, 3, "#f3f6ef")],
                ),
            },
            {
                "step": "03 BOTTOM",
                "title": "90° / 90° Geometry",
                "desc": "Front shin mostly vertical, back knee hovers just above the floor, spine upright.",
                "svg": _svg_pose(
                    [(54, 38, 54, 66), (54, 66, 82, 68), (82, 68, 82, 102), (54, 66, 46, 98), (46, 98, 22, 100)],
                    [(54, 30, 7, "#ff6b4a"), (54, 66, 3.5, "#ff6b4a"), (82, 68, 4.5, "#ff6b4a"), (46, 98, 3.5, "#f5a623")],
                ),
            },
            {
                "step": "04 DRIVE",
                "title": "Push Through Front Heel",
                "desc": "Power up through the front leg to standing without wobbling or leaning excessively.",
                "svg": _svg_pose(
                    [(60, 26, 60, 58), (60, 58, 56, 80), (56, 80, 56, 102), (60, 58, 64, 80), (64, 80, 64, 102)],
                    [(60, 20, 7, "#ff6b4a"), (60, 34, 3.5, "#f3f6ef"), (60, 58, 4, "#ff6b4a"), (56, 80, 3.5, "#f5a623"), (64, 80, 3.5, "#f5a623")],
                ),
            },
        ],
        "steps": [
            "Start standing tall with feet hip-width apart and hands on hips or holding dumbbells.",
            "Step smoothly forward (or backward for knee-friendlier reverse lunges) keeping feet hip-width.",
            "Lower your back knee straight down toward the floor while keeping your chest tall.",
            "Pause lightly when your front knee hits ~90° and back knee hovers 1–2 inches off the ground.",
            "Drive through your front midfoot/heel to return smoothly to standing, then alternate legs.",
        ],
        "mistakes": [
            ("Wobbling / Off Balance", "Imagine standing on railroad tracks rather than a single balance beam — widen your stance slightly."),
            ("Slamming Back Knee Down", "Control the last 3 inches softly to build strength and protect the patella."),
            ("Excessive Forward Torso Lean", "Keep shoulders stacked above hips and engage your core throughout the stride."),
        ],
        "warmup": "10 leg swings per leg · 8 world's greatest stretch · 6 bodyweight split squats per side.",
        "progressions": "Assisted Split Squat → Reverse Lunge → Forward Walking Lunge → Bulgarian Split Squat.",
    },
    "Jumping Jacks": {
        "code": "EX-06",
        "difficulty": "Beginner",
        "equipment": "Bodyweight",
        "primary": "Full-Body Cardio · Calves",
        "secondary": "Shoulders · Adductors · Core",
        "tempo": "Rhythmic · light soft landings",
        "breathing": "Inhale opening arms/legs · Exhale returning to center",
        "camera_angle": "Front-facing full-body view so both hands overhead and feet stay visible.",
        "summary": "A classic high-efficiency cardiovascular warm-up and conditioning drill that elevates heart rate while mobilizing shoulders and hips.",
        "phases": [
            {
                "step": "01 START",
                "title": "Tall Ready Stance",
                "desc": "Feet together, arms resting smoothly at sides, core lightly engaged.",
                "svg": _svg_pose(
                    [(60, 26, 60, 62), (60, 34, 46, 60), (60, 34, 74, 60), (60, 62, 56, 102), (60, 62, 64, 102)],
                    [(60, 20, 7, "#f5a623"), (60, 34, 3.5, "#f6f3ed"), (46, 60, 3.5, "#ff6b4a"), (74, 60, 3.5, "#ff6b4a")],
                ),
            },
            {
                "step": "02 JUMP OUT",
                "title": "Spring & Open",
                "desc": "Hop feet wider than shoulder width while sweeping arms out past shoulder height.",
                "svg": _svg_pose(
                    [(60, 26, 60, 60), (60, 34, 30, 28), (60, 34, 90, 28), (60, 60, 42, 100), (60, 60, 78, 100)],
                    [(60, 20, 7, "#f5a623"), (30, 28, 4, "#ff6b4a"), (90, 28, 4, "#ff6b4a"), (42, 100, 3.5, "#f5a623"), (78, 100, 3.5, "#f5a623")],
                ),
            },
            {
                "step": "03 PEAK",
                "title": "Full Overhead Star",
                "desc": "Hands nearly meet above head, knees softly unlocked on balls of feet.",
                "svg": _svg_pose(
                    [(60, 28, 60, 62), (60, 34, 44, 12), (60, 34, 76, 12), (60, 62, 34, 102), (60, 62, 86, 102)],
                    [(60, 21, 7, "#ff6b4a"), (44, 12, 4.5, "#ff6b4a"), (76, 12, 4.5, "#ff6b4a"), (34, 102, 3.5, "#ff6b4a"), (86, 102, 3.5, "#ff6b4a")],
                ),
            },
            {
                "step": "04 RETURN",
                "title": "Soft Center Landing",
                "desc": "Rebound quietly back to starting stance to register the rep cleanly.",
                "svg": _svg_pose(
                    [(60, 26, 60, 62), (60, 34, 46, 60), (60, 34, 74, 60), (60, 62, 56, 102), (60, 62, 64, 102)],
                    [(60, 20, 7, "#ff6b4a"), (60, 62, 4, "#f5a623"), (56, 102, 3.5, "#f5a623"), (64, 102, 3.5, "#f5a623")],
                ),
            },
        ],
        "steps": [
            "Stand tall facing the camera with feet together and arms down at your sides.",
            "Jump feet out wider than shoulder width while sweeping both arms smoothly overhead.",
            "Land lightly on the balls of your feet with a slight knee bend to absorb impact.",
            "Reverse the motion immediately back to center — the AI counts each full open-close cycle.",
        ],
        "mistakes": [
            ("Short Half-Arm Raises", "Bring wrists above head height every rep so shoulder mobility and AI detection stay sharp."),
            ("Heavy Flat-Footed Landings", "Stay light on the forefoot with soft knees to protect shins and joints."),
            ("Narrow Foot Hop", "Step or hop feet visibly wider than shoulder width on every open phase."),
        ],
        "warmup": "20s ankle bounces · 10 arm circles each way · 20s easy march in place.",
        "progressions": "Step Jacks (low impact) → Standard Jumping Jacks → Power Star Jacks → Seal Jacks.",
    },
    "High Knees": {
        "code": "EX-07",
        "difficulty": "Beginner – Intermediate",
        "equipment": "Bodyweight",
        "primary": "Hip Flexors · Cardio Engine",
        "secondary": "Core · Quads · Calves",
        "tempo": "Brisk alternating rhythm",
        "breathing": "Steady rhythmic breathing — never hold your breath",
        "camera_angle": "45° side-front view so both knees rising to hip level are clearly visible.",
        "summary": "Explosive cardio and lower-ab drill that sharpens running mechanics, hip flexor power, and aerobic conditioning.",
        "phases": [
            {
                "step": "01 TALL",
                "title": "Upright Sprinter Base",
                "desc": "Ribs stacked over hips, elbows bent at 90°, light on forefoot.",
                "svg": _svg_pose(
                    [(60, 26, 60, 62), (60, 62, 56, 102), (60, 62, 64, 102), (60, 36, 48, 50), (60, 36, 72, 50)],
                    [(60, 20, 7, "#f5a623"), (60, 62, 3.5, "#f6f3ed"), (56, 102, 3, "#f5a623"), (64, 102, 3, "#f5a623")],
                ),
            },
            {
                "step": "02 DRIVE L",
                "title": "Left Knee to Hip",
                "desc": "Snap left knee up toward hip height while opposite arm drives forward.",
                "svg": _svg_pose(
                    [(58, 26, 58, 62), (58, 62, 56, 102), (58, 62, 82, 62), (82, 62, 82, 88), (58, 36, 40, 48), (58, 36, 74, 42)],
                    [(58, 20, 7, "#f5a623"), (82, 62, 4.5, "#ff6b4a"), (58, 62, 3.5, "#f6f3ed"), (56, 102, 3, "#f5a623")],
                ),
            },
            {
                "step": "03 SWITCH",
                "title": "Quick Mid-Air Exchange",
                "desc": "Stay buoyant through ankles and keep torso tall without leaning backward.",
                "svg": _svg_pose(
                    [(60, 26, 60, 62), (60, 62, 48, 82), (48, 82, 42, 102), (60, 62, 74, 78), (74, 78, 72, 98)],
                    [(60, 20, 7, "#f5a623"), (48, 82, 3.5, "#f5a623"), (74, 78, 3.5, "#f5a623")],
                ),
            },
            {
                "step": "04 DRIVE R",
                "title": "Right Knee to Hip",
                "desc": "Alternate smoothly maintaining consistent height and tall posture.",
                "svg": _svg_pose(
                    [(62, 26, 62, 62), (62, 62, 64, 102), (62, 62, 38, 62), (38, 62, 38, 88), (62, 36, 80, 48), (62, 36, 46, 42)],
                    [(62, 20, 7, "#ff6b4a"), (38, 62, 4.5, "#ff6b4a"), (62, 62, 3.5, "#f6f3ed"), (64, 102, 3, "#f5a623")],
                ),
            },
        ],
        "steps": [
            "Stand tall with feet hip-width apart and elbows bent near 90°.",
            "Drive one knee sharply up until your thigh approaches parallel with the floor.",
            "Quickly switch legs while pumping opposite arms for balance and speed.",
            "Maintain a tall, stacked spine — avoid hunching forward or leaning back.",
        ],
        "mistakes": [
            ("Leaning Backwards", "Keep eyes level and brace your lower abs so shoulders stay directly over hips."),
            ("Low Knee Height", "Slow down slightly if needed and drive every knee toward hip level."),
            ("Flat Heavy Steps", "Land quietly on mid-to-forefoot to keep cadence smooth and safe."),
        ],
        "warmup": "15 march-in-place reps · 10 ankle circles per foot · 10 leg swings.",
        "progressions": "High March → Standard High Knees → High-Knee Intervals (30s fast) → A-Skips.",
    },
    "Plank Hold": {
        "code": "EX-08",
        "difficulty": "Beginner – All Levels",
        "equipment": "Bodyweight / Mat",
        "primary": "Deep Core · Transverse Abdominis",
        "secondary": "Glutes · Shoulders · Quads",
        "tempo": "Isometric hold (tracked in seconds)",
        "breathing": "Slow, controlled belly breaths — keep tension without holding breath",
        "camera_angle": "Low side-profile angle capturing shoulders, hips, and ankles in one straight line.",
        "summary": "An isometric core-stability staple. Our AI tracks your body alignment in real time and counts every second held with crisp straight-line posture.",
        "phases": [
            {
                "step": "01 SETUP",
                "title": "Elbows Under Shoulders",
                "desc": "Place forearms parallel or hands clasped; gaze slightly ahead of wrists.",
                "svg": _svg_pose(
                    [(26, 88, 62, 80), (62, 80, 92, 72), (92, 72, 92, 102)],
                    [(98, 66, 6.5, "#f5a623"), (92, 72, 3.5, "#f6f3ed"), (62, 80, 4, "#f5a623"), (92, 102, 3.5, "#ff6b4a")],
                ),
            },
            {
                "step": "02 BRACE",
                "title": "Lock Straight Line",
                "desc": "Squeeze glutes, quads, and abs so hips stay perfectly level.",
                "svg": _svg_pose(
                    [(24, 78, 58, 76), (58, 76, 92, 74), (92, 74, 92, 102)],
                    [(99, 68, 6.5, "#ff6b4a"), (92, 74, 3.5, "#ff6b4a"), (58, 76, 4.5, "#ff6b4a"), (24, 78, 3.5, "#ff6b4a")],
                ),
            },
            {
                "step": "03 HOLD",
                "title": "Timer Counts Clean Form",
                "desc": "Hold timer advances automatically while alignment stays straight.",
                "svg": _svg_pose(
                    [(24, 78, 58, 76), (58, 76, 92, 74), (92, 74, 92, 102)],
                    [(99, 68, 6.5, "#ff6b4a"), (92, 74, 3.5, "#f6f3ed"), (58, 76, 4.5, "#ff6b4a"), (24, 78, 3.5, "#f6f3ed")],
                ),
            },
            {
                "step": "04 RELEASE",
                "title": "Soft Reset",
                "desc": "Lower knees gently to the mat when form starts to sag or shake.",
                "svg": _svg_pose(
                    [(26, 98, 58, 90), (58, 90, 90, 74), (90, 74, 90, 102)],
                    [(97, 68, 6.5, "#f5a623"), (90, 74, 3.5, "#f6f3ed"), (58, 90, 3.5, "#f5a623")],
                ),
            },
        ],
        "steps": [
            "Start on your forearms with elbows stacked directly beneath your shoulders.",
            "Step feet straight back, tighten quads and glutes, and gently tuck your tailbone.",
            "Push the floor away gently with your forearms so upper back stays broad and strong.",
            "Hold steadily — the target value in the sidebar acts as your target hold seconds per set.",
        ],
        "mistakes": [
            ("Hips Sagging Toward Floor", "Tuck pelvis slightly and squeeze glutes hard; drop to knees before losing spine alignment."),
            ("Hips Piked Up High", "Shift weight subtly forward and draw lower ribs toward hip bones."),
            ("Cranking Neck Upward", "Keep chin neutral and look at a fixed spot right between your forearms."),
        ],
        "warmup": "10 cat-cow spinal glides · 20s wrist/shoulder mobility · 10 scapular protraction reps.",
        "progressions": "Knee Plank → Standard Forearm Plank → High-Plank Shoulder Taps → RKC / Weighted Plank.",
    },
    "Yoga: Tree Pose": {
        "code": "YG-01",
        "difficulty": "Beginner",
        "equipment": "Yoga Mat (optional)",
        "primary": "Balance · Ankle Stability · Glutes",
        "secondary": "Inner Thighs · Core · Focus",
        "tempo": "Calm static hold (tracked in seconds)",
        "breathing": "Slow steady nasal breaths — 4s inhale, 4s exhale",
        "camera_angle": "Front-facing full-body view with plenty of headroom for raised hands.",
        "summary": "Vrikshasana cultivates calm focus, ankle strength, and hip openness. Our AI tracks standing-leg straightness, bent knee elevation, and shoulder levelness.",
        "phases": [
            {
                "step": "01 ROOT",
                "title": "Mountain Grounding",
                "desc": "Stand tall, spread toes wide, and fix your gaze (drishti) on one steady point.",
                "svg": _svg_pose(
                    [(60, 26, 60, 60), (60, 60, 56, 102), (60, 60, 64, 102), (60, 36, 48, 56), (60, 36, 72, 56)],
                    [(60, 20, 7, "#f5a623"), (60, 60, 3.5, "#f6f3ed"), (56, 102, 3.5, "#ff6b4a"), (64, 102, 3.5, "#ff6b4a")],
                ),
            },
            {
                "step": "02 LIFT",
                "title": "Open Raised Hip",
                "desc": "Lift one foot to your ankle, calf, or inner thigh — NEVER directly on the knee joint.",
                "svg": _svg_pose(
                    [(60, 26, 60, 60), (60, 60, 60, 102), (60, 60, 82, 70), (82, 70, 62, 78)],
                    [(60, 20, 7, "#f5a623"), (60, 60, 3.5, "#f6f3ed"), (82, 70, 4.5, "#ff6b4a"), (62, 78, 3.5, "#f5a623")],
                ),
            },
            {
                "step": "03 ALIGN",
                "title": "Hands to Heart or Sky",
                "desc": "Level both shoulders, engage your standing glute, and lengthen through the crown.",
                "svg": _svg_pose(
                    [(60, 26, 60, 60), (60, 60, 60, 102), (60, 60, 82, 70), (82, 70, 62, 78), (60, 36, 48, 18), (60, 36, 72, 18), (48, 18, 60, 10), (72, 18, 60, 10)],
                    [(60, 20, 7, "#ff6b4a"), (82, 70, 4.5, "#ff6b4a"), (60, 10, 4, "#f5a623"), (60, 102, 3.5, "#ff6b4a")],
                ),
            },
            {
                "step": "04 SWITCH",
                "title": "Balance Both Sides",
                "desc": "Release softly with control and repeat for an equal hold on the opposite leg.",
                "svg": _svg_pose(
                    [(60, 26, 60, 60), (60, 60, 60, 102), (60, 60, 38, 70), (38, 70, 58, 78), (60, 36, 48, 22), (60, 36, 72, 22)],
                    [(60, 20, 7, "#ff6b4a"), (38, 70, 4.5, "#ff6b4a"), (60, 102, 3.5, "#ff6b4a")],
                ),
            },
        ],
        "steps": [
            "Shift weight evenly into your standing foot and engage your thigh gently without locking the knee.",
            "Place your lifted sole against the ankle (beginner), calf, or inner upper thigh — avoid pressing into the knee side.",
            "Press foot and leg lightly toward each other for centered stability.",
            "Bring palms together at your chest or extend arms overhead, breathing smoothly and calmly.",
        ],
        "mistakes": [
            ("Pressing Foot Against Knee Joint", "Move the resting foot lower onto the calf/ankle or higher onto the inner thigh."),
            ("Popping Standing Hip Outward", "Squeeze the standing glute gently inward to stack hip cleanly over ankle."),
            ("Rushed Holding Breath", "Pick one unmoving focal point ahead and exhale softly to stabilize balance."),
        ],
        "warmup": "10 ankle rolls per side · 30s hip-opening butterfly stretch · 5 deep nasal breaths.",
        "progressions": "Toe-Supported Tree → Calf Tree → Inner-Thigh Tree → Eyes-Closed / Overhead Reach Tree.",
    },
    "Yoga: Warrior II": {
        "code": "YG-02",
        "difficulty": "Beginner – Intermediate",
        "equipment": "Yoga Mat",
        "primary": "Quads · Glutes · Hip Openers",
        "secondary": "Shoulders · Ankles · Stamina",
        "tempo": "Steady isometric hold (seconds)",
        "breathing": "Full steady inhales lifting chest · Grounded exhales sinking deeper",
        "camera_angle": "Wide front-facing view capturing both outstretched fingertips and both feet.",
        "summary": "Virabhadrasana II builds fierce leg endurance, opens the hips, and strengthens shoulder stability while centering your focus forward.",
        "phases": [
            {
                "step": "01 WIDE",
                "title": "Wide Grounded Stance",
                "desc": "Step feet ~3.5–4 ft apart; front toes forward, back foot angled slightly inward.",
                "svg": _svg_pose(
                    [(60, 26, 60, 60), (60, 60, 34, 102), (60, 60, 86, 102), (60, 36, 40, 48), (60, 36, 80, 48)],
                    [(60, 20, 7, "#f5a623"), (34, 102, 3.5, "#f5a623"), (86, 102, 3.5, "#f5a623")],
                ),
            },
            {
                "step": "02 BEND",
                "title": "Front Knee Near 90°",
                "desc": "Sink hips downward stacking front knee directly over the front ankle.",
                "svg": _svg_pose(
                    [(58, 30, 58, 64), (58, 64, 30, 70), (30, 70, 30, 102), (58, 64, 92, 102)],
                    [(58, 22, 7, "#f5a623"), (30, 70, 4.5, "#ff6b4a"), (92, 102, 3.5, "#f5a623")],
                ),
            },
            {
                "step": "03 EXTEND",
                "title": "Horizon Arms Level",
                "desc": "Stretch both arms wide parallel to the mat, shoulders relaxed away from ears.",
                "svg": _svg_pose(
                    [(58, 30, 58, 64), (58, 64, 30, 70), (30, 70, 30, 102), (58, 64, 92, 102), (16, 38, 104, 38)],
                    [(58, 22, 7, "#ff6b4a"), (30, 70, 4.5, "#ff6b4a"), (16, 38, 4, "#ff6b4a"), (104, 38, 4, "#ff6b4a")],
                ),
            },
            {
                "step": "04 HOLD",
                "title": "Gaze Past Front Fingers",
                "desc": "Keep torso vertically centered between legs — never lean forward over front knee.",
                "svg": _svg_pose(
                    [(58, 30, 58, 64), (58, 64, 30, 70), (30, 70, 30, 102), (58, 64, 92, 102), (16, 38, 104, 38)],
                    [(58, 22, 7, "#ff6b4a"), (58, 64, 4, "#f5a623"), (30, 70, 4.5, "#ff6b4a")],
                ),
            },
        ],
        "steps": [
            "Take a wide stance with your front toes pointing straight out and back heel grounded at ~15°.",
            "Bend your front knee until it stacks cleanly above your ankle (aiming near 90°).",
            "Keep the back leg strong and straight, rooting through the outer edge of the back foot.",
            "Raise both arms evenly parallel to the floor and gaze softly over your front fingertips.",
        ],
        "mistakes": [
            ("Leaning Torso Forward", "Stack your shoulders straight over your hips — pull back slightly through the rear hand."),
            ("Front Knee Collapsing In", "Press the front knee gently toward your pinky toe side to activate outer glutes."),
            ("Shrugged Shoulders", "Soften shoulder blades downward while reaching outward through fingertips."),
        ],
        "warmup": "5 gentle lunges per side · 30s side stretch · 10 shoulder rolls.",
        "progressions": "High Warrior II → Deep 90° Warrior II → Extended Side Angle → Reverse Warrior Flow.",
    },
    "Yoga: Downward Dog": {
        "code": "YG-03",
        "difficulty": "Beginner – All Levels",
        "equipment": "Yoga Mat",
        "primary": "Hamstrings · Calves · Spine",
        "secondary": "Shoulders · Wrists · Full Posterior Chain",
        "tempo": "Lengthening static hold (seconds)",
        "breathing": "Deep steady breaths expanding ribcage and lengthening the back",
        "camera_angle": "Wide side-profile view showing hands, hips apex, and heels on the mat.",
        "summary": "Adho Mukha Svanasana is yoga's signature full-body reset — decompressing the spine while stretching hamstrings and strengthening shoulders.",
        "phases": [
            {
                "step": "01 BASE",
                "title": "Tabletop Hands Wide",
                "desc": "Start on all fours, fingers spread wide, wrists under shoulders, toes tucked.",
                "svg": _svg_pose(
                    [(34, 68, 76, 68), (76, 68, 76, 102), (34, 68, 34, 102), (34, 102, 22, 102)],
                    [(84, 62, 6, "#f5a623"), (76, 68, 3.5, "#f6f3ed"), (34, 68, 3.5, "#f5a623")],
                ),
            },
            {
                "step": "02 LIFT",
                "title": "Send Hips Up & Back",
                "desc": "Press through palms and lift tailbone diagonally upward to form a crisp V-shape.",
                "svg": _svg_pose(
                    [(24, 102, 60, 38), (60, 38, 96, 102)],
                    [(76, 66, 6, "#f5a623"), (60, 38, 4.5, "#ff6b4a"), (24, 102, 3.5, "#f5a623"), (96, 102, 3.5, "#f5a623")],
                ),
            },
            {
                "step": "03 LENGTHEN",
                "title": "Clean Inverted V",
                "desc": "Relax neck between biceps, press chest softly toward thighs, heels float down.",
                "svg": _svg_pose(
                    [(22, 102, 60, 34), (60, 34, 98, 102)],
                    [(76, 64, 6, "#ff6b4a"), (60, 34, 5, "#ff6b4a"), (22, 102, 3.5, "#ff6b4a"), (98, 102, 3.5, "#ff6b4a")],
                ),
            },
            {
                "step": "04 BREATHE",
                "title": "Hold With Long Spine",
                "desc": "Soften knees slightly if hamstrings are tight — prioritize a straight back over flat heels.",
                "svg": _svg_pose(
                    [(22, 102, 60, 34), (60, 34, 98, 102)],
                    [(76, 64, 6, "#ff6b4a"), (60, 34, 5, "#ff6b4a"), (42, 68, 3, "#f5a623")],
                ),
            },
        ],
        "steps": [
            "Begin on hands and knees with fingers spread wide and index fingers pointing forward.",
            "Tuck your toes, exhale, and drive your hips upward and backward toward the ceiling.",
            "Keep your spine long and ears resting softly between your upper arms.",
            "Gently guide heels downward without rounding your lower back — micro-bend knees as needed.",
        ],
        "mistakes": [
            ("Rounded Upper Back", "Bend both knees generously so your pelvis can tilt and lengthen your spine."),
            ("Weight Collapsed Into Wrists", "Root firmly through thumb/index pads and push the mat away with your shoulders."),
            ("Hanging Head Too Tightly", "Let the neck hang naturally and gaze toward your knees or thighs."),
        ],
        "warmup": "30s wrist circles · 8 cat-cow breaths · 20s child's pose.",
        "progressions": "Bent-Knee Downward Dog → Full Downward Dog → Pedal Heels → Three-Legged Dog.",
    },
    "Yoga: Cobra Pose": {
        "code": "YG-04",
        "difficulty": "Beginner",
        "equipment": "Yoga Mat",
        "primary": "Spinal Extensors · Chest Opener",
        "secondary": "Shoulders · Glutes · Posture",
        "tempo": "Gentle lift & calm hold (seconds)",
        "breathing": "Inhale gently lifting chest · Exhale softening shoulders downward",
        "camera_angle": "Low side-profile view capturing chest lift, elbows, hips, and legs.",
        "summary": "Bhujangasana counteracts desk slouching by gently strengthening the spine and opening the chest while grounding the pelvis smoothly on the mat.",
        "phases": [
            {
                "step": "01 PRONE",
                "title": "Grounded Belly Setup",
                "desc": "Lie face down, legs extended together, tops of feet resting softly on the mat.",
                "svg": _svg_pose(
                    [(20, 96, 60, 96), (60, 96, 94, 94)],
                    [(100, 90, 6, "#f5a623"), (60, 96, 3.5, "#f6f3ed"), (20, 96, 3, "#f5a623")],
                ),
            },
            {
                "step": "02 LIFT",
                "title": "Baby Cobra Rise",
                "desc": "Draw shoulder blades down and gently peel chest off the mat using back strength.",
                "svg": _svg_pose(
                    [(20, 96, 62, 92), (62, 92, 92, 74), (92, 74, 86, 88), (86, 88, 92, 102)],
                    [(98, 68, 6, "#f5a623"), (92, 74, 3.5, "#f6f3ed"), (62, 92, 4, "#ff6b4a")],
                ),
            },
            {
                "step": "03 OPEN",
                "title": "Open Chest & Collarbones",
                "desc": "Keep a soft bend in elbows hugged close to ribs; keep hips anchored to the mat.",
                "svg": _svg_pose(
                    [(20, 96, 60, 92), (60, 92, 90, 58), (90, 58, 86, 80), (86, 80, 92, 102)],
                    [(96, 50, 6.5, "#ff6b4a"), (90, 58, 4.5, "#ff6b4a"), (60, 92, 4, "#ff6b4a")],
                ),
            },
            {
                "step": "04 RELEASE",
                "title": "Slow Exhale Down",
                "desc": "Lower sternum smoothly back to the mat before resting in child's pose.",
                "svg": _svg_pose(
                    [(20, 96, 60, 96), (60, 96, 94, 94)],
                    [(100, 90, 6, "#ff6b4a"), (60, 96, 3.5, "#f5a623")],
                ),
            },
        ],
        "steps": [
            "Lie face down with legs straight and palms placed lightly underneath your shoulders.",
            "Keep elbows hugged snugly close to your ribcage pointing backward.",
            "Inhale and lift your chest upward smoothly — keep pubic bone and hips grounded.",
            "Draw shoulders down away from your ears, soften the jaw, and hold calmly.",
        ],
        "mistakes": [
            ("Locking Out Elbows Too High", "Keep a gentle micro-bend so the extension comes evenly through the upper and mid spine."),
            ("Shrugging Shoulders Into Ears", "Slide shoulder blades down your back and broaden across the collarbone."),
            ("Throwing Head Backwards", "Keep gaze slightly forward on the mat to protect the cervical spine."),
        ],
        "warmup": "20s prone breathing · 8 gentle shoulder rolls · 5 Sphinx pose breaths.",
        "progressions": "Sphinx Pose → Baby Cobra → Full Cobra → Upward-Facing Dog.",
    },
}


def render_exercise_guide():
    st.markdown(
        '<div class="sec-header" style="margin-top:0.2rem;">'
        '<div class="sec-title">Exercise Academy · Form Library</div>'
        '<div class="sec-meta">BIOMECHANICAL GUIDES</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    if "guide_selected_ex" not in st.session_state or st.session_state.guide_selected_ex not in FITNESS_EXERCISES:
        st.session_state.guide_selected_ex = FITNESS_EXERCISES[0]

    gh_l, gh_r = st.columns([3.2, 1.1], gap="small")
    with gh_l:
        st.caption(f"Showing all **{len(FITNESS_EXERCISES)} Strength & Cardio** exercises. Looking for Yoga asanas?")
    with gh_r:
        if st.button("Open Yoga Studio →", key="guide_goto_yoga", width="stretch"):
            st.session_state.active_view = "yoga"
            st.session_state.yoga_subview = "library"
            st.rerun()

    visible_options = FITNESS_EXERCISES

    # Exercise selector grid (4 per row so every button stays crisp)
    for start in range(0, len(visible_options), 4):
        chunk = visible_options[start:start + 4]
        btn_cols = st.columns(4, gap="small")
        for i, ex_name in enumerate(chunk):
            short_name = ex_name.replace(" (Dumbbell)", "")
            is_active = st.session_state.guide_selected_ex == ex_name
            with btn_cols[i]:
                if st.button(
                    short_name,
                    key=f"guide_tab_{ex_name}",
                    width="stretch",
                    type="primary" if is_active else "secondary",
                ):
                    st.session_state.guide_selected_ex = ex_name
                    st.rerun()

    selected = st.session_state.guide_selected_ex
    g = EXERCISE_GUIDES[selected]

    # Guide Hero Header
    col_info, col_action = st.columns([2.4, 1], gap="medium")
    with col_info:
        st.markdown(
            f'<div class="guide-hero">'
            f'<div class="mission-tag">// {html.escape(g["code"])} · {html.escape(g["difficulty"].upper())}</div>'
            f'<div class="guide-title">{html.escape(selected)}</div>'
            f'<p class="mission-desc" style="max-width:none;">{html.escape(g["summary"])}</p>'
            f'<div class="guide-meta-strip">'
            f'<span class="checkpoint-chip">PRIMARY: {html.escape(g["primary"])}</span>'
            f'<span class="checkpoint-chip">TEMPO: {html.escape(g["tempo"])}</span>'
            f'<span class="checkpoint-chip">GEAR: {html.escape(g["equipment"])}</span>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    with col_action:
        st.markdown(
            f'<div class="guide-cam-box">'
            f'<div class="tele-kicker"><span>CAMERA SETUP</span></div>'
            f'<p class="guide-cam-txt">{html.escape(g["camera_angle"])}</p>'
            f'<div class="tele-kicker" style="margin-top:0.7rem;"><span>BREATHING</span></div>'
            f'<p class="guide-cam-txt">{html.escape(g["breathing"])}</p>'
            f'</div>',
            unsafe_allow_html=True,
        )
        if st.button(f"Train {selected.replace(' (Dumbbell)', '')} →", key="guide_train_btn", type="primary", width="stretch"):
            st.session_state.pending_plan_exercise = selected
            st.session_state.workout_started = False
            st.session_state.active_view = "coach"
            st.rerun()

    # 4-Phase Biomechanical Breakdown
    st.markdown(
        '<div class="sec-header">'
        '<div class="sec-title">Movement Phases</div>'
        '<div class="sec-meta">VISUAL CHECKPOINTS</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    phase_cards = []
    for p in g["phases"]:
        phase_cards.append(
            f'<div class="phase-card">'
            f'<div class="phase-step">{html.escape(p["step"])}</div>'
            f'<div class="phase-svg-wrap">{p["svg"]}</div>'
            f'<div class="phase-title">{html.escape(p["title"])}</div>'
            f'<div class="phase-desc">{html.escape(p["desc"])}</div>'
            f'</div>'
        )
    st.markdown(f'<div class="phase-grid">{"".join(phase_cards)}</div>', unsafe_allow_html=True)

    # Steps + Mistakes side by side
    col_steps, col_mistakes = st.columns([1.05, 1], gap="large")
    with col_steps:
        st.markdown(
            '<div class="sec-header"><div class="sec-title">Step-by-Step Execution</div><div class="sec-meta">HOW TO PERFORM</div></div>',
            unsafe_allow_html=True,
        )
        steps_html = "".join(
            f'<div class="guide-step-row">'
            f'<div class="guide-step-num">{idx:02d}</div>'
            f'<div class="guide-step-txt">{html.escape(s)}</div>'
            f'</div>'
            for idx, s in enumerate(g["steps"], start=1)
        )
        st.markdown(steps_html, unsafe_allow_html=True)

    with col_mistakes:
        st.markdown(
            '<div class="sec-header"><div class="sec-title">Common Mistakes &amp; Fixes</div><div class="sec-meta">FORM CLINIC</div></div>',
            unsafe_allow_html=True,
        )
        mistake_html = "".join(
            f'<div class="mistake-card">'
            f'<div class="mistake-bad">✕ {html.escape(m)}</div>'
            f'<div class="mistake-fix">✓ {html.escape(fix)}</div>'
            f'</div>'
            for m, fix in g["mistakes"]
        )
        st.markdown(mistake_html, unsafe_allow_html=True)

    # Warm-up & Progression strip
    st.markdown(
        f'<div class="guide-extra-grid">'
        f'<div class="tele-card"><div class="tele-card-lbl" style="color:#f5a623;margin-bottom:0.3rem;">WARM-UP PREP</div><div class="guide-cam-txt">{html.escape(g["warmup"])}</div></div>'
        f'<div class="tele-card"><div class="tele-card-lbl" style="color:#ff6b4a;margin-bottom:0.3rem;">PROGRESSION PATH</div><div class="guide-cam-txt">{html.escape(g["progressions"])}</div></div>'
        f'</div>',
        unsafe_allow_html=True,
    )
