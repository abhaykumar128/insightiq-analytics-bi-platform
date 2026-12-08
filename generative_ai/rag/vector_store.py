"""FAISS Vector Store with Metadata Persistence."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional
import faiss
import numpy as np

from generative_ai.config import get_ai_settings
from generative_ai.rag.embeddings import LocalDenseEmbedder


class FAISSVectorStore:
    """Manages FAISS cosine-similarity index and chunk metadata on disk."""

    def __init__(self, index_dir: Optional[Path] = None) -> None:
        settings = get_ai_settings()
        self.index_dir = index_dir or settings.VECTOR_INDEX_DIR
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self.index_file = self.index_dir / "knowledge.faiss"
        self.meta_file = self.index_dir / "chunks.json"
        self.embedder = LocalDenseEmbedder(dim=384)
        self.index: Optional[faiss.IndexFlatIP] = None
        self.chunks: List[Dict[str, Any]] = []

    def build(self, chunks: List[Dict[str, Any]]) -> int:
        texts = [c["text"] for c in chunks]
        vectors = self.embedder.embed_documents(texts)
        index = faiss.IndexFlatIP(vectors.shape[1])
        if len(vectors) > 0:
            index.add(vectors)
        self.index = index
        self.chunks = chunks

        faiss.write_index(index, str(self.index_file))
        with open(self.meta_file, "w", encoding="utf-8") as f:
            json.dump(chunks, f, indent=2)
        return len(chunks)

    def load(self) -> bool:
        if not self.index_file.exists() or not self.meta_file.exists():
            return False
        self.index = faiss.read_index(str(self.index_file))
        with open(self.meta_file, "r", encoding="utf-8") as f:
            self.chunks = json.load(f)
        return True

    def search(
        self,
        query: str,
        top_k: int = 5,
        category_filter: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        if self.index is None and not self.load():
            return []
        assert self.index is not None
        if len(self.chunks) == 0:
            return []

        q_vec = self.embedder.embed_query(query)
        fetch_k = min(len(self.chunks), max(top_k * 4, 20))
        scores, indices = self.index.search(q_vec, fetch_k)

        results: List[Dict[str, Any]] = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= len(self.chunks):
                continue
            chunk = self.chunks[idx]
            if category_filter and chunk["metadata"].get("category") != category_filter:
                continue
            results.append(
                {
                    "chunk_id": chunk["chunk_id"],
                    "text": chunk["text"],
                    "metadata": chunk["metadata"],
                    "similarity_score": round(float(score), 4),
                }
            )
            if len(results) >= top_k:
                break
        return results
