# Agentic AI Business Intelligence Copilot & Autonomous Insight Engine

## 1. Module-Level Architecture

- `generative_ai/config/`: Environment-driven configuration (`LLM_PROVIDER`, `LLM_MODEL`, `GEMINI_API_KEY`, `AI_READONLY_DATABASE_URL`), execution bounds (`MAX_AGENT_STEPS=8`, `MAX_TOOL_CALLS=12`), and approved schema/view whitelists.
- `generative_ai/rag/`: Document loader (`.md` docs and `.sql` migrations), deterministic 384-dim dense embeddings, persisted FAISS `IndexFlatIP` vector store, and lexical+semantic reranked retriever.
- `generative_ai/text_to_sql/` & `tools/sql_tool.py`: `SQLGlot` AST parser validating single-statement read-only `SELECT` queries against `APPROVED_TABLES`, blocking DML/DDL, unsafe PG functions, system catalogs, and sensitive columns; executes in `BEGIN READ ONLY` PostgreSQL transactions (or read-only SQLite analytical mirror when PostgreSQL is offline).
- `generative_ai/agents/`: Bounded `LangGraph` `StateGraph` (`CopilotOrchestrator`) routing to `SQLQueryAgent`, `BusinessAnalyticsAgent`, `ForecastingAgent` (connected to `machine_learning` registry), `AnomalyInvestigationAgent`, `RecommendationAgent`, and `ReportGenerationAgent`.
- `generative_ai/guardrails/` & `memory/`: Prompt-injection detector, RBAC capability checks, HTML/JS-stripped chart validation, user-isolated conversation memory, and audit logging.
- `generative_ai/monitoring/`: Deduplicated `AutonomousInsightEngine` surfacing insights across sales, categories, ML forecasts, anomalies, and data completeness.
- `database/migrations/010_create_ai_schema.sql`: `ai` schema tables (`conversations`, `messages`, `agent_runs`, `tool_executions`, `generated_insights`, `recommendations`, `generated_reports`, `feedback`, `audit_logs`).

---

## 2. Environment Variables

Configure in `backend/.env` or root `.env` (never expose API keys to frontend code):
- `LLM_PROVIDER=gemini`
- `LLM_MODEL=gemini-2.5-flash`
- `GEMINI_API_KEY=<your-server-side-key>`
- `AI_READONLY_DATABASE_URL=postgresql+psycopg://readonly_ai_user:***@localhost:5432/analytics_warehouse`

---

## 3. Execution & Verification Commands

```bash
# Build FAISS vector knowledge index
python -c "from generative_ai.rag import build_rag_index; print('Chunks indexed:', build_rag_index())"

# Run AI evaluation & security test suite
python -m pytest generative_ai/tests/test_generative_ai.py -v

# Start FastAPI backend & Vite frontend
cd backend && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
cd frontend && npm run dev -- --host 0.0.0.0 --port 3000
```

---

## 4. Known Limitations

- If `GEMINI_API_KEY` is omitted or external network is blocked, the Copilot automatically falls back to deterministic evidence synthesis grounded in SQL, KPI, ML, and RAG outputs so zero fabricated text is returned.
- Actual profit/margin calculations remain intentionally blocked because verified product cost (COGS) does not exist in the Olist dataset.
