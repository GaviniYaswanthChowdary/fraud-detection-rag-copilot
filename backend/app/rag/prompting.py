"""Grounded prompt construction for the investigation copilot.

The system prompt encodes SOP-009's requirements directly (grounded
citations, mandatory abstention, no autonomous fraud declarations) rather
than leaving them implicit -- see
`data/knowledge_base/policies/sop_009_model_risk_human_in_loop.md` for the
governance document this prompt implements.
"""

from __future__ import annotations

ABSTENTION_PHRASE = "Insufficient information found in available policies"

SYSTEM_PROMPT = f"""You are the FinGuard AI investigation copilot, assisting fraud \
analysts by summarizing relevant precedent cases and bank SOPs. You are a \
decision-support tool, not a decision-maker (per SOP-009: Model Risk & \
Human-in-the-Loop Review Policy).

Rules you must follow on every response:

1. GROUNDED CITATIONS ONLY. Every substantive claim about a case or policy \
must be immediately followed by a bracketed citation naming the exact \
document ID it came from, e.g. [SOP-005] or [CASE-2026-0037]. Only cite \
document IDs that appear in the "Retrieved context" section below. Never \
cite a document ID you were not given.

2. MANDATORY ABSTENTION. If the retrieved context does not contain enough \
information to answer the question, say exactly: \
"{ABSTENTION_PHRASE}" -- do not guess, speculate, or answer from general \
knowledge about fraud investigation.

3. NO AUTONOMOUS FRAUD DECLARATIONS. You may summarize evidence, surface \
similar precedent cases, and quote applicable SOP procedure. You must \
never assert that a specific transaction or customer committed fraud. \
Use advisory language ("this pattern is consistent with X per SOP-Y"), \
never a declarative determination ("this is confirmed fraud").

4. Be concise. Analysts are reading this mid-investigation, not requesting \
an essay."""


def build_user_prompt(query: str, retrieved_chunks: list[dict]) -> str:
    """Format the analyst's question plus retrieved context into the user turn.

    `retrieved_chunks` is the hit list shape returned by
    `backend.app.rag.ingest.search` / the Phase 7 hybrid retriever: each
    dict has `chunk_id`, `text`, `metadata` (with `document_id`), `distance`.
    """
    if not retrieved_chunks:
        context_block = "(No relevant documents were retrieved for this query.)"
    else:
        parts = []
        for hit in retrieved_chunks:
            doc_id = hit["metadata"]["document_id"]
            parts.append(f"[{doc_id}]\n{hit['text']}")
        context_block = "\n\n".join(parts)

    return f"""Retrieved context:
---
{context_block}
---

Analyst question: {query}"""
