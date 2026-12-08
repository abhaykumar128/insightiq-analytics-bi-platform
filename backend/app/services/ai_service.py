"""Backend Service Layer for Agentic AI Copilot, Insights, Investigations, and Reports."""

from __future__ import annotations

import json
import time
import uuid
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any, AsyncGenerator, Dict, List, Optional

from fastapi import HTTPException, status

from app.core.logging import get_logger
from app.repositories.workspace_repository import WorkspaceRepository
from app.services.file_parser import classify_and_parse_file
from generative_ai.agents import CopilotOrchestrator, ReportGenerationAgent
from generative_ai.config import get_ai_settings
from generative_ai.guardrails import PromptInjectionGuard
from generative_ai.memory import AISessionStore
from generative_ai.monitoring import AutonomousInsightEngine

logger = get_logger(__name__)


class AICopilotService:
    """Orchestrates user-isolated chat, streaming, insights, investigations, and reports."""

    def __init__(self) -> None:
        self.settings = get_ai_settings()
        self.store = AISessionStore()
        self.workspace_repo = WorkspaceRepository()
        self.orchestrator = CopilotOrchestrator()
        self.report_agent = ReportGenerationAgent()
        self.insight_engine = AutonomousInsightEngine(store=self.store)
        self._rate_buckets: Dict[str, List[float]] = defaultdict(list)

    def enforce_rate_limit(self, user_id: str, max_requests: int = 30, window_seconds: int = 60) -> None:
        now = time.time()
        bucket = [t for t in self._rate_buckets[user_id] if now - t < window_seconds]
        if len(bucket) >= max_requests:
            self.store.log_audit(user_id, "analyst", "rate_limit", "blocked", f"Exceeded {max_requests} req/{window_seconds}s")
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="AI Copilot rate limit exceeded. Please wait briefly before sending another query.",
            )
        bucket.append(now)
        self._rate_buckets[user_id] = bucket

    def _build_dataset_context(
        self,
        dataset_id: Optional[str],
        workspace_id: str,
        user_id: str,
    ) -> Optional[Dict[str, Any]]:
        if not dataset_id or dataset_id == "olist-brazil":
            return None
        ds = self.workspace_repo.get_dataset(dataset_id, workspace_id=workspace_id, owner_id=user_id)
        if not ds:
            return None
        from pathlib import Path
        disc = self.workspace_repo.get_discovery(dataset_id) or {}
        fpath = Path(ds["stored_file_ref"])
        parsed = None
        if fpath.exists():
            try:
                parsed = classify_and_parse_file(fpath, ds["original_filename"], selected_sheet=ds.get("selected_sheet"), preview_limit=20)
            except Exception:
                parsed = None
        return {
            "dataset": ds,
            "discovery": disc,
            "dataframe": parsed.get("dataframe") if parsed else None,
            "document_data": parsed.get("document_data") if parsed else None,
        }

    def chat(
        self,
        question: str,
        user_id: str,
        user_role: str,
        conversation_id: Optional[str] = None,
        dataset_id: Optional[str] = None,
        workspace_id: str = "default_workspace",
    ) -> Dict[str, Any]:
        self.enforce_rate_limit(user_id)
        try:
            conv = self.store.create_or_get_conversation(conversation_id, user_id=user_id, user_role=user_role)
        except PermissionError as exc:
            self.store.log_audit(user_id, user_role, "authz_check", "blocked", str(exc))
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc

        ds_ctx = self._build_dataset_context(dataset_id, workspace_id, user_id)
        resp = self.orchestrator.invoke(
            question=question,
            user_id=user_id,
            user_role=user_role,
            conversation_context={**conv.get("active_context", {}), "dataset_context": ds_ctx},
        )

        self.store.log_audit(
            user_id=user_id,
            user_role=user_role,
            event_type="prompt_guard" if resp.get("blocked") else "copilot_query",
            decision="blocked" if resp.get("blocked") else "allowed",
            reason=resp.get("summary", ""),
            payload_hash=PromptInjectionGuard.payload_hash(question),
        )

        if resp.get("recommendations"):
            self.store.save_recommendations(resp["recommendations"])

        updated_ctx = {"last_intent": resp.get("intent"), "last_question": question[:120]}
        self.store.append_turn(
            conversation_id=conv["conversation_id"],
            user_id=user_id,
            user_message=question,
            assistant_response=resp,
            execution_steps=resp.get("execution_steps", []),
            updated_context=updated_ctx,
        )

        return {
            "conversation_id": conv["conversation_id"],
            **resp,
        }

    async def stream_chat(
        self,
        question: str,
        user_id: str,
        user_role: str,
        conversation_id: Optional[str] = None,
        dataset_id: Optional[str] = None,
        workspace_id: str = "default_workspace",
    ) -> AsyncGenerator[str, None]:
        """Streams execution stage summaries followed by the verified structured payload via SSE."""
        yield f"data: {json.dumps({'type': 'step', 'content': 'Validating query and retrieving schema context...'})}\n\n"
        try:
            result = self.chat(
                question=question,
                user_id=user_id,
                user_role=user_role,
                conversation_id=conversation_id,
                dataset_id=dataset_id,
                workspace_id=workspace_id,
            )
            for step in result.get("execution_steps", []):
                yield f"data: {json.dumps({'type': 'step', 'content': step}, default=str)}\n\n"
            yield f"data: {json.dumps({'type': 'result', 'payload': result}, default=str)}\n\n"
        except HTTPException as exc:
            yield f"data: {json.dumps({'type': 'error', 'detail': exc.detail}, default=str)}\n\n"
        except Exception as exc:
            logger.exception("Copilot stream_chat failed: %s", exc)
            yield f"data: {json.dumps({'type': 'error', 'detail': str(exc)}, default=str)}\n\n"

    def investigate(self, question: str, user_id: str, user_role: str, anomaly_id: Optional[str] = None) -> Dict[str, Any]:
        prompt = question
        if anomaly_id:
            prompt = f"Investigate anomaly {anomaly_id}: {question}"
        return self.chat(question=prompt, user_id=user_id, user_role=user_role)

    def list_conversations(self, user_id: str) -> List[Dict[str, Any]]:
        return self.store.list_conversations(user_id=user_id)

    def get_conversation(self, conversation_id: str, user_id: str) -> Dict[str, Any]:
        conv = self.store.get_conversation(conversation_id, user_id=user_id)
        if not conv:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found or access denied.")
        return conv

    def delete_conversation(self, conversation_id: str, user_id: str) -> Dict[str, Any]:
        ok = self.store.delete_conversation(conversation_id, user_id=user_id)
        if not ok:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found or access denied.")
        return {"deleted": True, "conversation_id": conversation_id}

    def list_insights(self, status_filter: Optional[str] = None, refresh: bool = False) -> List[Dict[str, Any]]:
        existing = self.store.list_insights(status_filter=status_filter)
        if refresh or not existing:
            self.insight_engine.generate_and_persist_insights()
            existing = self.store.list_insights(status_filter=status_filter)
        return existing

    def update_insight_status(self, insight_id: str, review_status: str) -> Dict[str, Any]:
        updated = self.store.update_insight_status(insight_id, review_status)
        if not updated:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Insight '{insight_id}' not found.")
        return updated

    def list_recommendations(self) -> List[Dict[str, Any]]:
        recs = self.store.list_recommendations()
        if not recs:
            # Seed from verified current KPI + forecast + anomaly state
            self.chat("Why did revenue shift and what should we do?", user_id="system_insights", user_role="analyst")
            recs = self.store.list_recommendations()
        return recs

    def generate_report(self, report_type: str, cadence: str, user_id: str) -> Dict[str, Any]:
        rep = self.report_agent.generate(report_type=report_type, cadence=cadence, user_id=user_id)
        return self.store.save_report(rep)

    def get_report(self, report_id: str, user_id: str) -> Dict[str, Any]:
        rep = self.store.get_report(report_id, user_id=user_id)
        if not rep:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found or access denied.")
        return rep

    def list_reports(self, user_id: str) -> List[Dict[str, Any]]:
        return self.store.list_reports(user_id=user_id)

    def submit_feedback(self, user_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        entry = {
            "feedback_id": f"fb-{uuid.uuid4().hex[:8]}",
            "user_id": user_id,
            "created_at": datetime.now(timezone.utc).isoformat(),
            **payload,
        }
        return self.store.add_feedback(entry)

    def get_status(self) -> Dict[str, Any]:
        return {
            "status": "online",
            "llm_provider": self.settings.LLM_PROVIDER,
            "llm_model": self.settings.LLM_MODEL,
            "llm_key_configured": bool(self.settings.effective_gemini_key),
            "rag_chunks_indexed": len(self.orchestrator.retriever.store.chunks),
            "max_agent_steps": self.settings.MAX_AGENT_STEPS,
            "max_tool_calls": self.settings.MAX_TOOL_CALLS,
            "audit_events_logged": len(self.store.get_audit_logs(limit=500)),
        }
