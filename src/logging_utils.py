"""Append-only JSON-line logger for query/answer/governance audit trail."""
import json
from dataclasses import asdict

from src.config import GOVERNANCE_LOG_PATH
from src.evaluation import EvaluationResult
from src.governance import GovernanceResult


def log_query(
    timestamp: str,
    query: str,
    sources: list[str],
    answer: str,
    governance: GovernanceResult,
    evaluation: EvaluationResult,
) -> None:
    """Append a single structured log entry. Never include API keys or secrets."""
    entry = {
        "timestamp": timestamp,
        "query": query,
        "sources": sources,
        "answer": answer,
        "governance": asdict(governance),
        "evaluation": asdict(evaluation),
    }
    with open(GOVERNANCE_LOG_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def read_log() -> list[dict]:
    """Read all logged entries, most recent first. Returns [] if no log exists yet."""
    if not GOVERNANCE_LOG_PATH.exists():
        return []
    entries = []
    with open(GOVERNANCE_LOG_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                entries.append(json.loads(line))
    return list(reversed(entries))
