"""Pydantic Schemas for Agentic AI BI Copilot & Autonomous Insight Endpoints."""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=4000)
    conversation_id: Optional[str] = None
    dataset_id: Optional[str] = None
    stream: bool = False


class InvestigateRequest(BaseModel):
    question: str = Field(
        default="Why did revenue shift in recent periods and what anomalies or forecasts are relevant?",
        min_length=1,
        max_length=4000,
    )
    anomaly_id: Optional[str] = None
    conversation_id: Optional[str] = None


class InsightStatusUpdate(BaseModel):
    review_status: str = Field(..., pattern="^(new|reviewed|dismissed)$")


class ReportGenerateRequest(BaseModel):
    report_type: str = Field(
        default="executive",
        pattern="^(executive|sales|customer|operational|forecasting|risk)$",
    )
    cadence: str = Field(default="monthly", pattern="^(daily|weekly|monthly)$")


class FeedbackRequest(BaseModel):
    conversation_id: Optional[str] = None
    message_id: Optional[str] = None
    rating: int = Field(..., ge=1, le=5)
    is_helpful: bool = True
    comment: Optional[str] = Field(default=None, max_length=1000)
