"""Persistent Workspace Initialization, Preferences, Onboarding, Activity, & Saved Assets Routes."""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, Header, status
from pydantic import BaseModel

from app.repositories.workspace_repository import WorkspaceRepository
from app.services.dataset_service import DatasetService

router = APIRouter(prefix="/workspace", tags=["My Workspace"])
repo = WorkspaceRepository()
dataset_service = DatasetService(repo=repo)


def get_workspace_actor(
    x_user_id: str = Header(default="default_analyst"),
    x_workspace_id: str = Header(default="default_workspace"),
) -> Dict[str, str]:
    return {"owner_id": x_user_id, "workspace_id": x_workspace_id}


class PreferencesPatch(BaseModel):
    experience_level: Optional[str] = None
    last_active_dataset_id: Optional[str] = None
    external_ai_enabled: Optional[bool] = None
    preferences: Optional[Dict[str, Any]] = None


class OnboardingPatch(BaseModel):
    welcome_completed: Optional[bool] = None
    sidebar_tour_completed: Optional[bool] = None
    completed_page_tours: Optional[List[str]] = None


class SaveChartRequest(BaseModel):
    dataset_id: Optional[str] = None
    title: str
    chart_spec: Dict[str, Any]


class SaveAnalysisRequest(BaseModel):
    dataset_id: Optional[str] = None
    title: str
    analysis_type: str = "discovery"
    payload: Dict[str, Any]


@router.get("/init")
async def initialize_workspace(actor: Dict[str, str] = Depends(get_workspace_actor)) -> Dict[str, Any]:
    """Atomically loads workspace datasets, preferences, onboarding, roadmaps, saved assets, and recent activity."""
    ws_id, uid = actor["workspace_id"], actor["owner_id"]
    datasets = dataset_service.list_datasets(workspace_id=ws_id, owner_id=uid, include_archived=False)
    archived = dataset_service.list_datasets(workspace_id=ws_id, owner_id=uid, only_archived=True)
    prefs = repo.get_preferences(uid, ws_id)
    onboarding = repo.get_onboarding(uid, ws_id)
    activity = repo.list_activity(ws_id, uid, limit=40)
    roadmaps = repo.list_roadmaps(ws_id, uid)
    saved_charts = repo.list_saved_charts(ws_id, uid)
    saved_analyses = repo.list_saved_analyses(ws_id, uid)

    # Restore last active dataset cleanly if still present and unarchived
    last_id = prefs.get("last_active_dataset_id")
    active_ids = {d["dataset_id"] for d in datasets}
    restored_dataset_missing = bool(last_id and last_id not in active_ids)
    active_dataset_id = last_id if (last_id in active_ids) else (datasets[0]["dataset_id"] if datasets else None)

    return {
        "workspace_id": ws_id,
        "owner_id": uid,
        "datasets": datasets,
        "archived_datasets": archived,
        "active_dataset_id": active_dataset_id,
        "restored_dataset_missing": restored_dataset_missing,
        "preferences": prefs,
        "onboarding": onboarding,
        "activity": activity,
        "roadmaps": roadmaps,
        "saved_charts": saved_charts,
        "saved_analyses": saved_analyses,
    }


@router.get("/preferences")
async def get_preferences(actor: Dict[str, str] = Depends(get_workspace_actor)) -> Dict[str, Any]:
    return repo.get_preferences(actor["owner_id"], actor["workspace_id"])


@router.put("/preferences")
async def update_preferences(
    payload: PreferencesPatch,
    actor: Dict[str, str] = Depends(get_workspace_actor),
) -> Dict[str, Any]:
    return repo.update_preferences(
        actor["owner_id"],
        actor["workspace_id"],
        payload.model_dump(exclude_none=True),
    )


@router.get("/onboarding")
async def get_onboarding(actor: Dict[str, str] = Depends(get_workspace_actor)) -> Dict[str, Any]:
    return repo.get_onboarding(actor["owner_id"], actor["workspace_id"])


@router.put("/onboarding")
async def update_onboarding(
    payload: OnboardingPatch,
    actor: Dict[str, str] = Depends(get_workspace_actor),
) -> Dict[str, Any]:
    return repo.update_onboarding(
        actor["owner_id"],
        actor["workspace_id"],
        payload.model_dump(exclude_none=True),
    )


@router.get("/activity")
async def get_activity(actor: Dict[str, str] = Depends(get_workspace_actor)) -> List[Dict[str, Any]]:
    return repo.list_activity(actor["workspace_id"], actor["owner_id"], limit=60)


@router.get("/roadmaps")
async def list_roadmaps(actor: Dict[str, str] = Depends(get_workspace_actor)) -> List[Dict[str, Any]]:
    return repo.list_roadmaps(actor["workspace_id"], actor["owner_id"])


@router.get("/saved-charts")
async def list_saved_charts(actor: Dict[str, str] = Depends(get_workspace_actor)) -> List[Dict[str, Any]]:
    return repo.list_saved_charts(actor["workspace_id"], actor["owner_id"])


@router.post("/saved-charts", status_code=status.HTTP_201_CREATED)
async def save_chart(
    payload: SaveChartRequest,
    actor: Dict[str, str] = Depends(get_workspace_actor),
) -> Dict[str, Any]:
    return repo.save_chart(actor["workspace_id"], actor["owner_id"], payload.dataset_id, payload.title, payload.chart_spec)


@router.get("/saved-analyses")
async def list_saved_analyses(actor: Dict[str, str] = Depends(get_workspace_actor)) -> List[Dict[str, Any]]:
    return repo.list_saved_analyses(actor["workspace_id"], actor["owner_id"])


@router.post("/saved-analyses", status_code=status.HTTP_201_CREATED)
async def save_analysis(
    payload: SaveAnalysisRequest,
    actor: Dict[str, str] = Depends(get_workspace_actor),
) -> Dict[str, Any]:
    return repo.save_analysis(
        actor["workspace_id"],
        actor["owner_id"],
        payload.dataset_id,
        payload.title,
        payload.analysis_type,
        payload.payload,
    )


@router.post("/sample-seed", status_code=status.HTTP_201_CREATED)
async def seed_sample(actor: Dict[str, str] = Depends(get_workspace_actor)) -> Dict[str, Any]:
    return dataset_service.seed_sample_dataset(actor["workspace_id"], actor["owner_id"])
