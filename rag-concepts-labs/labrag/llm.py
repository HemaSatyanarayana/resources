"""Generators: the LLM that writes the final answer from retrieved context.

RAG's last step hands the model a prompt built from the question plus the chunks
you retrieved, and asks for an answer. What you actually want to test about that
step is *not* the model's prose — it is *which context reached the prompt*. So
the fake here records every prompt it is given and returns a canned reply.

    llm = ScriptedLLM(["The capital is Paris."])
    answer = llm.complete(prompt)
    assert "Paris" in answer
    assert "Paris" in llm.last_prompt          # did retrieval put it there?

Both fake and real expose one method, `complete(prompt) -> str`, so a pipeline
written against one runs unchanged against the other.
"""

from __future__ import annotations

import os
from typing import Sequence


class ScriptedLLM:
    """Deterministic generator. Replays `replies` in order and records prompts.

    When the script runs out it falls back to `default(prompt)` — by default a
    marker string that quotes the prompt, so a test can still assert on what was
    sent even without scripting a reply.
    """

    def __init__(self, replies: Sequence[str] | None = None, default=None):
        self._replies = list(replies or [])
        self._i = 0
        self._default = default or (lambda p: f"[scripted-llm answer for prompt]:\n{p}")
        self.prompts: list[str] = []

    def complete(self, prompt: str) -> str:
        self.prompts.append(prompt)
        if self._i < len(self._replies):
            reply = self._replies[self._i]
            self._i += 1
            return reply
        return self._default(prompt)

    @property
    def call_count(self) -> int:
        return len(self.prompts)

    @property
    def last_prompt(self) -> str:
        return self.prompts[-1] if self.prompts else ""


# --- real chat model, for running a lab "for real" --------------------------

REQUIRED_VARS = ("LLM_BASE_URL", "LLM_API_KEY", "LLM_MODEL")


def llm_missing_vars() -> list[str]:
    return [v for v in REQUIRED_VARS if not os.environ.get(v)]


def llm_configured() -> bool:
    return not llm_missing_vars()


class OpenAIChat:
    """Thin wrapper over any OpenAI-compatible /chat/completions endpoint."""

    def __init__(self):
        from openai import OpenAI  # lazy

        self._model = os.environ["LLM_MODEL"]
        self._temperature = float(os.environ.get("LLM_TEMPERATURE", "0") or 0)
        self._client = OpenAI(
            base_url=os.environ["LLM_BASE_URL"],
            api_key=os.environ["LLM_API_KEY"],
        )

    def complete(self, prompt: str) -> str:
        resp = self._client.chat.completions.create(
            model=self._model,
            temperature=self._temperature,
            messages=[{"role": "user", "content": prompt}],
        )
        return resp.choices[0].message.content or ""


def get_chat_model():
    """Return a real generator built from LLM_* env vars. Tests never call this."""
    missing = llm_missing_vars()
    if missing:
        raise RuntimeError(
            "No LLM configured. Copy `.env.example` to `.env` and set "
            + ", ".join(REQUIRED_VARS)
            + f". Missing: {', '.join(missing)}. "
            "You do not need this for the tests — they use ScriptedLLM."
        )
    return OpenAIChat()
