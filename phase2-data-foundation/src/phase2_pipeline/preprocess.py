from __future__ import annotations

import json
import re
from typing import Dict, Tuple

import pandas as pd


LOCATION_ALIASES = {
    "bangalore": "bengaluru",
    "blr": "bengaluru",
    "bengaluru": "bengaluru",
    "new delhi": "delhi",
    "ncr": "delhi",
}


def normalize_text(value: object) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    if text == "" or text.lower() in {"nan", "none", "null", "n/a", "na"}:
        return None
    return text


def normalize_location(value: object) -> str | None:
    text = normalize_text(value)
    if not text:
        return None
    collapsed = re.sub(r"\s+", " ", text.lower())
    return LOCATION_ALIASES.get(collapsed, collapsed)


def normalize_cuisine(value: object) -> str | None:
    text = normalize_text(value)
    if not text:
        return None
    parts = re.split(r"[|,/]+", text.lower())
    cleaned = sorted({p.strip() for p in parts if p.strip()})
    if not cleaned:
        return None
    return ", ".join(cleaned)


def parse_estimated_cost(value: object) -> float | None:
    text = normalize_text(value)
    if not text:
        return None
    numbers = re.findall(r"\d+(?:\.\d+)?", text.replace(",", ""))
    if not numbers:
        return None
    try:
        return float(numbers[0])
    except ValueError:
        return None


def parse_rating(value: object) -> float | None:
    text = normalize_text(value)
    if not text:
        return None
    if text.lower() in {"new", "-", "not rated"}:
        return None
    numbers = re.findall(r"\d+(?:\.\d+)?", text)
    if not numbers:
        return None
    try:
        rating = float(numbers[0])
    except ValueError:
        return None

    if rating > 5:
        rating = rating / 2.0 if rating <= 10 else 5.0
    if rating < 0:
        return None
    return min(rating, 5.0)


def preprocess_frame(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, int]]:
    work = df.copy()

    work["restaurant_name"] = work["restaurant_name"].map(normalize_text)
    work["location"] = work["location"].map(normalize_location)
    work["cuisine"] = work["cuisine"].map(normalize_cuisine)
    work["estimated_cost"] = work["estimated_cost"].map(parse_estimated_cost)
    work["rating"] = work["rating"].map(parse_rating)

    before_drop = len(work)
    work = work.dropna(subset=["restaurant_name", "location", "cuisine", "rating"])
    dropped_missing_critical = before_drop - len(work)

    before_dedup = len(work)
    work = work.drop_duplicates(subset=["restaurant_name", "location", "cuisine"], keep="first")
    dropped_duplicates = before_dedup - len(work)

    work = work.sort_values(by=["location", "restaurant_name"]).reset_index(drop=True)

    report = {
        "rows_after_preprocess": int(len(work)),
        "dropped_missing_critical_fields": int(dropped_missing_critical),
        "dropped_duplicates": int(dropped_duplicates),
        "missing_estimated_cost_after_preprocess": int(work["estimated_cost"].isna().sum()),
    }
    return work, report


def write_json_report(path: str, payload: Dict) -> None:
    with open(path, "w", encoding="utf-8") as file:
        json.dump(payload, file, indent=2)
