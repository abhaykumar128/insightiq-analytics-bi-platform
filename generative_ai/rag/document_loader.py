"""RAG Document Loader & Chunking for Schema, KPIs, ETL, Quality, and ML Docs."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List
from langchain_text_splitters import RecursiveCharacterTextSplitter

from generative_ai.config import get_ai_settings


def _infer_category(path: Path) -> str:
    p = str(path).lower()
    if "kpi" in p:
        return "kpi_definitions"
    if "ml_engine" in p or "008_" in p or "009_" in p:
        return "machine_learning"
    if "etl" in p or "quality" in p:
        return "etl_and_quality"
    if "database" in p or "003_" in p or "004_" in p or "007_" in p:
        return "database_schema"
    if "powerbi" in p:
        return "powerbi"
    return "general"


def load_and_chunk_knowledge_base() -> List[Dict[str, Any]]:
    """Loads project markdown and SQL schema files into versioned, metadata-tagged chunks."""
    settings = get_ai_settings()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.RAG_CHUNK_SIZE,
        chunk_overlap=settings.RAG_CHUNK_OVERLAP,
        separators=["\n## ", "\n### ", "\n-- ", "\n\n", "\n", " "],
    )

    candidate_files: List[Path] = []
    if settings.DOCS_DIR.exists():
        candidate_files.extend(sorted(settings.DOCS_DIR.rglob("*.md")))
    mig_dir = settings.DATABASE_DIR / "migrations"
    if mig_dir.exists():
        candidate_files.extend(sorted(mig_dir.glob("*.sql")))

    chunks: List[Dict[str, Any]] = []
    chunk_counter = 0

    for fpath in candidate_files:
        try:
            text = fpath.read_text(encoding="utf-8")
        except Exception:
            continue
        if not text.strip():
            continue

        rel_path = str(fpath.relative_to(settings.PROJECT_ROOT)).replace("\\", "/")
        category = _infer_category(fpath)
        splits = splitter.split_text(text)

        for idx, body in enumerate(splits):
            chunk_counter += 1
            chunks.append(
                {
                    "chunk_id": f"doc-{chunk_counter:04d}",
                    "text": body.strip(),
                    "metadata": {
                        "source": rel_path,
                        "category": category,
                        "chunk_index": idx,
                        "doc_version": settings.RAG_DOC_VERSION,
                    },
                }
            )

    return chunks
