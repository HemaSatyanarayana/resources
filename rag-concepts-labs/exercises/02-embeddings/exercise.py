"""Exercise 02 — Embeddings & similarity: what "nearest" actually means.

An embedding is a chunk turned into a list of floats, positioned so that similar
meanings sit close together. "Retrieval" is then just geometry: embed the
question, find the chunks whose vectors point the same way. This exercise builds
that search by brute force — no database yet — so that when exercise 03 hands the
job to Qdrant, you know exactly what it is doing for you.

WRITE THIS FILE YOURSELF, from scratch. It is empty on purpose.

The README teaches the concepts and the exact contract:

    exercises/02-embeddings/README.md

The spec imports these names — they must exist with these exact spellings:

    cosine(a, b)                    cosine similarity of two vectors
    l2_normalize(vec)               scale a vector to unit length
    top_k(query_vec, doc_vecs, k)   the k nearest, as (index, score), best first
    search(embedder, query, texts, k=3)   embed everything, then top_k

The tests inject `labrag.HashingEmbeddings` — a deterministic *lexical* fake.
It is enough to prove your geometry is right, and its blind spot (synonyms) is
part of the lesson.

Then:

    uv run pytest exercises/02-embeddings -v
"""
