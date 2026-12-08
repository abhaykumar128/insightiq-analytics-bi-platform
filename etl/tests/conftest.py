"""Pytest Fixtures for ETL and Data Quality Engine Tests

Provides small, isolated synthetic datasets to test extraction, cleaning,
transformation, and quality engine assertion rules.
"""

import pandas as pd

try:
    import pytest
    fixture = pytest.fixture
except ImportError:
    # Fallback dummy decorator when pytest is not installed in the runtime environment
    def fixture(func):
        return func


@fixture
def sample_customers_raw() -> pd.DataFrame:
    """Synthetic customer raw data with whitespace, duplicates, and nulls."""
    return pd.DataFrame([
        {
            "customer_id": "cust_001",
            "customer_unique_id": "uniq_001",
            "customer_zip_code_prefix": "01310",
            "customer_city": "sao paulo ",
            "customer_state": "sp",
        },
        {
            "customer_id": "cust_002",
            "customer_unique_id": "uniq_002",
            "customer_zip_code_prefix": "20040",
            "customer_city": "rio de janeiro",
            "customer_state": "RJ",
        },
        # Duplicate record on customer_id
        {
            "customer_id": "cust_001",
            "customer_unique_id": "uniq_001",
            "customer_zip_code_prefix": "01310",
            "customer_city": "sao paulo",
            "customer_state": "sp",
        },
        # Invalid record: null primary key
        {
            "customer_id": "",
            "customer_unique_id": "uniq_003",
            "customer_zip_code_prefix": "30130",
            "customer_city": "belo horizonte",
            "customer_state": "MG",
        },
    ])


@fixture
def sample_orders_raw() -> pd.DataFrame:
    """Synthetic orders raw data with valid, late, and anachronistic timestamps."""
    return pd.DataFrame([
        {
            "order_id": "ord_001",
            "customer_id": "cust_001",
            "order_status": "delivered",
            "order_purchase_timestamp": "2018-05-01 10:00:00",
            "order_approved_at": "2018-05-01 10:30:00",
            "order_delivered_carrier_date": "2018-05-02 14:00:00",
            "order_delivered_customer_date": "2018-05-06 18:00:00",
            "order_estimated_delivery_date": "2018-05-15 00:00:00",
        },
        {
            "order_id": "ord_002",
            "customer_id": "cust_002",
            "order_status": "shipped",
            "order_purchase_timestamp": "2018-05-02 11:00:00",
            "order_approved_at": "2018-05-02 11:30:00",
            "order_delivered_carrier_date": "2018-05-03 10:00:00",
            "order_delivered_customer_date": None,
            "order_estimated_delivery_date": "2018-05-20 00:00:00",
        },
        # Inconsistent timestamp: delivery date BEFORE purchase date
        {
            "order_id": "ord_003",
            "customer_id": "cust_001",
            "order_status": "delivered",
            "order_purchase_timestamp": "2018-05-10 10:00:00",
            "order_approved_at": "2018-05-10 10:30:00",
            "order_delivered_carrier_date": "2018-05-08 14:00:00",
            "order_delivered_customer_date": "2018-05-05 18:00:00",
            "order_estimated_delivery_date": "2018-05-25 00:00:00",
        },
    ])


@fixture
def sample_payments_raw() -> pd.DataFrame:
    """Synthetic payments with valid, negative, and invalid enum values."""
    return pd.DataFrame([
        {
            "order_id": "ord_001",
            "payment_sequential": "1",
            "payment_type": "credit_card",
            "payment_installments": "3",
            "payment_value": "120.50",
        },
        {
            "order_id": "ord_001",
            "payment_sequential": "2",
            "payment_type": "voucher",
            "payment_installments": "1",
            "payment_value": "30.00",
        },
        # Invalid enum payment_type
        {
            "order_id": "ord_002",
            "payment_sequential": "1",
            "payment_type": "bitcoin_crypto",
            "payment_installments": "1",
            "payment_value": "50.00",
        },
        # Negative payment value
        {
            "order_id": "ord_003",
            "payment_sequential": "1",
            "payment_type": "boleto",
            "payment_installments": "1",
            "payment_value": "-45.00",
        },
    ])


@fixture
def sample_reviews_raw() -> pd.DataFrame:
    """Synthetic reviews with valid and out-of-bounds scores."""
    return pd.DataFrame([
        {
            "review_id": "rev_001",
            "order_id": "ord_001",
            "review_score": "5",
            "review_comment_title": "Great",
            "review_comment_message": "Fast delivery and great product.",
            "review_creation_date": "2018-05-07 00:00:00",
            "review_answer_timestamp": "2018-05-08 12:00:00",
        },
        # Invalid score: 0 (must be 1-5)
        {
            "review_id": "rev_002",
            "order_id": "ord_002",
            "review_score": "0",
            "review_comment_title": "Terrible",
            "review_comment_message": "Never arrived.",
            "review_creation_date": "2018-05-15 00:00:00",
            "review_answer_timestamp": "2018-05-15 14:00:00",
        },
    ])
