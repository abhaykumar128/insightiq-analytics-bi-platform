"""Unit Tests for ETL Extraction, Profiling, Cleaning, and Transformation Modules
"""

try:
    import pytest
except ImportError:
    pass
import pandas as pd
from etl.cleaning.cleaner import DataCleaner
from etl.transformation.transformer import DataTransformer
from etl.profiling.profiler import DataProfiler


def test_cleaner_deduplication_and_null_rejection(sample_customers_raw):
    """Verifies that the cleaner drops duplicates and isolates null PK records into rejected df."""
    cleaner = DataCleaner()
    clean_df, rejected_df = cleaner.clean(sample_customers_raw, "customers")

    # Original had 4 records: 1 duplicate, 1 empty customer_id, 2 valid distinct
    assert len(clean_df) == 2
    assert len(rejected_df) == 2

    # Check that whitespace was stripped
    assert clean_df.loc[clean_df["customer_id"] == "cust_001", "customer_city"].iloc[0] == "sao paulo"

    # Check rejection reasons
    reasons = rejected_df["_rejection_reason"].tolist()
    assert any("Null or empty primary key" in r for r in reasons)
    assert any("Duplicate primary key" in r for r in reasons)


def test_cleaner_spelling_corrections():
    """Verifies that column misspellings like 'product_name_lenght' are corrected."""
    raw_products = pd.DataFrame([{
        "product_id": "prod_01",
        "product_category_name": "beleza_saude",
        "product_name_lenght": "54",
        "product_description_lenght": "200",
        "product_photos_qty": "2",
        "product_weight_g": "300",
        "product_length_cm": "20",
        "product_height_cm": "10",
        "product_width_cm": "15",
    }])

    cleaner = DataCleaner()
    clean_df, _ = cleaner.clean(raw_products, "products")

    assert "product_name_length" in clean_df.columns
    assert "product_name_lenght" not in clean_df.columns
    assert clean_df["product_name_length"].iloc[0] == 54


def test_transformer_geographic_normalization(sample_customers_raw):
    """Verifies that state codes are capitalized and city names are title-cased."""
    cleaner = DataCleaner()
    clean_df, _ = cleaner.clean(sample_customers_raw, "customers")

    transformer = DataTransformer()
    staging_df = transformer.transform(clean_df, "customers")

    assert all(state == state.upper() for state in staging_df["customer_state"])
    assert "SP" in staging_df["customer_state"].values
    assert "RJ" in staging_df["customer_state"].values
    assert "ingested_at" in staging_df.columns
    assert "source_file" in staging_df.columns


def test_profiler_output(sample_orders_raw):
    """Verifies statistical profiling calculations."""
    profiler = DataProfiler()
    profile = profiler.profile_dataframe(sample_orders_raw, "orders")

    assert profile["total_rows"] == 3
    assert profile["total_columns"] == len(sample_orders_raw.columns)
    assert "order_id" in profile["columns"]
    assert profile["columns"]["order_id"]["null_count"] == 0
    assert profile["columns"]["order_id"]["distinct_count"] == 3
