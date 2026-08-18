"""BM25 lexical search, complementing dense retrieval for exact-term
matches (SOP codes, merchant names) that semantic embeddings can
under-weight -- a query embedding for "SOP-005" competes on general
semantic similarity like any other text, when what the analyst actually
wants is the document literally named SOP-005. Implemented directly
against `rank-bm25`, not wrapped in a retrieval framework.
"""

from __future__ import annotations

import re
from pathlib import Path

from rank_bm25 import BM25Okapi

from backend.app.rag.chunking import Chunk, ChunkingConfig

TOKEN_PATTERN = re.compile(r"[a-z0-9]+")


def _tokenize(text: str) -> list[str]:
    return TOKEN_PATTERN.findall(text.lower())


def _matches_where(chunk: Chunk, where: dict) -> bool:
    metadata = chunk.to_chroma_metadata()
    return all(metadata.get(key) == value for key, value in where.items())


class BM25Index:
    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self._bm25 = BM25Okapi([_tokenize(c.text) for c in chunks])

    def search(self, query: str, top_k: int = 10, where: dict | None = None) -> list[dict]:
        scores = self._bm25.get_scores(_tokenize(query))
        eligible = [i for i in range(len(self.chunks)) if where is None or _matches_where(self.chunks[i], where)]
        ranked = sorted(eligible, key=lambda i: scores[i], reverse=True)[:top_k]

        hits = []
        for idx in ranked:
            if scores[idx] <= 0:
                continue
            chunk = self.chunks[idx]
            hits.append(
                {
                    "chunk_id": chunk.chunk_id,
                    "text": chunk.text,
                    "metadata": chunk.to_chroma_metadata(),
                    "bm25_score": float(scores[idx]),
                }
            )
        return hits


def build_bm25_index(
    cases_dir: Path,
    policies_dir: Path,
    config: ChunkingConfig | None = None,
) -> BM25Index:
    from backend.app.rag.ingest import build_chunks

    chunks = build_chunks(cases_dir, policies_dir, config)
    return BM25Index(chunks)
