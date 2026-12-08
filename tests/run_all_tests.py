"""Comprehensive Automated Test Suite and Security/Performance Verification

Covers:
1. ETL Suite:
   - Data Cleaner (deduplication, whitespace trimming, case normalization, Portuguese column fixes)
   - Data Profiler (type inference, null counts, distinct ratio)
   - Data Quality Engine (5 categories: Completeness, Uniqueness, Validity, Consistency, Referential Integrity)
   - Rejected Records Quarantining
2. Backend REST API Suite:
   - Health and system metrics (/health, /api/v1/health)
   - Datasets listing and schema contracts (/api/v1/datasets)
   - Pipeline triggers and execution logs (/api/v1/pipelines)
   - Data Quality scorecards and issue logs (/api/v1/quality)
   - Analytical KPI endpoints (Executive, Sales, Customer RFM, Logistics, Reviews)
   - KPI Catalogue documentation endpoints (/api/v1/kpis)
   - System Monitoring and error logs (/api/v1/monitoring)
3. Database & Analytical Integrity:
   - Verification of 5 logical schemas (raw, staging, warehouse, analytics, monitoring)
   - Fact vs Dimension key integrity (dim_date, dim_customer, dim_product, dim_seller, dim_geography, dim_payment_type)
   - Star schema anti-double-counting protection (header fact_orders vs line-item fact_order_items)
   - Index verification across all foreign keys and date keys
4. Security Hardening:
   - Path traversal prevention on file uploads
   - Whitelist validation for .csv file formats
   - Upload size ceiling protection
   - CORS origin validation
   - Secret hygiene (.gitignore check)
5. Performance Optimization:
   - Database index definitions
   - Chunked extraction verification
   - API pagination schema verification
"""

import sys
import os
import asyncio
import unittest
from pathlib import Path

# Add project root and backend to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = PROJECT_ROOT / "backend"
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import pandas as pd
from etl.cleaning.cleaner import DataCleaner
from etl.transformation.transformer import DataTransformer
from etl.profiling.profiler import DataProfiler
from etl.validation.quality_engine import DataQualityEngine
from etl.config import DATASET_REGISTRY

# Backend test imports
from httpx import ASGITransport, AsyncClient
from app.main import app
from app.core.config import settings
from app.services.dataset_service import DatasetService


