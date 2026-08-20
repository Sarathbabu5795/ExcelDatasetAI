"""Retrieval Agent: embeds a query and returns the top-k relevant chunks with metadata."""
from src.config import TOP_K_RETRIEVAL
from src.embeddings import embed_query
from src.vector_store import SearchResult, VectorStore


def retrieve(query: str, store: VectorStore, top_k: int = TOP_K_RETRIEVAL) -> list[SearchResult]:
    """Return the top-k chunks most similar to the query, or an empty list if the store is empty."""
    if not query.strip() or store.is_empty():
        return []
    query_vector = embed_query(query)
    return store.search(query_vector, top_k)
