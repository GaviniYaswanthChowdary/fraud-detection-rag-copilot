import shutil

import numpy as np
import pytest

from backend.app.core.config import get_settings
from backend.app.rag.bm25_search import build_bm25_index
from backend.app.rag.embeddings import BGEEmbedder
from backend.app.rag.hybrid_retrieval import CrossEncoderReranker, HybridRetriever, reciprocal_rank_fusion
from backend.app.rag.ingest import ingest
from backend.app.rag.vector_store import ChromaVectorStore, VectorStore


def test_rrf_basic_scoring_matches_formula():
    rankings = [["a", "b", "c"]]
    scores = reciprocal_rank_fusion(rankings, k=60)
    assert scores["a"] == pytest.approx(1 / 61)
    assert scores["b"] == pytest.approx(1 / 62)
    assert scores["c"] == pytest.approx(1 / 63)


def test_rrf_item_in_both_rankings_scores_higher_than_single_ranking_item():
    dense = ["x", "y", "z"]
    bm25 = ["z", "w", "v"]
    scores = reciprocal_rank_fusion([dense, bm25], k=60)
    # "z" appears in both rankings; "x" (dense-only, rank 1) does not.
    assert scores["z"] > scores["x"]


def test_rrf_top1_in_one_list_can_lose_to_consistent_middling_item():
    # An item ranked #1 in one list but absent from the other can still be
    # outscored by an item ranked reasonably in both -- this is the core
    # value of fusing two retrievers instead of trusting either alone.
    dense = ["only_in_dense", "shared"]
    bm25 = ["shared", "only_in_bm25"]
    scores = reciprocal_rank_fusion([dense, bm25], k=60)
    assert scores["shared"] > scores["only_in_dense"]
    assert scores["shared"] > scores["only_in_bm25"]


def test_rrf_empty_rankings_produce_empty_scores():
    assert reciprocal_rank_fusion([[], []]) == {}


class _StubReranker:
    """Bypasses the real cross-encoder model so fusion-logic tests stay fast."""

    def rerank(self, query, candidates):
        return sorted(candidates, key=lambda c: c["chunk_id"])


class _FakeVectorStore(VectorStore):
    def __init__(self, hits: list[dict]):
        self._hits = hits

    def upsert(self, ids, embeddings, documents, metadatas):
        raise NotImplementedError

    def query(self, query_embedding, top_k=5, where=None):
        return self._hits[:top_k]

    def count(self):
        return len(self._hits)

    def reset(self):
        self._hits = []


class _FakeBM25Index:
    def __init__(self, hits: list[dict]):
        self._hits = hits

    def search(self, query, top_k=10, where=None):
        return self._hits[:top_k]


class _FakeEmbedder:
    def embed_query(self, text):
        return np.zeros(3)


def _hit(chunk_id: str) -> dict:
    return {"chunk_id": chunk_id, "text": f"text for {chunk_id}", "metadata": {"document_id": chunk_id}, "distance": 0.1}


def test_hybrid_retriever_merges_dense_and_bm25_candidates():
    dense_hits = [_hit("a"), _hit("b")]
    bm25_hits = [_hit("b"), _hit("c")]

    retriever = HybridRetriever(
        vector_store=_FakeVectorStore(dense_hits),
        bm25_index=_FakeBM25Index(bm25_hits),
        embedder=_FakeEmbedder(),
        reranker=_StubReranker(),
        fusion_candidates=10,
    )
    results = retriever.retrieve("some query", top_k=10)
    result_ids = {r["chunk_id"] for r in results}
    assert result_ids == {"a", "b", "c"}


def test_hybrid_retriever_respects_top_k():
    dense_hits = [_hit("a"), _hit("b"), _hit("c")]
    retriever = HybridRetriever(
        vector_store=_FakeVectorStore(dense_hits),
        bm25_index=_FakeBM25Index([]),
        embedder=_FakeEmbedder(),
        reranker=_StubReranker(),
    )
    results = retriever.retrieve("query", top_k=2)
    assert len(results) == 2


# --- Integration test using real embedder + real cross-encoder + real KB subset ---


@pytest.fixture(scope="module")
def real_hybrid_setup(tmp_path_factory):
    settings = get_settings()
    root = tmp_path_factory.mktemp("hybrid_kb")
    cases_dir = root / "cases"
    policies_dir = root / "policies"
    cases_dir.mkdir()
    policies_dir.mkdir()

    for f in sorted(settings.kb_cases_dir.glob("*.md"))[:8]:
        shutil.copy(f, cases_dir / f.name)
    for f in sorted(settings.kb_policies_dir.glob("*.md")):
        shutil.copy(f, policies_dir / f.name)

    embedder = BGEEmbedder()
    persist_dir = tmp_path_factory.mktemp("hybrid_chroma")
    store = ChromaVectorStore(persist_dir, collection_name="test_hybrid")
    ingest(cases_dir, policies_dir, store=store, embedder=embedder)
    bm25_index = build_bm25_index(cases_dir, policies_dir)

    retriever = HybridRetriever(
        vector_store=store,
        bm25_index=bm25_index,
        embedder=embedder,
        reranker=CrossEncoderReranker(),
    )
    return retriever


@pytest.mark.integration
def test_hybrid_retrieval_surfaces_exact_sop_id_match(real_hybrid_setup):
    """A query mentioning SOP-005 by name should retrieve SOP-005 content,
    the exact case BM25 exists to strengthen over pure dense retrieval."""
    results = real_hybrid_setup.retrieve("What does SOP-005 say about chargebacks?", top_k=3)
    doc_ids = [r["metadata"]["document_id"] for r in results]
    assert "SOP-005" in doc_ids


@pytest.mark.integration
def test_hybrid_retrieval_results_have_rerank_scores_descending(real_hybrid_setup):
    results = real_hybrid_setup.retrieve("account takeover credential compromise", top_k=5)
    scores = [r["rerank_score"] for r in results]
    assert scores == sorted(scores, reverse=True)


@pytest.mark.integration
def test_min_rerank_score_filters_out_irrelevant_results(real_hybrid_setup):
    retriever = HybridRetriever(
        vector_store=real_hybrid_setup.vector_store,
        bm25_index=real_hybrid_setup.bm25_index,
        embedder=real_hybrid_setup.embedder,
        reranker=real_hybrid_setup.reranker,
        min_rerank_score=1e9,  # impossibly high floor -- nothing should pass
    )
    results = retriever.retrieve("account takeover credential compromise", top_k=5)
    assert results == []
