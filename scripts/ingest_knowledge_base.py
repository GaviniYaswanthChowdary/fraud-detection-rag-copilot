"""CLI: chunk, embed, and ingest the knowledge base into ChromaDB, then run
a handful of smoke-test queries to sanity-check retrieval quality.

Usage
-----
    python scripts/ingest_knowledge_base.py
"""

import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.app.core.config import get_settings
from backend.app.core.logging_config import configure_logging, get_logger
from backend.app.rag.chunking import ChunkingConfig
from backend.app.rag.embeddings import BGEEmbedder
from backend.app.rag.ingest import build_chunks, ingest, search
from backend.app.rag.vector_store import ChromaVectorStore

logger = get_logger(__name__)

SMOKE_TEST_QUERIES = [
    "customer disputes a charge made while traveling internationally",
    "many small transactions in a short time at a gift card merchant",
    "new device login followed by a large outbound transfer",
    "how long do we have to issue provisional credit on a dispute",
]


def main() -> None:
    settings = get_settings()
    configure_logging(settings.log_level)

    chunking_config = ChunkingConfig(
        max_chunk_chars=settings.chunk_max_chars,
        min_chunk_chars=settings.chunk_min_chars,
        chunk_overlap_chars=settings.chunk_overlap_chars,
    )

    logger.info("Chunking knowledge base documents")
    chunks = build_chunks(settings.kb_cases_dir, settings.kb_policies_dir, chunking_config)
    lengths = [len(c.text) for c in chunks]
    section_counts = Counter(c.section for c in chunks)

    print(f"\nBuilt {len(chunks)} chunks from {len({c.document_id for c in chunks})} documents")
    print(f"  chunk length: min={min(lengths)} max={max(lengths)} avg={sum(lengths) / len(lengths):.0f}")
    print(f"  {sum(1 for l in lengths if l > settings.chunk_max_chars)} chunks exceed max_chunk_chars "
          f"(long unsplittable sentences, expected to be rare)")
    print(f"  distinct sections: {len(section_counts)}")

    logger.info("Loading embedding model '%s' (first run downloads the model)", settings.embedding_model_name)
    embedder = BGEEmbedder(settings.embedding_model_name)

    logger.info("Ingesting into ChromaDB at %s", settings.chroma_persist_dir)
    store = ChromaVectorStore(settings.chroma_persist_dir, collection_name=settings.chroma_collection_name)
    result = ingest(
        settings.kb_cases_dir,
        settings.kb_policies_dir,
        store=store,
        embedder=embedder,
        chunking_config=chunking_config,
    )
    logger.info(
        "Ingested %d chunks from %d documents (embedding dim=%d)",
        result["n_chunks"],
        result["n_documents"],
        result["embedding_dimension"],
    )

    print("\nSmoke-test retrieval")
    print("=" * 70)
    for query in SMOKE_TEST_QUERIES:
        hits = search(query, store=store, embedder=embedder, top_k=3)
        print(f"\nQuery: {query!r}")
        for hit in hits:
            meta = hit["metadata"]
            similarity = 1 - hit["distance"]  # cosine space: distance = 1 - cosine similarity
            snippet = hit["text"][:110].replace("\n", " ")
            print(f"  [{similarity:.3f}] {meta['document_id']} ({meta['section']}): {snippet}...")


if __name__ == "__main__":
    main()
