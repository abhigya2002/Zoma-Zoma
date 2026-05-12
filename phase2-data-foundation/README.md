# Phase 2: Data Foundation Setup

This folder contains a standalone implementation of **Phase 2** from the project plan:

- Load Zomato dataset from Hugging Face
- Validate and normalize schema
- Clean and preprocess records
- Deduplicate restaurants
- Save query-ready outputs
- Generate a data quality report

## Structure

- `requirements.txt` - Python dependencies
- `run_pipeline.py` - CLI entry point
- `src/phase2_pipeline/`
  - `config.py` - paths and runtime settings
  - `schema.py` - schema validation and column resolution
  - `preprocess.py` - normalization/cleaning helpers
  - `pipeline.py` - end-to-end orchestration

## Quick Start

1. Create environment and install dependencies:
   - `pip install -r requirements.txt`

2. Run pipeline:
   - `python run_pipeline.py`

3. Optional custom dataset:
   - `python run_pipeline.py --dataset-id "ManikaSaini/zomato-restaurant-recommendation"`

## Output Artifacts

Generated under `artifacts/`:

- `artifacts/raw/raw_dataset.csv`
- `artifacts/processed/restaurants_cleaned.csv`
- `artifacts/processed/restaurants_cleaned.parquet` (if parquet engine available)
- `artifacts/reports/preprocessing_report.json`

## Notes

- The pipeline uses a robust column-matching approach because public datasets can vary in naming conventions.
- If a required canonical field cannot be resolved, the pipeline fails fast with a clear error.
