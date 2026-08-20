"""Thin wrapper around OpenRouter's OpenAI-compatible chat completions API.

Never logs or exposes the API key.
"""
from functools import lru_cache

from openai import OpenAI

from src.config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, OPENROUTER_MODEL


class LLMConfigError(Exception):
    """Raised when the LLM client is used without a configured API key."""


@lru_cache(maxsize=1)
def get_client() -> OpenAI:
    if not OPENROUTER_API_KEY:
        raise LLMConfigError(
            "OPENROUTER_API_KEY is not set. Add it to a .env file (see .env.example)."
        )
    return OpenAI(base_url=OPENROUTER_BASE_URL, api_key=OPENROUTER_API_KEY)


def complete(system_prompt: str, user_prompt: str, max_tokens: int = 1024) -> str:
    """Send a single-turn request to the configured OpenRouter model and return the text."""
    client = get_client()
    response = client.chat.completions.create(
        model=OPENROUTER_MODEL,
        max_tokens=max_tokens,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    return (response.choices[0].message.content or "").strip()
