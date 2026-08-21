"""Readable output for when you run an exercise by hand (`uv run python ...`)."""

from __future__ import annotations

from typing import Iterable


def print_chunks(chunks: Iterable[str], title: str = "chunks") -> None:
    chunks = list(chunks)
    print(f"\n=== {title} ({len(chunks)}) ===")
    for i, c in enumerate(chunks):
        preview = c if len(c) <= 90 else c[:87] + "..."
        print(f"[{i:>2}] ({len(c):>3} chars) {preview!r}")


def print_hits(hits, title: str = "results") -> None:
    """Print an iterable of (score, text) or objects with .score/.payload."""
    print(f"\n=== {title} ===")
    for rank, hit in enumerate(hits, 1):
        if isinstance(hit, tuple):
            score, text = hit
            print(f"{rank:>2}. score={score:+.4f}  {str(text)[:80]!r}")
        else:
            payload = getattr(hit, "payload", {}) or {}
            text = payload.get("text", "")
            print(f"{rank:>2}. score={getattr(hit, 'score', 0):+.4f}  {str(text)[:80]!r}")


def print_answer(question: str, answer: str, contexts=None) -> None:
    print(f"\nQ: {question}")
    if contexts is not None:
        print(f"   (grounded on {len(list(contexts))} retrieved chunk(s))")
    print(f"A: {answer}\n")
