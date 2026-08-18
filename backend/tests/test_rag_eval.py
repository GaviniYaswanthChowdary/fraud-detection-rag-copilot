import pytest

from backend.app.eval.rag_eval import (
    AbstentionEvalExample,
    RetrievalEvalExample,
    evaluate_copilot_groundedness,
    evaluate_retrieval_abstention,
    hit_rate_at_k,
)
from backend.app.rag.copilot import InvestigationCopilot
from backend.app.rag.llm_client import FakeLLMClient


class _FakeRetriever:
    """Scripted retriever: returns a fixed hit list keyed by query, so
    hit_rate_at_k/MRR math can be verified against hand-computed values."""

    def __init__(self, hits_by_query: dict[str, list[dict]]):
        self.hits_by_query = hits_by_query

    def retrieve(self, query, top_k=5, where=None):
        return self.hits_by_query.get(query, [])[:top_k]


def _hit(document_id: str, category: str = "card_not_present") -> dict:
    return {"metadata": {"document_id": document_id, "category": category}}


def test_hit_rate_and_mrr_hand_computed():
    retriever = _FakeRetriever(
        {
            "q1": [_hit("SOP-002"), _hit("SOP-005")],  # SOP-005 relevant at rank 2
            "q2": [_hit("SOP-999")],  # nothing relevant
        }
    )
    examples = [
        RetrievalEvalExample("q1", expected_document_ids=["SOP-005"]),
        RetrievalEvalExample("q2", expected_document_ids=["SOP-005"]),
    ]
    result = hit_rate_at_k(retriever, examples, k=5)

    assert result["hit_rate"] == pytest.approx(0.5)  # only q1 had a hit
    assert result["mrr"] == pytest.approx((1 / 2 + 0.0) / 2)  # rank 2 for q1, 0 for q2


def test_hit_rate_perfect_when_relevant_always_first():
    retriever = _FakeRetriever({"q1": [_hit("SOP-005")], "q2": [_hit("SOP-003")]})
    examples = [
        RetrievalEvalExample("q1", expected_document_ids=["SOP-005"]),
        RetrievalEvalExample("q2", expected_document_ids=["SOP-003"]),
    ]
    result = hit_rate_at_k(retriever, examples, k=5)
    assert result["hit_rate"] == 1.0
    assert result["mrr"] == 1.0


def test_category_based_relevance_matches():
    retriever = _FakeRetriever({"q1": [_hit("CASE-2026-0001", category="velocity_burst")]})
    examples = [RetrievalEvalExample("q1", expected_categories=["velocity_burst"])]
    result = hit_rate_at_k(retriever, examples, k=5)
    assert result["hit_rate"] == 1.0


def test_mean_precision_at_k():
    # Two of three retrieved docs are relevant.
    retriever = _FakeRetriever({"q1": [_hit("SOP-005"), _hit("SOP-005"), _hit("SOP-999")]})
    examples = [RetrievalEvalExample("q1", expected_document_ids=["SOP-005"])]
    result = hit_rate_at_k(retriever, examples, k=3)
    assert result["mean_precision_at_k"] == pytest.approx(2 / 3, abs=1e-3)


def test_evaluate_retrieval_abstention_accuracy():
    retriever = _FakeRetriever(
        {
            "in_scope": [_hit("SOP-005")],
            "out_of_scope": [],
        }
    )
    examples = [
        AbstentionEvalExample("in_scope", should_have_context=True),
        AbstentionEvalExample("out_of_scope", should_have_context=False),
    ]
    result = evaluate_retrieval_abstention(retriever, examples)
    assert result["accuracy"] == 1.0
    assert all(d["correct"] for d in result["details"])


def test_evaluate_retrieval_abstention_flags_wrong_calls():
    # in_scope query wrongly returns nothing; out_of_scope wrongly returns something.
    retriever = _FakeRetriever({"in_scope": [], "out_of_scope": [_hit("SOP-005")]})
    examples = [
        AbstentionEvalExample("in_scope", should_have_context=True),
        AbstentionEvalExample("out_of_scope", should_have_context=False),
    ]
    result = evaluate_retrieval_abstention(retriever, examples)
    assert result["accuracy"] == 0.0


def _hit_full(document_id: str) -> dict:
    return {"chunk_id": f"{document_id}::chunk_0", "text": "some text", "metadata": {"document_id": document_id}, "distance": 0.1}


def test_evaluate_copilot_groundedness_all_grounded():
    retriever = _FakeRetriever({"q": [_hit_full("SOP-005")]})
    fake_llm = FakeLLMClient("Per [SOP-005], the answer is X.")
    copilot = InvestigationCopilot(retrieve_fn=lambda q, k: retriever.retrieve(q, k), llm_client=fake_llm)

    result = evaluate_copilot_groundedness(copilot, ["q"])
    assert result["citation_grounding_rate"] == 1.0
    assert result["abstention_rate"] == 0.0


def test_evaluate_copilot_groundedness_detects_fabrication():
    retriever = _FakeRetriever({"q": [_hit_full("SOP-005")]})
    fake_llm = FakeLLMClient("Per [SOP-005] and also [SOP-999] (fabricated).")
    copilot = InvestigationCopilot(retrieve_fn=lambda q, k: retriever.retrieve(q, k), llm_client=fake_llm)

    result = evaluate_copilot_groundedness(copilot, ["q"])
    assert result["citation_grounding_rate"] == 0.0
    assert result["details"][0]["ungrounded"] == ["SOP-999"]


def test_evaluate_copilot_groundedness_counts_abstention():
    retriever = _FakeRetriever({"q": []})  # no context -> copilot abstains without calling the LLM
    fake_llm = FakeLLMClient("should never be used")
    copilot = InvestigationCopilot(retrieve_fn=lambda q, k: retriever.retrieve(q, k), llm_client=fake_llm)

    result = evaluate_copilot_groundedness(copilot, ["q"])
    assert result["abstention_rate"] == 1.0
    assert result["citation_grounding_rate"] == 1.0  # trivially grounded: no citations at all
