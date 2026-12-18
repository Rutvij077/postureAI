
from pydantic import BaseModel, Field
from typing import List


class Landmark(BaseModel):
    x: float
    y: float
    z: float = 0.0
    visibility: float = 1.0


class AnalysisRequest(BaseModel):
    exercise: str
    landmarks: List[Landmark]
    image_width: int = Field(gt=0)
    image_height: int = Field(gt=0)
