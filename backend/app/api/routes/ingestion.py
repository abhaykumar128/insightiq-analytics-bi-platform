"""Ingestion Management API Routes

Endpoints:
POST /api/v1/ingestion/trigger
GET  /api/v1/ingestion/status
"""

from typing import Any, Dict, List
from fastapi import APIRouter, BackgroundTasks, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db_session
from app.schemas.pipeline import PipelineRunResponse, PipelineRunTrigger
from app.services.pipeline_service import PipelineService

router = APIRouter(prefix="/ingestion", tags=["Datasets & Ingestion"])
pipeline_service = PipelineService()


@router.post(
    "/trigger",
    response_model=PipelineRunResponse,
    summary="Trigger Dataset Ingestion",
    description="Asynchronously triggers the ingestion and staging pipeline for a dataset.",
)
async def trigger_ingestion(
    payload: PipelineRunTrigger,
    background_tasks: BackgroundTasks,
) -> PipelineRunResponse:
    return pipeline_service.trigger_pipeline_run(
        mode=payload.mode,
        dataset=payload.dataset,
        force=payload.force,
        background_tasks=background_tasks,
    )


@router.get(
    "/status",
    summary="Staging Tables Row Counts & Ingestion Status",
    description="Returns current row counts and last ingestion timestamps for all PostgreSQL staging tables.",
)
async def get_ingestion_status(
    session: AsyncSession = Depends(get_db_session),
) -> Dict[str, Any]:
    staging_tables = [
        "stg_customers", "stg_orders", "stg_order_items", "stg_products",
        "stg_sellers", "stg_payments", "stg_reviews", "stg_geolocation", "stg_category_translation"
    ]
    status_report: Dict[str, Any] = {}

    for table in staging_tables:
        try:
            res = await session.execute(text(f"SELECT COUNT(*) AS cnt FROM staging.{table};"))
            cnt = res.scalar() or 0
            status_report[table] = {"row_count": cnt, "status": "loaded" if cnt > 0 else "empty"}
        except Exception:
            status_report[table] = {"row_count": 0, "status": "unreachable_or_not_created"}

    return {"staging_tables": status_report}
