
from fastapi import FastAPI, HTTPException

from api.schemas import AnalysisRequest
from posture_engine import ExerciseAnalyzer
from feedback_rules import generate_feedback
from form_scoring import calculate_form_score
from exercise_rules import EXERCISES


app = FastAPI(
    title="PostureAI API",
    description="Exercise posture analysis backend",
    version="1.0.0"
)

analyzer = ExerciseAnalyzer()


@app.get("/")
def home():
    return {"message": "Welcome to PostureAI API"}


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "PostureAI"
    }


@app.post("/analyze")
def analyze_posture(request: AnalysisRequest):

    if request.exercise not in EXERCISES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported exercise: {request.exercise}"
        )

    try:
        result = analyzer.analyze_frame(
            request.landmarks,
            request.exercise,
            request.image_width,
            request.image_height
        )

        feedback = generate_feedback(result)
        form_score = calculate_form_score(result)

        return {
            "exercise": request.exercise,
            "status": result["status"],
            "measurements": result["measurements"],
            "missing_measurements": result["missing_measurements"],
            "unsupported_measurements": result["unsupported_measurements"],
            "feedback": feedback,
            "form_score": form_score
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )

    
@app.get("/exercises")
def get_exercises():

    from exercise_rules import EXERCISE_CATEGORIES

    return {
        "categories": EXERCISE_CATEGORIES
    }

