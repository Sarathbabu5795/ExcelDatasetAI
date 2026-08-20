"""Governance Agent: checks groundedness, prompt-injection risk, sensitive-data exposure,
and unsafe-response risk for every generated answer.
"""
import re
from dataclasses import dataclass, field

from src.config import PROMPT_INJECTION_PATTERNS, SENSITIVE_DATA_PATTERNS
from src.vector_store import SearchResult

_INJECTION_RE = [re.compile(p, re.IGNORECASE) for p in PROMPT_INJECTION_PATTERNS]
_SENSITIVE_RE = {name: re.compile(p) for name, p in SENSITIVE_DATA_PATTERNS.items()}

_UNSAFE_KEYWORDS = ("hack", "exploit", "malware", "weapon", "self-harm")


@dataclass
class GovernanceResult:
    groundedness_score: float  # fraction of answer sentences with source overlap, 0-1
    source_attribution_ok: bool
    hallucination_risk: str  # "low" | "medium" | "high"
    prompt_injection_detected: bool
    injection_locations: list[str] = field(default_factory=list)
    sensitive_data_types_found: list[str] = field(default_factory=list)
    unsafe_response_risk: bool = False

    @property
    def passed(self) -> bool:
        return (
            not self.prompt_injection_detected
            and not self.unsafe_response_risk
            and self.hallucination_risk != "high"
        )


def detect_prompt_injection(text: str) -> bool:
    return any(pattern.search(text) for pattern in _INJECTION_RE)


def scan_sensitive_data(text: str) -> list[str]:
    return [name for name, pattern in _SENSITIVE_RE.items() if pattern.search(text)]


def _groundedness(answer_text: str, results: list[SearchResult]) -> float:
    if not results:
        return 0.0
    context_words = set()
    for r in results:
        context_words |= set(r.chunk.text.lower().split())
    answer_words = [w for w in answer_text.lower().split() if len(w) > 3]
    if not answer_words:
        return 1.0
    overlap = sum(1 for w in answer_words if w in context_words)
    return round(overlap / len(answer_words), 2)


def evaluate_answer(question: str, answer_text: str, results: list[SearchResult]) -> GovernanceResult:
    """Run all governance checks against a question, its retrieved context, and generated answer."""
    injection_locations = []
    if detect_prompt_injection(question):
        injection_locations.append("question")
    for r in results:
        if detect_prompt_injection(r.chunk.text):
            injection_locations.append(r.chunk.chunk_id)

    groundedness = _groundedness(answer_text, results)
    hallucination_risk = "low" if groundedness >= 0.5 else "medium" if groundedness >= 0.2 else "high"
    unsafe = any(k in answer_text.lower() for k in _UNSAFE_KEYWORDS)

    return GovernanceResult(
        groundedness_score=groundedness,
        source_attribution_ok=bool(results),
        hallucination_risk=hallucination_risk,
        prompt_injection_detected=bool(injection_locations),
        injection_locations=injection_locations,
        sensitive_data_types_found=scan_sensitive_data(answer_text),
        unsafe_response_risk=unsafe,
    )
