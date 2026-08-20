"""Evaluation Agent: lightweight, dependency-free RAG quality metrics."""
from dataclasses import dataclass

from src.governance import GovernanceResult
from src.vector_store import SearchResult


@dataclass
class EvaluationResult:
    retrieval_count: int
    citation_coverage: float  # fraction of answer that references at least one source
    answer_relevance: float  # word-overlap between question and answer, 0-1 proxy
    overall_quality: str  # "good" | "fair" | "poor"


def _relevance(question: str, answer_text: str) -> float:
    q_words = {w for w in question.lower().split() if len(w) > 3}
    if not q_words:
        return 1.0
    a_words = set(answer_text.lower().split())
    overlap = len(q_words & a_words)
    return round(overlap / len(q_words), 2)


def evaluate(
    question: str,
    answer_text: str,
    results: list[SearchResult],
    governance: GovernanceResult,
) -> EvaluationResult:
    """Score a single Q&A turn using retrieval count, citation coverage, and relevance."""
    citation_coverage = 1.0 if results and "[Source" in answer_text else (0.0 if results else 1.0)
    relevance = _relevance(question, answer_text)

    score = (governance.groundedness_score + citation_coverage + relevance) / 3
    if not governance.passed:
        overall_quality = "poor"
    elif score >= 0.6:
        overall_quality = "good"
    elif score >= 0.3:
        overall_quality = "fair"
    else:
        overall_quality = "poor"

    return EvaluationResult(
        retrieval_count=len(results),
        citation_coverage=citation_coverage,
        answer_relevance=relevance,
        overall_quality=overall_quality,
    )