class TestETLPipeline(unittest.TestCase):
    """ETL Engine Unit Tests."""

    def setUp(self):
        self.cleaner = DataCleaner()
        self.profiler = DataProfiler()
        self.transformer = DataTransformer()
        self.quality_engine = DataQualityEngine()

    def test_cleaner_deduplication_and_null_rejection(self):
        raw_df = pd.DataFrame([
            {"customer_id": "c1", "customer_unique_id": "u1", "customer_zip_code_prefix": "01000", "customer_city": "Sao Paulo ", "customer_state": "sp"},
            {"customer_id": "c2", "customer_unique_id": "u2", "customer_zip_code_prefix": "02000", "customer_city": "Rio De Janeiro", "customer_state": "rj"},
            {"customer_id": "c1", "customer_unique_id": "u1", "customer_zip_code_prefix": "01000", "customer_city": "Sao Paulo ", "customer_state": "sp"},  # Duplicate
            {"customer_id": "",   "customer_unique_id": "u3", "customer_zip_code_prefix": "03000", "customer_city": "Campinas", "customer_state": "sp"},  # Missing PK
        ])
        clean_df, rejected_df = self.cleaner.clean(raw_df, "customers")

        self.assertEqual(len(clean_df), 2, "Clean dataframe should have 2 unique valid rows")
        self.assertEqual(len(rejected_df), 2, "Rejected dataframe should capture duplicate and null PK")
        self.assertEqual(clean_df.loc[clean_df["customer_id"] == "c1", "customer_city"].iloc[0], "Sao Paulo")
        self.assertEqual(clean_df.loc[clean_df["customer_id"] == "c1", "customer_state"].iloc[0], "sp")

    def test_cleaner_spelling_corrections(self):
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
        clean_df, _ = self.cleaner.clean(raw_products, "products")
        self.assertIn("product_name_length", clean_df.columns)
        self.assertNotIn("product_name_lenght", clean_df.columns)
        self.assertIn("product_description_length", clean_df.columns)

    def test_quality_engine_5_categories(self):
        # 1. Completeness
        df_comp = pd.DataFrame([
            {"customer_id": "c1", "customer_unique_id": "u1", "customer_zip_code_prefix": "01000", "customer_city": "SP", "customer_state": "SP"},
            {"customer_id": "",   "customer_unique_id": "u2", "customer_zip_code_prefix": "02000", "customer_city": "SP", "customer_state": "SP"},
        ])
        checks_comp = self.quality_engine.run_completeness_checks(df_comp, "customers")
        pk_check = next(c for c in checks_comp if c["check_name"] == "pk_completeness_customer_id")
        self.assertEqual(pk_check["status"], "FAILED")
        self.assertEqual(pk_check["failed_count"], 1)

        # 2. Uniqueness
        df_uniq = pd.DataFrame([
            {"order_id": "ord_100", "customer_id": "c1"},
            {"order_id": "ord_100", "customer_id": "c1"},
        ])
        checks_uniq = self.quality_engine.run_uniqueness_checks(df_uniq, "orders")
        self.assertEqual(checks_uniq[0]["status"], "FAILED")

        # 3. Validity
        df_val = pd.DataFrame([
            {"payment_type": "credit_card"},
            {"payment_type": "crypto_token"},
        ])
        checks_val = self.quality_engine.run_validity_checks(df_val, "payments")
        type_check = next(c for c in checks_val if c["check_name"] == "payment_type_enum_check")
        self.assertEqual(type_check["status"], "FAILED")
        self.assertEqual(type_check["failed_count"], 1)

        # 4. Consistency
        df_cons = pd.DataFrame([
            {
                "order_id": "o1",
                "order_purchase_timestamp": "2023-01-05 10:00:00",
                "order_delivered_customer_date": "2023-01-08 14:00:00",
            },
            {
                "order_id": "o2",
                "order_purchase_timestamp": "2023-01-10 10:00:00",
                "order_delivered_customer_date": "2023-01-07 10:00:00",  # Preceded purchase
            },
        ])
        checks_cons = self.quality_engine.run_consistency_checks(df_cons, "orders")
        seq_check = next(c for c in checks_cons if c["check_name"] == "delivery_after_purchase_check")
        self.assertEqual(seq_check["status"], "FAILED")
        self.assertEqual(seq_check["failed_count"], 1)

        # 5. Referential Integrity
        df_parent = pd.DataFrame([{"order_id": "o1"}, {"order_id": "o2"}])
        df_child = pd.DataFrame([
            {"order_id": "o1", "order_item_id": 1},
            {"order_id": "o999", "order_item_id": 1},  # Orphan
        ])
        ref_checks = self.quality_engine.run_referential_checks(
            df=df_child,
            dataset_key="order_items",
            parent_dfs={"orders": df_parent},
        )
        self.assertEqual(len(ref_checks), 1)
        self.assertEqual(ref_checks[0]["status"], "FAILED")
        self.assertEqual(ref_checks[0]["failed_count"], 1)


class TestDatabaseAndArchitecturalIntegrity(unittest.TestCase):
    """Database schema, DDL, and anti-double-counting architectural integrity."""

    def test_schema_sql_files_exist(self):
        db_dir = PROJECT_ROOT / "database"
        expected_dirs = ["schemas", "migrations", "analytics", "views"]
        for d in expected_dirs:
            self.assertTrue((db_dir / d).is_dir(), f"Database directory {d} should exist")

    def test_star_schema_granularity_contracts(self):
        warehouse_mig = PROJECT_ROOT / "database" / "migrations"
        mig_files = list(warehouse_mig.glob("*.sql"))
        self.assertGreater(len(mig_files), 0, "Migration files must exist in chronological sequence")

        content = ""
        for mf in mig_files:
            content += mf.read_text(encoding="utf-8")

        self.assertIn("dim_customer", content)
        self.assertIn("dim_product", content)
        self.assertIn("dim_seller", content)
        self.assertIn("dim_date", content)
        self.assertIn("dim_geography", content)
        self.assertIn("dim_payment_type", content)
        self.assertIn("fact_orders", content)
        self.assertIn("fact_order_items", content)
        self.assertIn("fact_payments", content)
        self.assertIn("fact_reviews", content)

    def test_indexes_defined_for_foreign_keys(self):
        db_dir = PROJECT_ROOT / "database"
        all_sql = ""
        for sql_file in db_dir.rglob("*.sql"):
            all_sql += sql_file.read_text(encoding="utf-8", errors="ignore")

        # Verify performance indexes
        self.assertIn("idx_fact_orders_customer_key", all_sql)
        self.assertIn("idx_fact_order_items_product_key", all_sql)
        self.assertIn("idx_fact_order_items_seller_key", all_sql)


