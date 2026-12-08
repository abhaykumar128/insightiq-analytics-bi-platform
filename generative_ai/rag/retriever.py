"""Semantic Retriever with Optional Lexical Reranking."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from generative_ai.config import get_ai_settings
from generative_ai.rag.indexing import build_rag_index
from generative_ai.rag.vector_store import FAISSVectorStore


class KnowledgeRetriever:
    """Retrieves schema, KPI definitions, and domain docs from FAISS with lexical reranking."""

    def __init__(self) -> None:
        self.settings = get_ai_settings()
        self.store = FAISSVectorStore()
        if not self.store.load():
            build_rag_index()
            self.store.load()

    def retrieve(
        self,
        query: str,
        top_k: Optional[int] = None,
        category_filter: Optional[str] = None,
        rerank: bool = True,
    ) -> List[Dict[str, Any]]:
        k = top_k or self.settings.RAG_TOP_K
        candidates = self.store.search(query, top_k=k * 2 if rerank else k, category_filter=category_filter)
        if not rerank or not candidates:
            return candidates[:k]

        q_tokens = set(re.findall(r"[a-z0-9_]{3,}", query.lower()))
        for c in candidates:
            text_tokens = set(re.findall(r"[a-z0-9_]{3,}", c["text"].lower()))
            overlap = len(q_tokens & text_tokens) / max(1, len(q_tokens))
            c["rerank_score"] = round(0.70 * c["similarity_score"] + 0.30 * overlap, 4)

        candidates.sort(key=lambda x: x.get("rerank_score", x["similarity_score"]), reverse=True)
        return candidates[:k]
