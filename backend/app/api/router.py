"""API Router Aggregator

Registers all modular route controllers under the /api/v1 versioned prefix.
"""

from fastapi import APIRouter
from app.api.routes import (
    ai,
    analytics,
    datasets,
    health,
    ingestion,
    kpis,
    ml,
    monitoring,
    pipelines,
    quality,
    reports,
    workspace,
)

api_router = APIRouter()

# 1. Health & Diagnostics
api_router.include_router(health.router)

# 2. Datasets & Ingestion
api_router.include_router(datasets.router)
api_router.include_router(ingestion.router)

# 3. Pipeline Execution
api_router.include_router(pipelines.router)

# 4. Data Quality & Reliability
api_router.include_router(quality.router)

# 5. Analytics & Business Intelligence
api_router.include_router(analytics.router)

# 6. KPI Engine & Catalogue
api_router.include_router(kpis.router)

# 7. Pipeline Monitoring & Observability
api_router.include_router(monitoring.router)

# 8. Report Center & File Export
api_router.include_router(reports.router)

# 9. AI & Predictive Analytics (ML Forecasting, Anomalies, SHAP, MLOps)
api_router.include_router(ml.router)

# 10. Agentic AI BI Copilot & Autonomous Insight Engine
api_router.include_router(ai.router)

# 11. Persistent Workspaces, Onboarding, & Saved Assets
api_router.include_router(workspace.router)
