"""ETL Configuration and Dataset Schema Specifications

Defines source paths, target staging tables, expected column schemas,
data types, and pipeline default parameters.
"""

from pathlib import Path
from typing import Dict, List, Any
import os

# Base paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
STAGING_DATA_DIR = DATA_DIR / "staging"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
REJECTED_DATA_DIR = DATA_DIR / "rejected"
REPORTS_DIR = BASE_DIR / "reports" / "data_quality"

# Database defaults (can be overridden via environment variables)
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", 5432))
POSTGRES_DB = os.getenv("POSTGRES_DB", "analytics_warehouse")
POSTGRES_USER = os.getenv("POSTGRES_USER", "analytics_user")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "your_secure_password_placeholder")
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}",
)

# Extraction chunk size
DEFAULT_CHUNK_SIZE = 50000

# Mapping of dataset keys to file names and schema contracts
DATASET_REGISTRY: Dict[str, Dict[str, Any]] = {
    "customers": {
        "file_name": "olist_customers_dataset.csv",
        "staging_table": "stg_customers",
        "staging_schema": "staging",
        "primary_key": ["customer_id"],
        "expected_columns": [
            "customer_id",
            "customer_unique_id",
            "customer_zip_code_prefix",
            "customer_city",
            "customer_state",
        ],
        "date_columns": [],
        "numeric_columns": [],
    },
    "orders": {
        "file_name": "olist_orders_dataset.csv",
        "staging_table": "stg_orders",
        "staging_schema": "staging",
        "primary_key": ["order_id"],
        "expected_columns": [
            "order_id",
            "customer_id",
            "order_status",
            "order_purchase_timestamp",
            "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
        ],
        "date_columns": [
            "order_purchase_timestamp",
            "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
        ],
        "numeric_columns": [],
    },
    "order_items": {
        "file_name": "olist_order_items_dataset.csv",
        "staging_table": "stg_order_items",
        "staging_schema": "staging",
        "primary_key": ["order_id", "order_item_id"],
        "expected_columns": [
            "order_id",
            "order_item_id",
            "product_id",
            "seller_id",
            "shipping_limit_date",
            "price",
            "freight_value",
        ],
        "date_columns": ["shipping_limit_date"],
        "numeric_columns": ["order_item_id", "price", "freight_value"],
    },
    "products": {
        "file_name": "olist_products_dataset.csv",
        "staging_table": "stg_products",
        "staging_schema": "staging",
        "primary_key": ["product_id"],
        "expected_columns": [
            "product_id",
            "product_category_name",
            "product_name_lenght",
            "product_description_lenght",
            "product_photos_qty",
            "product_weight_g",
            "product_length_cm",
            "product_height_cm",
            "product_width_cm",
        ],
        "column_renames": {
            "product_name_lenght": "product_name_length",
            "product_description_lenght": "product_description_length",
        },
        "date_columns": [],
        "numeric_columns": [
            "product_name_length",
            "product_description_length",
            "product_photos_qty",
            "product_weight_g",
            "product_length_cm",
            "product_height_cm",
            "product_width_cm",
        ],
    },
    "sellers": {
        "file_name": "olist_sellers_dataset.csv",
        "staging_table": "stg_sellers",
        "staging_schema": "staging",
        "primary_key": ["seller_id"],
        "expected_columns": [
            "seller_id",
            "seller_zip_code_prefix",
            "seller_city",
            "seller_state",
        ],
        "date_columns": [],
        "numeric_columns": [],
    },
    "payments": {
        "file_name": "olist_order_payments_dataset.csv",
        "staging_table": "stg_payments",
        "staging_schema": "staging",
        "primary_key": ["order_id", "payment_sequential"],
        "expected_columns": [
            "order_id",
            "payment_sequential",
            "payment_type",
            "payment_installments",
            "payment_value",
        ],
        "date_columns": [],
        "numeric_columns": ["payment_sequential", "payment_installments", "payment_value"],
    },
    "reviews": {
        "file_name": "olist_order_reviews_dataset.csv",
        "staging_table": "stg_reviews",
        "staging_schema": "staging",
        "primary_key": ["review_id", "order_id"],
        "expected_columns": [
            "review_id",
            "order_id",
            "review_score",
            "review_comment_title",
            "review_comment_message",
            "review_creation_date",
            "review_answer_timestamp",
        ],
        "date_columns": ["review_creation_date", "review_answer_timestamp"],
        "numeric_columns": ["review_score"],
    },
    "geolocation": {
        "file_name": "olist_geolocation_dataset.csv",
        "staging_table": "stg_geolocation",
        "staging_schema": "staging",
        "primary_key": ["geolocation_zip_code_prefix", "geolocation_lat", "geolocation_lng"],
        "expected_columns": [
            "geolocation_zip_code_prefix",
            "geolocation_lat",
            "geolocation_lng",
            "geolocation_city",
            "geolocation_state",
        ],
        "date_columns": [],
        "numeric_columns": ["geolocation_lat", "geolocation_lng"],
    },
    "category_translation": {
        "file_name": "product_category_name_translation.csv",
        "staging_table": "stg_category_translation",
        "staging_schema": "staging",
        "primary_key": ["product_category_name"],
        "expected_columns": [
            "product_category_name",
            "product_category_name_english",
        ],
        "date_columns": [],
        "numeric_columns": [],
    },
}
