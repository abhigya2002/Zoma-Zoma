from .candidate_builder import build_top_candidates
from .filter_engine import run_filter
from .models import CandidateItem, CandidateRequest, CandidateResponse
from .repository import load_restaurants_frame
from .validation import validate_and_normalize


def generate_candidates(payload: CandidateRequest) -> CandidateResponse:
    normalized = validate_and_normalize(payload)
    restaurants = load_restaurants_frame()

    filtered = run_filter(restaurants, normalized)
    if filtered.frame.empty:
        return CandidateResponse(
            candidate_count=0,
            used_relaxation=True,
            relaxation_step=filtered.relaxation_step,
            candidates=[],
        )

    top = build_top_candidates(filtered.frame, normalized)

    candidates = []
    for idx, row in top.iterrows():
        candidates.append(
            CandidateItem(
                rank=idx + 1,
                restaurant_name=str(row["restaurant_name"]),
                location=str(row["location"]),
                cuisine=str(row["cuisine"]),
                rating=float(row["rating"]),
                estimated_cost=(None if row["estimated_cost"] != row["estimated_cost"] else float(row["estimated_cost"])),
                score=round(float(row["final_score"]), 4),
            )
        )

    return CandidateResponse(
        candidate_count=len(candidates),
        used_relaxation=filtered.used_relaxation,
        relaxation_step=filtered.relaxation_step,
        candidates=candidates,
    )
