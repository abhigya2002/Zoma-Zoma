from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, Iterable, List

import pandas as pd


CANONICAL_FIELDS = {
    "restaurant_name": ["restaurant_name", "name", "restaurant", "res_name"],
    "location": ["location", "city", "locality", "address_city"],
    "cuisine": ["cuisine", "cuisines", "food_type"],
    "estimated_cost": [
        "estimated_cost",
        "cost",
        "approx_cost",
        "approx_cost_for_two_people",
        "price_for_two",
        "average_cost_for_two",
    ],
    "rating": ["rating", "rate", "aggregate_rating", "user_rating", "stars"],
}


@dataclass
class ResolvedSchema:
    canonical_to_source: Dict[str, str]
    unresolved_fields: List[str]


def _normalize_col_name(column: str) -> str:
    return re.sub(r"[^a-z0-9]", "", column.lower())


def resolve_columns(columns: Iterable[str]) -> ResolvedSchema:
    original_columns = list(columns)
    normalized_lookup = {_normalize_col_name(col): col for col in original_columns}

    canonical_to_source: Dict[str, str] = {}
    unresolved: List[str] = []

    for canonical, aliases in CANONICAL_FIELDS.items():
        matched = None
        for alias in aliases:
            key = _normalize_col_name(alias)
            if key in normalized_lookup:
                matched = normalized_lookup[key]
                break

        if matched is None:
            unresolved.append(canonical)
        else:
            canonical_to_source[canonical] = matched

    return ResolvedSchema(canonical_to_source=canonical_to_source, unresolved_fields=unresolved)


def build_canonical_frame(df: pd.DataFrame, resolved: ResolvedSchema) -> pd.DataFrame:
    missing = resolved.unresolved_fields
    if missing:
        raise ValueError(f"Required canonical fields not found in dataset columns: {missing}")

    selected = {}
    for canonical, source in resolved.canonical_to_source.items():
        selected[canonical] = df[source]

    canonical_df = pd.DataFrame(selected)
    return canonical_df
