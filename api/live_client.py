
import cv2
import mediapipe as mp
import requests

API_URL = "http://127.0.0.1:8000/analyze"
EXERCISE = "squat"

mp_pose = mp.solutions.pose
mp_draw = mp.solutions.drawing_utils

pose = mp_pose.Pose(
    model_complexity=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

if not cap.isOpened():
    raise RuntimeError("Could not open webcam")

try:
    while True:
        success, frame = cap.read()

        if not success:
            print("Could not read webcam frame.")
            break

        frame = cv2.flip(frame, 1)
        height, width, _ = frame.shape

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(rgb)

        if results.pose_landmarks:
            mp_draw.draw_landmarks(
                frame,
                results.pose_landmarks,
                mp_pose.POSE_CONNECTIONS
            )

            landmarks = [
                {
                    "x": lm.x,
                    "y": lm.y,
                    "z": lm.z,
                    "visibility": lm.visibility
                }
                for lm in results.pose_landmarks.landmark
            ]

            payload = {
                "exercise": EXERCISE,
                "landmarks": landmarks,
                "image_width": width,
                "image_height": height
            }

            try:
                response = requests.post(
                    API_URL,
                    json=payload,
                    timeout=2
                )
                response.raise_for_status()
                data = response.json()

                cv2.putText(
                    frame,
                    f"Status: {data['status']}",
                    (20, 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2
                )

                score = data["form_score"]["score"]
                score_text = (
                    f"Form Score: {score}"
                    if score is not None
                    else "Form Score: Waiting"
                )

                cv2.putText(
                    frame,
                    score_text,
                    (20, 65),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 255),
                    2
                )

                for i, message in enumerate(data["feedback"][:3]):
                    cv2.putText(
                        frame,
                        message[:65],
                        (20, 110 + i * 30),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.55,
                        (255, 255, 255),
                        2
                    )

            except requests.RequestException as error:
                cv2.putText(
                    frame,
                    "API connection error",
                    (20, 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 0, 255),
                    2
                )
                print("API error:", error)

        else:
            cv2.putText(
                frame,
                "No pose detected",
                (20, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255),
                2
            )

        cv2.imshow("PostureAI - Live Analysis", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    cap.release()
    pose.close()
    cv2.destroyAllWindows()
