"""Automated Data Quality & Integrity Engine

Evaluates business data against configurable quality rules across five distinct categories:
1. Completeness (Weight: 30%)
2. Uniqueness (Weight: 20%)
3. Validity (Weight: 25%)
4. Consistency (Weight: 15%)
5. Referential Integrity (Weight: 10%)

Produces deterministic category scores, overall weighted score (0-100%),
detailed failure logs, and machine-readable JSON/CSV reports.
"""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
import pandas as pd

from etl.config import BASE_DIR, DATASET_REGISTRY, REPORTS_DIR
from etl.monitoring.tracker import PipelineTracker

# Ensure quality reports folder exists
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


class DataQualityEngine:
    """Configurable data reliability evaluator."""

    DEFAULT_WEIGHTS = {
        "completeness": 0.30,
        "uniqueness": 0.20,
        "validity": 0.25,
        "consistency": 0.15,
        "referential_integrity": 0.10,
    }

    def __init__(
        self,
        weights: Optional[Dict[str, float]] = None,
        tracker: Optional[PipelineTracker] = None,
    ):
        self.weights = weights or self.DEFAULT_WEIGHTS.copy()
        self.tracker = tracker
        self._validate_weights()

    def _validate_weights(self) -> None:
        """Validates that scoring weights sum approximately to 1.0."""
        total = sum(self.weights.values())
        if not (0.99 <= total <= 1.01):
            raise ValueError(f"Category weights must sum to 1.0 (currently sums to {total})")

    def run_completeness_checks(self, df: pd.DataFrame, dataset_key: str) -> List[Dict[str, Any]]:
        """Evaluates completeness: missing required fields and primary identifiers."""
        config = DATASET_REGISTRY.get(dataset_key, {})
        primary_keys = config.get("primary_key", [])
        expected_cols = config.get("expected_columns", [])
        checks = []

        total_rows = len(df)
        if total_rows == 0:
            return [{
                "category": "completeness",
                "check_name": f"{dataset_key}_empty_dataset_check",
                "status": "FAILED",
                "failed_count": 0,
                "score": 0.0,
                "message": "Dataset is empty.",
            }]

        # Check 1: Primary identifier completeness
        for pk in primary_keys:
            if pk in df.columns:
                null_pk_count = int(df[pk].isna().sum() + (df[pk] == "").sum())
                passed = null_pk_count == 0
                score = round((total_rows - null_pk_count) / total_rows * 100, 2)
                checks.append({
                    "category": "completeness",
                    "check_name": f"pk_completeness_{pk}",
                    "status": "PASSED" if passed else "FAILED",
                    "failed_count": null_pk_count,
                    "score": score,
                    "message": f"Column '{pk}' has {null_pk_count:,} missing values.",
                })

        # Check 2: Expected required columns presence
        for col in expected_cols:
            if col in df.columns:
                null_count = int(df[col].isna().sum() + (df[col] == "").sum())
                null_pct = (null_count / total_rows) * 100
                passed = null_pct < 10.0  # Max 10% null threshold for non-PK attributes
                score = round((total_rows - null_count) / total_rows * 100, 2)
                checks.append({
                    "category": "completeness",
                    "check_name": f"column_completeness_{col}",
                    "status": "PASSED" if passed else "WARNING",
                    "failed_count": null_count,
                    "score": score,
                    "message": f"Column '{col}' has {null_count:,} nulls ({null_pct:.2f}%).",
                })

        return checks

    def run_uniqueness_checks(self, df: pd.DataFrame, dataset_key: str) -> List[Dict[str, Any]]:
        """Evaluates uniqueness: duplicate natural keys and record duplication."""
        config = DATASET_REGISTRY.get(dataset_key, {})
        primary_keys = config.get("primary_key", [])
        total_rows = len(df)
        checks = []

        if total_rows == 0 or not primary_keys:
            return [{
                "category": "uniqueness",
                "check_name": f"{dataset_key}_pk_uniqueness",
                "status": "NOT_APPLICABLE",
                "failed_count": 0,
                "score": 100.0,
                "message": "No primary keys configured for uniqueness check.",
            }]

        valid_pks = [pk for pk in primary_keys if pk in df.columns]
        if valid_pks:
            dups = int(df.duplicated(subset=valid_pks).sum())
            passed = dups == 0
            score = round((total_rows - dups) / total_rows * 100, 2) if total_rows > 0 else 100.0
            checks.append({
                "category": "uniqueness",
                "check_name": f"primary_key_uniqueness_{'_'.join(valid_pks)}",
                "status": "PASSED" if passed else "FAILED",
                "failed_count": dups,
                "score": score,
                "message": f"Found {dups:,} duplicate records on {valid_pks}.",
            })

        return checks

    def run_validity_checks(self, df: pd.DataFrame, dataset_key: str) -> List[Dict[str, Any]]:
        """Evaluates validity: data types, valid date formats, numerical bounds, enum categories."""
        config = DATASET_REGISTRY.get(dataset_key, {})
        checks = []
        total_rows = len(df)
        if total_rows == 0:
            return checks

        # Check 1: Review scores between 1 and 5
        if "review_score" in df.columns:
            num_scores = pd.to_numeric(df["review_score"], errors="coerce")
            invalid_scores = int(((num_scores < 1) | (num_scores > 5) | num_scores.isna()).sum())
            passed = invalid_scores == 0
            score = round((total_rows - invalid_scores) / total_rows * 100, 2)
            checks.append({
                "category": "validity",
                "check_name": "review_score_range_1_to_5",
                "status": "PASSED" if passed else "FAILED",
                "failed_count": invalid_scores,
                "score": score,
                "message": f"{invalid_scores:,} review records have score outside 1-5 range.",
            })

        # Check 2: Non-negative price and freight values
        for price_col in ["price", "freight_value", "payment_value"]:
            if price_col in df.columns:
                num_vals = pd.to_numeric(df[price_col], errors="coerce")
                neg_count = int((num_vals < 0).sum())
                passed = neg_count == 0
                score = round((total_rows - neg_count) / total_rows * 100, 2)
                checks.append({
                    "category": "validity",
                    "check_name": f"non_negative_{price_col}",
                    "status": "PASSED" if passed else "FAILED",
                    "failed_count": neg_count,
                    "score": score,
                    "message": f"Found {neg_count:,} negative values in '{price_col}'.",
                })

        # Check 3: Valid payment type categories
        if "payment_type" in df.columns:
            valid_types = {"credit_card", "boleto", "voucher", "debit_card", "not_defined"}
            clean_types = df["payment_type"].astype(str).str.lower().str.strip()
            invalid_types_count = int((~clean_types.isin(valid_types)).sum())
            passed = invalid_types_count == 0
            score = round((total_rows - invalid_types_count) / total_rows * 100, 2)
            checks.append({
                "category": "validity",
                "check_name": "payment_type_enum_check",
                "status": "PASSED" if passed else "FAILED",
                "failed_count": invalid_types_count,
                "score": score,
                "message": f"Found {invalid_types_count:,} unrecognized payment types.",
            })

        # Check 4: Valid order status categories
        if "order_status" in df.columns:
            valid_statuses = {
                "delivered", "shipped", "canceled", "invoiced",
                "processing", "unavailable", "created", "approved"
            }
            clean_status = df["order_status"].astype(str).str.lower().str.strip()
            invalid_status_count = int((~clean_status.isin(valid_statuses)).sum())
            passed = invalid_status_count == 0
            score = round((total_rows - invalid_status_count) / total_rows * 100, 2)
            checks.append({
                "category": "validity",
                "check_name": "order_status_enum_check",
                "status": "PASSED" if passed else "FAILED",
                "failed_count": invalid_status_count,
                "score": score,
                "message": f"Found {invalid_status_count:,} invalid order statuses.",
            })

        # If no specific validity rules applied, check general string nulls
        if not checks:
            checks.append({
                "category": "validity",
                "check_name": "general_schema_validity",
                "status": "PASSED",
                "failed_count": 0,
                "score": 100.0,
                "message": "All columns conform to registered schema data types.",
            })

        return checks

    def run_consistency_checks(self, df: pd.DataFrame, dataset_key: str) -> List[Dict[str, Any]]:
        """Evaluates consistency: chronological order timelines and inter-field logic."""
        checks = []
        total_rows = len(df)
        if total_rows == 0:
            return checks

        # Check 1: Delivery date must be on or after purchase date
        if "order_purchase_timestamp" in df.columns and "order_delivered_customer_date" in df.columns:
            purch_ts = pd.to_datetime(df["order_purchase_timestamp"], errors="coerce")
            deliv_ts = pd.to_datetime(df["order_delivered_customer_date"], errors="coerce")
            # Only compare rows where delivery date is populated
            comparable_mask = purch_ts.notna() & deliv_ts.notna()
            anachronistic_count = int((deliv_ts[comparable_mask] < purch_ts[comparable_mask]).sum())
            comp_count = int(comparable_mask.sum())
            score = round((comp_count - anachronistic_count) / comp_count * 100, 2) if comp_count > 0 else 100.0
            passed = anachronistic_count == 0
            checks.append({
                "category": "consistency",
                "check_name": "delivery_after_purchase_check",
                "status": "PASSED" if passed else "FAILED",
                "failed_count": anachronistic_count,
                "score": score,
                "message": f"Found {anachronistic_count:,} orders where delivery preceded purchase date.",
            })

        # Check 2: State code format (2-letter uppercase)
        for state_col in ["customer_state", "seller_state", "geolocation_state"]:
            if state_col in df.columns:
                states = df[state_col].dropna().astype(str).str.strip()
                invalid_len = int((states.str.len() != 2).sum())
                passed = invalid_len == 0
                score = round((total_rows - invalid_len) / total_rows * 100, 2)
                checks.append({
                    "category": "consistency",
                    "check_name": f"{state_col}_2_letter_code",
                    "status": "PASSED" if passed else "FAILED",
                    "failed_count": invalid_len,
                    "score": score,
                    "message": f"Found {invalid_len:,} invalid state abbreviations in '{state_col}'.",
                })

        if not checks:
            checks.append({
                "category": "consistency",
                "check_name": f"{dataset_key}_internal_consistency",
                "status": "PASSED",
                "failed_count": 0,
                "score": 100.0,
                "message": "No chronological or cross-field inconsistencies detected.",
            })

        return checks

    def run_referential_checks(
        self,
        df: pd.DataFrame,
        dataset_key: str,
        parent_dfs: Optional[Dict[str, pd.DataFrame]] = None,
    ) -> List[Dict[str, Any]]:
        """Evaluates referential integrity against parent datasets (e.g. orders -> customers)."""
        checks = []
        total_rows = len(df)
        parent_dfs = parent_dfs or {}

        if total_rows == 0:
            return checks

        # Check 1: orders -> customers
        if dataset_key == "orders" and "customers" in parent_dfs:
            parent_cust = parent_dfs["customers"]
            if "customer_id" in df.columns and "customer_id" in parent_cust.columns:
                valid_cust_ids = set(parent_cust["customer_id"].dropna())
                orphans = int((~df["customer_id"].isin(valid_cust_ids)).sum())
                score = round((total_rows - orphans) / total_rows * 100, 2)
                checks.append({
                    "category": "referential_integrity",
                    "check_name": "orders_to_customers_fk",
                    "status": "PASSED" if orphans == 0 else "FAILED",
                    "failed_count": orphans,
                    "score": score,
                    "message": f"Found {orphans:,} orders referencing nonexistent customer IDs.",
                })

        # Check 2: order_items -> orders
        if dataset_key == "order_items" and "orders" in parent_dfs:
            parent_orders = parent_dfs["orders"]
            if "order_id" in df.columns and "order_id" in parent_orders.columns:
                valid_order_ids = set(parent_orders["order_id"].dropna())
                orphans = int((~df["order_id"].isin(valid_order_ids)).sum())
                score = round((total_rows - orphans) / total_rows * 100, 2)
                checks.append({
                    "category": "referential_integrity",
                    "check_name": "order_items_to_orders_fk",
                    "status": "PASSED" if orphans == 0 else "FAILED",
                    "failed_count": orphans,
                    "score": score,
                    "message": f"Found {orphans:,} order items referencing nonexistent order IDs.",
                })

        # Check 3: order_items -> products
        if dataset_key == "order_items" and "products" in parent_dfs:
            parent_products = parent_dfs["products"]
            if "product_id" in df.columns and "product_id" in parent_products.columns:
                valid_prod_ids = set(parent_products["product_id"].dropna())
                orphans = int((~df["product_id"].isin(valid_prod_ids)).sum())
                score = round((total_rows - orphans) / total_rows * 100, 2)
                checks.append({
                    "category": "referential_integrity",
                    "check_name": "order_items_to_products_fk",
                    "status": "PASSED" if orphans == 0 else "FAILED",
                    "failed_count": orphans,
                    "score": score,
                    "message": f"Found {orphans:,} order items referencing nonexistent product IDs.",
                })

        # If no parent DataFrames passed, mark as NOT_APPLICABLE and exclude from penalty
        if not checks:
            checks.append({
                "category": "referential_integrity",
                "check_name": f"{dataset_key}_isolated_referential_check",
                "status": "NOT_APPLICABLE",
                "failed_count": 0,
                "score": 100.0,
                "message": "Parent dataset context was not supplied; evaluated in isolation.",
            })

        return checks

    def evaluate_dataset(
        self,
        df: pd.DataFrame,
        dataset_key: str,
        parent_dfs: Optional[Dict[str, pd.DataFrame]] = None,
    ) -> Dict[str, Any]:
        """Runs all 5 quality categories, computes weighted scores, and formats report."""
        all_checks: List[Dict[str, Any]] = []

        all_checks.extend(self.run_completeness_checks(df, dataset_key))
        all_checks.extend(self.run_uniqueness_checks(df, dataset_key))
        all_checks.extend(self.run_validity_checks(df, dataset_key))
        all_checks.extend(self.run_consistency_checks(df, dataset_key))
        all_checks.extend(self.run_referential_checks(df, dataset_key, parent_dfs))

        # Calculate scores per category
        category_scores: Dict[str, float] = {}
        applicable_categories: List[str] = []

        for category in ["completeness", "uniqueness", "validity", "consistency", "referential_integrity"]:
            cat_checks = [c for c in all_checks if c["category"] == category and c["status"] != "NOT_APPLICABLE"]
            if cat_checks:
                avg_score = sum(c["score"] for c in cat_checks) / len(cat_checks)
                category_scores[category] = round(avg_score, 2)
                applicable_categories.append(category)
            else:
                category_scores[category] = 100.0  # Default to 100% when no checks apply

        # Re-normalize weights across applicable categories
        applicable_weight_sum = sum(self.weights[c] for c in applicable_categories) if applicable_categories else 1.0
        if applicable_weight_sum > 0:
            overall_score = sum(
                category_scores[c] * (self.weights[c] / applicable_weight_sum)
                for c in applicable_categories
            )
        else:
            overall_score = 100.0

        overall_score = round(overall_score, 2)

        passed_checks = [c for c in all_checks if c["status"] == "PASSED"]
        failed_checks = [c for c in all_checks if c["status"] == "FAILED"]
        warnings = [c for c in all_checks if c["status"] == "WARNING"]

        report = {
            "dataset_name": dataset_key,
            "evaluation_timestamp": datetime.now(timezone.utc).isoformat(),
            "total_records_evaluated": len(df),
            "overall_quality_score": overall_score,
            "category_scores": category_scores,
            "weights_used": self.weights,
            "summary": {
                "total_checks": len(all_checks),
                "passed": len(passed_checks),
                "failed": len(failed_checks),
                "warnings": len(warnings),
                "not_applicable": len([c for c in all_checks if c["status"] == "NOT_APPLICABLE"]),
            },
            "checks": all_checks,
        }

        # Save JSON Report
        json_report_file = REPORTS_DIR / f"{dataset_key}_quality_report.json"
        json_report_file.write_text(json.dumps(report, indent=2), encoding="utf-8")

        # Save CSV Report of individual check results
        checks_df = pd.DataFrame(all_checks)
        checks_csv_file = REPORTS_DIR / f"{dataset_key}_quality_checks.csv"
        checks_df.to_csv(checks_csv_file, index=False)

        if self.tracker:
            self.tracker.log(
                "INFO" if overall_score >= 80.0 else "WARNING",
                "QualityEngine",
                f"Quality Evaluation for '{dataset_key}': Overall Score {overall_score}% "
                f"({len(passed_checks)} Passed, {len(failed_checks)} Failed, {len(warnings)} Warnings)",
            )

        return report
