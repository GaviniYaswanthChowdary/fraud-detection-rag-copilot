from backend.app.rag.copilot import InvestigationCopilot
from backend.app.rag.llm_client import FakeLLMClient
from backend.app.rag.prompting import ABSTENTION_PHRASE


def _hit(document_id: str, text: str, distance: float) -> dict:
    return {
        "chunk_id": f"{document_id}::chunk_0",
        "text": text,
        "metadata": {"document_id": document_id},
        "distance": distance,
    }


def test_abstains_when_no_hits_retrieved():
    copilot = InvestigationCopilot(
        retrieve_fn=lambda query, top_k: [],
        llm_client=FakeLLMClient("should never be used"),
    )
    result = copilot.answer("some unrelated question")

    assert result.abstained
    assert result.answer == ABSTENTION_PHRASE
    assert result.retrieved_chunks == []


def test_abstains_when_retrieve_fn_filters_everything_out():
    # retrieve_fn owns relevance-thresholding (see copilot.py docstring); a
    # retrieval strategy that decides nothing is relevant enough returns [].
    copilot = InvestigationCopilot(
        retrieve_fn=lambda query, top_k: [],
        llm_client=FakeLLMClient("should never be used"),
    )
    result = copilot.answer("some question retrieval found nothing relevant for")

    assert result.abstained
    assert result.retrieved_chunks == []


def test_calls_llm_when_relevant_hits_found():
    relevant_hit = _hit("SOP-005", "Regulatory Context: provisional credit within 10 days.", distance=0.1)
    fake_llm = FakeLLMClient("Provisional credit is due within 10 business days [SOP-005].")
    copilot = InvestigationCopilot(
        retrieve_fn=lambda query, top_k: [relevant_hit],
        llm_client=fake_llm,
    )
    result = copilot.answer("how long for provisional credit")

    assert not result.abstained
    assert "[SOP-005]" in result.answer
    assert fake_llm.last_system is not None
    assert "how long for provisional credit" in fake_llm.last_user


def test_citation_check_flags_ungrounded_citation():
    relevant_hit = _hit("SOP-005", "Regulatory context text.", distance=0.1)
    fake_llm = FakeLLMClient("Per [SOP-005] and also [SOP-999] (fabricated).")
    copilot = InvestigationCopilot(
        retrieve_fn=lambda query, top_k: [relevant_hit],
        llm_client=fake_llm,
    )
    result = copilot.answer("some question")

    assert not result.citation_check.is_fully_grounded
    assert result.citation_check.ungrounded_ids == ["SOP-999"]
    assert result.citation_check.grounded_ids == ["SOP-005"]


def test_citation_check_fully_grounded_when_all_citations_match_retrieved():
    hits = [_hit("SOP-001", "text one", 0.1), _hit("CASE-2026-0001", "text two", 0.15)]
    fake_llm = FakeLLMClient("Consistent with [SOP-001] and precedent [CASE-2026-0001].")
    copilot = InvestigationCopilot(retrieve_fn=lambda query, top_k: hits, llm_client=fake_llm)
    result = copilot.answer("some question")

    assert result.citation_check.is_fully_grounded


def test_recognizes_model_initiated_abstention():
    relevant_hit = _hit("SOP-001", "unrelated procedural text", distance=0.2)
    fake_llm = FakeLLMClient(ABSTENTION_PHRASE)
    copilot = InvestigationCopilot(retrieve_fn=lambda query, top_k: [relevant_hit], llm_client=fake_llm)
    result = copilot.answer("a question the retrieved context can't actually answer")

    assert result.abstained


def test_retrieve_fn_called_with_top_k():
    seen_args = {}

    def retrieve_fn(query, top_k):
        seen_args["query"] = query
        seen_args["top_k"] = top_k
        return []

    copilot = InvestigationCopilot(retrieve_fn=retrieve_fn, llm_client=FakeLLMClient("x"), top_k=7)
    copilot.answer("test query")

    assert seen_args == {"query": "test query", "top_k": 7}
