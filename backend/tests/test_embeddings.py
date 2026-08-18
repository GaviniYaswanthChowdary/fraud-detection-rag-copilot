import numpy as np
import pytest

from backend.app.rag.embeddings import BGEEmbedder

pytestmark = pytest.mark.integration


@pytest.fixture(scope="module")
def embedder():
    return BGEEmbedder()


def test_embed_texts_returns_expected_shape(embedder):
    texts = ["A card-not-present purchase was made online.", "The customer traveled internationally."]
    embeddings = embedder.embed_texts(texts)
    assert embeddings.shape == (2, embedder.dimension)


def test_embed_texts_are_unit_normalized(embedder):
    embeddings = embedder.embed_texts(["some passage text", "another passage"])
    norms = np.linalg.norm(embeddings, axis=1)
    np.testing.assert_allclose(norms, 1.0, atol=1e-4)


def test_embed_query_is_unit_normalized(embedder):
    vec = embedder.embed_query("card testing burst")
    assert np.linalg.norm(vec) == pytest.approx(1.0, abs=1e-4)


def test_embed_query_applies_instruction_prefix_differently_than_embed_texts(embedder):
    text = "account takeover via credential stuffing"
    query_vec = embedder.embed_query(text)
    passage_vec = embedder.embed_texts([text])[0]
    # The BGE query instruction prefix changes the input to the model, so the
    # resulting vector should not be identical to the unprefixed passage embedding.
    assert not np.allclose(query_vec, passage_vec, atol=1e-6)


def test_semantically_similar_texts_are_closer_than_dissimilar_ones(embedder):
    anchor = embedder.embed_query("card-not-present fraud investigation")
    similar = embedder.embed_texts(["Investigation Notes: a card-not-present transaction was flagged for review."])[0]
    dissimilar = embedder.embed_texts(["Weekly grocery budgeting tips for a family of four."])[0]

    sim_to_similar = float(np.dot(anchor, similar))
    sim_to_dissimilar = float(np.dot(anchor, dissimilar))
    assert sim_to_similar > sim_to_dissimilar
