"""BGE dense embeddings via sentence-transformers.

`BAAI/bge-small-en-v1.5` is an **asymmetric** retrieval model: passages are
embedded as-is, but queries must be prefixed with an instruction string for
the model to produce vectors comparable to its passage embeddings. This is
a documented property of the BGE model family (not specific to this
project) -- skipping the query prefix silently degrades retrieval quality
without raising any error, which is why `embed_query` and `embed_texts`
are separate methods instead of one that guesses.
"""

from __future__ import annotations

import numpy as np
from sentence_transformers import SentenceTransformer

DEFAULT_MODEL_NAME = "BAAI/bge-small-en-v1.5"
QUERY_INSTRUCTION = "Represent this sentence for searching relevant passages: "


class BGEEmbedder:
    def __init__(self, model_name: str = DEFAULT_MODEL_NAME):
        self.model_name = model_name
        self._model: SentenceTransformer | None = None

    @property
    def model(self) -> SentenceTransformer:
        if self._model is None:
            self._model = SentenceTransformer(self.model_name)
        return self._model

    @property
    def dimension(self) -> int:
        return self.model.get_sentence_embedding_dimension()

    def embed_texts(self, texts: list[str]) -> np.ndarray:
        """Embed passages/documents (no instruction prefix)."""
        return np.asarray(self.model.encode(texts, normalize_embeddings=True, show_progress_bar=False))

    def embed_query(self, query: str) -> np.ndarray:
        """Embed a search query (with the BGE retrieval instruction prefix)."""
        prefixed = QUERY_INSTRUCTION + query
        return np.asarray(self.model.encode(prefixed, normalize_embeddings=True, show_progress_bar=False))
