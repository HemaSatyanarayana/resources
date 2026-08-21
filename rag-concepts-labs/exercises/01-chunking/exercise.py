"""Exercise 01 — Chunking: cutting documents into retrieval units.

Retrieval does not fetch documents; it fetches *chunks*. How you cut the text
decides what a single search result can possibly contain — which makes chunking
the highest-leverage, most-underestimated decision in the whole pipeline. Before
any embedding or database, you make chunks.

WRITE THIS FILE YOURSELF, from scratch. It is empty on purpose.

The README teaches the concepts and the exact contract:

    exercises/01-chunking/README.md

The spec imports these names — they must exist with these exact spellings:

    chunk_fixed(text, size, overlap)            fixed-size character windows
    chunk_words(text, size, overlap)            fixed-size word windows
    chunk_by_separator(text, separator="\\n\\n")  structure-aware split

Then:

    uv run pytest exercises/01-chunking -v
"""
