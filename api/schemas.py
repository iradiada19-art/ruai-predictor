from pydantic import BaseModel, Field
from typing import Literal


class PredictionRequest(BaseModel):
    text: str = Field(
        ...,
        min_length=1,
        max_length=20000,
        description="Текст для классификации"
    )


class Probabilities(BaseModel):
    Human: float
    AI: float


class PredictionResponse(BaseModel):
    prediction: Literal["Human", "AI"]
    class_id: int
    probabilities: Probabilities
    disclaimer: str


class HealthResponse(BaseModel):
    status: str
    model: str