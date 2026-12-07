"""Qdrant access for the knowledge collection. The only module that talks to Qdrant for RAG."""

import uuid
from collections.abc import Sequence
from dataclasses import asdict
from functools import lru_cache

from qdrant_client import QdrantClient, models

from app.ai.rag.documents import Chunk
from app.core.config import get_settings

INDEXED = ("doc_id", "visibility", "language", "category")


@lru_cache
def get_client() -> QdrantClient:
    s = get_settings()
    return QdrantClient(
        url=s.qdrant_url,
        api_key=s.qdrant_api_key.get_secret_value() if s.qdrant_api_key else None,
        timeout=int(s.rag_timeout_s),
    )


def point_id(chunk_id: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"prnt-knowledge:{chunk_id}"))


def chunk_payload(chunk: Chunk, embed_model: str) -> dict:
    return asdict(chunk) | {
        "status": chunk.status,
        "content_hash": chunk.content_hash,
        "embed_model": embed_model,
    }


class KnowledgeStore:
    def __init__(self, client: QdrantClient, collection: str) -> None:
        self.client = client
        self.collection = collection

    def ensure(self, dim: int, embed_model: str) -> bool:
        """Create the collection if needed; recreate it if the embedding model changed.

        Returns True when the collection was (re)created. Vectors are derived data, so a
        model change simply rebuilds them.
        """
        if self.client.collection_exists(self.collection):
            info = self.client.get_collection(self.collection)
            size = info.config.params.vectors.size  # type: ignore[union-attr]
            sample, _ = self.client.scroll(self.collection, limit=1, with_payload=["embed_model"])
            same_model = not sample or (sample[0].payload or {}).get("embed_model") == embed_model
            if size == dim and same_model:
                return False
            self.client.delete_collection(self.collection)
        self.client.create_collection(
            self.collection,
            vectors_config=models.VectorParams(size=dim, distance=models.Distance.COSINE),
        )
        for field in INDEXED:
            self.client.create_payload_index(
                self.collection, field, field_schema=models.PayloadSchemaType.KEYWORD
            )
        return True

    def existing(self) -> dict[str, str]:
        """chunk_id -> content_hash for every stored point."""
        out: dict[str, str] = {}
        offset = None
        while True:
            points, offset = self.client.scroll(
                self.collection,
                limit=256,
                offset=offset,
                with_payload=["chunk_id", "content_hash"],
            )
            for p in points:
                payload = p.payload or {}
                out[payload["chunk_id"]] = payload["content_hash"]
            if offset is None:
                return out

    def upsert(self, chunks: Sequence[Chunk], vectors: Sequence[list[float]], model: str) -> None:
        self.client.upsert(
            self.collection,
            points=[
                models.PointStruct(
                    id=point_id(c.chunk_id), vector=v, payload=chunk_payload(c, model)
                )
                for c, v in zip(chunks, vectors, strict=True)
            ],
            wait=True,
        )

    def delete(self, chunk_ids: Sequence[str]) -> None:
        if chunk_ids:
            self.client.delete(
                self.collection,
                points_selector=models.PointIdsList(points=[point_id(c) for c in chunk_ids]),
                wait=True,
            )

    def search(self, vector: list[float], limit: int) -> list[tuple[float, dict]]:
        """Public chunks only: visibility is enforced here, never chosen by the caller or model."""
        res = self.client.query_points(
            self.collection,
            query=vector,
            limit=limit,
            with_payload=True,
            query_filter=models.Filter(
                must=[
                    models.FieldCondition(key="visibility", match=models.MatchValue(value="public"))
                ]
            ),
        )
        return [(p.score, p.payload or {}) for p in res.points]


def get_store() -> KnowledgeStore:
    return KnowledgeStore(get_client(), get_settings().rag_collection)
