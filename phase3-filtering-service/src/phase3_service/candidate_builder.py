import pandas as pd

from .validation import NormalizedRequest


def _budget_midpoint(req: NormalizedRequest) -> float:
    if req.max_cost == float("inf"):
        return max(req.min_cost + 1000.0, 2000.0)
    return (req.min_cost + req.max_cost) / 2.0


def score_candidates(frame: pd.DataFrame, req: NormalizedRequest) -> pd.DataFrame:
    work = frame.copy()
    midpoint = _budget_midpoint(req)

    work["rating_score"] = work["rating"] / 5.0
    work["cost_score"] = work["estimated_cost"].apply(
        lambda c: 0.5 if pd.isna(c) else max(0.0, 1.0 - (abs(float(c) - midpoint) / max(midpoint, 1.0)))
    )
    work["cuisine_score"] = work["cuisine"].apply(lambda c: 1.0 if req.cuisine in c else 0.7)
    work["final_score"] = (0.55 * work["rating_score"]) + (0.25 * work["cost_score"]) + (0.20 * work["cuisine_score"])

    work = work.sort_values(by=["final_score", "rating", "restaurant_name"], ascending=[False, False, True])
    work = work.drop_duplicates(subset=["restaurant_name", "location", "cuisine"], keep="first").reset_index(drop=True)
    return work


def build_top_candidates(frame: pd.DataFrame, req: NormalizedRequest) -> pd.DataFrame:
    ranked = score_candidates(frame, req)
    return ranked.head(req.top_k).reset_index(drop=True)
