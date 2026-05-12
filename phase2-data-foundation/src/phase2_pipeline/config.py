from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Phase2Config:
    dataset_id: str = "ManikaSaini/zomato-restaurant-recommendation"
    split: str = "train"
    project_root: Path = Path(__file__).resolve().parents[2]

    @property
    def artifacts_dir(self) -> Path:
        return self.project_root / "artifacts"

    @property
    def raw_dir(self) -> Path:
        return self.artifacts_dir / "raw"

    @property
    def processed_dir(self) -> Path:
        return self.artifacts_dir / "processed"

    @property
    def reports_dir(self) -> Path:
        return self.artifacts_dir / "reports"

    @property
    def raw_csv_path(self) -> Path:
        return self.raw_dir / "raw_dataset.csv"

    @property
    def cleaned_csv_path(self) -> Path:
        return self.processed_dir / "restaurants_cleaned.csv"

    @property
    def cleaned_parquet_path(self) -> Path:
        return self.processed_dir / "restaurants_cleaned.parquet"

    @property
    def report_json_path(self) -> Path:
        return self.reports_dir / "preprocessing_report.json"
