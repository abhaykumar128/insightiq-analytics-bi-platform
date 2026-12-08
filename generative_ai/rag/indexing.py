"""RAG Index Builder."""

from __future__ import annotations

from generative_ai.rag.document_loader import load_and_chunk_knowledge_base
from generative_ai.rag.vector_store import FAISSVectorStore


def build_rag_index() -> int:
    """Loads documentation & schema files and indexes them into FAISS."""
    chunks = load_and_chunk_knowledge_base()
    store = FAISSVectorStore()
    return store.build(chunks)
