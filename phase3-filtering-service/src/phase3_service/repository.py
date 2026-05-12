import os
from pathlib import Path

import pandas as pd


DEFAULT_DATA_PATH = Path(r"D:\NewProject\phase2-data-foundation\artifacts\processed\restaurants_cleaned.csv")


def get_data_path() -> Path:
    raw = os.getenv("PHASE3_DATA_PATH")
    return Path(raw) if raw else DEFAULT_DATA_PATH


def load_restaurants_frame() -> pd.DataFrame:
    data_path = get_data_path()
    if not data_path.exists():
        raise FileNotFoundError(
            f"Cleaned dataset not found at '{data_path}'. "
            "Run Phase 2 pipeline first or set PHASE3_DATA_PATH."
        )

    frame = pd.read_csv(data_path)
    required = {"restaurant_name", "location", "cuisine", "rating", "estimated_cost"}
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError(f"Dataset missing required columns: {sorted(missing)}")

    frame["location"] = frame["location"].astype(str).str.lower().str.strip()
    frame["cuisine"] = frame["cuisine"].astype(str).str.lower().str.strip()
    frame["restaurant_name"] = frame["restaurant_name"].astype(str).str.strip()
    frame["rating"] = pd.to_numeric(frame["rating"], errors="coerce")
    frame["estimated_cost"] = pd.to_numeric(frame["estimated_cost"], errors="coerce")
    return frame.dropna(subset=["restaurant_name", "location", "cuisine", "rating"]).reset_index(drop=True)
