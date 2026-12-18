
import cv2
import mediapipe as mp
import requests


mp_pose = mp.solutions.pose

pose = mp_pose.Pose(
    static_image_mode=True,
    model_complexity=1,
    min_detection_confidence=0.5
)

cap = cv2.VideoCapture(0)

try:
    success, frame = cap.read()

    if not success:
        raise RuntimeError("Could not capture webcam frame")

    frame = cv2.flip(frame, 1)
    height, width, _ = frame.shape

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = pose.process(rgb)

    if not results.pose_landmarks:
        raise RuntimeError("No pose detected. Try again.")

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
        "exercise": "squat",
        "landmarks": landmarks,
        "image_width": width,
        "image_height": height
    }

    response = requests.post(
        "http://127.0.0.1:8000/analyze",
        json=payload
    )

    print("Status code:", response.status_code)
    print(response.json())

finally:
    cap.release()
    pose.close()
