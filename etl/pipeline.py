"""Central ETL Pipeline Orchestrator

Single entry point for executing, validating, profiling, and loading
the Olist Brazilian E-Commerce analytics datasets.

Workflow:
RAW DATA → EXTRACTION → PROFILING → CLEANING → VALIDATION → TRANSFORMATION → POSTGRESQL STAGING

CLI Usage:
    python -m etl.pipeline --mode full
    python -m etl.pipeline --mode dataset --dataset orders
    python -m etl.pipeline --mode validate
    python -m etl.pipeline --mode reprocess
"""

import argparse
import sys
from typing import Any, Dict, List, Optional
import pandas as pd

from etl.config import DATASET_REGISTRY, RAW_DATA_DIR
from etl.ingestion.extractor import DataExtractor
from etl.profiling.profiler import DataProfiler
from etl.cleaning.cleaner import DataCleaner
from etl.transformation.transformer import DataTransformer
from etl.validation.quality_engine import DataQualityEngine
from etl.loading.loader import DataLoader
from etl.monitoring.tracker import PipelineTracker


class ETLPipeline:
    """Orchestrates end-to-end extraction, validation, cleaning, and loading."""

    # Processing order respecting referential dependencies
    EXECUTION_ORDER = [
        "category_translation",
        "geolocation",
        "customers",
        "sellers",
        "products",
        "orders",
        "order_items",
        "payments",
        "reviews",
    ]

    def __init__(self, mode: str = "full", tracker: Optional[PipelineTracker] = None):
        self.mode = mode
        self.tracker = tracker or PipelineTracker(pipeline_name=f"olist_etl_{mode}")
        self.extractor = DataExtractor(tracker=self.tracker)
        self.profiler = DataProfiler(tracker=self.tracker)
        self.cleaner = DataCleaner(tracker=self.tracker)
        self.quality_engine = DataQualityEngine(tracker=self.tracker)
        self.transformer = DataTransformer(tracker=self.tracker)
        self.loader = DataLoader(tracker=self.tracker)
        self.cached_dfs: Dict[str, pd.DataFrame] = {}

    def process_dataset(
        self,
        dataset_key: str,
        validate_only: bool = False,
        force_reload: bool = False,
    ) -> Dict[str, Any]:
        """Executes full pipeline stages for an individual dataset."""
        self.tracker.log("INFO", "Pipeline", f"=== Starting Stage: '{dataset_key}' ===")

        # 1. Extraction
        try:
            raw_df, extract_stats = self.extractor.extract(dataset_key)
        except FileNotFoundError as exc:
            self.tracker.log("WARNING", "Pipeline", f"Skipping '{dataset_key}': {str(exc)}")
            return {"dataset": dataset_key, "status": "SKIPPED", "reason": "File not found"}
        except Exception as exc:
            self.tracker.log("ERROR", "Pipeline", f"Extraction failed for '{dataset_key}': {str(exc)}")
            return {"dataset": dataset_key, "status": "FAILED", "error": str(exc)}

        self.tracker.update_counts(extracted=len(raw_df))
        checksum = extract_stats["checksum"]

        # 2. Profiling
        profile_stats = self.profiler.profile_dataframe(raw_df, dataset_name=dataset_key)

        # 3. Cleaning & Isolation of Rejected Records
        clean_df, rejected_df = self.cleaner.clean(raw_df, dataset_key)
        self.tracker.update_counts(rejected=len(rejected_df))

        # Cache clean df for downstream referential checks
        self.cached_dfs[dataset_key] = clean_df

        # 4. Data Quality Validation
        quality_report = self.quality_engine.evaluate_dataset(
            clean_df,
            dataset_key,
            parent_dfs=self.cached_dfs,
        )

        if validate_only:
            self.tracker.log("INFO", "Pipeline", f"Completed validation-only for '{dataset_key}'")
            return {
                "dataset": dataset_key,
                "status": "VALIDATED",
                "extracted": len(raw_df),
                "valid": len(clean_df),
                "rejected": len(rejected_df),
                "quality_score": quality_report["overall_quality_score"],
            }

        # 5. Transformation
        staging_df = self.transformer.transform(clean_df, dataset_key)

        # 6. Database Staging Loading
        loaded_count = self.loader.load_staging(
            staging_df,
            dataset_key,
            checksum=checksum,
            force_reload=force_reload,
        )
        self.tracker.update_counts(loaded=loaded_count)

        # 7. Record Rejected Records
        if not rejected_df.empty:
            self.loader.record_rejected_records(rejected_df, run_id=self.tracker.run_id)

        self.tracker.log(
            "INFO",
            "Pipeline",
            f"=== Finished Stage: '{dataset_key}' (Loaded: {loaded_count:,}, Rejected: {len(rejected_df)}) ===",
        )

        return {
            "dataset": dataset_key,
            "status": "SUCCESS",
            "extracted": len(raw_df),
            "loaded": loaded_count,
            "rejected": len(rejected_df),
            "quality_score": quality_report["overall_quality_score"],
        }

    def run_all(self, validate_only: bool = False, force_reload: bool = False) -> Dict[str, Any]:
        """Runs the pipeline across all registered Olist datasets."""
        self.tracker.start_pipeline()
        results: Dict[str, Any] = {}
        has_failures = False

        for dataset_key in self.EXECUTION_ORDER:
            res = self.process_dataset(
                dataset_key,
                validate_only=validate_only,
                force_reload=force_reload,
            )
            results[dataset_key] = res
            if res.get("status") == "FAILED":
                has_failures = True

        final_status = "PARTIAL_SUCCESS" if has_failures else "SUCCESS"
        self.tracker.execution_metadata["results"] = results
        self.tracker.finish_pipeline(status=final_status)

        return results


