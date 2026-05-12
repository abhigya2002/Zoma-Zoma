from typing import List

from .models import CandidateInput


def _fallback_score(candidate: CandidateInput) -> float:
    deterministic = candidate.deterministic_score if candidate.deterministic_score is not None else 0.5
    rating_component = candidate.rating / 5.0
    return (0.7 * rating_component) + (0.3 * deterministic)


def fallback_rank(candidates: List[CandidateInput], top_k: int) -> List[CandidateInput]:
    ranked = sorted(
        candidates,
        key=lambda c: (_fallback_score(c), c.rating, c.restaurant_name.lower()),
        reverse=True,
    )
    return ranked[:top_k]
