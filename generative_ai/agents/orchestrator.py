"""Agent 1: LangGraph Central Orchestrator Agent.

Coordinates bounded multi-step investigations, deterministic intent routing, RAG context retrieval,
specialist agents, Gemini LLM synthesis (when configured), and structured evidence-grounded output.
"""

from __future__ import annotations

import logging
import time
from typing import Any, Dict, List, Optional, TypedDict

from langgraph.graph import END, StateGraph

from generative_ai.agents.analytics_agent import BusinessAnalyticsAgent
from generative_ai.agents.anomaly_agent import AnomalyInvestigationAgent
from generative_ai.agents.forecasting_agent import ForecastingAgent
from generative_ai.agents.query_agent import SQLQueryAgent
from generative_ai.agents.recommendation_agent import RecommendationAgent
from generative_ai.agents.report_agent import ReportGenerationAgent
from generative_ai.config import get_ai_settings
from generative_ai.guardrails import PromptInjectionGuard, RoleAccessControl, validate_chart_specification
from generative_ai.prompts import COPILOT_SYNTHESIS_PROMPT, SYSTEM_GROUNDING_POLICY
from generative_ai.rag import KnowledgeRetriever
from generative_ai.tools import ChartTool

logger = logging.getLogger(__name__)
_SYNTH_LLM_COOLDOWN_UNTIL: float = 0.0


class AgentWorkflowState(TypedDict, total=False):
    question: str
    user_id: str
    user_role: str
    conversation_context: Dict[str, Any]
    intent: str
    steps_completed: List[str]
    tool_calls: int
    rag_docs: List[Dict[str, Any]]
    sql_result: Dict[str, Any]
    analytics_result: Dict[str, Any]
    forecast_result: Dict[str, Any]
    anomaly_result: Dict[str, Any]
    recommendations: List[Dict[str, Any]]
    chart_specification: Optional[Dict[str, Any]]
    final_response: Dict[str, Any]
    blocked: bool
    block_reason: str


