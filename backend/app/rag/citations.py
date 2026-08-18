"""Citation extraction and hallucination-guard validation.

The copilot's system prompt instructs Claude to cite `[SOP-005]` /
`[CASE-2026-0037]`-style bracketed document IDs. That instruction is not
self-enforcing -- a model can still cite a document ID that was never
actually retrieved (a fabricated citation). `validate_citations` is the
guard: it diffs what was cited against what was actually retrieved, so the
copilot can flag or strip fabricated citations instead of silently trusting
the model's compliance with its own prompt.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

CITATION_PATTERN = re.compile(r"\[((?:SOP|CASE)-[A-Za-z0-9-]+)\]")


@dataclass
class CitationCheck:
    cited_ids: list[str]
    grounded_ids: list[str]
    ungrounded_ids: list[str]

    @property
    def is_fully_grounded(self) -> bool:
        return len(self.ungrounded_ids) == 0

    @property
    def has_any_citation(self) -> bool:
        return len(self.cited_ids) > 0


def extract_citations(text: str) -> list[str]:
    """Return unique cited document IDs in order of first appearance."""
    seen: list[str] = []
    for match in CITATION_PATTERN.finditer(text):
        doc_id = match.group(1)
        if doc_id not in seen:
            seen.append(doc_id)
    return seen


def validate_citations(text: str, retrieved_document_ids: list[str]) -> CitationCheck:
    """Check every citation in `text` against the set of actually-retrieved document IDs."""
    cited = extract_citations(text)
    retrieved_set = set(retrieved_document_ids)
    grounded = [c for c in cited if c in retrieved_set]
    ungrounded = [c for c in cited if c not in retrieved_set]
    return CitationCheck(cited_ids=cited, grounded_ids=grounded, ungrounded_ids=ungrounded)
