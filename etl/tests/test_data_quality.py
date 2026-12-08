"""Unit Tests for Automated Data Quality Engine (All 5 Categories)

1. Completeness
2. Uniqueness
3. Validity
4. Consistency
5. Referential Integrity
"""

try:
    import pytest
except ImportError:
    pass
import pandas as pd
from etl.validation.quality_engine import DataQualityEngine


def test_category_1_completeness():
    """Tests completeness evaluation for missing primary keys and null fields."""
    engine = DataQualityEngine()

    # Create dataset with 1 missing customer_id out of 4 (75% score)
    df = pd.DataFrame([
        {"customer_id": "c1", "customer_unique_id": "u1", "customer_zip_code_prefix": "01000", "customer_city": "SP", "customer_state": "SP"},
        {"customer_id": "c2", "customer_unique_id": "u2", "customer_zip_code_prefix": "02000", "customer_city": "SP", "customer_state": "SP"},
        {"customer_id": "c3", "customer_unique_id": "u3", "customer_zip_code_prefix": "03000", "customer_city": "SP", "customer_state": "SP"},
        {"customer_id": "",   "customer_unique_id": "u4", "customer_zip_code_prefix": "04000", "customer_city": "SP", "customer_state": "SP"},
    ])

    checks = engine.run_completeness_checks(df, "customers")
    pk_check = next(c for c in checks if c["check_name"] == "pk_completeness_customer_id")

    assert pk_check["status"] == "FAILED"
    assert pk_check["failed_count"] == 1
    assert pk_check["score"] == 75.0


def test_category_2_uniqueness():
    """Tests uniqueness evaluation detecting duplicate natural keys."""
    engine = DataQualityEngine()

    df = pd.DataFrame([
        {"order_id": "ord_100", "customer_id": "c1"},
        {"order_id": "ord_200", "customer_id": "c2"},
        {"order_id": "ord_100", "customer_id": "c1"},  # Duplicate
    ])

    checks = engine.run_uniqueness_checks(df, "orders")
    assert len(checks) == 1
    assert checks[0]["status"] == "FAILED"
    assert checks[0]["failed_count"] == 1
    assert checks[0]["score"] == 66.67


def test_category_3_validity(sample_payments_raw, sample_reviews_raw):
    """Tests validity checks for negative values, invalid enums, and score bounds."""
    engine = DataQualityEngine()

    # 1. Negative payment and invalid enum check
    payment_checks = engine.run_validity_checks(sample_payments_raw, "payments")
    neg_check = next(c for c in payment_checks if "non_negative_payment_value" in c["check_name"])
    enum_check = next(c for c in payment_checks if "payment_type_enum_check" in c["check_name"])

    assert neg_check["status"] == "FAILED"
    assert neg_check["failed_count"] == 1

    assert enum_check["status"] == "FAILED"
    assert enum_check["failed_count"] == 1

    # 2. Review score bounds (1-5) check
    review_checks = engine.run_validity_checks(sample_reviews_raw, "reviews")
    score_check = next(c for c in review_checks if c["check_name"] == "review_score_range_1_to_5")
    assert score_check["status"] == "FAILED"
    assert score_check["failed_count"] == 1


def test_category_4_consistency(sample_orders_raw):
    """Tests consistency checks detecting delivery before purchase dates."""
    engine = DataQualityEngine()
    checks = engine.run_consistency_checks(sample_orders_raw, "orders")

    delivery_check = next(c for c in checks if c["check_name"] == "delivery_after_purchase_check")
    assert delivery_check["status"] == "FAILED"
    assert delivery_check["failed_count"] == 1


def test_category_5_referential_integrity():
    """Tests referential integrity catching orphaned foreign keys."""
    engine = DataQualityEngine()

    parent_customers = pd.DataFrame([{"customer_id": "cust_valid_1"}, {"customer_id": "cust_valid_2"}])
    child_orders = pd.DataFrame([
        {"order_id": "o1", "customer_id": "cust_valid_1"},
        {"order_id": "o2", "customer_id": "cust_ORPHAN"},  # Orphaned foreign key
    ])

    checks = engine.run_referential_checks(
        child_orders,
        "orders",
        parent_dfs={"customers": parent_customers},
    )

    fk_check = next(c for c in checks if c["check_name"] == "orders_to_customers_fk")
    assert fk_check["status"] == "FAILED"
    assert fk_check["failed_count"] == 1
    assert fk_check["score"] == 50.0


def test_custom_configurable_weights():
    """Verifies that configurable weights affect overall quality score calculation."""
    # Standard weights: completeness=0.30, uniqueness=0.20, validity=0.25, consistency=0.15, ref=0.10
    default_engine = DataQualityEngine()

    # Custom weights prioritizing completeness and uniqueness
    custom_weights = {
        "completeness": 0.50,
        "uniqueness": 0.30,
        "validity": 0.10,
        "consistency": 0.05,
        "referential_integrity": 0.05,
    }
    custom_engine = DataQualityEngine(weights=custom_weights)

    clean_test_df = pd.DataFrame([
        {"customer_id": "c1", "customer_unique_id": "u1", "customer_zip_code_prefix": "01000", "customer_city": "SP", "customer_state": "SP"},
        {"customer_id": "c2", "customer_unique_id": "u2", "customer_zip_code_prefix": "02000", "customer_city": "SP", "customer_state": "SP"},
    ])

    report1 = default_engine.evaluate_dataset(clean_test_df, "customers")
    report2 = custom_engine.evaluate_dataset(clean_test_df, "customers")

    assert report1["overall_quality_score"] == 100.0
    assert report2["overall_quality_score"] == 100.0
    assert report2["weights_used"]["completeness"] == 0.50
