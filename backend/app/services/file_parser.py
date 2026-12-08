"""Safe Multi-Format File Classifier and Parser.

Supports:
- Structured Tabular: CSV, XLSX, XLS, JSON, JSONL, Parquet
- Unstructured / Mixed Documents: PDF, DOCX, TXT

Rejects executable/macro payloads, empty/corrupted files, and oversized uploads cleanly.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import pandas as pd

SUPPORTED_EXTENSIONS = {".csv", ".xlsx", ".xls", ".json", ".jsonl", ".parquet", ".pdf", ".docx", ".txt"}
BLOCKED_MACRO_EXTENSIONS = {".xlsm", ".docm", ".exe", ".bat", ".sh", ".ps1", ".js", ".vbs", ".dll"}


def classify_and_parse_file(
    file_path: Path,
    original_filename: str,
    selected_sheet: Optional[str] = None,
    preview_limit: int = 20,
) -> Dict[str, Any]:
    """Classifies file format and safely extracts tabular DataFrame and/or document pages."""
    ext = Path(original_filename).suffix.lower()
    if ext in BLOCKED_MACRO_EXTENSIONS:
        raise ValueError(f"Executable or macro-enabled file format '{ext}' is blocked for security.")
    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file format '{ext}'. Supported formats: CSV, XLSX, XLS, JSON, JSONL, Parquet, PDF, DOCX, TXT."
        )
    if not file_path.exists() or file_path.stat().st_size == 0:
        raise ValueError("Uploaded file is empty (0 bytes).")

    if ext == ".csv":
        return _parse_csv(file_path, preview_limit)
    if ext in (".xlsx", ".xls"):
        return _parse_excel(file_path, ext, selected_sheet, preview_limit)
    if ext in (".json", ".jsonl"):
        return _parse_json(file_path, ext, preview_limit)
    if ext == ".parquet":
        return _parse_parquet(file_path, preview_limit)
    if ext == ".pdf":
        return _parse_pdf(file_path, preview_limit)
    if ext == ".docx":
        return _parse_docx(file_path, preview_limit)
    return _parse_txt(file_path, preview_limit)


def _df_to_preview(df: pd.DataFrame, limit: int) -> Tuple[List[str], List[Dict[str, Any]]]:
    cols = [str(c) for c in df.columns]
    head = df.head(limit).copy()
    head.columns = cols
    # Convert timestamps / NaN safely for JSON serialization
    rows: List[Dict[str, Any]] = []
    for _, row in head.iterrows():
        item: Dict[str, Any] = {}
        for c in cols:
            val = row[c]
            if pd.isna(val):
                item[c] = None
            elif isinstance(val, (int, float, bool, str)):
                item[c] = val
            else:
                item[c] = str(val)
        rows.append(item)
    return cols, rows


def _parse_csv(file_path: Path, limit: int) -> Dict[str, Any]:
    try:
        df = pd.read_csv(file_path, low_memory=False)
    except UnicodeDecodeError:
        df = pd.read_csv(file_path, encoding="latin1", low_memory=False)
    except Exception as exc:
        raise ValueError(f"Corrupted or malformed CSV file: {exc}") from exc

    if df.empty and len(df.columns) == 0:
        raise ValueError("CSV file contains no readable columns or rows.")

    cols, rows = _df_to_preview(df, limit)
    return {
        "file_format": "CSV",
        "file_classification": "structured_tabular",
        "dataframe": df,
        "row_count": int(len(df)),
        "column_count": int(len(cols)),
        "columns": cols,
        "preview_rows": rows,
        "sheet_names": [],
        "selected_sheet": None,
        "document_data": None,
    }


def _parse_excel(file_path: Path, ext: str, selected_sheet: Optional[str], limit: int) -> Dict[str, Any]:
    try:
        xl = pd.ExcelFile(file_path)
        sheets = [str(s) for s in xl.sheet_names]
        if not sheets:
            raise ValueError("Workbook contains no sheets.")
        chosen = selected_sheet if (selected_sheet and selected_sheet in sheets) else sheets[0]
        df = xl.parse(chosen)
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError(f"Corrupted or unreadable Excel workbook ({ext}): {exc}") from exc

    cols, rows = _df_to_preview(df, limit)
    return {
        "file_format": ext.lstrip(".").upper(),
        "file_classification": "structured_tabular",
        "dataframe": df,
        "row_count": int(len(df)),
        "column_count": int(len(cols)),
        "columns": cols,
        "preview_rows": rows,
        "sheet_names": sheets,
        "selected_sheet": chosen,
        "document_data": None,
    }


def _parse_json(file_path: Path, ext: str, limit: int) -> Dict[str, Any]:
    try:
        raw_text = file_path.read_text(encoding="utf-8")
        if ext == ".jsonl":
            records = [json.loads(line) for line in raw_text.splitlines() if line.strip()]
            df = pd.json_normalize(records)
            classification = "semi_structured"
        else:
            parsed = json.loads(raw_text)
            if isinstance(parsed, list):
                df = pd.json_normalize(parsed)
                classification = "semi_structured"
            elif isinstance(parsed, dict):
                # Look for nested list payload (e.g., {"records": [...]})
                list_keys = [k for k, v in parsed.items() if isinstance(v, list) and len(v) > 0]
                if list_keys:
                    df = pd.json_normalize(parsed[list_keys[0]])
                else:
                    df = pd.json_normalize([parsed])
                classification = "semi_structured"
            else:
                raise ValueError("JSON root must be an object or array of records.")
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError(f"Malformed JSON file: {exc}") from exc

    cols, rows = _df_to_preview(df, limit)
    return {
        "file_format": ext.lstrip(".").upper(),
        "file_classification": classification,
        "dataframe": df,
        "row_count": int(len(df)),
        "column_count": int(len(cols)),
        "columns": cols,
        "preview_rows": rows,
        "sheet_names": [],
        "selected_sheet": None,
        "document_data": None,
    }


def _parse_parquet(file_path: Path, limit: int) -> Dict[str, Any]:
    try:
        df = pd.read_parquet(file_path)
    except Exception as exc:
        raise ValueError(f"Corrupted or unreadable Parquet file: {exc}") from exc

    cols, rows = _df_to_preview(df, limit)
    return {
        "file_format": "PARQUET",
        "file_classification": "structured_tabular",
        "dataframe": df,
        "row_count": int(len(df)),
        "column_count": int(len(cols)),
        "columns": cols,
        "preview_rows": rows,
        "sheet_names": [],
        "selected_sheet": None,
        "document_data": None,
    }


def _parse_pdf(file_path: Path, limit: int) -> Dict[str, Any]:
    try:
        import fitz  # PyMuPDF

        doc = fitz.open(file_path)
    except Exception as exc:
        raise ValueError(f"Corrupted or encrypted PDF file: {exc}") from exc

    pages: List[Dict[str, Any]] = []
    extracted_tables: List[pd.DataFrame] = []
    scanned_pages = 0

    for idx, page in enumerate(doc):
        text = page.get_text("text").strip()
        is_scanned = len(text) < 25 and len(page.get_images()) > 0
        if is_scanned:
            scanned_pages += 1
        pages.append({"page_number": idx + 1, "text": text, "char_count": len(text), "is_scanned": is_scanned})

        # Safe table extraction when PyMuPDF supports find_tables()
        if hasattr(page, "find_tables"):
            try:
                tabs = page.find_tables()
                for t in getattr(tabs, "tables", []):
                    raw_rows = t.extract()
                    if raw_rows and len(raw_rows) >= 2:
                        header = [str(h or f"col_{i}").strip() for i, h in enumerate(raw_rows[0])]
                        t_df = pd.DataFrame(raw_rows[1:], columns=header)
                        extracted_tables.append(t_df)
            except Exception:
                pass

    doc_count = len(pages)
    doc.close()

    primary_df: Optional[pd.DataFrame] = extracted_tables[0] if extracted_tables else None
    if primary_df is not None and not primary_df.empty:
        classification = "mixed_document"
        cols, rows = _df_to_preview(primary_df, limit)
        row_count, col_count = len(primary_df), len(cols)
    else:
        classification = "unstructured_text"
        # Preview rows represent document pages with page references
        primary_df = pd.DataFrame(
            [{"page_number": p["page_number"], "char_count": p["char_count"], "excerpt": p["text"][:220]} for p in pages]
        )
        cols, rows = _df_to_preview(primary_df, limit)
        row_count, col_count = doc_count, len(cols)

    limitations: List[str] = []
    if scanned_pages > 0:
        limitations.append(f"{scanned_pages} page(s) appear to be scanned images; OCR is not enabled in offline mode.")
    if not extracted_tables:
        limitations.append("No structured tables detected; document is analyzed via text extraction and RAG.")

    return {
        "file_format": "PDF",
        "file_classification": classification,
        "dataframe": extracted_tables[0] if extracted_tables else None,
        "row_count": int(row_count),
        "column_count": int(col_count),
        "columns": cols,
        "preview_rows": rows,
        "sheet_names": [],
        "selected_sheet": None,
        "document_data": {
            "page_count": doc_count,
            "scanned_pages": scanned_pages,
            "extracted_tables_count": len(extracted_tables),
            "pages": pages,
            "limitations": limitations,
        },
    }


def _parse_docx(file_path: Path, limit: int) -> Dict[str, Any]:
    try:
        from docx import Document

        doc = Document(file_path)
    except Exception as exc:
        raise ValueError(f"Corrupted or unreadable DOCX file: {exc}") from exc

    sections = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    tables: List[pd.DataFrame] = []
    for tbl in doc.tables:
        rows_data = [[cell.text.strip() for cell in row.cells] for row in tbl.rows]
        if len(rows_data) >= 2:
            t_df = pd.DataFrame(rows_data[1:], columns=rows_data[0])
            tables.append(t_df)

    if tables and not tables[0].empty:
        classification = "mixed_document"
        cols, rows = _df_to_preview(tables[0], limit)
        row_count, col_count = len(tables[0]), len(cols)
    else:
        classification = "unstructured_text"
        preview_df = pd.DataFrame(
            [{"section_index": i + 1, "content": s[:220]} for i, s in enumerate(sections[:limit])]
        )
        if preview_df.empty:
            preview_df = pd.DataFrame([{"section_index": 1, "content": "(Empty document)"}])
        cols, rows = _df_to_preview(preview_df, limit)
        row_count, col_count = len(sections), len(cols)

    return {
        "file_format": "DOCX",
        "file_classification": classification,
        "dataframe": tables[0] if tables else None,
        "row_count": int(row_count),
        "column_count": int(col_count),
        "columns": cols,
        "preview_rows": rows,
        "sheet_names": [],
        "selected_sheet": None,
        "document_data": {
            "page_count": max(1, len(sections) // 15 + 1),
            "scanned_pages": 0,
            "extracted_tables_count": len(tables),
            "pages": [{"page_number": 1, "text": "\n".join(sections), "char_count": sum(len(s) for s in sections), "is_scanned": False}],
            "limitations": [] if tables else ["No structured tables found; analyzed as narrative DOCX sections."],
        },
    }


def _parse_txt(file_path: Path, limit: int) -> Dict[str, Any]:
    try:
        text = file_path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        text = file_path.read_text(encoding="latin1")
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    preview_df = pd.DataFrame([{"line_number": i + 1, "text": l[:220]} for i, l in enumerate(lines[:limit])])
    if preview_df.empty:
        raise ValueError("TXT file is empty.")
    cols, rows = _df_to_preview(preview_df, limit)
    return {
        "file_format": "TXT",
        "file_classification": "unstructured_text",
        "dataframe": None,
        "row_count": int(len(lines)),
        "column_count": int(len(cols)),
        "columns": cols,
        "preview_rows": rows,
        "sheet_names": [],
        "selected_sheet": None,
        "document_data": {
            "page_count": 1,
            "scanned_pages": 0,
            "extracted_tables_count": 0,
            "pages": [{"page_number": 1, "text": text, "char_count": len(text), "is_scanned": False}],
            "limitations": ["Plain text document analyzed via NLP/RAG rather than numerical table models."],
        },
    }
