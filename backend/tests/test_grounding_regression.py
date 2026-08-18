"""Regression tests locking in SOP-009's guarantees as testable properties.

SOP-009 (data/knowledge_base/policies/sop_009_model_risk_human_in_loop.md)
requires: grounded citations only, mandatory abstention when context is
insufficient, and no autonomous fraud declarations. These are prompt-level
and code-level guarantees that a future edit (rewording the system prompt,
"simplifying" the citation regex, changing the abstention check) could
silently break without any of the feature-level tests elsewhere catching
it. Each test here names the specific guarantee it protects.
"""

import pytest

from backend.app.rag.citations import extract_citations
from backend.app.rag.copilot import InvestigationCopilot
from backend.app.rag.llm_client import FakeLLMClient
from backend.app.rag.prompting import ABSTENTION_PHRASE, SYSTEM_PROMPT

pytestmark = pytest.mark.regression


def _hit(document_id: str) -> dict:
    return {"chunk_id": f"{document_id}::chunk_0", "text": "text", "metadata": {"document_id": document_id}, "distance": 0.1}


def test_abstention_phrase_is_the_exact_string_the_prompt_promises():
    """The system prompt instructs the model to say this exact phrase.
    If the phrase in prompting.py ever drifts from what's documented in
    the prompt text itself, abstention detection silently breaks."""
    assert ABSTENTION_PHRASE in SYSTEM_PROMPT
    assert ABSTENTION_PHRASE == "Insufficient information found in available policies"


def test_system_prompt_forbids_autonomous_fraud_declarations():
    lowered = SYSTEM_PROMPT.lower()
    assert "never assert" in lowered or "must never" in lowered
    assert "fraud" in lowered


def test_system_prompt_requires_citation_for_every_claim():
    lowered = SYSTEM_PROMPT.lower()
    assert "citation" in lowered
    assert "only cite" in lowered or "cite only" in lowered


def test_copilot_abstains_without_ever_calling_the_llm_when_context_is_empty():
    """Regression guard on cost/safety: an empty retrieval must short-circuit
    before any LLM call, not rely on the model choosing to abstain."""
    fake_llm = FakeLLMClient("this should never be returned")
    copilot = InvestigationCopilot(retrieve_fn=lambda q, k: [], llm_client=fake_llm)

    result = copilot.answer("anything")

    assert result.abstained
    assert result.answer == ABSTENTION_PHRASE
    assert fake_llm.last_system is None  # generate() was never called


def test_fabricated_citation_is_flagged_not_silently_trusted():
    fake_llm = FakeLLMClient("Per [SOP-005] and also [SOP-002] (never retrieved).")
    copilot = InvestigationCopilot(retrieve_fn=lambda q, k: [_hit("SOP-005")], llm_client=fake_llm)

    result = copilot.answer("some question")

    assert not result.citation_check.is_fully_grounded
    assert "SOP-002" in result.citation_check.ungrounded_ids
    # The fabricated citation is surfaced, not removed -- callers (API/UI)
    # decide how to warn the analyst; this module must never hide it.
    assert "[SOP-002]" in result.answer


def test_citation_extraction_requires_exact_uppercase_document_prefix():
    """Locks in the citation regex's strictness: lowercase or malformed
    citation-like text must not be treated as a real, checkable citation
    (a looser match could make ungrounded claims invisible to the guard)."""
    assert extract_citations("see [sop-005] for details") == []
    assert extract_citations("see [SOP-005] for details") == ["SOP-005"]


def test_grounded_citation_list_never_includes_ids_outside_retrieved_set():
    scenarios = [
        (["SOP-001"], "Per [SOP-001]."),
        (["SOP-001", "SOP-002"], "Per [SOP-001] and [SOP-002]."),
        (["SOP-001"], "Per [SOP-001] and [SOP-999]."),
    ]
    for retrieved_ids, answer in scenarios:
        fake_llm = FakeLLMClient(answer)
        copilot = InvestigationCopilot(
            retrieve_fn=lambda q, k, ids=retrieved_ids: [_hit(i) for i in ids],
            llm_client=fake_llm,
        )
        result = copilot.answer("q")
        assert set(result.citation_check.grounded_ids).issubset(set(retrieved_ids))


def test_advisory_language_example_is_accepted_by_prompt_convention():
    """Documents the prompt's own worked example of acceptable vs.
    forbidden phrasing (SOP-009's advisory-language requirement), so a
    reviewer editing the prompt sees the contract, not just prose."""
    assert "consistent with" in SYSTEM_PROMPT.lower()
    assert '"this is confirmed fraud"' in SYSTEM_PROMPT.lower() or "confirmed fraud" in SYSTEM_PROMPT.lower()
