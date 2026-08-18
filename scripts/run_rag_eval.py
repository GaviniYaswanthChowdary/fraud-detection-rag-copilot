"""CLI: run the Phase 11 RAG evaluation harness against the real, ingested
knowledge base -- retrieval Hit Rate@k/MRR, retrieval-side abstention
accuracy, and copilot citation-groundedness/abstention rate -- and write a
combined report alongside the Phase 2 ML evaluation report already on disk.

Groundedness evaluation calls the real Claude API if ANTHROPIC_API_KEY is
set; otherwise it falls back to a scripted FakeLLMClient so the harness
still runs end-to-end, with the report noting which mode produced the
numbers (fake-mode citation/groundedness numbers reflect the script, not
real model behavior -- useful for exercising the harness, not for judging
Claude's actual grounding quality).

Usage
-----
    python scripts/run_rag_eval.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.app.core.config import get_settings
from backend.app.core.logging_config import configure_logging, get_logger
from backend.app.eval.rag_eval import (
    ABSTENTION_EVAL_SET,
    RETRIEVAL_EVAL_SET,
    evaluate_copilot_groundedness,
    evaluate_retrieval_abstention,
    hit_rate_at_k,
)
from backend.app.rag.bm25_search import build_bm25_index
from backend.app.rag.copilot import InvestigationCopilot
from backend.app.rag.embeddings import BGEEmbedder
from backend.app.rag.hybrid_retrieval import CrossEncoderReranker, HybridRetriever
from backend.app.rag.llm_client import AnthropicLLMClient, FakeLLMClient
from backend.app.rag.vector_store import ChromaVectorStore

logger = get_logger(__name__)

GROUNDEDNESS_EVAL_QUERIES = [
    "What does SOP-005 say about chargebacks?",
    "how long do we have to issue provisional credit on a dispute",
    "what are the velocity thresholds for card testing",
    "account takeover response protocol",
    "can the RAG copilot declare a transaction is fraud on its own",
]

# One scripted response per query above (FakeLLMClient consumes them in
# order), each citing the document that query is actually expected to
# retrieve -- a single canned response reused across all queries would
# score as "ungrounded" for every query it doesn't happen to match,
# which demonstrates the guard works but isn't a useful fake-mode demo.
FAKE_GROUNDED_RESPONSES = [
    "Governs how a customer-disputed chargeback is investigated and decided [SOP-005].",
    "Provisional credit must be issued within 10 business days of the dispute being filed [SOP-005].",
    "A soft block triggers after more than 8 authorization attempts within a rolling one-hour window [SOP-003].",
    "Containment is immediate: outbound transfers are held before customer contact, per the ATO protocol [SOP-002].",
    "No -- the copilot may summarize evidence and cite SOPs, but a fraud determination is reserved for the analyst [SOP-009].",
]


def main() -> None:
    settings = get_settings()
    configure_logging(settings.log_level)

    store = ChromaVectorStore(settings.chroma_persist_dir, collection_name=settings.chroma_collection_name)
    if store.count() == 0:
        print("No documents in the vector store. Run scripts/ingest_knowledge_base.py first.")
        sys.exit(1)

    embedder = BGEEmbedder(settings.embedding_model_name)
    bm25_index = build_bm25_index(settings.kb_cases_dir, settings.kb_policies_dir)
    retriever = HybridRetriever(
        vector_store=store,
        bm25_index=bm25_index,
        embedder=embedder,
        reranker=CrossEncoderReranker(settings.reranker_model_name),
        fusion_candidates=settings.hybrid_fusion_candidates,
        rrf_k=settings.rrf_k,
        min_rerank_score=0.0,
    )

    logger.info("Running retrieval Hit Rate@k / MRR over %d examples", len(RETRIEVAL_EVAL_SET))
    retrieval_results = hit_rate_at_k(retriever, RETRIEVAL_EVAL_SET, k=5)
    logger.info(
        "Hit Rate@5=%.4f MRR=%.4f mean_precision@5=%.4f",
        retrieval_results["hit_rate"],
        retrieval_results["mrr"],
        retrieval_results["mean_precision_at_k"],
    )

    logger.info("Running retrieval-side abstention accuracy over %d examples", len(ABSTENTION_EVAL_SET))
    abstention_results = evaluate_retrieval_abstention(retriever, ABSTENTION_EVAL_SET)
    logger.info("Retrieval abstention accuracy=%.4f", abstention_results["accuracy"])

    if settings.anthropic_api_key:
        llm_client = AnthropicLLMClient(api_key=settings.anthropic_api_key)
        groundedness_mode = "live_claude_api"
        logger.info("Running groundedness eval against the LIVE Claude API")
    else:
        llm_client = FakeLLMClient(FAKE_GROUNDED_RESPONSES)
        groundedness_mode = "fake_llm_client"
        logger.info("ANTHROPIC_API_KEY not set -- running groundedness eval against a scripted FakeLLMClient")

    copilot = InvestigationCopilot(retrieve_fn=lambda q, k: retriever.retrieve(q, top_k=k), llm_client=llm_client)
    groundedness_results = evaluate_copilot_groundedness(copilot, GROUNDEDNESS_EVAL_QUERIES)
    logger.info(
        "Groundedness (%s): citation_grounding_rate=%.4f abstention_rate=%.4f",
        groundedness_mode,
        groundedness_results["citation_grounding_rate"],
        groundedness_results["abstention_rate"],
    )

    report = {
        "retrieval": retrieval_results,
        "retrieval_abstention": abstention_results,
        "groundedness": {"mode": groundedness_mode, **groundedness_results},
    }

    if settings.model_evaluation_report_path.exists():
        with open(settings.model_evaluation_report_path, "r", encoding="utf-8") as f:
            ml_report = json.load(f)
        report["ml_summary"] = {
            "champion_model": ml_report["champion_model"],
            "test_pr_auc": ml_report["test_results_champion_held_out"]["pr_auc"],
            "test_recall_at_precision_0.9": next(
                r["recall"] for r in ml_report["test_results_champion_held_out"]["recall_at_precision"] if r["precision_target"] == 0.9
            ),
        }

    output_path = settings.processed_data_dir / "rag_eval_report.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    logger.info("Wrote combined evaluation report -> %s", output_path)


if __name__ == "__main__":
    main()
