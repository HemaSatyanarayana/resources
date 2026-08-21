"""Embedders: one fake (for tests), one real (for running against a provider).

An *embedder* turns text into a fixed-length vector of floats. Similar text
should land near similar text. Every exercise depends on one, and every exercise
takes it as an argument — inject the fake in tests, the real one in production —
so the same pipeline code runs both ways.

Both embedders here expose the same tiny interface, which is all the labs use:

    e.dim                       -> int, the vector length
    e.embed_query(text)         -> list[float]
    e.embed_documents([t, ...]) -> list[list[float]]

--------------------------------------------------------------------------------
`HashingEmbeddings` — the deterministic fake the tests run on
--------------------------------------------------------------------------------
It hashes each word into a bucket and L2-normalises the result (the classic
"hashing trick"). Cosine similarity between two of its vectors is therefore high
when the texts *share words* and near zero when they don't.

That makes it **lexical, not semantic** — and that is the point, twice over:

  * it is free, offline, and perfectly deterministic, so the suite is reliable;
  * its blind spot *is a lesson*. "cheap" and "inexpensive" score ~0 together,
    because they share no letters. Watching the fake miss that synonym is how
    you feel, in your hands, why real embeddings exist and why exercise 07
    (hybrid) and 09 (query rewriting) are worth doing. A real model closes that
    gap; a keyword index never does.

Do not ship it. It is a teaching instrument.
"""

from __future__ import annotations

import hashlib
import math
import os
import re
from typing import Sequence

_TOKEN = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    """Lowercase and split into alphanumeric word tokens. Used by the fake
    embedder and, in the hybrid-search lab, by your sparse index."""
    return _TOKEN.findall(text.lower())


def _hash(token: str) -> int:
    # Stable across processes and runs, unlike Python's salted built-in hash().
    return int.from_bytes(hashlib.md5(token.encode()).digest()[:8], "big")


class HashingEmbeddings:
    """Deterministic bag-of-words embedder. Lexical similarity only.

    Each word is hashed to one of `dim` buckets and counted there (term
    frequency); the vector is then L2-normalised. With a roomy `dim` collisions
    are rare, so cosine similarity tracks shared-word overlap almost exactly —
    which is what keeps the test suite deterministic.
    """

    def __init__(self, dim: int = 256):
        self.dim = dim

    def embed_query(self, text: str) -> list[float]:
        vec = [0.0] * self.dim
        for tok in tokenize(text):
            vec[_hash(tok) % self.dim] += 1.0
        norm = math.sqrt(sum(x * x for x in vec))
        if norm == 0.0:
            return vec  # empty / all-out-of-vocab text -> zero vector
        return [x / norm for x in vec]

    def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        return [self.embed_query(t) for t in texts]


def cosine_similarity(a: Sequence[float], b: Sequence[float]) -> float:
    """Cosine of the angle between two vectors, in [-1, 1].

    For L2-normalised vectors (everything `HashingEmbeddings` returns) this is
    just the dot product, and Qdrant's Cosine distance ranks by exactly this.
    """
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return dot / (na * nb)


# --- real embeddings, for running a lab "for real" --------------------------

REQUIRED_VARS = ("EMBED_BASE_URL", "EMBED_API_KEY", "EMBED_MODEL")


def embeddings_missing_vars() -> list[str]:
    return [v for v in REQUIRED_VARS if not os.environ.get(v)]


def embeddings_configured() -> bool:
    return not embeddings_missing_vars()


class OpenAIEmbeddings:
    """Thin wrapper over any OpenAI-compatible /embeddings endpoint, exposing the
    same interface as `HashingEmbeddings`."""

    def __init__(self):
        from openai import OpenAI  # lazy: only when actually used

        self._model = os.environ["EMBED_MODEL"]
        self._dim = int(os.environ["EMBED_DIM"]) if os.environ.get("EMBED_DIM") else 1536
        self._client = OpenAI(
            base_url=os.environ["EMBED_BASE_URL"],
            api_key=os.environ["EMBED_API_KEY"],
        )

    @property
    def dim(self) -> int:
        return self._dim

    def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        resp = self._client.embeddings.create(model=self._model, input=list(texts))
        return [d.embedding for d in resp.data]

    def embed_query(self, text: str) -> list[float]:
        return self.embed_documents([text])[0]


def get_embeddings():
    """Return a real embedder built from EMBED_* env vars.

    Raises RuntimeError with setup instructions when the env is incomplete. Tests
    never call this — they construct `HashingEmbeddings()` directly."""
    missing = embeddings_missing_vars()
    if missing:
        raise RuntimeError(
            "No embedder configured. Copy `.env.example` to `.env` and set "
            + ", ".join(REQUIRED_VARS)
            + f". Missing: {', '.join(missing)}. "
            "You do not need this for the tests — they use HashingEmbeddings."
        )
    return OpenAIEmbeddings()