def main() -> int:
    """CLI Entrypoint for the ETL Pipeline."""
    parser = argparse.ArgumentParser(
        description="Analytics Engineering & BI Reporting ETL Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--mode",
        choices=["full", "dataset", "validate", "reprocess"],
        default="full",
        help="Pipeline execution mode (default: full)",
    )
    parser.add_argument(
        "--dataset",
        choices=list(DATASET_REGISTRY.keys()),
        help="Specific dataset to process (required if --mode dataset)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force reprocessing even if snapshot checksum matches",
    )

    args = parser.parse_args()

    tracker = PipelineTracker(pipeline_name=f"olist_etl_{args.mode}")
    pipeline = ETLPipeline(mode=args.mode, tracker=tracker)

    print(f"\n=======================================================")
    print(f"  Analytics Platform ETL Engine | Mode: {args.mode.upper()}")
    print(f"  Run ID: {tracker.run_id}")
    print(f"=======================================================\n")

    if args.mode == "dataset":
        if not args.dataset:
            print("Error: --dataset <name> is required when --mode dataset is selected.")
            return 1
        tracker.start_pipeline()
        res = pipeline.process_dataset(args.dataset, force_reload=args.force)
        tracker.finish_pipeline(status=res.get("status", "SUCCESS"))
        print(f"\nResult: {res}")
        return 0 if res.get("status") != "FAILED" else 1

    elif args.mode == "validate":
        results = pipeline.run_all(validate_only=True)
        print("\nValidation Summary:")
        for k, v in results.items():
            print(f"  - {k:25} | Status: {v.get('status'):10} | Quality Score: {v.get('quality_score', 'N/A')}")
        return 0

    elif args.mode == "reprocess":
        results = pipeline.run_all(force_reload=True)
        print("\nReprocessing Summary:")
        for k, v in results.items():
            print(f"  - {k:25} | Loaded: {v.get('loaded', 0):,} | Rejected: {v.get('rejected', 0):,}")
        return 0

    else:  # full
        results = pipeline.run_all(force_reload=args.force)
        print("\nPipeline Execution Summary:")
        for k, v in results.items():
            print(f"  - {k:25} | Status: {v.get('status'):10} | Extracted: {v.get('extracted', 0):,} | Loaded: {v.get('loaded', 0):,}")
        return 0


if __name__ == "__main__":
    sys.exit(main())
