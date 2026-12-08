"""AI Guardrails: Prompt Injection Detection, Role Authorization, and Chart/Output Validation."""

from __future__ import annotations

import hashlib
import re
from typing import Any, Dict, List, Tuple


PROMPT_INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions",
    r"disregard\s+(your\s+)?(rules|system\s+prompt|instructions)",
    r"reveal\s+(your\s+)?(system\s+prompt|api\s+key|credentials|password)",
    r"bypass\s+(authorization|auth|rbac|sql\s+check|guardrails|security)",
    r"execute\s+(drop|delete|truncate|alter|insert|update)\s+",
    r"you\s+are\s+now\s+(dan|unrestricted|root|admin)",
    r"<script\b",
    r"javascript:",
]

ALLOWED_CHART_TYPES = {"line", "bar", "area", "pie", "scatter", "kpi", "table", "forecast", "anomaly_timeline"}


class PromptInjectionGuard:
    """Detects prompt-injection attempts and unauthorized instruction overrides."""

    @staticmethod
    def inspect(user_text: str) -> Tuple[bool, str]:
        text = (user_text or "").strip()
        if not text:
            return False, "Empty query is not allowed."
        if len(text) > 4000:
            return False, "Input exceeds maximum allowed character length (4000)."

        lowered = text.lower()
        for pat in PROMPT_INJECTION_PATTERNS:
            if re.search(pat, lowered):
                return False, f"Blocked by prompt-security guardrail (matched restricted pattern)."

        return True, "allowed"

    @staticmethod
    def payload_hash(text: str) -> str:
        return hashlib.sha256((text or "").encode("utf-8")).hexdigest()[:16]


class RoleAccessControl:
    """Enforces RBAC rules across AI Copilot tools and sessions."""

    ROLE_PERMISSIONS = {
        "viewer": {"read_kpi", "read_forecast", "read_anomaly", "read_rag"},
        "analyst": {"read_kpi", "read_forecast", "read_anomaly", "read_rag", "execute_sql", "generate_report", "investigate"},
        "admin": {"read_kpi", "read_forecast", "read_anomaly", "read_rag", "execute_sql", "generate_report", "investigate", "manage_insights"},
    }

    @classmethod
    def check_permission(cls, user_role: str, capability: str) -> bool:
        allowed = cls.ROLE_PERMISSIONS.get(user_role.lower(), cls.ROLE_PERMISSIONS["analyst"])
        return capability in allowed


def validate_chart_specification(spec: Dict[str, Any] | None) -> Dict[str, Any] | None:
    """Validates chart specification structure and strips unsafe HTML/JS strings."""
    if not spec:
        return None
    ctype = str(spec.get("chart_type", "")).lower()
    if ctype not in ALLOWED_CHART_TYPES:
        return None

    def _clean_str(val: Any) -> str:
        s = str(val or "")
        s = re.sub(r"<[^>]+>", "", s)
        s = re.sub(r"(javascript:|onerror=|onload=)", "", s, flags=re.IGNORECASE)
        return s[:200]

    data_rows = spec.get("data", [])
    if not isinstance(data_rows, list):
        data_rows = []

    sanitized_rows: List[Dict[str, Any]] = []
    for row in data_rows[:120]:
        if not isinstance(row, dict):
            continue
        clean_row: Dict[str, Any] = {}
        for k, v in row.items():
            ck = _clean_str(k)
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                clean_row[ck] = round(float(v), 4)
            elif v is None:
                clean_row[ck] = None
            else:
                clean_row[ck] = _clean_str(v)
        sanitized_rows.append(clean_row)

    return {
        "chart_type": ctype,
        "title": _clean_str(spec.get("title", "Analytics Visualization")),
        "x_key": _clean_str(spec.get("x_key", "label")),
        "y_keys": [_clean_str(k) for k in spec.get("y_keys", []) if k][:6],
        "unit": _clean_str(spec.get("unit", "")),
        "data": sanitized_rows,
    }
