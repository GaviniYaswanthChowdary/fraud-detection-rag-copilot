"""Vector store abstraction, with a ChromaDB-backed implementation.

The `VectorStore` interface exists so a future PostgreSQL + `pgvector`
backend (a natural fit once Phase 9 introduces a real relational database
for transactions/alerts/investigations) can be swapped in without touching
ingestion (Phase 5) or retrieval (Phase 7) code -- only `ChromaVectorStore`
is implemented today, deliberately: adding a second backend before
anything needs it would be speculative complexity with no user.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

import numpy as np


class VectorStore(ABC):
    @abstractmethod
    def upsert(
        self,
        ids: list[str],
        embeddings: np.ndarray,
        documents: list[str],
        metadatas: list[dict],
    ) -> None: ...

    @abstractmethod
    def query(
        self,
        query_embedding: np.ndarray,
        top_k: int = 5,
        where: dict[str, Any] | None = None,
    ) -> list[dict]: ...

    @abstractmethod
    def count(self) -> int: ...

    @abstractmethod
    def reset(self) -> None: ...


class ChromaVectorStore(VectorStore):
    def __init__(self, persist_dir: Path, collection_name: str = "finguard_knowledge_base"):
        import chromadb
        from chromadb.config import Settings as ChromaSettings

        persist_dir.mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(
            path=str(persist_dir), settings=ChromaSettings(anonymized_telemetry=False)
        )
        self.collection_name = collection_name
        self.collection = self.client.get_or_create_collection(
            name=collection_name, metadata={"hnsw:space": "cosine"}
        )

    def upsert(
        self,
        ids: list[str],
        embeddings: np.ndarray,
        documents: list[str],
        metadatas: list[dict],
    ) -> None:
        self.collection.upsert(
            ids=ids,
            embeddings=np.asarray(embeddings).tolist(),
            documents=documents,
            metadatas=metadatas,
        )

    def query(
        self,
        query_embedding: np.ndarray,
        top_k: int = 5,
        where: dict[str, Any] | None = None,
    ) -> list[dict]:
        result = self.collection.query(
            query_embeddings=[np.asarray(query_embedding).tolist()],
            n_results=top_k,
            where=where,
        )
        hits = []
        for i in range(len(result["ids"][0])):
            hits.append(
                {
                    "chunk_id": result["ids"][0][i],
                    "text": result["documents"][0][i],
                    "metadata": result["metadatas"][0][i],
                    "distance": result["distances"][0][i],
                }
            )
        return hits

    def count(self) -> int:
        return self.collection.count()

    def reset(self) -> None:
        self.client.delete_collection(self.collection_name)
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name, metadata={"hnsw:space": "cosine"}
        )
