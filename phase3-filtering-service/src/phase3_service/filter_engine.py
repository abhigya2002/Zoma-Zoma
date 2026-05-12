from dataclasses import dataclass
from typing import Optional

import pandas as pd

from .validation import NormalizedRequest


@dataclass
class FilterResult:
    frame: pd.DataFrame
    used_relaxation: bool
    relaxation_step: Optional[str]


def _filter_location_and_rating(frame: pd.DataFrame, req: NormalizedRequest) -> pd.DataFrame:
    return frame[(frame["location"] == req.location) & (frame["rating"] >= req.min_rating)].copy()


def _apply_budget(frame: pd.DataFrame, req: NormalizedRequest) -> pd.DataFrame:
    has_cost = frame["estimated_cost"].notna()
    in_range = (frame["estimated_cost"] >= req.min_cost) & (frame["estimated_cost"] < req.max_cost)
    return frame[(~has_cost) | in_range].copy()


def _apply_cuisine(frame: pd.DataFrame, req: NormalizedRequest) -> pd.DataFrame:
    tokens = [token.strip() for token in req.cuisine.split(",") if token.strip()]
    if not tokens:
        return frame
    mask = frame["cuisine"].apply(lambda value: any(token in value for token in tokens))
    return frame[mask].copy()


def run_filter(frame: pd.DataFrame, req: NormalizedRequest) -> FilterResult:
    # Step 1: strict path (location + rating + budget + cuisine)
    strict = _filter_location_and_rating(frame, req)
    strict = _apply_budget(strict, req)
    strict = _apply_cuisine(strict, req)
    if not strict.empty:
        return FilterResult(frame=strict, used_relaxation=False, relaxation_step=None)

    # Step 2: relax cuisine
    relax_cuisine = _filter_location_and_rating(frame, req)
    relax_cuisine = _apply_budget(relax_cuisine, req)
    if not relax_cuisine.empty:
        return FilterResult(frame=relax_cuisine, used_relaxation=True, relaxation_step="cuisine_relaxed")

    # Step 3: relax budget + cuisine (keep location + rating strict)
    relax_budget = _filter_location_and_rating(frame, req)
    if not relax_budget.empty:
        return FilterResult(frame=relax_budget, used_relaxation=True, relaxation_step="budget_and_cuisine_relaxed")

    return FilterResult(frame=frame.iloc[0:0].copy(), used_relaxation=True, relaxation_step="no_match")
