"""Ingestion pipeline: load knowledge base documents, chunk, embed, upsert.

Also exposes `search`, a thin convenience wrapper used by the smoke-test
in scripts/ingest_knowledge_base.py today and by Phase 7's hybrid
retrieval and Phase 8's API later.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from backend.app.rag.chunking import Chunk, ChunkingConfig, chunk_document
from backend.app.rag.embeddings import BGEEmbedder
from backend.app.rag.knowledge_base import load_all_documents
from backend.app.rag.vector_store import ChromaVectorStore, VectorStore


def build_chunks(
    cases_dir: Path,
    policies_dir: Path,
    config: ChunkingConfig | None = None,
) -> list[Chunk]:
    """Load every knowledge base document and chunk it."""
    documents = load_all_documents(cases_dir, policies_dir)
    chunks: list[Chunk] = []
    for doc in documents:
        chunks.extend(chunk_document(doc, config))
    return chunks


def ingest(
    cases_dir: Path,
    policies_dir: Path,
    store: VectorStore,
    embedder: BGEEmbedder | None = None,
    chunking_config: ChunkingConfig | None = None,
) -> dict:
    """Chunk + embed + upsert the full knowledge base into `store`.

    Resets the store first so re-running ingestion after editing knowledge
    base documents doesn't leave stale chunks from deleted/renamed sections.
    """
    chunks = build_chunks(cases_dir, policies_dir, chunking_config)
    embedder = embedder or BGEEmbedder()

    texts = [c.text for c in chunks]
    embeddings = embedder.embed_texts(texts)

    store.reset()
    store.upsert(
        ids=[c.chunk_id for c in chunks],
        embeddings=embeddings,
        documents=texts,
        metadatas=[c.to_chroma_metadata() for c in chunks],
    )

    return {
        "n_chunks": len(chunks),
        "n_documents": len({c.document_id for c in chunks}),
        "embedding_dimension": embedder.dimension,
    }


def search(
    query: str,
    store: VectorStore,
    embedder: BGEEmbedder | None = None,
    top_k: int = 5,
    where: dict[str, Any] | None = None,
) -> list[dict]:
    """Embed a query and return the top_k nearest chunks from `store`."""
    embedder = embedder or BGEEmbedder()
    query_embedding = embedder.embed_query(query)
    return store.query(query_embedding, top_k=top_k, where=where)


def search_above_similarity(
    query: str,
    store: VectorStore,
    embedder: BGEEmbedder | None = None,
    top_k: int = 5,
    min_similarity: float = 0.35,
    where: dict[str, Any] | None = None,
) -> list[dict]:
    """Dense search filtered to a minimum cosine similarity (`1 - distance`).

    A `retrieve_fn` for `InvestigationCopilot` in the dense-only case: dense
    search always returns *nearest* neighbors even when nothing in the
    corpus is actually relevant, so the copilot's abstention contract
    (empty list = abstain) needs a caller-side relevance floor. See
    `backend.app.rag.copilot` for why this floor lives here rather than in
    the copilot itself.
    """
    hits = search(query, store=store, embedder=embedder, top_k=top_k, where=where)
    return [h for h in hits if (1 - h["distance"]) >= min_similarity]


def build_chroma_store(persist_dir: Path, collection_name: str) -> ChromaVectorStore:
    return ChromaVectorStore(persist_dir, collection_name=collection_name)
