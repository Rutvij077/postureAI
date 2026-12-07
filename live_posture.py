import cv2
import mediapipe as mp
from repetition_counter import RepetitionCounter
from form_scoring import calculate_form_score

from exercise_controls import get_next_exercise
from posture_engine import ExerciseAnalyzer
from feedback_rules import generate_feedback


# Initialize MediaPipe
mp_pose = mp.solutions.pose
mp_draw = mp.solutions.drawing_utils

pose = mp_pose.Pose(
    static_image_mode=False,
    model_complexity=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# Initialize webcam
cap = cv2.VideoCapture(0)

# Initial exercise
exercise = "squat"

# Initialize analysis coordinator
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

try:

    if not cap.isOpened():
        raise RuntimeError("Unable to open webcam.")

    while cap.isOpened():

        success, frame = cap.read()

        if not success:
            break

        frame = cv2.flip(frame, 1)

        height, width, _ = frame.shape

        # Convert BGR to RGB
        rgb = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        # Detect pose
        results = pose.process(rgb)

        
        if results.pose_landmarks:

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

            if exercise == "push_up":
                elbow_angle = result["measurements"].get(
                    "elbow_angle_degrees"
                )
                pushup_counter.update(elbow_angle)

            if exercise == "bicep_curl":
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

            # Display form score
            score = form_score["score"]
            score_status = form_score["status"]

            score_text = (
                f"Form Score: {int(score)}/100 | {score_status}"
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
                (10, 140),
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
            cv2.putText(
                frame,
                f"Squat Reps: {rep_counter.reps}",
                (10, 65),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 255),
                2
            )

        if exercise == "push_up":
            cv2.putText(
                frame,
                f"Push-up Reps: {pushup_counter.reps}",
                (10, 65),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 255),
                2
            )

        if exercise == "bicep_curl":
            cv2.putText(
                frame,
                f"Bicep Curl Reps: {bicep_counter.reps}",
                (10, 65),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 255),
                2
            )


        # Display selected exercise
        cv2.putText(
            frame,
            f"Exercise: {exercise}",
            (280, height - 55),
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

        elif key == ord("n"):

            exercise = get_next_exercise(exercise)

            # Reset temporal analysis
            analyzer.reset()
            rep_counter.reset()
            pushup_counter.reset()
            bicep_counter.reset()
            print("Selected exercise:", exercise)


finally:

    # Release resources
    cap.release()
    pose.close()
    cv2.destroyAllWindows()
