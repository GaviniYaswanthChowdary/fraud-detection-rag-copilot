"""Hybrid retrieval: dense (BGE + Chroma) fused with lexical (BM25) via
Reciprocal Rank Fusion, then reranked with a cross-encoder.

Why fuse two retrievers instead of one
-----------------------------------------
Dense embeddings retrieve by meaning (a query about "customer traveling
internationally" matches a case that never uses those exact words) but can
under-weight exact identifiers -- a query containing "SOP-005" competes on
general semantic similarity like any other token, when what the analyst
actually wants is the document literally named SOP-005. BM25 is the
reverse: exact term matches, no notion of synonymy. Reciprocal Rank Fusion
combines their *rankings* rather than their scores, which sidesteps having
to calibrate two incomparable score scales against each other (cosine
similarity and a BM25 score aren't on the same axis).

Why rerank afterward
------------------------
RRF is a cheap, robust way to combine two rankings, but it still orders
results by retrieval sub-scores, not by how well each candidate actually
answers the query. A cross-encoder scores (query, passage) pairs jointly
-- more accurate, much slower than embedding similarity -- so it only runs
on the fused shortlist, never the full corpus. This two-stage design (fast
fusion narrows candidates, slow reranker picks among them) is what makes
cross-encoder reranking affordable at all.
"""

from __future__ import annotations

from backend.app.rag.bm25_search import BM25Index
from backend.app.rag.embeddings import BGEEmbedder
from backend.app.rag.vector_store import VectorStore

DEFAULT_RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"


def reciprocal_rank_fusion(rankings: list[list[str]], k: int = 60) -> dict[str, float]:
    """Fuse multiple ranked ID lists into one score per ID.

    score(id) = sum, over every ranking that contains id, of 1 / (k + rank)
    (rank is 1-indexed). k=60 is the standard default from the original RRF
    paper -- large enough that no single retriever's #1 pick dominates the
    fused ranking outright.
    """
    scores: dict[str, float] = {}
    for ranking in rankings:
        for rank, doc_id in enumerate(ranking, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank)
    return scores


class CrossEncoderReranker:
    def __init__(self, model_name: str = DEFAULT_RERANKER_MODEL):
        self.model_name = model_name
        self._model = None

    @property
    def model(self):
        if self._model is None:
            from sentence_transformers import CrossEncoder

            self._model = CrossEncoder(self.model_name)
        return self._model

    def rerank(self, query: str, candidates: list[dict]) -> list[dict]:
        if not candidates:
            return []
        pairs = [(query, c["text"]) for c in candidates]
        scores = self.model.predict(pairs)
        reranked = [{**c, "rerank_score": float(score)} for c, score in zip(candidates, scores)]
        reranked.sort(key=lambda h: h["rerank_score"], reverse=True)
        return reranked


class HybridRetriever:
    def __init__(
        self,
        vector_store: VectorStore,
        bm25_index: BM25Index,
        embedder: BGEEmbedder,
        reranker: CrossEncoderReranker | None = None,
        fusion_candidates: int = 20,
        rrf_k: int = 60,
        min_rerank_score: float | None = None,
    ):
        self.vector_store = vector_store
        self.bm25_index = bm25_index
        self.embedder = embedder
        self.reranker = reranker or CrossEncoderReranker()
        self.fusion_candidates = fusion_candidates
        self.rrf_k = rrf_k
        self.min_rerank_score = min_rerank_score

    def retrieve(self, query: str, top_k: int = 5, where: dict | None = None) -> list[dict]:
        query_embedding = self.embedder.embed_query(query)
        dense_hits = self.vector_store.query(query_embedding, top_k=self.fusion_candidates, where=where)
        bm25_hits = self.bm25_index.search(query, top_k=self.fusion_candidates, where=where)

        hit_lookup: dict[str, dict] = {h["chunk_id"]: h for h in dense_hits}
        for h in bm25_hits:
            hit_lookup.setdefault(h["chunk_id"], h)

        dense_ranking = [h["chunk_id"] for h in dense_hits]
        bm25_ranking = [h["chunk_id"] for h in bm25_hits]
        fused_scores = reciprocal_rank_fusion([dense_ranking, bm25_ranking], k=self.rrf_k)
        fused_order = sorted(fused_scores.items(), key=lambda kv: kv[1], reverse=True)

        fused_candidates = [hit_lookup[chunk_id] for chunk_id, _ in fused_order if chunk_id in hit_lookup][
            : self.fusion_candidates
        ]

        reranked = self.reranker.rerank(query, fused_candidates)
        if self.min_rerank_score is not None:
            reranked = [h for h in reranked if h["rerank_score"] >= self.min_rerank_score]
        return reranked[:top_k]