class CopilotOrchestrator:
    """Bounded LangGraph multi-agent workflow orchestrating BI Copilot & Investigations."""

    def __init__(self) -> None:
        self.settings = get_ai_settings()
        self.retriever = KnowledgeRetriever()
        self.sql_agent = SQLQueryAgent()
        self.analytics_agent = BusinessAnalyticsAgent()
        self.forecast_agent = ForecastingAgent()
        self.anomaly_agent = AnomalyInvestigationAgent()
        self.rec_agent = RecommendationAgent()
        self.report_agent = ReportGenerationAgent()
        self.graph = self._build_graph()

    def _classify_intent(self, question: str) -> str:
        q = question.lower()
        if any(w in q for w in ("why ", "decrease", "drop", "spike", "anomal", "investigat", "unusual", "issue")):
            if any(w in q for w in ("forecast", "next month", "predict", "will happen")):
                return "full_investigation_with_forecast"
            return "anomaly_investigation"
        if any(w in q for w in ("forecast", "predict", "next 7", "next 14", "next 30", "next 90", "next month", "next week", "demand")):
            return "sales_forecasting"
        if any(w in q for w in ("shap", "explain model", "reliable", "accuracy", "rmse", "mae", "wape", "drift")):
            return "model_explanation"
        if any(w in q for w in ("quality", "missing", "null", "completeness")):
            return "data_quality"
        if any(w in q for w in ("report", "brief", "executive summary")):
            return "report_generation"
        if any(w in q for w in ("recommend", "what should we do", "action")):
            return "recommendations"
        if any(w in q for w in ("top ", "highest", "which ", "compare", "show ", "last month", "revenue", "orders", "cancel", "delivery", "region", "categor", "seller")):
            return "historical_sql_analysis"
        return "general_kpi_query"

    def _node_guard_and_route(self, state: AgentWorkflowState) -> AgentWorkflowState:
        ok, reason = PromptInjectionGuard.inspect(state["question"])
        if not ok:
            return {"blocked": True, "block_reason": reason, "steps_completed": ["Security guardrail blocked unsafe input"]}

        # Check unsupported profit/margin questions explicitly
        q_low = state["question"].lower()
        if any(term in q_low for term in ("profit margin", "net profit", "gross margin", "cogs", "product cost")):
            return {
                "intent": "unsupported_metric",
                "steps_completed": ["Checked KPI glossary and verified schema coverage"],
                "rag_docs": self.retriever.retrieve("Total Revenue product cost limitation", top_k=2),
                "tool_calls": 1,
            }

        intent = self._classify_intent(state["question"])
        rag_docs = self.retriever.retrieve(state["question"], top_k=3)
        return {
            "blocked": False,
            "intent": intent,
            "rag_docs": rag_docs,
            "steps_completed": ["Retrieved KPI definitions and schema context"],
            "tool_calls": 1,
        }

    def _node_execute_specialists(self, state: AgentWorkflowState) -> AgentWorkflowState:
        if state.get("blocked") or state.get("intent") == "unsupported_metric":
            return {}

        # If a custom user-uploaded dataset is active, ground execution in that dataset/document
        ds_ctx = (state.get("conversation_context") or {}).get("dataset_context")
        if ds_ctx and ds_ctx.get("dataset"):
            return self._execute_on_active_dataset(state, ds_ctx)

        intent = state["intent"]
        q = state["question"]
        user_role = state.get("user_role", "analyst")
        steps = list(state.get("steps_completed", []))
        tool_calls = int(state.get("tool_calls", 0))

        sql_res: Dict[str, Any] = {}
        analytics_res: Dict[str, Any] = {}
        forecast_res: Dict[str, Any] = {}
        anomaly_res: Dict[str, Any] = {}

        # Bounded tool execution
        if intent in ("historical_sql_analysis", "general_kpi_query", "full_investigation_with_forecast", "anomaly_investigation") and tool_calls < self.settings.MAX_TOOL_CALLS:
            if RoleAccessControl.check_permission(user_role, "execute_sql"):
                sql_res = self.sql_agent.run(q)
                tool_calls += 1
                if sql_res.get("status") == "success":
                    steps.append(f"Executed validated read-only SQL ({sql_res.get('row_count', 0)} rows)")

        if intent in ("anomaly_investigation", "full_investigation_with_forecast", "recommendations", "general_kpi_query", "historical_sql_analysis") and tool_calls < self.settings.MAX_TOOL_CALLS:
            period_days = 90 if ("3 month" in q.lower() or "three month" in q.lower() or "90" in q.lower()) else 30
            analytics_res = self.analytics_agent.run(period_days=period_days)
            tool_calls += 1
            steps.append(f"Compared business KPIs across {period_days}-day periods")

        if intent in ("sales_forecasting", "model_explanation", "full_investigation_with_forecast", "recommendations") and tool_calls < self.settings.MAX_TOOL_CALLS:
            horizon = 7 if "next week" in q.lower() or "7 day" in q.lower() else 14 if "14" in q.lower() else 90 if "90" in q.lower() else 30
            target = "orders" if "order volume" in q.lower() else "revenue"
            forecast_res = self.forecast_agent.run(target_metric=target, horizon_days=horizon)
            tool_calls += 1
            if forecast_res.get("status") == "success":
                steps.append(f"Retrieved {horizon}-day ML forecast & validation metrics")

        if intent in ("anomaly_investigation", "full_investigation_with_forecast", "data_quality", "recommendations") and tool_calls < self.settings.MAX_TOOL_CALLS:
            anomaly_res = self.anomaly_agent.run(limit=6)
            tool_calls += 1
            steps.append("Checked detected business anomalies & data completeness")

        recs = self.rec_agent.run(analytics_res, forecast_res, anomaly_res)
        if recs:
            steps.append(f"Generated {len(recs)} evidence-grounded recommendations")

        return {
            "steps_completed": steps,
            "tool_calls": tool_calls,
            "sql_result": sql_res,
            "analytics_result": analytics_res,
            "forecast_result": forecast_res,
            "anomaly_result": anomaly_res,
            "recommendations": recs,
        }

    def _execute_on_active_dataset(self, state: AgentWorkflowState, ds_ctx: Dict[str, Any]) -> AgentWorkflowState:
        import pandas as pd

        ds = ds_ctx["dataset"]
        disc = ds_ctx.get("discovery") or {}
        df = ds_ctx.get("dataframe")
        doc_data = ds_ctx.get("document_data")
        q = state["question"].lower()
        steps = list(state.get("steps_completed", []))
        steps.append(f"Loaded active dataset '{ds['dataset_name']}' ({ds['file_format']})")

        findings: List[str] = []
        metrics: List[Dict[str, Any]] = [
            {"label": "Dataset Domain", "value": str(ds.get("detected_domain", "unknown")).replace("_", " ").title()},
            {"label": "Records", "value": f"{ds.get('row_count', 0):,}"},
            {"label": "Quality Score", "value": f"{ds.get('data_quality_score', '—')}%"},
        ]
        chart_spec = None

        if doc_data and not (df is not None and not df.empty):
            doc_info = disc.get("document_analysis") or {}
            pages = doc_data.get("pages", [])
            q_words = [w for w in q.split() if len(w) >= 3]
            matched_excerpts = []
            for p in pages:
                txt = p.get("text", "")
                score = sum(1 for w in q_words if w in txt.lower())
                if score > 0:
                    matched_excerpts.append((score, p["page_number"], txt[:260]))
            matched_excerpts.sort(reverse=True)

            findings.append(
                f"Document '{ds['original_filename']}' spans {doc_info.get('page_count', len(pages))} page(s) and {doc_info.get('word_count', 0):,} words."
            )
            if matched_excerpts:
                for _, pno, excerpt in matched_excerpts[:3]:
                    findings.append(f"Page {pno} excerpt: {excerpt}")
            elif doc_info.get("identified_risks"):
                for rk in doc_info["identified_risks"][:3]:
                    findings.append(f"Page {rk['page']} risk mention: {rk['excerpt']}")
            if any(w in q for w in ("forecast", "predict future sales")):
                findings.append("Numerical time-series forecasting is unsupported on unstructured documents without extracted time-series tables.")
            steps.append("Searched extracted document pages with page citations")
        elif df is not None and not df.empty:
            prof = disc.get("profile") or {}
            num_cols = prof.get("numeric_columns", [])
            cat_cols = prof.get("categorical_columns", [])
            summary_obj = disc.get("ai_summary") or {}
            if summary_obj.get("what_is_it_about"):
                findings.append(summary_obj["what_is_it_about"])
            if summary_obj.get("time_period"):
                findings.append(f"Time coverage: {summary_obj['time_period']}")
            if summary_obj.get("data_quality_issues"):
                findings.append(f"Data quality check: {summary_obj['data_quality_issues']}")

            # Compute exact grouped stats if user asks for highest/top/breakdown or category
            if cat_cols and num_cols:
                ccol = next((c for c in cat_cols if c.lower() in q), cat_cols[0])
                ncol = next((n for n in num_cols if n.lower() in q), num_cols[0])
                tmp = df[[ccol, ncol]].copy()
                tmp[ncol] = pd.to_numeric(tmp[ncol], errors="coerce")
                tmp = tmp.dropna()
                if not tmp.empty:
                    top_grp = tmp.groupby(ccol, as_index=False)[ncol].sum().sort_values(ncol, ascending=False).head(5)
                    top_str = ", ".join(f"{r[ccol]} ({r[ncol]:,.2f})" for _, r in top_grp.iterrows())
                    findings.append(f"Top {ccol} groups by sum of {ncol}: {top_str}.")
                    chart_spec = ChartTool.build_chart(
                        chart_type="bar",
                        title=f"{ncol} by {ccol} ({ds['dataset_name']})",
                        x_key=ccol,
                        y_keys=[ncol],
                        data=[{ccol: str(r[ccol])[:24], ncol: round(float(r[ncol]), 2)} for _, r in top_grp.iterrows()],
                    )
            elif disc.get("chart_recommendations"):
                chart_spec = disc["chart_recommendations"][0].get("chart_spec")

            if any(w in q for w in ("forecast", "predict")) and not (disc.get("capabilities") or {}).get("supports_forecasting"):
                findings.append("Forecasting readiness check: insufficient historical timestamps (requires 30+ unique chronological dates).")
            steps.append("Computed deterministic aggregations on active uploaded dataset")

        recs = [
            {
                "recommendation_id": "rec-ds-1",
                "business_problem": f"Exploring next analytical step for '{ds['dataset_name']}'",
                "supporting_evidence": f"Use cases detected: {', '.join(u['name'] for u in (disc.get('use_cases') or [])[:3])}",
                "recommended_action": "Follow the Personalized Analytics Roadmap in AI Data Discovery to validate quality and save charts.",
                "priority": "Medium",
                "expected_qualitative_benefit": "Ensures metrics and models match actual dataset capabilities.",
                "uncertainty_limitation": "Observations reflect uploaded records only.",
                "status": "open",
            }
        ]
        return {
            "steps_completed": steps,
            "tool_calls": int(state.get("tool_calls", 0)) + 1,
            "sql_result": {"custom_dataset_findings": findings, "custom_metrics": metrics, "custom_chart": chart_spec, "dataset": ds, "discovery": disc},
            "analytics_result": {},
            "forecast_result": {},
            "anomaly_result": {},
            "recommendations": recs,
        }

    def _node_build_chart_and_synthesize(self, state: AgentWorkflowState) -> AgentWorkflowState:
        if state.get("blocked"):
            return {
                "final_response": {
                    "answer": state.get("block_reason", "Request blocked by security guardrails."),
                    "summary": "Security guardrail triggered.",
                    "key_findings": [],
                    "supporting_metrics": [],
                    "chart_specification": None,
                    "recommendations": [],
                    "data_sources": [],
                    "limitations": ["Request violated input validation or authorization policy."],
                    "follow_up_questions": ["Show top 5 product categories by revenue.", "What is the 30-day revenue forecast?"],
                    "execution_steps": state.get("steps_completed", []),
                    "validated_sql": None,
                }
            }

        if state.get("intent") == "unsupported_metric":
            return {
                "final_response": {
                    "answer": (
                        "Insufficient data: Actual profit or profit margin cannot be calculated because verified product cost (COGS) "
                        "is not available in the Olist Brazilian E-Commerce warehouse schema. "
                        "Available financial metrics include Total Net Merchandise Revenue, Freight Value, and Average Order Value."
                    ),
                    "summary": "Product cost data is absent from the warehouse; profit calculations are intentionally omitted.",
                    "key_findings": ["Warehouse tracks item price and freight_value, not wholesale/unit cost."],
                    "supporting_metrics": [],
                    "chart_specification": None,
                    "recommendations": [],
                    "data_sources": ["docs/kpi_catalogue.md", "warehouse.fact_order_items"],
                    "limitations": ["Profit margin cannot be computed without verified cost inputs."],
                    "follow_up_questions": [
                        "What was our total net merchandise revenue over the last 30 days?",
                        "Which five product categories generated the highest revenue?",
                    ],
                    "execution_steps": state.get("steps_completed", []),
                    "validated_sql": None,
                }
            }

        sql_res = state.get("sql_result") or {}
        if "custom_dataset_findings" in sql_res:
            findings = sql_res["custom_dataset_findings"]
            metrics = sql_res["custom_metrics"]
            chart_spec = sql_res.get("custom_chart")
            ds = sql_res["dataset"]
            disc = sql_res.get("discovery") or {}
            answer = self._synthesize_answer(state["question"], findings, metrics, state.get("recommendations") or [])
            return {
                "final_response": {
                    "answer": answer,
                    "summary": findings[0] if findings else f"Analyzed {ds['dataset_name']}.",
                    "key_findings": findings,
                    "supporting_metrics": metrics,
                    "chart_specification": validate_chart_specification(chart_spec),
                    "recommendations": state.get("recommendations") or [],
                    "data_sources": [f"Active Dataset: {ds['original_filename']} ({ds['dataset_id']})"],
                    "limitations": [
                        "Answers are strictly bounded to the uploaded dataset's columns, date span, and extracted text.",
                        "Observational patterns do not prove causation.",
                    ],
                    "follow_up_questions": disc.get("suggested_questions") or ["Summarize this dataset.", "What use cases are ready to use?"],
                    "execution_steps": state.get("steps_completed", []),
                    "validated_sql": None,
                    "query_results": [],
                }
            }

        analytics_res = state.get("analytics_result") or {}
        forecast_res = state.get("forecast_result") or {}
        anomaly_res = state.get("anomaly_result") or {}
        recs = state.get("recommendations") or []
        intent = state.get("intent", "")

        # Build validated chart specification from real tool outputs
        chart_spec = None
        fc = forecast_res.get("forecast", {})
        if fc.get("available") and intent in ("sales_forecasting", "model_explanation", "full_investigation_with_forecast"):
            hist = [{"date": h["metric_date"], "actual": h["actual_value"], "predicted": None} for h in fc.get("historical_points", [])[-21:]]
            pred = [{"date": f["forecast_date"], "actual": None, "predicted": f["predicted_value"]} for f in fc.get("forecast_points", [])]
            chart_spec = ChartTool.build_chart(
                chart_type="forecast",
                title=f"{fc.get('horizon_days', 30)}-Day Forecast ({fc.get('model_name', 'ML Model')})",
                x_key="date",
                y_keys=["actual", "predicted"],
                data=hist + pred,
                unit="BRL" if "revenue" in str(fc.get("model_id", "revenue")) else "Orders",
            )
        elif sql_res.get("status") == "success" and sql_res.get("rows"):
            rows = sql_res["rows"]
            keys = list(rows[0].keys())
            x_key = keys[0]
            numeric_keys = [k for k in keys[1:] if isinstance(rows[0].get(k), (int, float))]
            if numeric_keys:
                chart_type = "bar" if any(k in x_key for k in ("category", "state")) else "line"
                chart_spec = ChartTool.build_chart(
                    chart_type=chart_type,
                    title=sql_res.get("rationale") or "Verified Warehouse Query Results",
                    x_key=x_key,
                    y_keys=numeric_keys[:2],
                    data=rows[:24],
                )

        # Build supporting metrics & key findings strictly from tool outputs
        supporting_metrics: List[Dict[str, Any]] = []
        key_findings: List[str] = []
        data_sources: List[str] = [d["metadata"]["source"] for d in state.get("rag_docs", [])]

        comp = analytics_res.get("comparison", {})
        if comp:
            data_sources.extend(analytics_res.get("data_sources", []))
            supporting_metrics.extend(
                [
                    {"label": f"Period Revenue ({comp['period_days']}d)", "value": f"R$ {comp['current_revenue']:,.2f}", "delta": f"{comp['revenue_change_pct']:+.2f}%"},
                    {"label": "Order Volume", "value": f"{comp['current_orders']:,}", "delta": f"{comp['orders_change_pct']:+.2f}%"},
                    {"label": "Average Order Value", "value": f"R$ {comp['current_aov']:,.2f}", "delta": f"{comp['aov_change_pct']:+.2f}%"},
                ]
            )
            key_findings.append(
                f"Historical KPI comparison ({comp['current_period']} vs {comp['previous_period']}): revenue shifted {comp['revenue_change_pct']:+.2f}% and orders shifted {comp['orders_change_pct']:+.2f}%."
            )
            if comp.get("top_category_movers"):
                top_m = comp["top_category_movers"][0]
                key_findings.append(f"Largest category mover: {top_m['category']} ({top_m['pct_change']:+.2f}% change).")

        if fc.get("available"):
            data_sources.append(f"ml.model_registry ({fc['model_id']})")
            supporting_metrics.append(
                {
                    "label": f"{fc['horizon_days']}d ML Forecast",
                    "value": f"R$ {fc['total_predicted']:,.2f}" if "revenue" in fc["model_id"] else f"{int(round(fc['total_predicted'])):,}",
                    "delta": f"{fc['projected_change_pct']:+.2f}%",
                }
            )
            key_findings.append(
                f"ML Prediction ({fc['model_name']}, val WAPE {fc.get('val_metrics', {}).get('wape', '—')}%): "
                f"{fc['horizon_days']}-day forecast projects {fc['projected_change_pct']:+.2f}% vs prior period "
                f"(90% interval: {fc['total_lower_bound']:,.2f} to {fc['total_upper_bound']:,.2f})."
            )
            if fc.get("top_shap_drivers"):
                drivers = ", ".join(f"{d['label']} ({d['importance_pct']}%)" for d in fc["top_shap_drivers"][:3])
                key_findings.append(f"Top SHAP predictive drivers (associative): {drivers}.")

        if sql_res.get("status") == "success" and sql_res.get("rows"):
            data_sources.append(f"SQL ({sql_res.get('execution_engine', 'readonly')})")
            preview_row = sql_res["rows"][0]
            key_findings.append(f"SQL query returned {sql_res['row_count']} rows; top record: {preview_row}.")

        anomalies = anomaly_res.get("anomalies", [])
        if anomalies:
            data_sources.append("ml.anomalies")
            key_findings.append(
                f"Anomaly monitor flagged {len(anomalies)} events; most severe recent event: {anomalies[0]['metric_label']} on {anomalies[0]['metric_date']} ({anomalies[0]['percentage_deviation']:+.1f}%, {anomalies[0]['severity']})."
            )

        quality = anomaly_res.get("data_quality", {})
        if quality:
            key_findings.append(
                f"Data quality completeness: {quality.get('composite_score_pct')}% ({quality.get('missing_calendar_days', 0)} missing calendar days)."
            )

        # Synthesize crisp executive narrative (using Gemini if configured, else deterministic evidence synthesis)
        answer = self._synthesize_answer(state["question"], key_findings, supporting_metrics, recs)

        follow_ups = [
            "Which five product categories generated the highest revenue?",
            "What is the predicted revenue for the next 30 days?",
            "Why did delivery delays or cancellations spike in recent periods?",
        ]

        return {
            "final_response": {
                "answer": answer,
                "summary": key_findings[0] if key_findings else "Analysis completed using verified warehouse tools.",
                "key_findings": key_findings,
                "supporting_metrics": supporting_metrics,
                "chart_specification": validate_chart_specification(chart_spec),
                "recommendations": recs,
                "data_sources": sorted(set(data_sources)),
                "limitations": [
                    "Observed correlations and SHAP attributions do not establish causal proof.",
                    "Product cost / profit margins are unavailable in the Olist dataset.",
                ],
                "follow_up_questions": follow_ups,
                "execution_steps": state.get("steps_completed", []),
                "validated_sql": sql_res.get("sql") if sql_res.get("status") == "success" else None,
                "query_results": sql_res.get("rows", [])[:15] if sql_res.get("status") == "success" else [],
            }
        }

    def _synthesize_answer(
        self,
        question: str,
        findings: List[str],
        metrics: List[Dict[str, Any]],
        recs: List[Dict[str, Any]],
    ) -> str:
        global _SYNTH_LLM_COOLDOWN_UNTIL
        deterministic_text = " ".join(findings) if findings else "No verified records matched the requested criteria."
        api_key = self.settings.effective_gemini_key
        if not api_key or not findings or time.time() < _SYNTH_LLM_COOLDOWN_UNTIL:
            return deterministic_text

        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            from langchain_core.messages import HumanMessage, SystemMessage

            llm = ChatGoogleGenerativeAI(
                model=self.settings.LLM_MODEL,
                google_api_key=api_key,
                temperature=0.1,
                max_output_tokens=1024,
                thinking_budget=0,
                timeout=6,
                max_retries=0,
            )
            evidence_block = "\n".join(f"- {f}" for f in findings)
            metrics_block = "\n".join(f"- {m['label']}: {m['value']} ({m.get('delta', '')})" for m in metrics)
            rec_block = "\n".join(f"- [{r['priority']}] {r['recommended_action']}" for r in recs)
            prompt = (
                f"{SYSTEM_GROUNDING_POLICY}\n{COPILOT_SYNTHESIS_PROMPT}\n\n"
                f"User Question: {question}\n\n"
                f"Verified Findings:\n{evidence_block}\n\n"
                f"Supporting Metrics:\n{metrics_block}\n\n"
                f"Recommendations:\n{rec_block}"
            )
            resp = llm.invoke([SystemMessage(content=prompt), HumanMessage(content="Provide an executive, strictly evidence-grounded answer.")])
            raw_content = resp.content
            if isinstance(raw_content, list):
                content = "\n".join(
                    str(part.get("text", ""))
                    for part in raw_content
                    if isinstance(part, dict) and part.get("type") == "text"
                ).strip()
            else:
                content = str(raw_content).strip()
            if content:
                return content
        except Exception as exc:
            _SYNTH_LLM_COOLDOWN_UNTIL = time.time() + 60.0
            logger.info("Gemini synthesis fallback used (%s); cooling down 60s.", exc)

        return deterministic_text

    def _build_graph(self):
        workflow = StateGraph(AgentWorkflowState)
        workflow.add_node("guard_and_route", self._node_guard_and_route)
        workflow.add_node("execute_specialists", self._node_execute_specialists)
        workflow.add_node("synthesize", self._node_build_chart_and_synthesize)

        workflow.set_entry_point("guard_and_route")
        workflow.add_edge("guard_and_route", "execute_specialists")
        workflow.add_edge("execute_specialists", "synthesize")
        workflow.add_edge("synthesize", END)
        return workflow.compile()

    def invoke(
        self,
        question: str,
        user_id: str = "default_analyst",
        user_role: str = "analyst",
        conversation_context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        t0 = time.perf_counter()
        result_state = self.graph.invoke(
            {
                "question": question,
                "user_id": user_id,
                "user_role": user_role,
                "conversation_context": conversation_context or {},
            }
        )
        resp = result_state["final_response"]
        resp["latency_ms"] = round((time.perf_counter() - t0) * 1000.0, 2)
        resp["intent"] = result_state.get("intent", "blocked" if result_state.get("blocked") else "general")
        resp["blocked"] = bool(result_state.get("blocked", False))
        return resp
