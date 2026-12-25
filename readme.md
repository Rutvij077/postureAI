# PostureAI — AI-Powered Exercise Posture Analysis

PostureAI is a computer-vision-based exercise posture analysis system that uses real-time webcam input to evaluate exercise movements, identify potential form issues, and provide feedback to users.

The application combines MediaPipe Pose, OpenCV, NumPy, FastAPI, Streamlit, and MySQL to deliver an interactive workout analysis experience.

## Features

- **Real-Time Pose Detection:** Detects human body landmarks using MediaPipe Pose.
- **Exercise Analysis:** Evaluates exercise-specific posture measurements using geometric calculations.
- **Form Feedback:** Provides feedback based on detected posture and movement.
- **Form Scoring:** Generates heuristic form scores for supported exercises.
- **Repetition Counting:** Tracks repetitions for selected exercises.
- **Static Hold Tracking:** Supports timed exercises such as plank and wall sit.
- **Interactive Dashboard:** Streamlit interface for exercise selection and live webcam analysis.
- **Workout History:** MySQL integration for storing and viewing workout sessions.

## Supported Exercises

### Gym Workouts
- Squat
- Deadlift
- Romanian Deadlift
- Bent-Over Row
- Bicep Curl
- Lat Pulldown
- Shoulder Press

### Home Workouts
- Push-Up
- Plank
- Forward Lunge
- Bodyweight Squat
- Tricep Dips
- Wall Sit

## Tech Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Computer Vision | OpenCV |
| Pose Detection | MediaPipe |
| Numerical Computation | NumPy |
| Backend | FastAPI |
| Frontend | Streamlit |
| Webcam Streaming | Streamlit-WebRTC |
| Database | MySQL |
| Database Connector | MySQL Connector/Python |
| API Communication | Requests |

## Project Structure

```text
postureAI/
│
├── api/
│   ├── __init__.py
│   ├── main.py
│   └── schemas.py
│
├── app.py
├── database.py
├── exercise_controls.py
├── exercise_rules.py
├── feedback_rules.py
├── form_scoring.py
├── live_posture.py
├── measurement_smoothing.py
├── pose_detection.py
├── posture_analysis.py
├── posture_engine.py
├── repetition_counter.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd postureAI
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure MySQL

Create the database:

```sql
CREATE DATABASE postureai;
USE postureai;
```

Create the workout history table:

```sql
CREATE TABLE workout_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    exercise VARCHAR(100) NOT NULL,
    workout_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    duration_seconds INT DEFAULT 0,
    repetitions INT DEFAULT 0,
    form_score FLOAT NULL
);
```

### 5. Configure Environment Variables

Create a `.env` file in the project root:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=postureai
```

Replace the placeholder password with your MySQL password.

**Important:** Never commit your `.env` file or database credentials to GitHub.

### 6. Run the FastAPI Backend

Open a terminal and execute:

```bash
uvicorn api.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 7. Run the Streamlit Dashboard

Open a second terminal, activate the virtual environment, and execute:

```bash
streamlit run app.py
```

The application will open in your browser.

## How It Works

1. The user selects an exercise from the Streamlit dashboard.
2. The webcam captures live video.
3. MediaPipe detects body landmarks.
4. OpenCV processes video frames and displays pose landmarks.
5. Landmark coordinates are sent to the FastAPI backend.
6. The posture engine calculates relevant joint angles and measurements.
7. Exercise-specific rules evaluate posture.
8. Feedback and form scores are displayed on the dashboard.
9. Workout information can be stored in MySQL for future reference.

## Limitations

- The system depends on webcam quality, lighting, and camera positioning.
- The user's body should remain sufficiently visible within the camera frame.
- Different exercises may require different camera angles.
- The analysis uses 2D pose landmarks and does not provide full 3D biomechanical assessment.
- Form scores and feedback are heuristic estimates and have not been clinically validated.
- Repetition counting is implemented only for selected exercises.

PostureAI is intended as an experimental fitness assistance project, not a substitute for professional fitness or medical advice.

## Future Improvements

- More accurate exercise-specific movement tracking.
- Improved repetition counting across additional exercises.
- Workout progress visualizations.
- User authentication and individual workout profiles.
- Cloud deployment and remote access.

## Author

Developed as an AI and Computer Vision project using Python and modern machine-learning application technologies.