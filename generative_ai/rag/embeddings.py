"""Embedding Generator for RAG FAISS Indexing."""

from __future__ import annotations

from typing import List
import numpy as np
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.preprocessing import normalize


class LocalDenseEmbedder:
    """Fast, deterministic, zero-network L2-normalized dense embedder (384-dim)."""

    def __init__(self, dim: int = 384) -> None:
        self.dim = dim
        self.vectorizer = HashingVectorizer(
            n_features=dim,
            ngram_range=(1, 2),
            alternate_sign=False,
            norm=None,
            lowercase=True,
        )

    def embed_documents(self, texts: List[str]) -> np.ndarray:
        if not texts:
            return np.zeros((0, self.dim), dtype=np.float32)
        mat = self.vectorizer.transform(texts).toarray().astype(np.float32)
        return normalize(mat, norm="l2").astype(np.float32)

    def embed_query(self, query: str) -> np.ndarray:
        return self.embed_documents([query])
