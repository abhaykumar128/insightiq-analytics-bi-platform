"""Unstructured & Mixed Document Analyzer for PDF, DOCX, and TXT uploads."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional


def analyze_document(document_data: Dict[str, Any] | None, original_filename: str) -> Optional[Dict[str, Any]]:
    if not document_data:
        return None
    pages = document_data.get("pages", [])
    full_text = "\n".join(p.get("text", "") for p in pages)
    word_count = len(full_text.split())

    # Deterministic keyword / risk / metric extraction grounded in page text
    risk_keywords = ["risk", "delay", "decline", "loss", "shortage", "warning", "compliance", "audit", "error", "fraud", "breach"]
    found_risks: List[Dict[str, Any]] = []
    extracted_numbers: List[Dict[str, Any]] = []

    for p in pages:
        pno = p["page_number"]
        txt = p.get("text", "")
        for line in txt.splitlines():
            clean = line.strip()
            if not clean:
                continue
            low = clean.lower()
            if any(rk in low for rk in risk_keywords) and len(found_risks) < 8:
                found_risks.append({"page": pno, "excerpt": clean[:200]})
            if re.search(r"(\$|R\$|€|%|USD|BRL)\s?\d+|\d+(\.\d+)?%", clean) and len(extracted_numbers) < 10:
                extracted_numbers.append({"page": pno, "excerpt": clean[:180]})

    top_headings = [l.strip() for l in full_text.splitlines() if 4 <= len(l.strip()) <= 70][:6]

    return {
        "filename": original_filename,
        "page_count": document_data.get("page_count", len(pages)),
        "scanned_pages": document_data.get("scanned_pages", 0),
        "extracted_tables_count": document_data.get("extracted_tables_count", 0),
        "word_count": word_count,
        "key_sections": top_headings,
        "extracted_metrics": extracted_numbers,
        "identified_risks": found_risks,
        "limitations": document_data.get("limitations", []),
        "excerpt_preview": full_text[:600].strip(),
    }
