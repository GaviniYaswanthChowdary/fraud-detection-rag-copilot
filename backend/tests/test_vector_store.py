import numpy as np
import pytest

from backend.app.rag.vector_store import ChromaVectorStore


@pytest.fixture
def store(tmp_path):
    return ChromaVectorStore(tmp_path / "chroma_test", collection_name="test_collection")


def _unit(vec: list[float]) -> np.ndarray:
    arr = np.asarray(vec, dtype=float)
    return arr / np.linalg.norm(arr)


def test_upsert_and_count(store):
    ids = ["a", "b", "c"]
    embeddings = np.array([_unit([1, 0, 0]), _unit([0, 1, 0]), _unit([0, 0, 1])])
    documents = ["doc a", "doc b", "doc c"]
    metadatas = [{"category": "x"}, {"category": "y"}, {"category": "z"}]

    store.upsert(ids, embeddings, documents, metadatas)
    assert store.count() == 3


def test_query_returns_nearest_by_cosine_similarity(store):
    ids = ["close", "far", "farthest"]
    embeddings = np.array([_unit([1, 0.05, 0]), _unit([0, 1, 0]), _unit([-1, 0, 0])])
    documents = ["close doc", "far doc", "farthest doc"]
    metadatas = [{"k": "close"}, {"k": "far"}, {"k": "farthest"}]
    store.upsert(ids, embeddings, documents, metadatas)

    query = _unit([1, 0, 0])
    hits = store.query(query, top_k=3)

    assert hits[0]["chunk_id"] == "close"
    assert hits[-1]["chunk_id"] == "farthest"
    # cosine distance to an identical-direction vector should be ~0
    assert hits[0]["distance"] == pytest.approx(0.0, abs=0.05)


def test_query_respects_where_filter(store):
    ids = ["a", "b"]
    embeddings = np.array([_unit([1, 0, 0]), _unit([1, 0, 0])])  # identical vectors
    documents = ["doc a", "doc b"]
    metadatas = [{"category": "case"}, {"category": "policy"}]
    store.upsert(ids, embeddings, documents, metadatas)

    hits = store.query(_unit([1, 0, 0]), top_k=5, where={"category": "policy"})
    assert len(hits) == 1
    assert hits[0]["chunk_id"] == "b"


def test_upsert_overwrites_existing_id(store):
    store.upsert(["a"], np.array([_unit([1, 0, 0])]), ["original"], [{"category": "x"}])
    store.upsert(["a"], np.array([_unit([0, 1, 0])]), ["updated"], [{"category": "y"}])

    assert store.count() == 1
    hits = store.query(_unit([0, 1, 0]), top_k=1)
    assert hits[0]["text"] == "updated"


def test_reset_clears_collection(store):
    metadatas = [{"category": "x"}, {"category": "y"}]
    store.upsert(["a", "b"], np.array([_unit([1, 0, 0]), _unit([0, 1, 0])]), ["a", "b"], metadatas)
    assert store.count() == 2

    store.reset()
    assert store.count() == 0
