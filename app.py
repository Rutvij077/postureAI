
import time

import av
import cv2
import mediapipe as mp
import requests
import streamlit as st

from streamlit_webrtc import VideoProcessorBase, webrtc_streamer
from exercise_rules import EXERCISE_CATEGORIES
from database import save_workout, get_workout_history

API_URL = "http://127.0.0.1:8000/analyze"


class PostureProcessor(VideoProcessorBase):

    def __init__(self, exercise):
        self.exercise = exercise
        self.pose = mp.solutions.pose.Pose(
            model_complexity=1,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.latest_result = None
        self.last_request_time = 0

    def recv(self, frame):

        image = frame.to_ndarray(format="bgr24")
        height, width, _ = image.shape

        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        results = self.pose.process(rgb)

        if results.pose_landmarks:

            mp.solutions.drawing_utils.draw_landmarks(
                image,
                results.pose_landmarks,
                mp.solutions.pose.POSE_CONNECTIONS
            )

            current_time = time.monotonic()

            if current_time - self.last_request_time >= 0.35:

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
                    "exercise": self.exercise,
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
                    self.latest_result = response.json()

                except requests.RequestException as error:
                    self.latest_result = {
                        "status": "API ERROR",
                        "feedback": [str(error)],
                        "form_score": {"score": None}
                    }

                self.last_request_time = current_time

        else:
            self.latest_result = {
                "status": "NO POSE",
                "feedback": ["Make sure your body is visible."],
                "form_score": {"score": None}
            }

        if self.latest_result:
            score = self.latest_result.get(
                "form_score", {}
            ).get("score")

            if score is not None:
                st.session_state["latest_form_score"] = float(score)
                cv2.putText(
                    image,
                    f"Form Score: {score}",
                    (20, 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 0),
                    2
                )

        return av.VideoFrame.from_ndarray(
            image,
            format="bgr24"
        )


st.set_page_config(
    page_title="PostureAI",
    page_icon="🏋️",
    layout="wide"
)

st.title("PostureAI")
st.caption("AI-powered exercise posture analysis")

st.sidebar.header("Workout Selection")

category = st.sidebar.selectbox(
    "Workout Category",
    list(EXERCISE_CATEGORIES.keys()),
    format_func=lambda key: EXERCISE_CATEGORIES[key]["name"]
)

exercises = EXERCISE_CATEGORIES[category]["exercises"]

exercise = st.sidebar.selectbox(
    "Select Exercise",
    exercises,
    format_func=lambda value: value.replace("_", " ").title()
)

st.subheader(
    f"Live Analysis: {exercise.replace('_', ' ').title()}"
)

st.info("Allow webcam access and keep your body visible to the camera.")

ctx = webrtc_streamer(
    key=f"posture-{exercise}",
    video_processor_factory=lambda: PostureProcessor(exercise),
    rtc_configuration={
        "iceServers": [
            {"urls": ["stun:stun.l.google.com:19302"]}
        ]
    },
    media_stream_constraints={
        "video": True,
        "audio": False
    },
    async_processing=True
)

status_placeholder = st.empty()
score_placeholder = st.empty()
feedback_placeholder = st.empty()

if ctx.state.playing:

    while ctx.state.playing:

        processor = ctx.video_processor

        if processor and processor.latest_result:

            result = processor.latest_result

            status_placeholder.write(
                f"**Analysis Status:** {result.get('status', 'Waiting')}"
            )

            score = result.get(
                "form_score", {}
            ).get("score")

            if score is not None:
                score_placeholder.metric(
                    "Form Score",
                    f"{score}/100"
                )
            else:
                score_placeholder.info("Form score unavailable")

            feedback_placeholder.markdown("**Feedback**")

            for message in result.get("feedback", []):
                feedback_placeholder.write(f"• {message}")

        time.sleep(0.5)

        st.divider()
        st.header("Save Workout Session")

        duration = st.number_input(
            "Workout Duration (seconds)",
            min_value=0,
            value=60,
            step=10
        )

        repetitions = st.number_input(
            "Repetitions completed",
            min_value=0,
            value=0,
            step=1
        )

        if st.button("Save Workout"):
            try:
                save_workout(
                    exercise=exercise,
                    duration=duration,
                    repetitions=repetitions,
                    form_score=st.session_state.get("latest_form_score")
                )
                st.success("Workout saved successfully!")

            except Exception as error:
                st.error(f"Could not save workout: {error}")


        st.divider()
        st.header("Workout History")

        try:
            history = get_workout_history()

            if history:
                st.dataframe(
                    history,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No workout sessions recorded yet.")

        except Exception as error:
            st.error(f"Could not load workout history: {error}")