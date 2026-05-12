from dataclasses import dataclass
from typing import Optional

from .models import CandidateRequest


BUDGET_TO_COST_RANGE = {
    "low": (0.0, 600.0),
    "medium": (600.0, 1500.0),
    "high": (1500.0, float("inf")),
}


def normalize_text(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None
    collapsed = " ".join(value.strip().lower().split())
    return collapsed or None


@dataclass
class NormalizedRequest:
    location: str
    budget: str
    cuisine: str
    min_rating: float
    additional_preferences: Optional[str]
    top_k: int
    min_cost: float
    max_cost: float


def validate_and_normalize(payload: CandidateRequest) -> NormalizedRequest:
    location = normalize_text(payload.location)
    cuisine = normalize_text(payload.cuisine)
    additional_preferences = normalize_text(payload.additional_preferences)

    if not location:
        raise ValueError("location must not be empty")
    if not cuisine:
        raise ValueError("cuisine must not be empty")

    min_cost, max_cost = BUDGET_TO_COST_RANGE[payload.budget]
    return NormalizedRequest(
        location=location,
        budget=payload.budget,
        cuisine=cuisine,
        min_rating=float(payload.min_rating),
        additional_preferences=additional_preferences,
        top_k=int(payload.top_k),
        min_cost=min_cost,
        max_cost=max_cost,
    )
