"""CLI: ask the investigation copilot a question against the ingested
knowledge base, using Phase 7's hybrid (BM25 + dense + reranked) retrieval.

Requires scripts/ingest_knowledge_base.py to have been run first. If
ANTHROPIC_API_KEY is not configured, retrieval still runs so you can
inspect what context would be sent to Claude, but no live call is made.

Usage
-----
    python scripts/query_copilot.py "how long do we have to issue provisional credit"
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.app.core.config import get_settings
from backend.app.core.logging_config import configure_logging, get_logger
from backend.app.rag.bm25_search import build_bm25_index
from backend.app.rag.copilot import InvestigationCopilot
from backend.app.rag.embeddings import BGEEmbedder
from backend.app.rag.hybrid_retrieval import CrossEncoderReranker, HybridRetriever
from backend.app.rag.llm_client import AnthropicLLMClient
from backend.app.rag.prompting import ABSTENTION_PHRASE, build_user_prompt
from backend.app.rag.vector_store import ChromaVectorStore

logger = get_logger(__name__)

MIN_RERANK_SCORE = 0.0  # empirically: ms-marco-MiniLM scores below ~0 indicate off-topic candidates


def main() -> None:
    if len(sys.argv) < 2:
        print('Usage: python scripts/query_copilot.py "your question"')
        sys.exit(1)
    query = " ".join(sys.argv[1:])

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
        min_rerank_score=MIN_RERANK_SCORE,
    )
    retrieve_fn = retriever.retrieve

    if settings.anthropic_api_key:
        llm_client = AnthropicLLMClient(api_key=settings.anthropic_api_key)
        print("Using live Claude API (ANTHROPIC_API_KEY is set).\n")
    else:
        print(
            "ANTHROPIC_API_KEY is not set -- showing retrieved context only, "
            "no live generation call will be made.\n"
        )
        relevant = retrieve_fn(query, 5)
        if not relevant:
            print(f"Would abstain: {ABSTENTION_PHRASE}")
            return
        print(f"Retrieved {len(relevant)} relevant chunk(s):\n")
        for h in relevant:
            print(f"  [{h['metadata']['document_id']}] (rerank_score={h['rerank_score']:.3f})")
            print(f"    {h['text'][:150]}...")
        print("\nPrompt that would be sent to Claude:\n" + "-" * 60)
        print(build_user_prompt(query, relevant)[:1000])
        return

    copilot = InvestigationCopilot(retrieve_fn=retrieve_fn, llm_client=llm_client)
    result = copilot.answer(query)

    print(f"Query: {query}\n")
    print(f"Answer:\n{result.answer}\n")
    print(f"Abstained: {result.abstained}")
    print(f"Retrieved documents: {[h['metadata']['document_id'] for h in result.retrieved_chunks]}")
    print(f"Cited documents: {result.citation_check.cited_ids}")
    if not result.citation_check.is_fully_grounded:
        print(f"WARNING -- fabricated citations detected: {result.citation_check.ungrounded_ids}")


if __name__ == "__main__":
    main()
