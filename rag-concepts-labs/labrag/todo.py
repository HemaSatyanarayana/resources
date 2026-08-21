"""A marker for the part you have not written yet.

Raise it from a stub so the module still imports while you work one piece at a
time — the spec for that piece stays red, the rest of the file keeps loading::

    def chunk_text(text, size, overlap):
        raise TODO("split text into overlapping windows")
"""

from __future__ import annotations


class TODO(NotImplementedError):
    """Raised from a stub you have not implemented. Subclass of
    NotImplementedError so `pytest` reports it distinctly from a real bug."""

    def __init__(self, hint: str = "not implemented yet"):
        super().__init__(f"TODO: {hint}")
