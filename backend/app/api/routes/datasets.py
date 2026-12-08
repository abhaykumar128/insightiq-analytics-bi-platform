"""Durable Dataset Management, Multi-Format Upload, AI Discovery, & Roadmap API Routes."""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, BackgroundTasks, Depends, File, Header, Query, UploadFile, status
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app.schemas.common import MessageResponse
from app.services.dataset_service import DatasetService

router = APIRouter(prefix="/datasets", tags=["Datasets & Ingestion"])
dataset_service = DatasetService()


def get_workspace_actor(
    x_user_id: str = Header(default="default_analyst"),
    x_workspace_id: str = Header(default="default_workspace"),
) -> Dict[str, str]:
    return {"owner_id": x_user_id, "workspace_id": x_workspace_id}


class DatasetPatchRequest(BaseModel):
    dataset_name: Optional[str] = None
    dataset_description: Optional[str] = None
    selected_sheet: Optional[str] = None
    detected_domain: Optional[str] = None


class RoadmapStepUpdate(BaseModel):
    status: str


@router.get("")
async def list_datasets(
    include_archived: bool = Query(default=False),
    only_archived: bool = Query(default=False),
    actor: Dict[str, str] = Depends(get_workspace_actor),
) -> List[Dict[str, Any]]:
    return dataset_service.list_datasets(
        workspace_id=actor["workspace_id"],
        owner_id=actor["owner_id"],
        include_archived=include_archived,
        only_archived=only_archived,
    )


@router.get("/system-olist")
async def list_system_olist_datasets() -> List[Dict[str, Any]]:
    return dataset_service.list_system_olist_datasets()


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_dataset(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    conflict_strategy: str = Query(default="prompt", pattern="^(prompt|new_copy|new_version)$"),
    dataset_name: Optional[str] = Query(default=None),
    selected_sheet: Optional[str] = Query(default=None),
    actor: Dict[str, str] = Depends(get_workspace_actor),
) -> Dict[str, Any]:
    return await dataset_service.save_uploaded_file(
        file=file,
        workspace_id=actor["workspace_id"],
        owner_id=actor["owner_id"],
        conflict_strategy=conflict_strategy,
        dataset_name=dataset_name,
        selected_sheet=selected_sheet,
        background_tasks=background_tasks,
    )


@router.get("/{dataset_id}")
async def get_dataset(
    dataset_id: str,
    actor: Dict[str, str] = Depends(get_workspace_actor),
) -> Dict[str, Any]:
    return dataset_service.get_dataset(dataset_id, workspace_id=actor["workspace_id"], owner_id=actor["owner_id"])


@router.get("/{dataset_id}/preview")
async def preview_dataset(
    dataset_id: str,
    limit: int = Query(default=20, ge=1, le=100),
    actor: Dict[str, str] = Depends(get_workspace_actor),
) -> Dict[str, Any]:
    return dataset_service.preview_dataset(dataset_id, workspace_id=actor["workspace_id"], owner_id=actor["owner_id"], limit=limit)


@router.get("/{dataset_id}/status")
async def dataset_status(
    dataset_id: str,
    actor: Dict[str, str] = Depends(get_workspace_actor),
) -> Dict[str, Any]:
    return dataset_service.get_status(dataset_id, workspace_id=actor["workspace_id"], owner_id=actor["owner_id"])


@router.get("/{dataset_id}/profile")
async def profile_dataset(
    dataset_id: str,
    actor: Dict[str, str] = Depends(get_workspace_actor),
) -> Dict[str, Any]:
    return dataset_service.get_profile(dataset_id, workspace_id=actor["workspace_id"], owner_id=actor["owner_id"])


@router.get("/{dataset_id}/history")
async def dataset_history(
    dataset_id: str,
    actor: Dict[str, str] = Depends(get_workspace_actor),
) -> List[Dict[str, Any]]:
    return dataset_service.get_history(dataset_id, workspace_id=actor["workspace_id"], owner_id=actor["owner_id"])


@router.get("/{dataset_id}/download")
async def download_dataset(
    dataset_id: str,
    actor: Dict[str, str] = Depends(get_workspace_actor),
) -> FileResponse:
    ds = dataset_service.get_dataset(dataset_id, workspace_id=actor["workspace_id"], owner_id=actor["owner_id"])
    return FileResponse(path=ds["stored_file_ref"], filename=ds["original_filename"])


@router.patch("/{dataset_id}")
async def patch_dataset(
    dataset_id: str,
    payload: DatasetPatchRequest,
    actor: Dict[str, str] = Depends(get_workspace_actor),
) -> Dict[str, Any]:
    return dataset_service.patch_dataset(
        dataset_id,
        workspace_id=actor["workspace_id"],
        owner_id=actor["owner_id"],
        patch=payload.model_dump(exclude_none=True),
    )


@router.post("/{dataset_id}/reprocess")
async def reprocess_dataset(
    dataset_id: str,
    actor: Dict[str, str] = Depends(get_workspace_actor),
) -> Dict[str, Any]:
    return dataset_service.reprocess_dataset(dataset_id, workspace_id=actor["workspace_id"], owner_id=actor["owner_id"])


@router.post("/{dataset_id}/archive")
async def archive_dataset(
    dataset_id: str,
    actor: Dict[str, str] = Depends(get_workspace_actor),
) -> Dict[str, Any]:
    return dataset_service.archive_dataset(dataset_id, workspace_id=actor["workspace_id"], owner_id=actor["owner_id"])


@router.post("/{dataset_id}/restore")
async def restore_dataset(
    dataset_id: str,
    actor: Dict[str, str] = Depends(get_workspace_actor),
) -> Dict[str, Any]:
    return dataset_service.restore_dataset(dataset_id, workspace_id=actor["workspace_id"], owner_id=actor["owner_id"])


@router.post("/{dataset_id}/discover")
async def run_discovery(
    dataset_id: str,
    actor: Dict[str, str] = Depends(get_workspace_actor),
) -> Dict[str, Any]:
    return dataset_service.run_discovery(dataset_id, workspace_id=actor["workspace_id"], owner_id=actor["owner_id"])


@router.get("/{dataset_id}/discovery")
async def get_discovery(
    dataset_id: str,
    actor: Dict[str, str] = Depends(get_workspace_actor),
) -> Dict[str, Any]:
    return dataset_service.get_discovery(dataset_id, workspace_id=actor["workspace_id"], owner_id=actor["owner_id"])


@router.patch("/{dataset_id}/roadmap/steps/{step_number}")
async def update_roadmap_step(
    dataset_id: str,
    step_number: int,
    payload: RoadmapStepUpdate,
    actor: Dict[str, str] = Depends(get_workspace_actor),
) -> Dict[str, Any]:
    return dataset_service.update_roadmap_step(
        dataset_id,
        workspace_id=actor["workspace_id"],
        owner_id=actor["owner_id"],
        step_number=step_number,
        new_status=payload.status,
    )


@router.delete("/{dataset_id}", response_model=MessageResponse)
async def delete_dataset(
    dataset_id: str,
    actor: Dict[str, str] = Depends(get_workspace_actor),
) -> MessageResponse:
    res = dataset_service.delete_dataset_file(dataset_id, workspace_id=actor["workspace_id"], owner_id=actor["owner_id"])
    return MessageResponse(**res)
