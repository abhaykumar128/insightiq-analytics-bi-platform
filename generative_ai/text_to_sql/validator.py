"""AST-Based PostgreSQL Query Security Validator using SQLGlot."""

from __future__ import annotations

from typing import Set, Tuple
import sqlglot
from sqlglot import exp

from generative_ai.config import get_ai_settings

UNSAFE_FUNCTIONS: Set[str] = {
    "pg_sleep",
    "pg_read_file",
    "pg_read_binary_file",
    "pg_ls_dir",
    "pg_stat_file",
    "dblink",
    "dblink_exec",
    "lo_import",
    "lo_export",
    "query_to_xml",
    "inet_server_addr",
    "version",
    "current_setting",
    "set_config",
}

FORBIDDEN_NODES = (
    exp.Insert,
    exp.Update,
    exp.Delete,
    exp.Drop,
    exp.Alter,
    exp.Create,
    exp.Command,
    exp.Set,
    exp.Transaction,
    exp.Commit,
    exp.Rollback,
    exp.Grant,
    exp.TruncateTable,
)


class SQLSecurityValidator:
    """Validates candidate SQL statements strictly at the AST level before execution."""

    def __init__(self) -> None:
        self.settings = get_ai_settings()

    def validate(self, sql: str) -> Tuple[bool, str, str]:
        """Returns (is_valid, reason, normalized_sql)."""
        raw_sql = (sql or "").strip()
        if not raw_sql:
            return False, "Empty SQL statement rejected.", ""

        try:
            parsed_list = sqlglot.parse(raw_sql, read="postgres")
        except Exception as exc:
            return False, f"SQL syntax parse failure: {exc}", ""

        # Reject multi-statement batches
        parsed_list = [p for p in parsed_list if p is not None]
        if len(parsed_list) != 1:
            return False, f"Only a single SQL statement is permitted (found {len(parsed_list)}).", ""

        tree = parsed_list[0]

        # Root must be SELECT or UNION
        if not isinstance(tree, (exp.Select, exp.Union)):
            return False, f"Unauthorized SQL operation '{type(tree).__name__}'. Only read-only SELECT queries are permitted.", ""

        # Check entire AST for forbidden write/DDL/command nodes
        for node in tree.walk():
            if isinstance(node, FORBIDDEN_NODES):
                return False, f"Forbidden AST node detected: {type(node).__name__}.", ""

        # Collect CTE names so they aren't mistaken for external tables
        cte_names: Set[str] = set()
        for cte in tree.find_all(exp.CTE):
            alias = cte.alias_or_name
            if alias:
                cte_names.add(alias.lower())

        # Validate every table reference against approved whitelist
        for tbl in tree.find_all(exp.Table):
            tname = (tbl.name or "").lower()
            schema = (tbl.db or "").lower()
            if not schema and tname in cte_names:
                continue
            full_name = f"{schema}.{tname}" if schema else tname
            if schema in ("pg_catalog", "information_schema", "ai"):
                return False, f"Access to restricted schema '{schema}' is denied.", ""
            if full_name not in self.settings.APPROVED_TABLES:
                return False, f"Table or view '{full_name}' is not in the approved read-only analytical whitelist.", ""

        # Block unsafe functions
        for fn in tree.find_all(exp.Anonymous):
            if (fn.name or "").lower() in UNSAFE_FUNCTIONS:
                return False, f"Unsafe SQL function '{fn.name}' is prohibited.", ""
        for fn in tree.find_all(exp.Func):
            fname = fn.sql_name().lower() if hasattr(fn, "sql_name") else ""
            if fname in UNSAFE_FUNCTIONS:
                return False, f"Unsafe SQL function '{fname}' is prohibited.", ""

        # Block sensitive columns
        for col in tree.find_all(exp.Column):
            if (col.name or "").lower() in self.settings.BLOCKED_SENSITIVE_COLUMNS:
                return False, f"Access to sensitive column '{col.name}' is restricted.", ""

        # Enforce maximum LIMIT row cap
        limit_node = tree.args.get("limit")
        if limit_node is None and isinstance(tree, exp.Select):
            tree = tree.limit(self.settings.SQL_MAX_ROWS)

        normalized = tree.sql(dialect="postgres")
        return True, "validated", normalized
