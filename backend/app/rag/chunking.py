"""Configurable semantic chunking for knowledge base documents.

Implemented by hand (regex + string splitting) rather than via a framework
text-splitter, per this project's "no black-box RAG abstractions" rule --
the mechanics need to be visible and tunable.

Strategy
--------
1. **Split on Markdown `##` headers.** Every case and policy document is
   already organized into sections (`## Summary`, `## Investigation
   Notes`, `## Resolution`, ...) -- these are natural semantic boundaries,
   and splitting on them beats a naive fixed-size sliding window because
   it never cuts a section's argument in half.
2. **Merge undersized sections.** A document's `## Outcome` section is
   often a single short line ("**Confirmed Fraud** (risk level: high)").
   Embedding that alone wastes a vector on almost no signal, and it's
   more useful merged with its neighbor. Consecutive sections are merged
   until each merged group reaches `chunk_min_chars`.
3. **Split oversized sections.** A long SOP section is split into
   overlapping sentence-aligned windows bounded by `chunk_max_chars`, with
   `chunk_overlap_chars` of trailing context carried into the next window
   so a fact split across the boundary isn't invisible to either chunk.
4. **Prefix each chunk with its document ID and section title.** A
   document's own body text never repeats its own ID (nothing in SOP-005's
   body literally says "SOP-005" -- only *other* documents that cite it
   do). Without the ID in the chunk text, BM25 exact-term search for
   "SOP-005" can only find documents that reference SOP-005, never
   SOP-005's own content -- a real gap this project's Phase 7 hybrid
   retrieval tests caught empirically. "SOP-005 - Purpose: ..." fixes it,
   and also gives dense embeddings a small assist distinguishing
   otherwise-similar sections across documents.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from backend.app.rag.knowledge_base import KnowledgeDocument

H1_PATTERN = re.compile(r"^#\s+(.+)$")
H2_PATTERN = re.compile(r"^##\s+(.+)$")
SENTENCE_SPLIT_PATTERN = re.compile(r"(?<=[.!?])\s+")


@dataclass
class ChunkingConfig:
    max_chunk_chars: int = 900
    min_chunk_chars: int = 150
    chunk_overlap_chars: int = 120

    def __post_init__(self) -> None:
        if self.min_chunk_chars >= self.max_chunk_chars:
            raise ValueError("min_chunk_chars must be < max_chunk_chars")
        if self.chunk_overlap_chars >= self.max_chunk_chars:
            raise ValueError("chunk_overlap_chars must be < max_chunk_chars")


@dataclass
class Chunk:
    chunk_id: str
    text: str
    document_id: str
    doc_type: str
    category: str
    risk_level: str
    outcome: str | None
    section: str
    tags: list[str] = field(default_factory=list)
    chunk_index: int = 0

    def to_chroma_metadata(self) -> dict:
        """Flatten to the primitive-only dict shape Chroma's metadata requires."""
        return {
            "document_id": self.document_id,
            "type": self.doc_type,
            "category": self.category,
            "risk_level": self.risk_level,
            "outcome": self.outcome or "",
            "section": self.section,
            "tags": ",".join(self.tags),
            "chunk_index": self.chunk_index,
        }


def _split_into_sections(body: str) -> list[tuple[str, str]]:
    """Split Markdown body into (section_title, section_text) pairs on '##' headers."""
    title = "Introduction"
    lines_buffer: list[str] = []
    sections: list[tuple[str, str]] = []

    for line in body.strip("\n").split("\n"):
        h1_match = H1_PATTERN.match(line)
        h2_match = H2_PATTERN.match(line)
        if h1_match:
            title = h1_match.group(1).strip()
            continue
        if h2_match:
            text = "\n".join(lines_buffer).strip()
            if text:
                sections.append((title, text))
            title = h2_match.group(1).strip()
            lines_buffer = []
            continue
        lines_buffer.append(line)

    trailing_text = "\n".join(lines_buffer).strip()
    if trailing_text:
        sections.append((title, trailing_text))
    return sections


def _merge_small_sections(sections: list[tuple[str, str]], min_chars: int) -> list[tuple[str, str]]:
    """Greedily merge consecutive sections until each group reaches min_chars."""
    merged: list[tuple[str, str]] = []
    buffer_title: str | None = None
    buffer_text = ""

    for title, text in sections:
        if buffer_text:
            buffer_title = f"{buffer_title} + {title}"
            buffer_text = f"{buffer_text}\n\n{text}"
        else:
            buffer_title, buffer_text = title, text

        if len(buffer_text) >= min_chars:
            merged.append((buffer_title, buffer_text))
            buffer_title, buffer_text = None, ""

    if buffer_text:
        if merged:
            prev_title, prev_text = merged[-1]
            merged[-1] = (f"{prev_title} + {buffer_title}", f"{prev_text}\n\n{buffer_text}")
        else:
            merged.append((buffer_title, buffer_text))

    return merged


def _split_long_text(text: str, max_chars: int, overlap_chars: int) -> list[str]:
    """Split into overlapping, sentence-aligned windows no longer than max_chars.

    A single sentence longer than max_chars is kept whole rather than cut
    mid-word -- this bounds chunk size in the common case without ever
    producing a chunk that ends on a word fragment.
    """
    if len(text) <= max_chars:
        return [text]

    sentences = SENTENCE_SPLIT_PATTERN.split(text)
    windows: list[str] = []
    current = ""

    for sentence in sentences:
        candidate = f"{current} {sentence}".strip() if current else sentence
        if len(candidate) <= max_chars:
            current = candidate
        else:
            if current:
                windows.append(current)
            overlap_text = current[-overlap_chars:] if current else ""
            current = f"{overlap_text} {sentence}".strip()

    if current:
        windows.append(current)
    return windows


def chunk_document(doc: KnowledgeDocument, config: ChunkingConfig | None = None) -> list[Chunk]:
    """Split one knowledge base document into retrieval-ready chunks."""
    config = config or ChunkingConfig()

    sections = _split_into_sections(doc.body)
    sections = _merge_small_sections(sections, config.min_chunk_chars)

    chunks: list[Chunk] = []
    chunk_index = 0
    for title, text in sections:
        for window in _split_long_text(text, config.max_chunk_chars, config.chunk_overlap_chars):
            chunks.append(
                Chunk(
                    chunk_id=f"{doc.document_id}::chunk_{chunk_index}",
                    text=f"{doc.document_id} - {title}: {window}",
                    document_id=doc.document_id,
                    doc_type=doc.type,
                    category=doc.category,
                    risk_level=doc.risk_level,
                    outcome=doc.outcome,
                    section=title,
                    tags=doc.tags,
                    chunk_index=chunk_index,
                )
            )
            chunk_index += 1

    return chunks
