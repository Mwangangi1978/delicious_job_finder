"""Thin LLM wrapper for Anthropic Claude or Mistral.

The active provider can be selected explicitly with LLM_PROVIDER, or inferred
from whichever API key is present. This keeps the pipeline flexible while still
letting the repo work with a single Anthropic or Mistral key.
"""

from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-5")
MISTRAL_MODEL = os.getenv("MISTRAL_MODEL", "mistral-large-latest")
VALID_PROVIDERS = {"anthropic", "mistral"}


class NoProviderError(RuntimeError):
    pass


def provider() -> str:
    requested = os.getenv("LLM_PROVIDER", "").strip().lower()
    if requested:
        if requested not in VALID_PROVIDERS:
            raise NoProviderError(
                "Invalid LLM_PROVIDER. Set LLM_PROVIDER=anthropic or "
                "LLM_PROVIDER=mistral in .env."
            )
        if requested == "anthropic" and not os.getenv("ANTHROPIC_API_KEY"):
            raise NoProviderError(
                "LLM_PROVIDER=anthropic requires ANTHROPIC_API_KEY to be set."
            )
        if requested == "mistral" and not os.getenv("MISTRAL_API_KEY"):
            raise NoProviderError(
                "LLM_PROVIDER=mistral requires MISTRAL_API_KEY to be set."
            )
        return requested

    if os.getenv("ANTHROPIC_API_KEY"):
        return "anthropic"
    if os.getenv("MISTRAL_API_KEY"):
        return "mistral"
    raise NoProviderError(
        "No LLM key found. Set LLM_PROVIDER=anthropic|mistral or provide "
        "ANTHROPIC_API_KEY / MISTRAL_API_KEY in .env (see .env.example)."
    )


def complete(system: str, prompt: str, max_tokens: int = 2000) -> str:
    p = provider()

    if p == "anthropic":
        import anthropic

        client = anthropic.Anthropic()
        msg = client.messages.create(
            model=ANTHROPIC_MODEL,
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(b.text for b in msg.content if b.type == "text").strip()

    # Mistral — plain HTTP so it is one less dependency.
    # You can swap MISTRAL_MODEL to a hosted open model such as
    # "open-mistral-nemo" or "mistral-small-latest".
    import requests

    r = requests.post(
        "https://api.mistral.ai/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {os.environ['MISTRAL_API_KEY']}",
            "Content-Type": "application/json",
        },
        json={
            "model": MISTRAL_MODEL,
            "max_tokens": max_tokens,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
        },
        timeout=120,
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"].strip()
