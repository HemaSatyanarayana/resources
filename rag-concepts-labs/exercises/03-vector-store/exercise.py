"""Exercise 03 — The vector store: hand the vectors to Qdrant.

Exercise 02 searched by comparing the query against every document. That is O(N)
per query and dies at scale. A vector database stores your vectors in an index
(Qdrant uses HNSW) so it can find the nearest few without scanning them all, and
it stores a *payload* — arbitrary JSON — alongside each vector, so a search
result carries the chunk text and its metadata back to you.

You will create a collection, upsert points, and search — the same three calls
whether Qdrant is embedded in your test process or running in Docker.

WRITE THIS FILE YOURSELF, from scratch. It is empty on purpose.

The README teaches the concepts and the exact contract:

    exercises/03-vector-store/README.md

The spec imports these names — they must exist with these exact spellings:

    create_collection(client, name, dim, distance=Distance.COSINE)
    index_documents(client, name, embedder, docs)
    search(client, name, embedder, query, k=3)   -> list of scored points

The tests build `QdrantClient(":memory:")` — a real Qdrant, in-process. To run it
against the Docker server instead: `docker compose up -d`, set QDRANT_URL, and
use `labrag.get_qdrant_client()`.

Then:

    uv run pytest exercises/03-vector-store -v
"""
