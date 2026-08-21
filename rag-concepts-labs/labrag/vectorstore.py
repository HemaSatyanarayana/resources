"""Qdrant client factory — in-memory for tests, a real server when you ask.

`qdrant-client` can run the whole engine *inside your process*:

    QdrantClient(":memory:")     # nothing persisted, gone on exit
    QdrantClient(path="./db")    # persisted to a local folder, no server
    QdrantClient(url="http://localhost:6333")   # the docker-compose server

The API is identical across all three, which is the whole trick behind this
course: the tests hit an in-memory instance (fast, isolated, no Docker), and the
exact same calls hit the real server when you run `docker compose up` and set
`QDRANT_URL`. You learn the real client, not a mock of it.

    get_qdrant_client()            # honours QDRANT_URL, else in-memory
    get_qdrant_client(memory=True) # force in-memory (what the specs do)
"""

from __future__ import annotations

import os


def get_qdrant_client(*, memory: bool = False):
    """Build a Qdrant client.

    - `memory=True` (or no `QDRANT_URL` in the environment): a fresh in-memory
      instance. Each call is an isolated, empty database — ideal per-test.
    - otherwise: connect to `QDRANT_URL` (the docker-compose server), passing
      `QDRANT_API_KEY` if set.
    """
    from qdrant_client import QdrantClient

    url = os.environ.get("QDRANT_URL")
    if memory or not url:
        return QdrantClient(":memory:")

    api_key = os.environ.get("QDRANT_API_KEY")
    return QdrantClient(url=url, api_key=api_key or None)
