"""Business Anomaly Detection & Automated Root-Factor Investigation."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List
import uuid
import pandas as pd

from machine_learning.anomaly_detection.isolation_forest import IsolationForestDetector
from machine_learning.anomaly_detection.statistical_baseline import RollingStatisticalDetector
from machine_learning.config import get_ml_settings
from machine_learning.data_access import WarehouseReader
from machine_learning.preprocessing import prepare_continuous_daily_series

MONITORED_METRICS: List[str] = [
    "total_revenue",
    "total_orders",
    "average_order_value",
    "cancellation_rate",
    "avg_delivery_days",
    "late_delivery_rate",
]

METRIC_LABELS: Dict[str, str] = {
    "total_revenue": "Daily Sales Revenue (BRL)",
    "total_orders": "Daily Order Volume",
    "average_order_value": "Average Order Value (BRL)",
    "cancellation_rate": "Order Cancellation Rate",
    "avg_delivery_days": "Average Delivery Transit Days",
    "late_delivery_rate": "Late Delivery SLA Rate",
}


def investigate_anomaly(
    anomaly: Dict[str, Any],
    daily_df: pd.DataFrame,
    cat_df: pd.DataFrame,
    reg_df: pd.DataFrame,
) -> Dict[str, Any]:
    """Performs automated dimensional decomposition for a detected business anomaly.

    Distinguishes clearly between observed statistical associations and confirmed causation.
    """
    metric_dt = pd.to_datetime(anomaly["metric_date"]).date()
    daily_work = daily_df.copy()
    daily_work["metric_date"] = pd.to_datetime(daily_work["metric_date"]).dt.date

    target_row = daily_work[daily_work["metric_date"] == metric_dt]
    baseline_window = daily_work[
        (daily_work["metric_date"] < metric_dt)
        & (daily_work["metric_date"] >= (pd.Timestamp(metric_dt) - pd.Timedelta(days=28)).date())
    ]

    contributing_factors: List[Dict[str, Any]] = []
    dimension_breakdowns: Dict[str, Any] = {}

    if not target_row.empty and not baseline_window.empty:
        tr = target_row.iloc[0]
        # 1. Decompose Order Volume vs AOV vs Cancellation vs Delivery
        for col, label in [
            ("total_orders", "Order Volume"),
            ("average_order_value", "Average Order Value"),
            ("cancellation_rate", "Cancellation Rate"),
            ("avg_delivery_days", "Delivery Transit Duration"),
            ("late_delivery_rate", "Late Delivery Rate"),
        ]:
            base_val = float(baseline_window[col].mean())
            obs_val = float(tr[col])
            pct_diff = ((obs_val - base_val) / base_val * 100.0) if abs(base_val) > 1e-9 else 0.0
            if abs(pct_diff) >= 5.0:
                contributing_factors.append(
                    {
                        "factor": label,
                        "metric_key": col,
                        "baseline_28d_avg": round(base_val, 3),
                        "observed_value": round(obs_val, 3),
                        "pct_change": round(pct_diff, 2),
                        "impact_score": round(abs(pct_diff), 2),
                    }
                )

    # 2. Category breakdown comparison
    if not cat_df.empty:
        cw = cat_df.copy()
        cw["metric_date"] = pd.to_datetime(cw["metric_date"]).dt.date
        c_day = cw[cw["metric_date"] == metric_dt]
        c_base = cw[
            (cw["metric_date"] < metric_dt)
            & (cw["metric_date"] >= (pd.Timestamp(metric_dt) - pd.Timedelta(days=28)).date())
        ]
        if not c_day.empty and not c_base.empty:
            base_cat = c_base.groupby("category_name")["revenue"].mean()
            cat_diffs = []
            for _, cr in c_day.iterrows():
                cname = cr["category_name"]
                bval = float(base_cat.get(cname, 0.0))
                oval = float(cr["revenue"])
                pdiff = ((oval - bval) / bval * 100.0) if bval > 1e-6 else 0.0
                cat_diffs.append({"category": cname, "observed": round(oval, 2), "baseline_avg": round(bval, 2), "pct_change": round(pdiff, 2)})
            cat_diffs.sort(key=lambda x: abs(x["pct_change"]), reverse=True)
            dimension_breakdowns["top_categories"] = cat_diffs[:5]

    # 3. Regional breakdown comparison
    if not reg_df.empty:
        rw = reg_df.copy()
        rw["metric_date"] = pd.to_datetime(rw["metric_date"]).dt.date
        r_day = rw[rw["metric_date"] == metric_dt]
        r_base = rw[
            (rw["metric_date"] < metric_dt)
            & (rw["metric_date"] >= (pd.Timestamp(metric_dt) - pd.Timedelta(days=28)).date())
        ]
        if not r_day.empty and not r_base.empty:
            base_reg = r_base.groupby("customer_state")["revenue"].mean()
            reg_diffs = []
            for _, rr in r_day.iterrows():
                st = rr["customer_state"]
                bval = float(base_reg.get(st, 0.0))
                oval = float(rr["revenue"])
                pdiff = ((oval - bval) / bval * 100.0) if bval > 1e-6 else 0.0
                reg_diffs.append({"state": st, "observed": round(oval, 2), "baseline_avg": round(bval, 2), "pct_change": round(pdiff, 2)})
            reg_diffs.sort(key=lambda x: abs(x["pct_change"]), reverse=True)
            dimension_breakdowns["top_regions"] = reg_diffs[:5]

    contributing_factors.sort(key=lambda x: x["impact_score"], reverse=True)

    # Data completeness check
    completeness = {
        "has_daily_record": not target_row.empty,
        "baseline_days_available": int(len(baseline_window)),
        "missing_source_data_suspected": target_row.empty or len(baseline_window) < 14,
    }

    top_factor_desc = (
        f"Primary co-moving factor: {contributing_factors[0]['factor']} ({contributing_factors[0]['pct_change']:+.1f}% vs 28d baseline)."
        if contributing_factors
        else "No single secondary KPI shifted more than 5%; check external calendar or campaign events."
    )

    summary = (
        f"{METRIC_LABELS.get(anomaly['affected_metric'], anomaly['affected_metric'])} deviated by "
        f"{anomaly['percentage_deviation']:+.1f}% on {anomaly['metric_date']} "
        f"(Observed: {anomaly['observed_value']:,.2f}, Expected Range: {anomaly['expected_min']:,.2f}–{anomaly['expected_max']:,.2f}). "
        f"{top_factor_desc}"
    )

    recommendations = [
        "Verify whether scheduled promotional campaigns or national retail holidays explain the volume shift.",
        "Audit carrier dispatch logs and seller SLA compliance for impacted states if delivery latency spiked.",
        "Confirm ETL ingestion row counts and rejected-record quarantine logs before escalating as a business incident.",
    ]

    return {
        "investigation_id": f"inv-{uuid.uuid4().hex[:10]}",
        "anomaly_id": anomaly["anomaly_id"],
        "summary": summary,
        "contributing_factors": contributing_factors,
        "dimension_breakdowns": dimension_breakdowns,
        "data_completeness_check": completeness,
        "recommended_actions": recommendations,
        "causal_disclaimer": (
            "This report ranks observed statistical associations and dimensional decompositions; "
            "it does not establish confirmed causal proof or imply fraud."
        ),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }


def detect_business_anomalies(limit: int = 25) -> Dict[str, Any]:
    """Runs statistical rolling Z-score + Isolation Forest and builds investigation reports."""
    settings = get_ml_settings()
    reader = WarehouseReader()
    raw_df, data_source = reader.load_daily_business_metrics()
    clean_df = prepare_continuous_daily_series(raw_df, date_col="metric_date")
    cat_df = reader.load_category_daily_metrics()
    reg_df = reader.load_regional_daily_metrics()

    # 1. Statistical Rolling Detector across key KPIs
    stat_detector = RollingStatisticalDetector(window=settings.ROLLING_WINDOW_DAYS)
    all_findings: List[Dict[str, Any]] = []
    for metric in MONITORED_METRICS:
        findings = stat_detector.detect_metric(
            clean_df,
            metric_col=metric,
            z_low=settings.ANOMALY_Z_LOW,
            z_medium=settings.ANOMALY_Z_MEDIUM,
            z_high=settings.ANOMALY_Z_HIGH,
            z_critical=settings.ANOMALY_Z_CRITICAL,
        )
        all_findings.extend(findings)

    # 2. Multivariate Isolation Forest cross-check
    if_det = IsolationForestDetector(contamination=settings.ISOLATION_FOREST_CONTAMINATION).fit(clean_df)
    if_scores = if_det.score(clean_df)
    if_map = {
        pd.Timestamp(r["metric_date"]).date().isoformat(): {
            "if_anomaly": bool(r["is_anomaly"]),
            "if_score": float(r["if_score"]),
        }
        for _, r in if_scores.iterrows()
    }

    # Sort by date desc & severity rank
    sev_rank = {"Critical": 4, "High": 3, "Medium": 2, "Low": 1}
    all_findings.sort(key=lambda x: (sev_rank.get(x["severity"], 0), x["metric_date"]), reverse=True)
    selected = all_findings[:limit]

    anomalies_out: List[Dict[str, Any]] = []
    investigations_out: Dict[str, Dict[str, Any]] = {}
    now_iso = datetime.now(timezone.utc).isoformat()

    for f in selected:
        anom_id = f"anom-{f['metric_date'].replace('-', '')}-{f['affected_metric'][:6]}"
        if_meta = if_map.get(f["metric_date"], {"if_anomaly": False, "if_score": 0.0})

        record = {
            "anomaly_id": anom_id,
            "detection_timestamp": now_iso,
            "metric_date": f["metric_date"],
            "affected_metric": f["affected_metric"],
            "metric_label": METRIC_LABELS.get(f["affected_metric"], f["affected_metric"]),
            "observed_value": f["observed_value"],
            "expected_min": f["expected_min"],
            "expected_max": f["expected_max"],
            "percentage_deviation": f["percentage_deviation"],
            "anomaly_score": f["anomaly_score"],
            "severity": f["severity"],
            "affected_category": "All Categories" if f["affected_metric"] != "avg_delivery_days" else "Logistics / Carrier",
            "affected_region": "BR-National",
            "affected_seller": None,
            "detection_method": "rolling_zscore + isolation_forest" if if_meta["if_anomaly"] else "rolling_zscore",
            "supporting_evidence": {
                "direction": f["direction"],
                "expected_mean": f["expected_mean"],
                "isolation_forest_flagged": if_meta["if_anomaly"],
                "isolation_forest_score": if_meta["if_score"],
            },
            "investigation_status": "investigated",
        }
        anomalies_out.append(record)
        investigations_out[anom_id] = investigate_anomaly(record, clean_df, cat_df, reg_df)

    return {
        "data_source": data_source,
        "detected_at": now_iso,
        "total_anomalies": len(anomalies_out),
        "severity_counts": {
            "Critical": sum(1 for a in anomalies_out if a["severity"] == "Critical"),
            "High": sum(1 for a in anomalies_out if a["severity"] == "High"),
            "Medium": sum(1 for a in anomalies_out if a["severity"] == "Medium"),
            "Low": sum(1 for a in anomalies_out if a["severity"] == "Low"),
        },
        "anomalies": anomalies_out,
        "investigations": investigations_out,
    }
