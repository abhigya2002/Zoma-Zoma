from typing import List, Optional

from pydantic import BaseModel, Field


class PreferenceInput(BaseModel):
    location: str = Field(..., min_length=2, max_length=100)
    budget: str = Field(..., pattern="^(low|medium|high)$")
    cuisine: str = Field(..., min_length=2, max_length=100)
    min_rating: float = Field(..., ge=0.0, le=5.0)
    additional_preferences: Optional[str] = Field(default=None, max_length=300)


class CandidateInput(BaseModel):
    candidate_id: str = Field(..., min_length=1, max_length=100)
    restaurant_name: str = Field(..., min_length=1, max_length=150)
    location: str = Field(..., min_length=1, max_length=100)
    cuisine: str = Field(..., min_length=1, max_length=200)
    rating: float = Field(..., ge=0.0, le=5.0)
    estimated_cost: Optional[float] = Field(default=None, ge=0.0)
    deterministic_score: Optional[float] = Field(default=None, ge=0.0, le=1.0)


class RankRequest(BaseModel):
    preferences: PreferenceInput
    candidates: List[CandidateInput] = Field(..., min_length=1, max_length=30)
    top_k: int = Field(default=5, ge=1, le=20)


class RankedRecommendation(BaseModel):
    rank: int
    candidate_id: str
    restaurant_name: str
    rating: float
    estimated_cost: Optional[float]
    explanation: str


class RankResponse(BaseModel):
    model: str
    used_fallback: bool
    fallback_reason: Optional[str]
    recommendations: List[RankedRecommendation]
