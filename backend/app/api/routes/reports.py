"""Report Generation & Export API Routes

Endpoints:
GET /api/v1/reports/export
"""

import io
import json
from typing import Optional
from fastapi import APIRouter, Depends, Query, Response
import pandas as pd
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db_session
from app.repositories.analytics_repository import AnalyticsRepository
from etl.config import REPORTS_DIR

router = APIRouter(prefix="/reports", tags=["Report Center"])


@router.get(
    "/export",
    summary="Export Analytics & Quality Reports",
    description="Streams a downloadable CSV or JSON export for sales, delivery, products, or data quality.",
)
async def export_report(
    report_type: str = Query(
        default="sales",
        regex="^(sales|delivery|products|quality|kpis)$",
        description="Report domain: 'sales', 'delivery', 'products', 'quality', 'kpis'",
    ),
    format: str = Query(
        default="csv",
        regex="^(csv|json)$",
        description="File format: 'csv' or 'json'",
    ),
    session: AsyncSession = Depends(get_db_session),
) -> Response:
    repo = AnalyticsRepository(session)
    data = []

    if report_type == "sales":
        data = await repo.get_monthly_sales()
    elif report_type == "delivery":
        data = await repo.get_delivery_performance()
    elif report_type == "products":
        data = await repo.get_product_categories(limit=100)
    elif report_type == "kpis":
        overview = await repo.get_overview_metrics()
        data = [{"kpi": k, "value": v} for k, v in overview.items()]
    elif report_type == "quality":
        # Consolidate checks from reports directory
        for r_path in REPORTS_DIR.glob("*_quality_report.json"):
            try:
                content = json.loads(r_path.read_text(encoding="utf-8"))
                for c in content.get("checks", []):
                    c["dataset"] = content.get("dataset_name")
                    data.append(c)
            except Exception:
                pass

    if format == "json":
        json_bytes = json.dumps(data, indent=2, default=str).encode("utf-8")
        return Response(
            content=json_bytes,
            media_type="application/json",
            headers={"Content-Disposition": f"attachment; filename={report_type}_report.json"},
        )
    else:  # CSV
        df = pd.DataFrame(data) if data else pd.DataFrame([{"message": "No data available"}])
        output = io.StringIO()
        df.to_csv(output, index=False)
        csv_bytes = output.getvalue().encode("utf-8")
        return Response(
            content=csv_bytes,
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename={report_type}_report.csv"},
        )
