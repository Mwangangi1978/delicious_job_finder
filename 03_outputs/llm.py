"""Thin LLM wrapper. Anthropic by default, Mistral as a keyless-ish fallback.

Provider is chosen by which key is present, so a clone with only a free Mistral
key still runs the whole pipeline.
"""

from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-5")
MISTRAL_MODEL = os.getenv("MISTRAL_MODEL", "mistral-large-latest")


class NoProviderError(RuntimeError):
    pass


def provider() -> str:
    if os.getenv("ANTHROPIC_API_KEY"):
        return "anthropic"
    if os.getenv("MISTRAL_API_KEY"):
        return "mistral"
    raise NoProviderError(
        "No LLM key found. Set ANTHROPIC_API_KEY or MISTRAL_API_KEY in .env "
        "(see .env.example)."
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

    # Mistral — plain HTTP so it is one less dependency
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
