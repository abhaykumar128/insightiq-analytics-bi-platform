"""Agentic AI Business Intelligence Copilot API Routes."""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, Header, Query, status
from fastapi.responses import StreamingResponse

from app.schemas.ai import (
    ChatRequest,
    FeedbackRequest,
    InsightStatusUpdate,
    InvestigateRequest,
    ReportGenerateRequest,
)
from app.services.ai_service import AICopilotService

router = APIRouter(prefix="/ai", tags=["Agentic AI BI Copilot"])
ai_service = AICopilotService()


def get_actor(
    x_user_id: str = Header(default="default_analyst"),
    x_user_role: str = Header(default="analyst"),
    x_workspace_id: str = Header(default="default_workspace"),
) -> Dict[str, str]:
    return {"user_id": x_user_id, "user_role": x_user_role, "workspace_id": x_workspace_id}


@router.post("/chat")
async def ai_chat(
    payload: ChatRequest,
    actor: Dict[str, str] = Depends(get_actor),
):
    if payload.stream:
        return StreamingResponse(
            ai_service.stream_chat(
                question=payload.question,
                user_id=actor["user_id"],
                user_role=actor["user_role"],
                conversation_id=payload.conversation_id,
                dataset_id=payload.dataset_id,
                workspace_id=actor["workspace_id"],
            ),
            media_type="text/event-stream",
        )
    return ai_service.chat(
        question=payload.question,
        user_id=actor["user_id"],
        user_role=actor["user_role"],
        conversation_id=payload.conversation_id,
        dataset_id=payload.dataset_id,
        workspace_id=actor["workspace_id"],
    )


@router.post("/investigate")
async def ai_investigate(
    payload: InvestigateRequest,
    actor: Dict[str, str] = Depends(get_actor),
) -> Dict[str, Any]:
    return ai_service.investigate(
        question=payload.question,
        user_id=actor["user_id"],
        user_role=actor["user_role"],
        anomaly_id=payload.anomaly_id,
    )


@router.get("/conversations")
async def list_conversations(actor: Dict[str, str] = Depends(get_actor)) -> List[Dict[str, Any]]:
    return ai_service.list_conversations(user_id=actor["user_id"])


@router.get("/conversations/{conversation_id}")
async def get_conversation(conversation_id: str, actor: Dict[str, str] = Depends(get_actor)) -> Dict[str, Any]:
    return ai_service.get_conversation(conversation_id, user_id=actor["user_id"])


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str, actor: Dict[str, str] = Depends(get_actor)) -> Dict[str, Any]:
    return ai_service.delete_conversation(conversation_id, user_id=actor["user_id"])


@router.get("/insights")
async def list_insights(
    review_status: Optional[str] = Query(default=None),
    refresh: bool = Query(default=False),
) -> List[Dict[str, Any]]:
    return ai_service.list_insights(status_filter=review_status, refresh=refresh)


@router.patch("/insights/{insight_id}")
async def update_insight(insight_id: str, payload: InsightStatusUpdate) -> Dict[str, Any]:
    return ai_service.update_insight_status(insight_id, payload.review_status)


@router.get("/recommendations")
async def list_recommendations() -> List[Dict[str, Any]]:
    return ai_service.list_recommendations()


@router.post("/reports/generate", status_code=status.HTTP_201_CREATED)
async def generate_report(
    payload: ReportGenerateRequest,
    actor: Dict[str, str] = Depends(get_actor),
) -> Dict[str, Any]:
    return ai_service.generate_report(
        report_type=payload.report_type,
        cadence=payload.cadence,
        user_id=actor["user_id"],
    )


@router.get("/reports")
async def list_reports(actor: Dict[str, str] = Depends(get_actor)) -> List[Dict[str, Any]]:
    return ai_service.list_reports(user_id=actor["user_id"])


@router.get("/reports/{report_id}")
async def get_report(report_id: str, actor: Dict[str, str] = Depends(get_actor)) -> Dict[str, Any]:
    return ai_service.get_report(report_id, user_id=actor["user_id"])


@router.post("/feedback", status_code=status.HTTP_201_CREATED)
async def submit_feedback(
    payload: FeedbackRequest,
    actor: Dict[str, str] = Depends(get_actor),
) -> Dict[str, Any]:
    return ai_service.submit_feedback(actor["user_id"], payload.model_dump())


@router.get("/status")
async def get_ai_status() -> Dict[str, Any]:
    return ai_service.get_status()
