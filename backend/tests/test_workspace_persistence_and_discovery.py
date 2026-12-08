"""Comprehensive Automated Tests for Persistent Workspace, Multi-Format Parsing, AI Data Discovery, & Copilot Dataset Grounding."""

from __future__ import annotations

import io
import json
import sys
from pathlib import Path
from typing import Dict

import docx
import fitz
import pandas as pd
import pytest
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BACKEND_DIR.parent
for p in (str(BACKEND_DIR), str(PROJECT_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from app.api.routes import ai as ai_route
from app.api.routes import datasets as datasets_route
from app.api.routes import workspace as workspace_route
from app.main import app
from app.repositories.workspace_repository import WorkspaceRepository
from app.services.dataset_service import DatasetService


@pytest.fixture()
def isolated_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Creates an isolated SQLite DB + persistent upload storage dir for tests."""
    db_path = tmp_path / "workspace_registry.db"
    uploads_root = tmp_path / "workspaces"
    uploads_root.mkdir(parents=True, exist_ok=True)

    repo = WorkspaceRepository(db_path=db_path)
    repo.uploads_root = uploads_root
    svc = DatasetService(repo=repo, raw_dir=tmp_path / "raw")

    monkeypatch.setattr(datasets_route, "dataset_service", svc)
    monkeypatch.setattr(workspace_route, "repo", repo)
    monkeypatch.setattr(workspace_route, "dataset_service", svc)
    monkeypatch.setattr(ai_route.ai_service, "workspace_repo", repo)

    return {
        "client": TestClient(app),
        "db_path": db_path,
        "uploads_root": uploads_root,
        "repo": repo,
        "svc": svc,
    }


def _make_sales_csv() -> bytes:
    rows = []
    for i in range(45):
        day = f"2024-01-{(i % 28) + 1:02d}"
        cat = ["Electronics", "Furniture", "Office", "Fashion"][i % 4]
        region = ["North", "South", "West"][i % 3]
        rows.append(
            {
                "order_id": f"ORD-{1000 + i}",
                "order_date": day,
                "category": cat,
                "region": region,
                "customer_id": f"CUST-{(i % 15) + 1}",
                "revenue": round(120.5 + i * 11.25, 2),
                "units_sold": (i % 5) + 1,
            }
        )
    return pd.DataFrame(rows).to_csv(index=False).encode("utf-8")


def _make_banking_fraud_csv() -> bytes:
    rows = []
    for i in range(40):
        rows.append(
            {
                "transaction_id": f"TX-{5000 + i}",
                "transaction_date": f"2024-02-{(i % 28) + 1:02d}",
                "account_id": f"ACC-{(i % 12) + 1}",
                "merchant_category": ["Wire", "POS", "ATM", "Online"][i % 4],
                "transaction_amount": round(45.0 + (i * 88.5), 2),
                "is_fraud": 1 if i % 7 == 0 else 0,
            }
        )
    return pd.DataFrame(rows).to_csv(index=False).encode("utf-8")


def _make_hr_csv() -> bytes:
    rows = []
    for i in range(36):
        rows.append(
            {
                "employee_id": f"EMP-{100 + i}",
                "department": ["Engineering", "Sales", "Support", "Finance"][i % 4],
                "monthly_salary": 4200 + (i % 6) * 650,
                "tenure_years": round(0.5 + (i % 10) * 0.8, 1),
                "attrition": "Yes" if i % 5 == 0 else "No",
            }
        )
    return pd.DataFrame(rows).to_csv(index=False).encode("utf-8")


def _make_multisheet_xlsx() -> bytes:
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        pd.DataFrame(
            [
                {"invoice_date": "2024-03-01", "product": "Laptop", "sales_amount": 1500.0},
                {"invoice_date": "2024-03-02", "product": "Monitor", "sales_amount": 420.0},
                {"invoice_date": "2024-03-03", "product": "Keyboard", "sales_amount": 110.0},
            ]
        ).to_excel(writer, sheet_name="Summary", index=False)
        pd.DataFrame(
            [
                {"expense_date": "2024-03-01", "department": "Cloud", "cost": 890.0},
                {"expense_date": "2024-03-05", "department": "Marketing", "cost": 1240.0},
            ]
        ).to_excel(writer, sheet_name="Expenses", index=False)
    return buf.getvalue()


def _make_pdf_bytes(text_pages: list[str]) -> bytes:
    doc = fitz.open()
    for content in text_pages:
        page = doc.new_page()
        page.insert_text((72, 72), content)
    raw = doc.tobytes()
    doc.close()
    return raw


def _make_docx_bytes() -> bytes:
    document = docx.Document()
    document.add_heading("Q3 Strategic Revenue Review", level=1)
    document.add_paragraph(
        "Enterprise software subscriptions grew 24% year-over-year reaching $4.8M ARR. "
        "Net retention improved to 114% across North America."
    )
    table = document.add_table(rows=3, cols=2)
    table.rows[0].cells[0].text = "Region"
    table.rows[0].cells[1].text = "Revenue"
    table.rows[1].cells[0].text = "North America"
    table.rows[1].cells[1].text = "$3,100,000"
    table.rows[2].cells[0].text = "EMEA"
    table.rows[2].cells[1].text = "$1,700,000"
    buf = io.BytesIO()
    document.save(buf)
    return buf.getvalue()


def test_sales_csv_upload_discovery_and_restart_persistence(isolated_env):
    client: TestClient = isolated_env["client"]
    res = client.post(
        "/api/v1/datasets/upload",
        files={"file": ("quarterly_sales.csv", _make_sales_csv(), "text/csv")},
    )
    assert res.status_code == 201, res.text
    payload = res.json()
    assert payload["duplicate_detected"] is False
    ds = payload["dataset"]
    ds_id = ds["dataset_id"]
    assert ds["row_count"] == 45
    assert ds["column_count"] == 7
    assert ds["exists_on_disk"] is True
    assert ds["ai_analysis_status"] == "completed"
    assert payload["discovery"]["domain_analysis"]["detected_domain"] in {"ecommerce", "retail"}
    assert len(payload["discovery"]["roadmap_steps"]) >= 4
    assert len(payload["discovery"]["chart_recommendations"]) >= 1

    # Simulate backend restart by instantiating a brand new Repository & Service pointing at same DB/storage
    fresh_repo = WorkspaceRepository(db_path=isolated_env["db_path"])
    fresh_repo.uploads_root = isolated_env["uploads_root"]
    fresh_svc = DatasetService(repo=fresh_repo)

    reloaded_list = fresh_svc.list_datasets()
    assert len(reloaded_list) == 1
    assert reloaded_list[0]["dataset_id"] == ds_id
    assert reloaded_list[0]["exists_on_disk"] is True
    reloaded_disc = fresh_svc.get_discovery(ds_id, "default_workspace", "default_analyst")
    assert reloaded_disc["discovery"]["profile"]["total_rows"] == 45
    assert fresh_repo.list_roadmaps("default_workspace", "default_analyst")[0]["dataset_id"] == ds_id


def test_banking_and_hr_domain_classification_and_ml_targets(isolated_env):
    client: TestClient = isolated_env["client"]

    # Banking CSV with fraud target
    bank_res = client.post(
        "/api/v1/datasets/upload",
        files={"file": ("card_transactions.csv", _make_banking_fraud_csv(), "text/csv")},
    )
    assert bank_res.status_code == 201
    bank_disc = bank_res.json()["discovery"]
    assert bank_disc["domain_analysis"]["detected_domain"] == "banking"
    ml_fams = {m["task_family"]: m for m in bank_disc["ml_recommendations"]}
    assert ml_fams["Classification"]["candidate_target"] == "is_fraud"
    assert ml_fams["Classification"]["readiness_status"] == "Ready to use"

    # HR CSV
    hr_res = client.post(
        "/api/v1/datasets/upload",
        files={"file": ("workforce_hr.csv", _make_hr_csv(), "text/csv")},
    )
    assert hr_res.status_code == 201
    hr_disc = hr_res.json()["discovery"]
    assert hr_disc["domain_analysis"]["detected_domain"] == "human_resources"


def test_no_date_column_and_missing_values_prevent_fake_forecasting(isolated_env):
    client: TestClient = isolated_env["client"]
    no_date_csv = pd.DataFrame(
        [
            {"customer": "A", "segment": "SMB", "spend": 100.0},
            {"customer": "B", "segment": None, "spend": 250.0},
            {"customer": "C", "segment": "Enterprise", "spend": None},
            {"customer": "D", "segment": "SMB", "spend": 180.0},
        ]
    ).to_csv(index=False).encode("utf-8")

    res = client.post(
        "/api/v1/datasets/upload",
        files={"file": ("customers_no_dates.csv", no_date_csv, "text/csv")},
    )
    assert res.status_code == 201
    disc = res.json()["discovery"]
    assert disc["capabilities"]["supports_time_series"] is False
    assert disc["capabilities"]["supports_forecasting"] is False
    assert disc["profile"]["avg_missing_pct"] > 0
    forecast_uc = next((u for u in disc["use_cases"] if "forecast" in u["use_case_id"]), None)
    if forecast_uc:
        assert forecast_uc["readiness_status"] != "ready"


def test_multisheet_xlsx_and_json_support(isolated_env):
    client: TestClient = isolated_env["client"]

    xlsx_res = client.post(
        "/api/v1/datasets/upload",
        files={"file": ("finance_pack.xlsx", _make_multisheet_xlsx(), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")},
    )
    assert xlsx_res.status_code == 201
    ds = xlsx_res.json()["dataset"]
    assert ds["sheet_names"] == ["Summary", "Expenses"]
    assert ds["selected_sheet"] == "Summary"
    assert ds["row_count"] == 3

    # Switch active sheet via PATCH
    patch_res = client.patch(f"/api/v1/datasets/{ds['dataset_id']}", json={"selected_sheet": "Expenses"})
    assert patch_res.status_code == 200
    assert patch_res.json()["row_count"] == 2

    # JSON upload
    json_bytes = json.dumps([{"city": "NYC", "sales": 400}, {"city": "LA", "sales": 320}]).encode("utf-8")
    j_res = client.post(
        "/api/v1/datasets/upload",
        files={"file": ("regional_sales.json", json_bytes, "application/json")},
    )
    assert j_res.status_code == 201
    assert j_res.json()["dataset"]["row_count"] == 2
    assert j_res.json()["dataset"]["file_format"] == "JSON"


def test_pdf_and_docx_document_analysis_and_no_tabular_forecasting(isolated_env):
    client: TestClient = isolated_env["client"]

    pdf_bytes = _make_pdf_bytes(
        [
            "Annual Risk Audit Report 2024. Total credit exposure declined by 8.2% while liquidity coverage remained 138%.",
            "Recommendation: automate weekly reconciliation checks across regional clearing branches.",
        ]
    )
    pdf_res = client.post(
        "/api/v1/datasets/upload",
        files={"file": ("risk_audit.pdf", pdf_bytes, "application/pdf")},
    )
    assert pdf_res.status_code == 201
    p_payload = pdf_res.json()
    assert p_payload["dataset"]["file_classification"] in {"unstructured_text", "mixed_document"}
    assert p_payload["discovery"]["document_analysis"]["page_count"] == 2
    # Pure document should never claim time-series ML forecasting is ready
    ml_fams = {m["task_family"]: m for m in p_payload["discovery"]["ml_recommendations"]}
    assert "Forecasting" not in ml_fams
    assert "Natural Language Processing" in ml_fams

    docx_res = client.post(
        "/api/v1/datasets/upload",
        files={"file": ("exec_review.docx", _make_docx_bytes(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    )
    assert docx_res.status_code == 201
    d_payload = docx_res.json()
    doc_analysis = d_payload["discovery"]["document_analysis"]
    assert "4.8M ARR" in doc_analysis["excerpt_preview"] or "Strategic Revenue" in " ".join(doc_analysis["key_sections"])


def test_duplicate_detection_versioning_workspace_isolation_and_error_handling(isolated_env):
    client: TestClient = isolated_env["client"]
    csv_bytes = _make_sales_csv()
    headers_alice: Dict[str, str] = {"x-user-id": "alice", "x-workspace-id": "ws_alpha"}
    headers_bob: Dict[str, str] = {"x-user-id": "bob", "x-workspace-id": "ws_beta"}

    # Upload by Alice
    up1 = client.post("/api/v1/datasets/upload", headers=headers_alice, files={"file": ("sales.csv", csv_bytes, "text/csv")})
    assert up1.status_code == 201
    alice_id = up1.json()["dataset"]["dataset_id"]

    # Duplicate upload with prompt strategy
    dup = client.post("/api/v1/datasets/upload?conflict_strategy=prompt", headers=headers_alice, files={"file": ("sales.csv", csv_bytes, "text/csv")})
    assert dup.status_code == 201
    assert dup.json()["duplicate_detected"] is True
    assert dup.json()["existing_dataset"]["dataset_id"] == alice_id

    # Duplicate upload with new_version strategy
    ver2 = client.post("/api/v1/datasets/upload?conflict_strategy=new_version", headers=headers_alice, files={"file": ("sales.csv", csv_bytes, "text/csv")})
    assert ver2.status_code == 201
    assert ver2.json()["duplicate_detected"] is False
    assert ver2.json()["dataset"]["dataset_version"] == 2
    assert ver2.json()["dataset"]["parent_dataset_id"] == alice_id

    # Bob cannot see or read Alice's dataset
    assert client.get("/api/v1/datasets", headers=headers_bob).json() == []
    assert client.get(f"/api/v1/datasets/{alice_id}", headers=headers_bob).status_code == 404

    # Workspace init restores Alice's datasets & onboarding state
    ws_init = client.get("/api/v1/workspace/init", headers=headers_alice)
    assert ws_init.status_code == 200
    assert len(ws_init.json()["datasets"]) == 2

    # Archive -> Restore -> Permanent Delete
    assert client.post(f"/api/v1/datasets/{alice_id}/archive", headers=headers_alice).status_code == 200
    assert len(client.get("/api/v1/datasets", headers=headers_alice).json()) == 1
    assert len(client.get("/api/v1/datasets?only_archived=true", headers=headers_alice).json()) == 1
    assert client.post(f"/api/v1/datasets/{alice_id}/restore", headers=headers_alice).status_code == 200
    assert len(client.get("/api/v1/datasets", headers=headers_alice).json()) == 2
    assert client.delete(f"/api/v1/datasets/{alice_id}", headers=headers_alice).status_code == 200
    assert client.get(f"/api/v1/datasets/{alice_id}", headers=headers_alice).status_code == 404

    # Error handling: 0-byte, unsupported .exe, corrupted .xlsx
    empty_res = client.post("/api/v1/datasets/upload", files={"file": ("empty.csv", b"", "text/csv")})
    assert empty_res.status_code >= 400
    exe_res = client.post("/api/v1/datasets/upload", files={"file": ("malware.exe", b"MZ12345", "application/octet-stream")})
    assert exe_res.status_code >= 400
    bad_xlsx = client.post("/api/v1/datasets/upload", files={"file": ("broken.xlsx", b"not-a-zip-archive", "application/vnd.ms-excel")})
    assert bad_xlsx.status_code >= 400


def test_copilot_queries_active_uploaded_csv_and_pdf(isolated_env):
    client: TestClient = isolated_env["client"]

    # Upload structured CSV and query via Copilot endpoint with dataset_id
    csv_up = client.post(
        "/api/v1/datasets/upload",
        files={"file": ("store_sales.csv", _make_sales_csv(), "text/csv")},
    )
    csv_id = csv_up.json()["dataset"]["dataset_id"]

    chat_csv = client.post(
        "/api/v1/ai/chat",
        json={"question": "Summarize the top categories and total revenue in this uploaded dataset.", "dataset_id": csv_id},
    )
    assert chat_csv.status_code == 200, chat_csv.text
    csv_body = chat_csv.json()
    assert csv_body["answer"]
    assert csv_body["blocked"] is False
    assert len(csv_body["data_sources"]) >= 1

    # Upload PDF document and query via Copilot
    pdf_up = client.post(
        "/api/v1/datasets/upload",
        files={"file": ("policy_brief.pdf", _make_pdf_bytes(["Quarterly Cybersecurity Policy: MFA is mandatory for all cloud databases."]), "application/pdf")},
    )
    pdf_id = pdf_up.json()["dataset"]["dataset_id"]
    chat_pdf = client.post(
        "/api/v1/ai/chat",
        json={"question": "What does the uploaded document say about MFA?", "dataset_id": pdf_id},
    )
    assert chat_pdf.status_code == 200, chat_pdf.text
    pdf_body = chat_pdf.json()
    assert "MFA" in pdf_body["answer"] or "policy_brief.pdf" in " ".join(pdf_body.get("data_sources", []))
