from backend.app.rag.citations import extract_citations, validate_citations


def test_extract_citations_finds_sop_and_case_ids():
    text = "This matches [SOP-005] and precedent [CASE-2026-0037] closely."
    assert extract_citations(text) == ["SOP-005", "CASE-2026-0037"]


def test_extract_citations_deduplicates_preserving_first_order():
    text = "See [SOP-001]. Also see [SOP-001] again, and [SOP-002]."
    assert extract_citations(text) == ["SOP-001", "SOP-002"]


def test_extract_citations_returns_empty_list_when_none_present():
    assert extract_citations("No citations here at all.") == []


def test_extract_citations_ignores_non_matching_brackets():
    text = "See [Figure 1] and [SOP-005] but not [RANDOM-TEXT-2]."
    assert extract_citations(text) == ["SOP-005"]


def test_validate_citations_all_grounded():
    text = "Per [SOP-001] and [SOP-002], the case was handled correctly."
    check = validate_citations(text, retrieved_document_ids=["SOP-001", "SOP-002", "SOP-003"])
    assert check.is_fully_grounded
    assert check.grounded_ids == ["SOP-001", "SOP-002"]
    assert check.ungrounded_ids == []


def test_validate_citations_flags_ungrounded_citation():
    text = "Per [SOP-001] and also [SOP-999] (never retrieved)."
    check = validate_citations(text, retrieved_document_ids=["SOP-001"])
    assert not check.is_fully_grounded
    assert check.grounded_ids == ["SOP-001"]
    assert check.ungrounded_ids == ["SOP-999"]


def test_validate_citations_with_no_citations_is_trivially_grounded():
    check = validate_citations("A plain answer with no citations.", retrieved_document_ids=["SOP-001"])
    assert check.is_fully_grounded
    assert not check.has_any_citation
