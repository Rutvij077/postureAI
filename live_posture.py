
import cv2
import mediapipe as mp
from repetition_counter import RepetitionCounter
from form_scoring import calculate_form_score
import time

from exercise_controls import get_next_exercise
from posture_engine import ExerciseAnalyzer
from feedback_rules import generate_feedback


mp_pose = mp.solutions.pose
mp_draw = mp.solutions.drawing_utils

pose = mp_pose.Pose(
    static_image_mode=False,
    model_complexity=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

exercise = "squat"

analyzer = ExerciseAnalyzer(stability_window=30)

rep_counter = RepetitionCounter()

pushup_counter = RepetitionCounter(
    standing_angle=160,
    bottom_angle=90
)

bicep_counter = RepetitionCounter(
    standing_angle=150,
    bottom_angle=60
)

previous_frame_time = time.monotonic()
smoothed_fps = 0

try:

    if not cap.isOpened():
        raise RuntimeError("Unable to open webcam.")

    while cap.isOpened():

        success, frame = cap.read()

        if not success:
            break

        frame = cv2.flip(frame, 1)

        height, width, _ = frame.shape

        resolution_text = f"Resolution: {width}x{height}"

        cv2.putText(
            frame,
            resolution_text,
            (width - 250, 60),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (255, 255, 255),
            1
        )

        current_time = time.monotonic()
        elapsed = current_time - previous_frame_time

        fps = 1 / elapsed if elapsed > 0 else 0
        smoothed_fps = (
            fps if smoothed_fps == 0
            else 0.9 * smoothed_fps + 0.1 * fps
        )
        previous_frame_time = current_time

        cv2.putText(
            frame,
            f"FPS: {smoothed_fps:.1f}",
            (width - 150, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (255, 255, 255),
            2
        )

        cv2.putText(
            frame,
            "N: Next Exercise | R: Reset Reps | Q: Quit",
            (10, height - 15),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (255, 255, 255),
            1
        )

        rgb = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        results = pose.process(rgb)

        if results.pose_landmarks:
            print("Detected landmarks:", len(results.pose_landmarks.landmark))

            mp_draw.draw_landmarks(
                frame,
                results.pose_landmarks,
                mp_pose.POSE_CONNECTIONS
            )

            result = analyzer.analyze_frame(
                results.pose_landmarks.landmark,
                exercise,
                width,
                height
            )

            feedback = generate_feedback(result)
            form_score = calculate_form_score(result)

            if exercise == "squat":
                knee_angle = result["measurements"].get(
                    "knee_angle_degrees"
                )
                rep_counter.update(knee_angle)

            elif exercise == "push_up":
                elbow_angle = result["measurements"].get(
                    "elbow_angle_degrees"
                )
                pushup_counter.update(elbow_angle)

            elif exercise == "bicep_curl":
                elbow_angle = result["measurements"].get(
                    "elbow_angle_degrees"
                )
                bicep_counter.update(elbow_angle)

            if exercise in ["plank", "wall_sit"]:

                measurements = result.get("measurements", {})

                duration = measurements.get("hold_duration_seconds", 0)
                target = measurements.get("hold_target_seconds", 30)
                completed = measurements.get("hold_completed", False)
                hold_status = measurements.get("hold_status", "INVALID")

                progress = min(duration / target, 1.0) if target > 0 else 0

                status_colors = {
                    "VALID": (0, 255, 0),
                    "TEMPORARY LOSS": (0, 255, 255),
                    "INVALID": (0, 0, 255)
                }

                cv2.putText(
                    frame,
                    f"Hold: {duration:.1f} / {target} sec",
                    (10, height - 85),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.65,
                    (255, 255, 255),
                    2
                )

                cv2.putText(
                    frame,
                    f"Posture: {hold_status}",
                    (280, height - 85),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.65,
                    status_colors.get(hold_status, (0, 0, 255)),
                    2
                )

                cv2.rectangle(
                    frame,
                    (10, height - 65),
                    (260, height - 50),
                    (100, 100, 100),
                    -1
                )

                cv2.rectangle(
                    frame,
                    (10, height - 65),
                    (10 + int(250 * progress), height - 50),
                    (0, 255, 0),
                    -1
                )

                status = (
                    "TARGET COMPLETED" if completed
                    else "HOLDING" if hold_status == "VALID"
                    else "DETECTION LOST" if hold_status == "TEMPORARY LOSS"
                    else "ADJUST POSTURE"
                )

                cv2.putText(
                    frame,
                    f"{status} - {int(progress * 100)}%",
                    (10, height - 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2
                )

            y_position = 30

            for message in feedback:
                cv2.putText(
                    frame,
                    message[:65],
                    (10, y_position),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (0, 255, 0),
                    2
                )

                y_position += 30

                if y_position > height - 100:
                    break

            score = form_score["score"]
            score_status = form_score["status"]
            score_y = min(y_position + 10, height - 110)

            score_text = (
                f"Form Score: {int(score)}% | {score_status}"
                if score is not None
                else "Form Score: Waiting for measurements"
            )

            score_color = (
                (0, 255, 0) if score is not None and score >= 85
                else (0, 255, 255) if score is not None and score >= 60
                else (0, 0, 255)
            )

            cv2.putText(
                frame,
                score_text,
                (10, score_y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                score_color,
                2
            )

        else:

            if exercise in ["plank", "wall_sit"]:

                hold_duration = analyzer.hold_tracker.update(False)
                hold_status = analyzer.hold_tracker.status

                analyzer.smoother.reset()
                analyzer.stability_tracker.reset()

                status_color = (
                    (0, 255, 0) if hold_status == "VALID"
                    else (0, 255, 255) if hold_status == "TEMPORARY LOSS"
                    else (0, 0, 255)
                )

                cv2.putText(
                    frame,
                    "No pose detected",
                    (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 0, 255),
                    2
                )

                cv2.putText(
                    frame,
                    f"Posture: {hold_status}",
                    (10, 60),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    status_color,
                    2
                )

                cv2.putText(
                    frame,
                    f"Hold: {hold_duration:.1f} sec",
                    (10, 90),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2
                )

            else:

                analyzer.reset()

                if exercise == "squat":
                    rep_counter.phase = None
                    rep_counter.frame_count = 0

                elif exercise == "push_up":
                    pushup_counter.phase = None
                    pushup_counter.frame_count = 0

                elif exercise == "bicep_curl":
                    bicep_counter.phase = None
                    bicep_counter.frame_count = 0

                cv2.putText(
                    frame,
                    "No pose detected",
                    (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 0, 255),
                    2
                )

        if exercise == "squat":
            counter = rep_counter
        elif exercise == "push_up":
            counter = pushup_counter
        elif exercise == "bicep_curl":
            counter = bicep_counter
        else:
            counter = None

        if counter is not None:

            phase = counter.phase or "READY"
            phase_color = (
                (0, 255, 0) if phase == "UP"
                else (0, 165, 255) if phase == "DOWN"
                else (255, 255, 0)
            )
            exercise_name = exercise.replace("_", " ").title()

            cv2.putText(
                frame,
                f"{exercise_name} | Reps: {counter.reps} | Phase: {phase}",
                (10, 65),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                phase_color,
                2
            )

        if exercise not in ["squat", "push_up", "bicep_curl"]:

            cv2.putText(
                frame,
                f"Exercise: {exercise.replace('_', ' ').title()}",
                (10, 65),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 0),
                2
            )

        cv2.imshow(
            "PostureAI - Live Analysis",
            frame
        )

        key = cv2.waitKey(1) & 0xFF

        if key == ord("q"):
            break

        elif key == ord("r"):

            if exercise == "squat":
                rep_counter.reset()
            elif exercise == "push_up":
                pushup_counter.reset()
            elif exercise == "bicep_curl":
                bicep_counter.reset()

            print("Repetition count reset")

        elif key == ord("n"):

            exercise = get_next_exercise(exercise)

            analyzer.reset()
            rep_counter.reset()
            pushup_counter.reset()
            bicep_counter.reset()

            print("Selected exercise:", exercise)

finally:

    cap.release()
    pose.close()
    cv2.destroyAllWindows()
