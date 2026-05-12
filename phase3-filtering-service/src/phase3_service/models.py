from typing import List, Literal, Optional

from pydantic import BaseModel, Field


BudgetType = Literal["low", "medium", "high"]


class CandidateRequest(BaseModel):
    location: str = Field(..., min_length=2, max_length=100)
    budget: BudgetType
    cuisine: str = Field(..., min_length=2, max_length=100)
    min_rating: float = Field(..., ge=0.0, le=5.0)
    additional_preferences: Optional[str] = Field(default=None, max_length=300)
    top_k: int = Field(default=5, ge=1, le=20)


class CandidateItem(BaseModel):
    rank: int
    restaurant_name: str
    location: str
    cuisine: str
    rating: float
    estimated_cost: Optional[float]
    score: float


class CandidateResponse(BaseModel):
    candidate_count: int
    used_relaxation: bool
    relaxation_step: Optional[str]
    candidates: List[CandidateItem]