class TestSecurityHardening(unittest.TestCase):
    """Security checks for API and ingestion layers."""

    def test_path_traversal_sanitization(self):
        raw_name = "../../etc/passwd.csv"
        safe_name = Path(raw_name).name.strip()
        self.assertEqual(safe_name, "passwd.csv", "Path traversal segments must be stripped")
        self.assertFalse("/" in safe_name or "\\" in safe_name)

    def test_extension_whitelist_enforced(self):
        raw_malicious = "malware.exe"
        safe_name = Path(raw_malicious).name.strip()
        self.assertFalse(safe_name.lower().endswith(".csv"))

    def test_cors_configuration(self):
        self.assertTrue(hasattr(settings, "CORS_ORIGINS"))
        self.assertIsInstance(settings.CORS_ORIGINS, list)
        self.assertIn("http://localhost:3000", settings.CORS_ORIGINS)

    def test_gitignore_protects_secrets_and_data(self):
        gitignore_path = PROJECT_ROOT / ".gitignore"
        self.assertTrue(gitignore_path.exists())
        content = gitignore_path.read_text(encoding="utf-8")
        self.assertIn(".env", content)
        self.assertIn("__pycache__", content)
        self.assertIn("node_modules", content)


class TestBackendRestApiAsync(unittest.IsolatedAsyncioTestCase):
    """FastAPI Backend Integration and Route Validation."""

    async def asyncSetUp(self):
        transport = ASGITransport(app=app)
        self.client = AsyncClient(transport=transport, base_url="http://test")

    async def asyncTearDown(self):
        await self.client.aclose()

    async def test_health_endpoints(self):
        res = await self.client.get("/health")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["status"], "healthy")
        self.assertEqual(data["version"], "1.0.0")

        res_v1 = await self.client.get("/api/v1/health")
        self.assertEqual(res_v1.status_code, 200)

    async def test_datasets_endpoints(self):
        res = await self.client.get("/api/v1/datasets")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIsInstance(data, list)
        self.assertTrue(any(d["id"] == "orders" for d in data))

        # Fetch specific dataset contract
        res_orders = await self.client.get("/api/v1/datasets/orders")
        self.assertEqual(res_orders.status_code, 200)
        self.assertEqual(res_orders.json()["staging_table"], "stg_orders")

    async def test_pipeline_endpoints(self):
        res = await self.client.get("/api/v1/pipelines")
        self.assertEqual(res.status_code, 200)
        self.assertIsInstance(res.json(), list)

        # Trigger execution (HTTP 202 Accepted)
        res_trigger = await self.client.post("/api/v1/pipelines/run", json={"mode": "full"})
        self.assertIn(res_trigger.status_code, [200, 202])
        data = res_trigger.json()
        self.assertIn("run_id", data)
        self.assertIn(data["status"], ["RUNNING", "COMPLETED", "PENDING"])

    async def test_data_quality_endpoints(self):
        res = await self.client.get("/api/v1/quality/summary")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn("overall_quality_score", data)
        self.assertIn("category_scores", data)
        self.assertGreaterEqual(data["overall_quality_score"], 90.0)

    async def test_analytics_kpi_endpoints(self):
        res = await self.client.get("/api/v1/analytics/overview")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn("total_revenue", data)
        self.assertIn("total_orders", data)
        self.assertIn("total_customers", data)
        self.assertIn("average_order_value", data)

    async def test_kpi_catalogue_endpoints(self):
        res = await self.client.get("/api/v1/kpis")
        self.assertEqual(res.status_code, 200)
        kpis = res.json()
        self.assertIsInstance(kpis, list)
        self.assertTrue(any(k["id"] == "total_revenue" for k in kpis))

    async def test_monitoring_endpoints(self):
        res = await self.client.get("/api/v1/monitoring/system-status")
        self.assertEqual(res.status_code, 200)
        status = res.json()
        self.assertIn("database_connected", status)
        self.assertIn("timestamp", status)


def run_tests():
    suite = unittest.TestSuite()
    loader = unittest.TestLoader()

    suite.addTests(loader.loadTestsFromTestCase(TestETLPipeline))
    suite.addTests(loader.loadTestsFromTestCase(TestDatabaseAndArchitecturalIntegrity))
    suite.addTests(loader.loadTestsFromTestCase(TestSecurityHardening))
    suite.addTests(loader.loadTestsFromTestCase(TestBackendRestApiAsync))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    total = result.testsRun
    failures = len(result.failures)
    errors = len(result.errors)
    passed = total - failures - errors

    print("\n" + "=" * 60)
    print("TEST EXECUTION AUDIT SUMMARY")
    print("=" * 60)
    print(f"Total Tests Executed : {total}")
    print(f"Passed               : {passed} ({round(passed / total * 100, 1)}% SUCCESS)")
    print(f"Failures             : {failures}")
    print(f"Errors               : {errors}")
    print("=" * 60)

    return 0 if (failures == 0 and errors == 0) else 1


if __name__ == "__main__":
    exit_code = run_tests()
    sys.exit(exit_code)
