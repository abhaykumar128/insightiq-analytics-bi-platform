"""Agent 2: SQL & Data Retrieval Specialist Agent."""

from __future__ import annotations

from typing import Any, Dict

from generative_ai.text_to_sql import TextToSQLGenerator
from generative_ai.tools import ReadOnlySQLTool


class SQLQueryAgent:
    """Converts natural-language analytical queries into AST-validated read-only SQL and executes them."""

    def __init__(self) -> None:
        self.generator = TextToSQLGenerator()
        self.sql_tool = ReadOnlySQLTool()

    def run(self, question: str) -> Dict[str, Any]:
        gen = self.generator.generate_and_validate(question)
        if not gen.get("success"):
            return {
                "agent": "SQLQueryAgent",
                "status": "rejected",
                "error": gen.get("error", "Could not generate valid SQL."),
                "sql": gen.get("sql", ""),
                "rows": [],
                "row_count": 0,
                "citations": gen.get("schema_citations", []),
            }

        exec_res = self.sql_tool.run(str(gen["sql"]))
        return {
            "agent": "SQLQueryAgent",
            "status": exec_res["status"],
            "execution_engine": exec_res.get("execution_engine"),
            "sql": exec_res["sql"],
            "rationale": gen.get("rationale", ""),
            "rows": exec_res["rows"],
            "row_count": exec_res["row_count"],
            "duration_ms": exec_res["duration_ms"],
            "error": exec_res.get("error"),
            "citations": gen.get("schema_citations", []),
        }
