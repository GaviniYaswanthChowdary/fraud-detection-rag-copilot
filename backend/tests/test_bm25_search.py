from backend.app.rag.bm25_search import BM25Index
from backend.app.rag.chunking import Chunk


def _chunk(chunk_id: str, text: str, document_id: str, category: str = "policy_test") -> Chunk:
    return Chunk(
        chunk_id=chunk_id,
        text=text,
        document_id=document_id,
        doc_type="policy",
        category=category,
        risk_level="medium",
        outcome=None,
        section="Body",
        tags=["test"],
        chunk_index=0,
    )


CHUNKS = [
    _chunk("a", "SOP-005 governs chargeback dispute investigation procedure.", "SOP-005"),
    _chunk("b", "Weekly grocery budgeting tips for a family of four.", "IRRELEVANT-1"),
    _chunk("c", "Card testing bursts trigger an automatic velocity block.", "SOP-003"),
    _chunk("d", "Chargeback disputes require documented evidence per policy.", "SOP-005-B"),
]


def test_exact_term_match_ranks_highest():
    index = BM25Index(CHUNKS)
    hits = index.search("SOP-005 chargeback dispute procedure", top_k=4)
    assert hits[0]["chunk_id"] == "a"


def test_zero_score_chunks_excluded():
    index = BM25Index(CHUNKS)
    hits = index.search("SOP-005", top_k=10)
    ids = {h["chunk_id"] for h in hits}
    assert "b" not in ids  # grocery budgeting chunk shares no terms with the query


def test_where_filter_restricts_candidates():
    index = BM25Index(CHUNKS)
    hits = index.search("chargeback dispute", top_k=10, where={"document_id": "SOP-005"})
    assert all(h["metadata"]["document_id"] == "SOP-005" for h in hits)
    assert len(hits) == 1


def test_hits_carry_metadata_and_score():
    index = BM25Index(CHUNKS)
    hits = index.search("velocity block card testing", top_k=1)
    assert hits[0]["metadata"]["document_id"] == "SOP-003"
    assert hits[0]["bm25_score"] > 0


def test_no_matching_terms_returns_empty():
    index = BM25Index(CHUNKS)
    hits = index.search("xyzxyz nonexistent qwerty", top_k=10)
    assert hits == []
