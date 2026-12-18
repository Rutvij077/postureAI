
import cv2
import mediapipe as mp
import requests

pose = mp.solutions.pose.Pose(
    static_image_mode=True,
    model_complexity=1,
    min_detection_confidence=0.5
)

cap = cv2.VideoCapture(0)

try:
    if not cap.isOpened():
        raise RuntimeError("Could not open webcam")

    print("Position your full body in the frame.")
    print("Press SPACE to capture or Q to quit.")

    while True:
        success, frame = cap.read()

        if not success:
            raise RuntimeError("Could not read webcam frame")

        frame = cv2.flip(frame, 1)

        cv2.imshow("PostureAI - Capture", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord('q'):
            print("Capture cancelled.")
            break

        if key == 32:
            height, width, _ = frame.shape
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = pose.process(rgb)

            if not results.pose_landmarks:
                print("No pose detected. Try again.")
                continue

            print("\nLandmark visibility:")

            for index in [7, 8, 11, 12, 23, 24, 25, 26, 27, 28]:
                lm = results.pose_landmarks.landmark[index]
                print(index, round(lm.visibility, 3))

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

            print("\nStatus code:", response.status_code)
            print(response.json())
            break

finally:
    cap.release()
    pose.close()
    cv2.destroyAllWindows()
