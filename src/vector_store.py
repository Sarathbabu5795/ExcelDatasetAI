"""FAISS-backed vector store for chunk similarity search."""
from dataclasses import dataclass

import faiss
import numpy as np

from src.chunking import Chunk


@dataclass
class SearchResult:
    chunk: Chunk
    score: float


class VectorStore:
    """Wraps a FAISS inner-product index over L2-normalized embeddings (cosine similarity)."""

    def __init__(self, dimension: int) -> None:
        self.dimension = dimension
        self.index = faiss.IndexFlatIP(dimension)
        self.chunks: list[Chunk] = []

    def add(self, chunks: list[Chunk], vectors: np.ndarray) -> None:
        if len(chunks) == 0:
            return
        if vectors.shape[0] != len(chunks):
            raise ValueError("Number of vectors must match number of chunks.")
        self.index.add(vectors)
        self.chunks.extend(chunks)

    def is_empty(self) -> bool:
        return self.index.ntotal == 0

    def search(self, query_vector: np.ndarray, top_k: int) -> list[SearchResult]:
        if self.is_empty():
            return []
        top_k = min(top_k, self.index.ntotal)
        query = query_vector.reshape(1, -1).astype("float32")
        scores, indices = self.index.search(query, top_k)
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:
                continue
            results.append(SearchResult(chunk=self.chunks[idx], score=float(score)))
        return results
