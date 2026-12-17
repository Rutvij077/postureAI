from fastapi import FastAPI

app = FastAPI(
    title="PostureAI API",
    description="Exercise posture analysis backend",
    version="1.0.0"
)


@app.get("/")
def home():
    return {"message": "Welcome to PostureAI API"}


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "PostureAI"
    }
