from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict

import pandas as pd
from datasets import load_dataset

from .config import Phase2Config
from .preprocess import preprocess_frame
from .schema import build_canonical_frame, resolve_columns


def _ensure_dirs(config: Phase2Config) -> None:
    config.raw_dir.mkdir(parents=True, exist_ok=True)
    config.processed_dir.mkdir(parents=True, exist_ok=True)
    config.reports_dir.mkdir(parents=True, exist_ok=True)


def _save_parquet_if_possible(df: pd.DataFrame, path: Path) -> bool:
    try:
        df.to_parquet(path, index=False)
        return True
    except Exception:
        return False


def _load_dataset_as_frame(dataset_id: str, split: str) -> pd.DataFrame:
    dataset = load_dataset(dataset_id, split=split)
    return dataset.to_pandas()


def _build_report(
    raw_df: pd.DataFrame,
    canonical_df: pd.DataFrame,
    cleaned_df: pd.DataFrame,
    preprocess_report: Dict[str, int],
    parquet_written: bool,
) -> Dict:
    return {
        "source_row_count": int(len(raw_df)),
        "canonical_row_count": int(len(canonical_df)),
        "cleaned_row_count": int(len(cleaned_df)),
        "columns_in_source": list(raw_df.columns),
        "columns_in_canonical_output": list(cleaned_df.columns),
        "parquet_written": parquet_written,
        "preprocess_stats": preprocess_report,
    }


def run_phase2_pipeline() -> None:
    parser = argparse.ArgumentParser(description="Run Phase 2 data ingestion and preprocessing pipeline.")
    parser.add_argument("--dataset-id", default=Phase2Config().dataset_id, help="Hugging Face dataset ID")
    parser.add_argument("--split", default=Phase2Config().split, help="Dataset split name")
    args = parser.parse_args()

    config = Phase2Config(dataset_id=args.dataset_id, split=args.split)
    _ensure_dirs(config)

    raw_df = _load_dataset_as_frame(dataset_id=config.dataset_id, split=config.split)
    raw_df.to_csv(config.raw_csv_path, index=False)

    resolved = resolve_columns(raw_df.columns)
    canonical_df = build_canonical_frame(raw_df, resolved)

    cleaned_df, preprocess_report = preprocess_frame(canonical_df)
    cleaned_df.to_csv(config.cleaned_csv_path, index=False)

    parquet_written = _save_parquet_if_possible(cleaned_df, config.cleaned_parquet_path)

    report = _build_report(
        raw_df=raw_df,
        canonical_df=canonical_df,
        cleaned_df=cleaned_df,
        preprocess_report=preprocess_report,
        parquet_written=parquet_written,
    )
    with open(config.report_json_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2)

    print("Phase 2 pipeline completed successfully.")
    print(f"Raw CSV: {config.raw_csv_path}")
    print(f"Cleaned CSV: {config.cleaned_csv_path}")
    print(f"Parquet written: {parquet_written}")
    print(f"Report: {config.report_json_path}")
