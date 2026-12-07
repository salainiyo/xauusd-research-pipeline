"""Pluggable embedders and vector stores.

Production: FastEmbedEmbedder (ONNX, bge-small-en-v1.5, ~130MB, no torch) and
ChromaStore (persistent, local). Tests: FakeEmbedder + InMemoryStore so the
suite runs with no model download and no network.
"""

from __future__ import annotations

import hashlib
import re
from typing import Protocol

import numpy as np


# ---------------------------------------------------------------------------
# Embedders
# ---------------------------------------------------------------------------

class Embedder(Protocol):
    dim: int

    def embed(self, texts: list[str]) -> np.ndarray: ...


class FakeEmbedder:
    """Deterministic bag-of-words hash embedder for tests (no downloads).

    Shared keywords land in the same dimensions, so cosine similarity is a
    meaningful lexical proxy. Not for production retrieval.
    """

    def __init__(self, dim: int = 256):
        self.dim = dim

    def embed(self, texts: list[str]) -> np.ndarray:
        out = np.zeros((len(texts), self.dim), dtype=np.float32)
        for i, text in enumerate(texts):
            for tok in re.findall(r"[a-z0-9]+", text.lower()):
                h = int(hashlib.md5(tok.encode()).hexdigest(), 16) % self.dim
                out[i, h] += 1.0
            norm = np.linalg.norm(out[i])
            if norm > 0:
                out[i] /= norm
        return out


class FastEmbedder:
    """ONNX bge-small-en-v1.5 via fastembed — light, offline after first pull.

    Uses a persistent cache under data/cache/fastembed so the ~130MB model is
    downloaded once and survives /tmp cleanup.
    """

    def __init__(self, model_name: str = "BAAI/bge-small-en-v1.5", cache_dir=None,
                 threads: int | None = None):
        from fastembed import TextEmbedding  # lazy import

        if cache_dir is None:
            try:
                import paths

                cache_dir = paths.CACHE / "fastembed"
                cache_dir.mkdir(parents=True, exist_ok=True)
            except Exception:
                cache_dir = None
        self._model = TextEmbedding(
            model_name=model_name, cache_dir=str(cache_dir), threads=threads
        )
        self.dim = 384

    def embed(self, texts: list[str]) -> np.ndarray:
        return np.asarray(list(self._model.embed(texts)), dtype=np.float32)


class SentenceTransformerEmbedder:
    """Optional heavy backend (pulls torch). Kept for quality comparisons."""

    def __init__(self, model_name: str = "BAAI/bge-small-en-v1.5"):
        from sentence_transformers import SentenceTransformer  # lazy import

        self._model = SentenceTransformer(model_name)
        self.dim = int(self._model.get_sentence_embedding_dimension())

    def embed(self, texts: list[str]) -> np.ndarray:
        return np.asarray(
            self._model.encode(texts, normalize_embeddings=True), dtype=np.float32
        )


# ---------------------------------------------------------------------------
# Vector stores
# ---------------------------------------------------------------------------

class VectorStore(Protocol):
    def add(self, ids, embeddings, documents, metadatas) -> None: ...
    def query(self, embedding, k, where=None) -> dict: ...
    def count(self) -> int: ...
    def book_sha_present(self, sha: str) -> bool: ...
    def reset(self) -> None: ...


class InMemoryStore:
    def __init__(self):
        self._ids: list[str] = []
        self._emb = np.zeros((0, 1), dtype=np.float32)
        self._docs: list[str] = []
        self._meta: list[dict] = []

    def add(self, ids, embeddings, documents, metadatas) -> None:
        emb = np.asarray(embeddings, dtype=np.float32)
        if self._emb.shape[0] == 0:
            self._emb = emb
        else:
            self._emb = np.vstack([self._emb, emb])
        self._ids.extend(ids)
        self._docs.extend(documents)
        self._meta.extend(metadatas)

    def query(self, embedding, k=8, where=None) -> dict:
        emb = np.asarray(embedding, dtype=np.float32).reshape(-1)
        if self._emb.shape[0] == 0:
            return {"ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]]}
        norms = np.linalg.norm(self._emb, axis=1) * max(np.linalg.norm(emb), 1e-12)
        sims = (self._emb @ emb) / np.maximum(norms, 1e-12)
        order = np.argsort(-sims)
        selected = []
        for idx in order:
            if where and not _matches(self._meta[idx], where):
                continue
            selected.append(idx)
            if len(selected) >= k:
                break
        return {
            "ids": [[self._ids[i] for i in selected]],
            "documents": [[self._docs[i] for i in selected]],
            "metadatas": [[self._meta[i] for i in selected]],
            "distances": [[float(1.0 - sims[i]) for i in selected]],
        }

    def count(self) -> int:
        return len(self._ids)

    def books(self) -> list[str]:
        return sorted({m.get("book", "") for m in self._meta if m.get("book")})

    def book_counts(self) -> dict[str, int]:
        out: dict[str, int] = {}
        for m in self._meta:
            b = m.get("book", "")
            if b:
                out[b] = out.get(b, 0) + 1
        return out

    def book_sha_present(self, sha: str) -> bool:
        return any(m.get("sha256") == sha for m in self._meta)

    def reset(self) -> None:
        self.__init__()


def _matches(meta: dict, where: dict) -> bool:
    for key, cond in where.items():
        val = meta.get(key)
        if isinstance(cond, dict):
            if "$eq" in cond and val != cond["$eq"]:
                return False
            if "$in" in cond and val not in cond["$in"]:
                return False
        elif val != cond:
            return False
    return True


class ChromaStore:
    """Persistent local Chroma store at paths.KB."""

    def __init__(self, path=None, collection: str = "trading_books"):
        import chromadb  # lazy import
        import paths

        path = path or paths.KB
        self._client = chromadb.PersistentClient(path=str(path))
        self._col = self._client.get_or_create_collection(
            name=collection, metadata={"hnsw:space": "cosine"}
        )

    def add(self, ids, embeddings, documents, metadatas) -> None:
        self._col.add(
            ids=list(ids),
            embeddings=[np.asarray(e).tolist() for e in embeddings],
            documents=list(documents),
            metadatas=list(metadatas),
        )

    def query(self, embedding, k=8, where=None) -> dict:
        return self._col.query(
            query_embeddings=[np.asarray(embedding).tolist()],
            n_results=k,
            where=where,
        )

    def count(self) -> int:
        return self._col.count()

    def books(self) -> list[str]:
        return sorted(self.book_counts())

    def book_counts(self) -> dict[str, int]:
        res = self._col.get(include=["metadatas"])
        out: dict[str, int] = {}
        for m in res.get("metadatas", []) or []:
            b = (m or {}).get("book", "")
            if b:
                out[b] = out.get(b, 0) + 1
        return out

    def book_sha_present(self, sha: str) -> bool:
        res = self._col.get(where={"sha256": sha}, limit=1)
        return len(res.get("ids", [])) > 0

    def reset(self) -> None:
        name = self._col.name
        self._client.delete_collection(name)
        self._col = self._client.get_or_create_collection(
            name=name, metadata={"hnsw:space": "cosine"}
        )
