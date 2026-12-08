"""Integration Tests for FastAPI Backend REST API Endpoints

Validates:
- Datasets endpoints
- Pipeline execution & retry endpoints
- Data quality endpoints
- Analytics & BI endpoints
- KPI catalogue endpoints
- Monitoring & system status endpoints
- Report export streaming
"""

import pytest
from httpx import ASGITransport, AsyncClient
from app.main import app


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.mark.asyncio
async def test_datasets_endpoints(client):
    """Verifies listing datasets and fetching specific dataset metadata."""
    res = await client.get("/api/v1/datasets")
    assert res.status_code == 200
    data = res.json()
    assert isinstance(data, list)
    assert any(d["id"] == "orders" for d in data)

    # Single dataset
    res_single = await client.get("/api/v1/datasets/orders")
    assert res_single.status_code == 200
    assert res_single.json()["staging_table"] == "stg_orders"


@pytest.mark.asyncio
async def test_pipeline_endpoints(client):
    """Verifies pipeline run trigger, run listing, and details."""
    # List runs
    res = await client.get("/api/v1/pipelines")
    assert res.status_code == 200
    assert isinstance(res.json(), list)

    # Trigger a run
    res_trigger = await client.post(
        "/api/v1/pipelines/run",
        json={"mode": "full", "force": False},
    )
    assert res_trigger.status_code == 202
    run_data = res_trigger.json()
    assert "run_id" in run_data
    assert run_data["status"] == "RUNNING"


@pytest.mark.asyncio
async def test_quality_endpoints(client):
    """Verifies data quality summary, checks list, and issues list."""
    res_summary = await client.get("/api/v1/quality/summary")
    assert res_summary.status_code == 200
    summary = res_summary.json()
    assert "overall_quality_score" in summary
    assert "category_scores" in summary

    res_checks = await client.get("/api/v1/quality/checks")
    assert res_checks.status_code == 200
    assert isinstance(res_checks.json(), list)

    res_issues = await client.get("/api/v1/quality/issues")
    assert res_issues.status_code == 200
    assert isinstance(res_issues.json(), list)


@pytest.mark.asyncio
async def test_analytics_endpoints(client):
    """Verifies all analytics endpoints return valid responses without database errors."""
    endpoints = [
        "/api/v1/analytics/overview",
        "/api/v1/analytics/sales?granularity=monthly",
        "/api/v1/analytics/sales?granularity=daily",
        "/api/v1/analytics/products",
        "/api/v1/analytics/customers",
        "/api/v1/analytics/geography",
        "/api/v1/analytics/delivery",
        "/api/v1/analytics/payments",
        "/api/v1/analytics/reviews",
    ]

    for ep in endpoints:
        res = await client.get(ep)
        assert res.status_code == 200, f"Endpoint {ep} failed with status {res.status_code}: {res.text}"


@pytest.mark.asyncio
async def test_kpi_endpoints(client):
    """Verifies KPI catalogue listing and individual metric query."""
    res_list = await client.get("/api/v1/kpis")
    assert res_list.status_code == 200
    kpis = res_list.json()
    assert isinstance(kpis, list)
    assert any(k["id"] == "total_revenue" for k in kpis)

    res_metric = await client.get("/api/v1/kpis/total_revenue")
    assert res_metric.status_code == 200
    data = res_metric.json()
    assert data["metric"] == "total_revenue"
    assert "value" in data
    assert data["unit"] == "BRL (R$)"


@pytest.mark.asyncio
async def test_monitoring_and_reports_endpoints(client):
    """Verifies system status, execution logs, and downloadable reports."""
    res_status = await client.get("/api/v1/monitoring/system-status")
    assert res_status.status_code == 200
    assert "database_connected" in res_status.json()

    res_logs = await client.get("/api/v1/monitoring/logs")
    assert res_logs.status_code == 200
    assert isinstance(res_logs.json(), list)

    # Test report export CSV
    res_export = await client.get("/api/v1/reports/export?report_type=sales&format=csv")
    assert res_export.status_code == 200
    assert "attachment; filename=sales_report.csv" in res_export.headers.get("content-disposition", "")
