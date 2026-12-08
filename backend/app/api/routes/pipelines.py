"""Pipeline Orchestration API Routes

Endpoints:
POST /api/v1/pipelines/run
GET  /api/v1/pipelines
GET  /api/v1/pipelines/{run_id}
POST /api/v1/pipelines/{run_id}/retry
"""

from typing import List, Optional
from fastapi import APIRouter, BackgroundTasks, Query, status

from app.schemas.pipeline import PipelineRunResponse, PipelineRunTrigger
from app.services.pipeline_service import PipelineService

router = APIRouter(prefix="/pipelines", tags=["Pipeline Execution"])
pipeline_service = PipelineService()


@router.post(
    "/run",
    response_model=PipelineRunResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Trigger Pipeline Run",
    description="Asynchronously starts a full or dataset-specific ETL pipeline in a background worker.",
)
async def run_pipeline(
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
    "",
    response_model=List[PipelineRunResponse],
    summary="List Pipeline Runs",
    description="Returns execution history with statuses, duration, and processed record counts.",
)
async def list_pipeline_runs(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> List[PipelineRunResponse]:
    return pipeline_service.list_pipeline_runs(limit=limit, offset=offset)


@router.get(
    "/{run_id}",
    response_model=PipelineRunResponse,
    summary="Get Pipeline Run Status",
    description="Retrieves the live or historical execution status and throughput stats of a run ID.",
)
async def get_pipeline_run(run_id: str) -> PipelineRunResponse:
    return pipeline_service.get_pipeline_run(run_id)


@router.post(
    "/{run_id}/retry",
    response_model=PipelineRunResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Retry Pipeline Run",
    description="Re-executes a failed pipeline run in the background.",
)
async def retry_pipeline_run(
    run_id: str,
    background_tasks: BackgroundTasks,
) -> PipelineRunResponse:
    previous_run = pipeline_service.get_pipeline_run(run_id)
    mode = "full"
    dataset = None
    if previous_run.execution_metadata:
        mode = previous_run.execution_metadata.get("mode", "full")
        dataset = previous_run.execution_metadata.get("dataset")

    return pipeline_service.trigger_pipeline_run(
        mode=mode,
        dataset=dataset,
        force=True,
        background_tasks=background_tasks,
    )
