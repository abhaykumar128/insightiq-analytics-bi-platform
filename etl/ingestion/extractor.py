"""Data Extraction Module

Safely reads raw CSV source datasets, computes cryptographic checksums,
validates schema presence, supports chunked streams, and records extraction statistics.
"""

import hashlib
import time
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Tuple
import pandas as pd

from etl.config import DATASET_REGISTRY, RAW_DATA_DIR, DEFAULT_CHUNK_SIZE
from etl.monitoring.tracker import PipelineTracker


class ExtractionError(Exception):
    """Raised when source file extraction fails or schema is violated."""
    pass


class DataExtractor:
    """Safely extracts tabular data from raw CSV files into Pandas DataFrames."""

    def __init__(self, raw_dir: Optional[Path] = None, tracker: Optional[PipelineTracker] = None):
        self.raw_dir = raw_dir or RAW_DATA_DIR
        self.tracker = tracker

    def _compute_checksum(self, file_path: Path) -> str:
        """Calculates SHA-256 checksum of source file for change detection and idempotency."""
        sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            while chunk := f.read(8192):
                sha256.update(chunk)
        return sha256.hexdigest()

    def get_file_metadata(self, dataset_key: str) -> Dict[str, Any]:
        """Gathers file stats: exists, size_bytes, modified_time, checksum."""
        config = DATASET_REGISTRY.get(dataset_key)
        if not config:
            raise ExtractionError(f"Dataset key '{dataset_key}' is not registered in DATASET_REGISTRY.")

        file_path = self.raw_dir / config["file_name"]
        if not file_path.exists():
            return {
                "dataset_key": dataset_key,
                "file_name": config["file_name"],
                "file_path": str(file_path),
                "exists": False,
            }

        return {
            "dataset_key": dataset_key,
            "file_name": config["file_name"],
            "file_path": str(file_path),
            "exists": True,
            "size_bytes": file_path.stat().st_size,
            "modified_time": file_path.stat().st_mtime,
            "checksum": self._compute_checksum(file_path),
        }

    def extract(self, dataset_key: str) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Extracts complete dataset into a single Pandas DataFrame with validation stats.

        Returns:
            Tuple of (DataFrame, extraction_metadata_dict)
        """
        config = DATASET_REGISTRY.get(dataset_key)
        if not config:
            raise ExtractionError(f"Unknown dataset '{dataset_key}'. Registered: {list(DATASET_REGISTRY.keys())}")

        file_path = self.raw_dir / config["file_name"]
        if not file_path.exists():
            msg = f"Missing source file: '{file_path}'. Please place '{config['file_name']}' in data/raw/."
            if self.tracker:
                self.tracker.log("ERROR", "Extractor", msg)
            raise FileNotFoundError(msg)

        start_time = time.perf_counter()
        checksum = self._compute_checksum(file_path)

        if self.tracker:
            self.tracker.log("INFO", "Extractor", f"Reading raw file '{config['file_name']}' ({file_path.stat().st_size} bytes)")

        try:
            # Read CSV safely with explicit utf-8 encoding and string handling
            df = pd.read_csv(
                file_path,
                dtype=str,  # Read all raw columns as string first to avoid premature loss of precision or corrupted parsing
                keep_default_na=False,  # Keep empty strings distinctly for cleaner null-handling in cleaning stage
            )
        except Exception as exc:
            msg = f"Failed to parse CSV '{config['file_name']}': {str(exc)}"
            if self.tracker:
                self.tracker.log("ERROR", "Extractor", msg)
            raise ExtractionError(msg) from exc

        duration = round(time.perf_counter() - start_time, 3)

        # Schema column presence check
        expected_cols = config.get("expected_columns", [])
        actual_cols = list(df.columns)
        missing_cols = [col for col in expected_cols if col not in actual_cols]

        if missing_cols:
            msg = (
                f"Schema mismatch in '{config['file_name']}': missing expected columns: {missing_cols}. "
                f"Actual columns found: {actual_cols}"
            )
            if self.tracker:
                self.tracker.log("ERROR", "Extractor", msg)
            raise ExtractionError(msg)

        stats = {
            "dataset_key": dataset_key,
            "file_name": config["file_name"],
            "checksum": checksum,
            "record_count": len(df),
            "column_count": len(df.columns),
            "columns": actual_cols,
            "extraction_duration_seconds": duration,
        }

        if self.tracker:
            self.tracker.log(
                "INFO",
                "Extractor",
                f"Extracted {len(df):,} records from '{config['file_name']}' in {duration}s",
                details=stats,
            )

        return df, stats

    def extract_chunks(
        self, dataset_key: str, chunk_size: int = DEFAULT_CHUNK_SIZE
    ) -> Iterator[pd.DataFrame]:
        """Streams large CSV files in configurable batches."""
        config = DATASET_REGISTRY.get(dataset_key)
        if not config:
            raise ExtractionError(f"Unknown dataset '{dataset_key}'.")

        file_path = self.raw_dir / config["file_name"]
        if not file_path.exists():
            raise FileNotFoundError(f"Missing source file: '{file_path}'")

        for chunk in pd.read_csv(file_path, chunksize=chunk_size, dtype=str, keep_default_na=False):
            yield chunk
