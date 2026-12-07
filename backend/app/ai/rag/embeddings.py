"""Embedding providers. Local fastembed (ONNX, CPU) in the app; a hashing fake for tests."""

import hashlib
import math
import re
import threading
from collections.abc import Sequence
from functools import lru_cache
from typing import Protocol

from app.core.config import get_settings

# Query/passage prefixes some models were trained with; fastembed does not add them.
PREFIXES: dict[str, tuple[str, str]] = {
    "intfloat/multilingual-e5-large": ("query: ", "passage: "),
    "google/embeddinggemma-300m": ("task: search result | query: ", "title: none | text: "),
}


class Embedder(Protocol):
    name: str
    dim: int

    def embed_documents(self, texts: Sequence[str]) -> list[list[float]]: ...

    def embed_query(self, text: str) -> list[float]: ...


class FastEmbedder:
    def __init__(self, model: str, cache_dir: str | None = None) -> None:
        from fastembed import TextEmbedding  # heavy import (onnxruntime): only when used

        self.name = model
        self._model = TextEmbedding(model_name=model, cache_dir=cache_dir)
        self._q, self._p = PREFIXES.get(model, ("", ""))
        self.dim = len(self.embed_query("dimension probe"))

    def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        return [v.tolist() for v in self._model.embed([self._p + t for t in texts])]

    def embed_query(self, text: str) -> list[float]:
        return next(iter(self._model.embed([self._q + text]))).tolist()


class HashEmbedder:
    """Deterministic bag-of-words vectors (lexical overlap only). Tests and offline demo."""

    name = "hash-bow-256"
    dim = 256

    def _vec(self, text: str) -> list[float]:
        v = [0.0] * self.dim
        for word in re.findall(r"\w{3,}", text.lower()):
            h = int.from_bytes(hashlib.blake2b(word.encode(), digest_size=4).digest(), "big")
            v[h % self.dim] += 1.0
        norm = math.sqrt(sum(x * x for x in v)) or 1.0
        return [x / norm for x in v]

    def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        return [self._vec(t) for t in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._vec(text)


class QueryCache:
    """In-process LRU for query vectors (M6). Repeated questions ("Jak dlouho trvá výroba?") skip
    the ONNX run. Vectors depend only on (model, text), so entries never go stale; the cache is
    per process and dies with it. Document embeddings are not cached (ingest hashes chunks)."""

    def __init__(self, inner: Embedder, size: int = 512) -> None:
        self.inner, self.name, self.dim = inner, inner.name, inner.dim
        self._query = lru_cache(maxsize=size)(lambda text: tuple(inner.embed_query(text)))

    def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        return self.inner.embed_documents(texts)

    def embed_query(self, text: str) -> list[float]:
        return list(self._query(" ".join(text.split())))  # a copy: callers may not mutate the cache

    def cache_info(self):
        return self._query.cache_info()


_lock = threading.Lock()
_instance: Embedder | None = None


def get_embedder() -> Embedder:
    """The process-wide embedder. Thread-safe: the start-up warm-up and the first chat must not
    load (or download) the model twice."""
    global _instance
    if _instance is None:
        with _lock:
            if _instance is None:
                s = get_settings()
                if s.embed_model == HashEmbedder.name:
                    _instance = HashEmbedder()
                else:
                    _instance = QueryCache(FastEmbedder(s.embed_model, cache_dir=s.embed_cache_dir))
    return _instance


def embedder_loaded() -> bool:
    """True when get_embedder() returns without loading a model (the hash fake is instant)."""
    return _instance is not None or get_settings().embed_model == HashEmbedder.name
