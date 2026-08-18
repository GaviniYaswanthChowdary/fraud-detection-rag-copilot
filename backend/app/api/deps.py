"""FastAPI dependency providers.

Heavyweight singletons (the trained model, the SHAP explainer, the BGE
embedder, the vector store, the BM25 index, the cross-encoder reranker)
are built once via `functools.lru_cache` and reused across requests --
reloading a joblib model or a SentenceTransformer per request would make
every endpoint call pay multi-second load latency for no reason.
"""

from __future__ import annotations

import json
from functools import lru_cache

import joblib

from backend.app.core.config import get_settings
from backend.app.ml.explain import FraudExplainer
from backend.app.rag.bm25_search import BM25Index, build_bm25_index
from backend.app.rag.embeddings import BGEEmbedder
from backend.app.rag.hybrid_retrieval import CrossEncoderReranker, HybridRetriever
from backend.app.rag.llm_client import AnthropicLLMClient, LLMClient
from backend.app.rag.vector_store import ChromaVectorStore


@lru_cache
def get_champion_model_info() -> dict:
    settings = get_settings()
    with open(settings.model_evaluation_report_path, "r", encoding="utf-8") as f:
        report = json.load(f)
    return {
        "champion_model": report["champion_model"],
        "threshold": report["threshold_optimization"]["best_threshold"],
    }


@lru_cache
def get_champion_model():
    settings = get_settings()
    info = get_champion_model_info()
    path = (
        settings.baseline_model_path
        if info["champion_model"] == "baseline_logistic_regression"
        else settings.ensemble_model_path
    )
    return joblib.load(path)


@lru_cache
def get_explainer() -> FraudExplainer:
    return FraudExplainer(get_champion_model())


@lru_cache
def get_embedder() -> BGEEmbedder:
    settings = get_settings()
    return BGEEmbedder(settings.embedding_model_name)


@lru_cache
def get_vector_store() -> ChromaVectorStore:
    settings = get_settings()
    return ChromaVectorStore(settings.chroma_persist_dir, collection_name=settings.chroma_collection_name)


@lru_cache
def get_bm25_index() -> BM25Index:
    settings = get_settings()
    return build_bm25_index(settings.kb_cases_dir, settings.kb_policies_dir)


@lru_cache
def get_reranker() -> CrossEncoderReranker:
    settings = get_settings()
    return CrossEncoderReranker(settings.reranker_model_name)


@lru_cache
def get_hybrid_retriever() -> HybridRetriever:
    settings = get_settings()
    return HybridRetriever(
        vector_store=get_vector_store(),
        bm25_index=get_bm25_index(),
        embedder=get_embedder(),
        reranker=get_reranker(),
        fusion_candidates=settings.hybrid_fusion_candidates,
        rrf_k=settings.rrf_k,
        min_rerank_score=0.0,
    )


def get_llm_client() -> LLMClient:
    """Not cached: constructing the Anthropic client is cheap, and caching
    would freeze a stale/missing API key across the process lifetime."""
    settings = get_settings()
    if not settings.anthropic_api_key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not configured. Set it in .env to enable the investigation copilot."
        )
    return AnthropicLLMClient(api_key=settings.anthropic_api_key)
