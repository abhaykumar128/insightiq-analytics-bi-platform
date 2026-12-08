"""User-Isolated Conversational Memory, Insights, Recommendations, Reports, and Audit Store."""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from generative_ai.config import get_ai_settings


class AISessionStore:
    """Manages conversations, messages, insights, reports, feedback, and security audit logs."""

    def __init__(self, store_path: Optional[Path] = None) -> None:
        settings = get_ai_settings()
        self.store_path = store_path or settings.STORE_PATH
        self.store_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.store_path.exists():
            self._write(
                {
                    "conversations": {},
                    "insights": {},
                    "recommendations": [],
                    "reports": {},
                    "feedback": [],
                    "audit_logs": [],
                }
            )

    def _read(self) -> Dict[str, Any]:
        with open(self.store_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _write(self, data: Dict[str, Any]) -> None:
        with open(self.store_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)

    def create_or_get_conversation(
        self,
        conversation_id: Optional[str],
        user_id: str,
        user_role: str = "analyst",
        title: str = "New Business Analysis",
    ) -> Dict[str, Any]:
        data = self._read()
        convs = data.setdefault("conversations", {})
        now = datetime.now(timezone.utc)

        if conversation_id and conversation_id in convs:
            conv = convs[conversation_id]
            # Strict user-specific session isolation
            if conv["user_id"] != user_id or conv.get("is_deleted"):
                raise PermissionError("Access denied or conversation does not exist for this user.")
            return conv

        cid = conversation_id or f"conv-{uuid.uuid4().hex[:10]}"
        conv = {
            "conversation_id": cid,
            "user_id": user_id,
            "user_role": user_role,
            "title": title[:120],
            "summary": "",
            "active_context": {},
            "messages": [],
            "is_deleted": False,
            "expires_at": (now + timedelta(days=90)).isoformat(),
            "created_at": now.isoformat(),
            "updated_at": now.isoformat(),
        }
        convs[cid] = conv
        self._write(data)
        return conv

    def append_turn(
        self,
        conversation_id: str,
        user_id: str,
        user_message: str,
        assistant_response: Dict[str, Any],
        execution_steps: List[str],
        updated_context: Dict[str, Any],
    ) -> Dict[str, Any]:
        data = self._read()
        conv = data["conversations"].get(conversation_id)
        if not conv or conv["user_id"] != user_id or conv.get("is_deleted"):
            raise PermissionError("Conversation access denied.")

        now_iso = datetime.now(timezone.utc).isoformat()
        if len(conv["messages"]) == 0:
            conv["title"] = user_message[:80]

        conv["messages"].append(
            {
                "message_id": f"msg-{uuid.uuid4().hex[:8]}",
                "role": "user",
                "content": user_message,
                "created_at": now_iso,
            }
        )
        conv["messages"].append(
            {
                "message_id": f"msg-{uuid.uuid4().hex[:8]}",
                "role": "assistant",
                "content": assistant_response.get("answer", ""),
                "structured_response": assistant_response,
                "execution_steps": execution_steps,
                "created_at": now_iso,
            }
        )

        # Rolling window context management & concise summary
        conv["active_context"] = {**conv.get("active_context", {}), **updated_context}
        user_turns = [m["content"] for m in conv["messages"] if m["role"] == "user"][-5:]
        conv["summary"] = " | ".join(t[:60] for t in user_turns)
        conv["updated_at"] = now_iso
        self._write(data)
        return conv

    def list_conversations(self, user_id: str) -> List[Dict[str, Any]]:
        data = self._read()
        items = [
            {
                "conversation_id": c["conversation_id"],
                "title": c["title"],
                "summary": c.get("summary", ""),
                "message_count": len(c.get("messages", [])),
                "updated_at": c["updated_at"],
                "created_at": c["created_at"],
            }
            for c in data.get("conversations", {}).values()
            if c.get("user_id") == user_id and not c.get("is_deleted")
        ]
        items.sort(key=lambda x: x["updated_at"], reverse=True)
        return items

    def get_conversation(self, conversation_id: str, user_id: str) -> Optional[Dict[str, Any]]:
        data = self._read()
        conv = data.get("conversations", {}).get(conversation_id)
        if not conv or conv.get("user_id") != user_id or conv.get("is_deleted"):
            return None
        return conv

    def delete_conversation(self, conversation_id: str, user_id: str) -> bool:
        data = self._read()
        conv = data.get("conversations", {}).get(conversation_id)
        if not conv or conv.get("user_id") != user_id:
            return False
        conv["is_deleted"] = True
        conv["updated_at"] = datetime.now(timezone.utc).isoformat()
        self._write(data)
        return True

    def upsert_insight(self, dedup_key: str, insight: Dict[str, Any]) -> Dict[str, Any]:
        data = self._read()
        insights = data.setdefault("insights", {})
        if dedup_key in insights:
            return insights[dedup_key]
        insights[dedup_key] = insight
        self._write(data)
        return insight

    def list_insights(self, status_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        data = self._read()
        items = list(data.get("insights", {}).values())
        if status_filter and status_filter != "ALL":
            items = [i for i in items if i.get("review_status") == status_filter]
        items.sort(key=lambda x: x.get("generated_at", ""), reverse=True)
        return items

    def update_insight_status(self, insight_id: str, new_status: str) -> Optional[Dict[str, Any]]:
        data = self._read()
        for k, ins in data.get("insights", {}).items():
            if ins.get("insight_id") == insight_id:
                ins["review_status"] = new_status
                ins["reviewed_at"] = datetime.now(timezone.utc).isoformat()
                data["insights"][k] = ins
                self._write(data)
                return ins
        return None

    def save_recommendations(self, recs: List[Dict[str, Any]]) -> None:
        if not recs:
            return
        data = self._read()
        existing = data.setdefault("recommendations", [])
        seen = {r.get("business_problem") for r in existing}
        for r in recs:
            if r.get("business_problem") not in seen:
                existing.insert(0, r)
                seen.add(r.get("business_problem"))
        data["recommendations"] = existing[:100]
        self._write(data)

    def list_recommendations(self) -> List[Dict[str, Any]]:
        return self._read().get("recommendations", [])

    def save_report(self, report: Dict[str, Any]) -> Dict[str, Any]:
        data = self._read()
        data.setdefault("reports", {})[report["report_id"]] = report
        self._write(data)
        return report

    def get_report(self, report_id: str, user_id: str) -> Optional[Dict[str, Any]]:
        rep = self._read().get("reports", {}).get(report_id)
        if not rep or rep.get("user_id") != user_id:
            return None
        return rep

    def list_reports(self, user_id: str) -> List[Dict[str, Any]]:
        reps = [r for r in self._read().get("reports", {}).values() if r.get("user_id") == user_id]
        reps.sort(key=lambda r: r.get("generated_at", ""), reverse=True)
        return reps

    def add_feedback(self, entry: Dict[str, Any]) -> Dict[str, Any]:
        data = self._read()
        data.setdefault("feedback", []).insert(0, entry)
        self._write(data)
        return entry

    def log_audit(
        self,
        user_id: str,
        user_role: str,
        event_type: str,
        decision: str,
        reason: str,
        payload_hash: str = "",
    ) -> None:
        data = self._read()
        logs = data.setdefault("audit_logs", [])
        logs.insert(
            0,
            {
                "audit_id": f"aud-{uuid.uuid4().hex[:10]}",
                "user_id": user_id,
                "user_role": user_role,
                "event_type": event_type,
                "decision": decision,
                "reason": reason,
                "payload_hash": payload_hash,
                "created_at": datetime.now(timezone.utc).isoformat(),
            },
        )
        data["audit_logs"] = logs[:500]
        self._write(data)

    def get_audit_logs(self, limit: int = 50) -> List[Dict[str, Any]]:
        return self._read().get("audit_logs", [])[:limit]
