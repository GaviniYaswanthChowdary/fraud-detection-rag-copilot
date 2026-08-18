import pytest

from backend.app.rag.chunking import ChunkingConfig, chunk_document
from backend.app.rag.knowledge_base import KnowledgeDocument

SHORT_SECTIONS_BODY = """# CASE-TEST-0001: Test Case

## Summary

Brief summary line.

## Outcome

**Confirmed Fraud** (risk level: high)
"""

LONG_SECTION_BODY = """# SOP-TEST: Test Policy

## Procedure

""" + " ".join(f"This is sentence number {i} of the long procedure section." for i in range(60))


def _doc(body: str, document_id: str = "CASE-TEST-0001") -> KnowledgeDocument:
    return KnowledgeDocument(
        document_id=document_id,
        type="case",
        category="card_not_present",
        risk_level="high",
        tags=["test", "example"],
        metadata={"outcome": "confirmed_fraud"},
        body=body,
        source_path=None,
    )


def test_short_sections_get_merged():
    doc = _doc(SHORT_SECTIONS_BODY)
    config = ChunkingConfig(max_chunk_chars=900, min_chunk_chars=150, chunk_overlap_chars=50)
    chunks = chunk_document(doc, config)

    # Both "Summary" and "Outcome" are individually below min_chunk_chars and
    # should be merged into a single chunk rather than left as two tiny chunks.
    assert len(chunks) == 1
    assert "Summary" in chunks[0].section
    assert "Outcome" in chunks[0].section


def test_long_section_gets_split_with_overlap():
    doc = _doc(LONG_SECTION_BODY)
    config = ChunkingConfig(max_chunk_chars=400, min_chunk_chars=50, chunk_overlap_chars=60)
    chunks = chunk_document(doc, config)

    assert len(chunks) > 1
    for chunk in chunks:
        # allow a little slack: a single sentence plus overlap may slightly exceed max
        assert len(chunk.text) <= config.max_chunk_chars + config.chunk_overlap_chars + 60

    # Consecutive windows should share overlapping trailing/leading context.
    first_tail = chunks[0].text[-40:]
    assert any(word in chunks[1].text for word in first_tail.split() if len(word) > 4)


def test_chunk_ids_are_unique_and_sequential():
    doc = _doc(LONG_SECTION_BODY)
    chunks = chunk_document(doc, ChunkingConfig(max_chunk_chars=300, min_chunk_chars=50, chunk_overlap_chars=40))
    ids = [c.chunk_id for c in chunks]
    assert len(ids) == len(set(ids))
    assert [c.chunk_index for c in chunks] == list(range(len(chunks)))


def test_chunk_metadata_propagates_from_document():
    doc = _doc(SHORT_SECTIONS_BODY)
    chunks = chunk_document(doc)
    for chunk in chunks:
        assert chunk.document_id == "CASE-TEST-0001"
        assert chunk.doc_type == "case"
        assert chunk.category == "card_not_present"
        assert chunk.risk_level == "high"
        assert chunk.outcome == "confirmed_fraud"
        assert chunk.tags == ["test", "example"]


def test_chunk_text_prefixed_with_document_id_and_section_title():
    doc = _doc(SHORT_SECTIONS_BODY)
    chunks = chunk_document(doc)
    assert chunks[0].text.startswith(f"{doc.document_id} - {chunks[0].section}:")


def test_to_chroma_metadata_is_flat_primitives():
    doc = _doc(SHORT_SECTIONS_BODY)
    chunk = chunk_document(doc)[0]
    metadata = chunk.to_chroma_metadata()
    for value in metadata.values():
        assert isinstance(value, (str, int, float, bool))


def test_chunking_config_rejects_min_greater_than_max():
    with pytest.raises(ValueError):
        ChunkingConfig(max_chunk_chars=100, min_chunk_chars=200, chunk_overlap_chars=10)


def test_chunking_config_rejects_overlap_exceeding_max():
    with pytest.raises(ValueError):
        ChunkingConfig(max_chunk_chars=100, min_chunk_chars=50, chunk_overlap_chars=150)


def test_single_sentence_longer_than_max_is_kept_whole_not_truncated():
    huge_sentence = "word " * 300 + "."
    body = f"# CASE-TEST-0002: Test\n\n## Notes\n\n{huge_sentence}\n"
    doc = _doc(body, document_id="CASE-TEST-0002")
    config = ChunkingConfig(max_chunk_chars=200, min_chunk_chars=50, chunk_overlap_chars=30)
    chunks = chunk_document(doc, config)

    assert len(chunks) == 1
    assert huge_sentence.strip() in chunks[0].text
