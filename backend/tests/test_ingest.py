"""Integration tests for the chunk -> embed -> upsert -> search pipeline.

Uses the real BGE embedder (shared across tests via a module-scoped
fixture, since loading the model is the expensive part) against a small
temp copy of a few real knowledge base documents, so these tests exercise
the actual retrieval path rather than mocking it away.
"""

import shutil

import pytest

from backend.app.core.config import get_settings
from backend.app.rag.embeddings import BGEEmbedder
from backend.app.rag.ingest import build_chunks, ingest, search
from backend.app.rag.vector_store import ChromaVectorStore

pytestmark = pytest.mark.integration


@pytest.fixture(scope="module")
def embedder():
    return BGEEmbedder()


@pytest.fixture(scope="module")
def small_kb(tmp_path_factory):
    """Copy a handful of real cases + all real policies into an isolated temp KB."""
    settings = get_settings()
    root = tmp_path_factory.mktemp("small_kb")
    cases_dir = root / "cases"
    policies_dir = root / "policies"
    cases_dir.mkdir()
    policies_dir.mkdir()

    case_files = sorted(settings.kb_cases_dir.glob("*.md"))[:10]
    assert case_files, "run scripts/build_knowledge_base.py before running these tests"
    for f in case_files:
        shutil.copy(f, cases_dir / f.name)

    policy_files = sorted(settings.kb_policies_dir.glob("*.md"))
    for f in policy_files:
        shutil.copy(f, policies_dir / f.name)

    return cases_dir, policies_dir


@pytest.fixture(scope="module")
def ingested_store(tmp_path_factory, small_kb, embedder):
    cases_dir, policies_dir = small_kb
    persist_dir = tmp_path_factory.mktemp("chroma_store")
    store = ChromaVectorStore(persist_dir, collection_name="test_ingest")
    ingest(cases_dir, policies_dir, store=store, embedder=embedder)
    return store


def test_build_chunks_produces_chunks_from_all_documents(small_kb):
    cases_dir, policies_dir = small_kb
    chunks = build_chunks(cases_dir, policies_dir)
    doc_ids = {c.document_id for c in chunks}
    assert len(doc_ids) == 10 + 9  # 10 sampled cases + all 9 policies
    assert len(chunks) > len(doc_ids)  # every doc splits into at least one chunk


def test_ingest_populates_store(ingested_store):
    assert ingested_store.count() > 0


def test_search_returns_relevant_chargeback_policy_for_dispute_query(ingested_store, embedder):
    hits = search(
        "how many days to issue provisional credit for a disputed transaction",
        store=ingested_store,
        embedder=embedder,
        top_k=3,
    )
    assert len(hits) > 0
    top_doc_ids = {h["metadata"]["document_id"] for h in hits}
    assert "SOP-005" in top_doc_ids or "SOP-008" in top_doc_ids


def test_search_can_filter_by_metadata(ingested_store, embedder):
    hits = search(
        "fraud investigation",
        store=ingested_store,
        embedder=embedder,
        top_k=5,
        where={"type": "policy"},
    )
    assert len(hits) > 0
    assert all(h["metadata"]["type"] == "policy" for h in hits)


def test_search_similarity_scores_are_ordered_descending(ingested_store, embedder):
    hits = search("account takeover credential compromise", store=ingested_store, embedder=embedder, top_k=5)
    distances = [h["distance"] for h in hits]
    assert distances == sorted(distances)
