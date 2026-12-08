"""Deterministic Dataset Profiler reusing core statistics without LLM guessing."""

from __future__ import annotations

from typing import Any, Dict, List
import numpy as np
import pandas as pd


def profile_tabular_dataframe(df: pd.DataFrame) -> Dict[str, Any]:
    """Computes deterministic row/column statistics, outliers, candidate keys, date range, and correlations."""
    total_rows = int(len(df))
    total_cols = int(len(df.columns))
    duplicate_rows = int(df.duplicated().sum()) if total_rows > 0 else 0

    col_profiles: List[Dict[str, Any]] = []
    numeric_cols: List[str] = []
    categorical_cols: List[str] = []
    date_cols: List[str] = []
    candidate_pks: List[str] = []
    candidate_fks: List[str] = []
    date_range_info: Dict[str, Any] = {}

    for col in df.columns:
        cname = str(col)
        s = df[col]
        missing_count = int(s.isna().sum() + (s.astype(str).str.strip() == "").sum())
        missing_pct = round((missing_count / max(1, total_rows)) * 100.0, 2)
        non_null = s.dropna()
        non_null_str = non_null.astype(str).str.strip()
        non_null_str = non_null_str[non_null_str != ""]
        unique_count = int(non_null.nunique())
        samples = non_null_str.head(4).tolist()

        # Check date parseability
        is_date = False
        parsed_dt = None
        if pd.api.types.is_datetime64_any_dtype(s):
            is_date = True
            parsed_dt = s.dropna()
        elif s.dtype == object and any(k in cname.lower() for k in ("date", "time", "timestamp", "created", "updated", "month", "year")):
            cand = pd.to_datetime(non_null_str.head(500), errors="coerce")
            if cand.notna().mean() >= 0.75:
                is_date = True
                parsed_dt = pd.to_datetime(non_null_str, errors="coerce").dropna()

        # Check numeric
        is_numeric = pd.api.types.is_numeric_dtype(s) and not pd.api.types.is_bool_dtype(s)
        num_series = None
        if is_numeric:
            num_series = pd.to_numeric(s, errors="coerce").dropna()
        elif not is_date and s.dtype == object and len(non_null_str) > 0:
            cleaned = non_null_str.str.replace(r"[,$R\s]", "", regex=True)
            cand_num = pd.to_numeric(cleaned, errors="coerce")
            if cand_num.notna().mean() >= 0.85:
                is_numeric = True
                num_series = cand_num.dropna()

        stats: Dict[str, Any] = {}
        inferred_type = "text"
        if is_date and parsed_dt is not None and len(parsed_dt) > 0:
            inferred_type = "datetime"
            date_cols.append(cname)
            dmin = str(parsed_dt.min().date())
            dmax = str(parsed_dt.max().date())
            span_days = int((parsed_dt.max() - parsed_dt.min()).days)
            stats = {"min_date": dmin, "max_date": dmax, "span_days": span_days, "unique_dates": int(parsed_dt.dt.date.nunique())}
            if not date_range_info or span_days > date_range_info.get("span_days", -1):
                date_range_info = {"column": cname, **stats}
        elif is_numeric and num_series is not None and len(num_series) > 0:
            inferred_type = "numeric"
            numeric_cols.append(cname)
            q1, q3 = float(num_series.quantile(0.25)), float(num_series.quantile(0.75))
            iqr = q3 - q1
            outliers = int(((num_series < (q1 - 1.5 * iqr)) | (num_series > (q3 + 1.5 * iqr))).sum()) if iqr > 0 else 0
            stats = {
                "min": round(float(num_series.min()), 4),
                "max": round(float(num_series.max()), 4),
                "mean": round(float(num_series.mean()), 4),
                "median": round(float(num_series.median()), 4),
                "std": round(float(num_series.std(ddof=1)), 4) if len(num_series) > 1 else 0.0,
                "outlier_count": outliers,
            }
        else:
            if unique_count <= max(50, int(total_rows * 0.3)):
                inferred_type = "categorical"
                categorical_cols.append(cname)
                top_vals = non_null_str.value_counts().head(5).to_dict()
                stats = {"top_values": {str(k): int(v) for k, v in top_vals.items()}}
            else:
                inferred_type = "identifier_or_text"

        # Candidate PK / FK heuristics
        if total_rows > 0 and missing_count == 0 and unique_count == total_rows and ("id" in cname.lower() or "code" in cname.lower() or "key" in cname.lower()):
            candidate_pks.append(cname)
        elif ("_id" in cname.lower() or cname.lower().endswith("id")) and unique_count < total_rows:
            candidate_fks.append(cname)

        col_profiles.append(
            {
                "column_name": cname,
                "dtype": inferred_type,
                "raw_dtype": str(s.dtype),
                "missing_count": missing_count,
                "missing_pct": missing_pct,
                "unique_count": unique_count,
                "sample_values": samples,
                "stats": stats,
            }
        )

    # Top numerical correlations
    correlations: List[Dict[str, Any]] = []
    if len(numeric_cols) >= 2:
        num_df = df[numeric_cols].apply(pd.to_numeric, errors="coerce")
        corr_mat = num_df.corr()
        for i in range(len(numeric_cols)):
            for j in range(i + 1, len(numeric_cols)):
                c1, c2 = numeric_cols[i], numeric_cols[j]
                val = corr_mat.loc[c1, c2]
                if pd.notna(val) and abs(float(val)) >= 0.35:
                    correlations.append({"col_a": c1, "col_b": c2, "pearson_r": round(float(val), 4)})
        correlations.sort(key=lambda x: abs(x["pearson_r"]), reverse=True)

    avg_missing = round(float(np.mean([c["missing_pct"] for c in col_profiles])) if col_profiles else 0.0, 2)
    dup_penalty = min(20.0, (duplicate_rows / max(1, total_rows)) * 100.0)
    quality_score = round(max(0.0, 100.0 - avg_missing - dup_penalty), 2)

    return {
        "total_rows": total_rows,
        "total_columns": total_cols,
        "duplicate_rows": duplicate_rows,
        "avg_missing_pct": avg_missing,
        "data_quality_score": quality_score,
        "numeric_columns": numeric_cols,
        "categorical_columns": categorical_cols,
        "date_columns": date_cols,
        "candidate_primary_keys": candidate_pks,
        "candidate_foreign_keys": candidate_fks,
        "date_range": date_range_info,
        "top_correlations": correlations[:6],
        "columns": col_profiles,
    }
