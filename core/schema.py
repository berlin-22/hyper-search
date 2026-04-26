from pydantic import BaseModel
from typing import Optional


class CourseResult(BaseModel):
    """A single course result returned by the search API."""
    title: str
    platform: str
    url: str
    thumbnail: Optional[str] = None
    language: Optional[str] = None
    difficulty: Optional[str] = None
    price: Optional[str] = None
    final_score: float = 0.0


class LearningStep(BaseModel):
    """One step in the suggested learning path."""
    level: str
    focus: str
    outcome: str


class SearchResponse(BaseModel):
    """Top-level response from the /search endpoint."""
    learning_path: list[LearningStep] = []
    youtube: list[CourseResult] = []
    udemy: list[CourseResult] = []
    coursera: list[CourseResult] = []


class HealthResponse(BaseModel):
    """Response for the /health endpoint."""
    status: str
    db_connected: bool
    model_loaded: bool
