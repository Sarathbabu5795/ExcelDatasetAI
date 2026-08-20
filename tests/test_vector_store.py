import numpy as np

from src.chunking import Chunk
from src.vector_store import VectorStore


def _chunk(chunk_id: str, text: str) -> Chunk:
    return Chunk(chunk_id=chunk_id, document_name="doc.xlsx", sheet_name="Sheet1", page_number=1, text=text)


def test_vector_store_round_trip_returns_closest_match():
    store = VectorStore(dimension=3)
    chunks = [_chunk("c1", "alpha"), _chunk("c2", "beta")]
    vectors = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]], dtype="float32")
    store.add(chunks, vectors)

    results = store.search(np.array([0.9, 0.1, 0.0], dtype="float32"), top_k=1)

    assert len(results) == 1
    assert results[0].chunk.chunk_id == "c1"


def test_empty_vector_store_search_returns_empty():
    store = VectorStore(dimension=3)
    assert store.is_empty()
    assert store.search(np.array([1.0, 0.0, 0.0], dtype="float32"), top_k=1) == []
