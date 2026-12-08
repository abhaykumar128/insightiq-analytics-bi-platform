"""Pydantic Schemas for AI Data Discovery, Use Cases, Roadmaps, Charts, and ML Advice."""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class SemanticColumnInfo(BaseModel):
    column_name: str
    dtype: str
    semantic_role: str            # identifier | timestamp | currency_amount | numeric_measure | category | geography | text | target_binary | target_numeric | contact_or_pii | unknown
    confidence: float
    explanation: str
    is_ambiguous: bool = False
    missing_count: int = 0
    missing_pct: float = 0.0
    unique_count: int = 0
    sample_values: List[str] = Field(default_factory=list)
    stats: Dict[str, Any] = Field(default_factory=dict)


class UseCaseRecommendation(BaseModel):
    use_case_id: str
    name: str
    simple_explanation: str
    business_problem_solved: str
    required_columns: List[str]
    available_columns: List[str]
    missing_requirements: List[str] = Field(default_factory=list)
    recommended_method: str
    recommended_chart: str
    suitable_algorithm: Optional[str] = None
    expected_output: str
    relevant_page: str
    difficulty_level: str         # Beginner | Intermediate | Advanced
    readiness_status: str       # Ready to use | Requires data cleaning | Requires additional data | Insufficient historical data | Not supported by this dataset


class RoadmapStep(BaseModel):
    step_number: int
    title: str
    purpose: str
    simple_explanation: str
    required_data: str
    recommended_action: str
    destination_page: str
    expected_output: str
    status: str = "pending"       # pending | in_progress | completed | skipped
    optional: bool = False
    prerequisites: List[int] = Field(default_factory=list)
    help_tip: str = ""


class ChartRecommendation(BaseModel):
    chart_id: str
    title: str
    chart_type: str               # line | bar | scatter | pie | area | histogram
    why_suitable: str
    question_answered: str
    columns_used: List[str]
    what_to_look_for: str
    limitations: str
    chart_spec: Dict[str, Any]


class MLRecommendation(BaseModel):
    task_family: str              # Regression | Classification | Clustering | Forecasting | Anomaly Detection | NLP
    model_names: List[str]
    what_it_does: str
    why_suitable: str
    required_features: List[str]
    candidate_target: Optional[str] = None
    target_required: bool
    readiness_status: str
    limitations: str
    evaluation_metrics: List[str]
    expected_output: str
