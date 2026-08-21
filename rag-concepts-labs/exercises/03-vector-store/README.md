# 03 — The vector store (Qdrant)

> **Concepts:** collections · points · payloads · distance config · upsert · `query_points` · HNSW & ANN · why a database beats brute force

## The idea

A **vector database** does two things your Python list couldn't:

1. **It indexes.** Brute-force kNN (exercise 02) compares the query to every
   vector — fine for 12 docs, fatal for 12 million. Qdrant builds an **HNSW**
   index (Hierarchical Navigable Small World: a layered graph you can greedily
   walk toward the query's neighbourhood). Search becomes ~O(log N) instead of
   O(N), at the cost of being **approximate** — ANN, approximate nearest
   neighbour. You trade a sliver of recall for orders of magnitude of speed, and
   the trade is tunable.
2. **It stores a payload.** Each vector carries arbitrary JSON — the chunk text,
   its source, category, timestamps. So a search returns not just "point #47 at
   distance 0.12" but the actual text to feed the LLM and the metadata to filter
   on (exercise 06).

### Qdrant's vocabulary — learn these words

| Term | What it is |
|---|---|
| **Collection** | a named table of vectors that all share one dimension and one distance metric |
| **Point** | one row: an `id`, a `vector`, and an optional `payload` (dict) |
| **Vector config** | the collection's fixed `size` (dimension) and `distance` (Cosine / Dot / Euclid) |
| **Upsert** | insert-or-replace a point by id (idempotent — re-indexing the same id overwrites) |
| **`query_points`** | the search call: give it a query vector and a `limit`, get back scored points |

Two rules that trip everyone up:

- **Dimension is fixed at collection creation.** Every vector you upsert must be
  exactly `size` long. This is why you can never mix two embedding models in one
  collection — different models, different dimensions and different geometry.
- **The distance metric is fixed too.** You pick Cosine / Dot / Euclid when you
  create the collection; Qdrant's returned `score` is in that metric. With Cosine
  the score is similarity in `[-1, 1]`, higher is nearer. (Internally Qdrant
  normalises vectors for Cosine, so it can rank with a fast dot product — exactly
  the trick from exercise 02.)

### The same client, three backends

`qdrant-client` runs the engine three ways behind one identical API:

```python
QdrantClient(":memory:")                     # in-process, ephemeral  -> the tests
QdrantClient(path="./qdrant_local")          # in-process, on disk     -> quick local dev
QdrantClient(url="http://localhost:6333")    # the docker-compose server -> production-like
```

Every call in this exercise is byte-for-byte the same across all three. That is
why the suite can be fast and Docker-free while teaching you the *real* client —
`labrag.get_qdrant_client()` picks the server when `QDRANT_URL` is set, in-memory
otherwise.

## The imports you need

```python
from __future__ import annotations

from qdrant_client.models import Distance, PointStruct, VectorParams
```

**`VectorParams`** — the vector config for a collection: `VectorParams(size=...,
distance=...)`. Passed to `create_collection` as `vectors_config`.

**`Distance`** — the metric enum: `Distance.COSINE`, `Distance.DOT`,
`Distance.EUCLID`. You want `COSINE` for these text embeddings.

**`PointStruct`** — one point to upsert: `PointStruct(id=..., vector=[...],
payload={...})`.

You do **not** import `QdrantClient` here — the client is *injected* into every
function (the spec passes an in-memory one; production passes a server one), the
same dependency-injection pattern as the embedder.

For the optional demo:

```python
from labrag import get_qdrant_client, HashingEmbeddings, DOCUMENTS, print_hits
```

## What to build

### 1. `create_collection(client, name, dim, distance=Distance.COSINE)`

Create a collection named `name` holding `dim`-dimensional vectors compared by
`distance`.

- **Make it idempotent / safe to re-run:** if the collection already exists,
  delete it first, then create. (Use `client.collection_exists(name)` and
  `client.delete_collection(name)`.) Re-running your indexing script should give
  a clean collection, not an error and not stale points.
- Create with `client.create_collection(collection_name=name,
  vectors_config=VectorParams(size=dim, distance=distance))`.

### 2. `index_documents(client, name, embedder, docs)`

Embed every doc and upsert it as a point.

For each `doc` (a `labrag.Doc` with `.id`, `.text`, `.category`, `.product`,
`.year`) build a `PointStruct` with:

- `id=doc.id`
- `vector=embedder.embed_query(doc.text)`
- `payload={"text": doc.text, "category": doc.category, "product": doc.product,
  "year": doc.year}`

Then upsert them **in one call**: `client.upsert(collection_name=name,
points=points)`. Batching the upsert matters at scale — one round trip beats N.

Storing `text` in the payload is not optional bookkeeping: at search time the
vector is useless to the LLM, but `payload["text"]` *is* the chunk you'll put in
the prompt. The metadata fields set up exercise 06's filtering.

### 3. `search(client, name, embedder, query, k=3) -> list of scored points`

1. Embed the query: `query_vec = embedder.embed_query(query)`.
2. `result = client.query_points(collection_name=name, query=query_vec, limit=k,
   with_payload=True)`.
3. `return result.points` — a list of scored points, best first. Each has `.id`,
   `.score`, and `.payload`.

`with_payload=True` is what makes the text and metadata come back; without it you
get bare ids and scores.

### 4. Optional: a runnable demo (works against Docker)

```python
if __name__ == "__main__":
    from labrag import get_qdrant_client, HashingEmbeddings, DOCUMENTS, print_hits

    client = get_qdrant_client()       # server if QDRANT_URL set, else in-memory
    embedder = HashingEmbeddings()
    create_collection(client, "demo", dim=embedder.dim)
    index_documents(client, "demo", embedder, DOCUMENTS)

    hits = search(client, "demo", embedder, "how do I reset my password", k=3)
    print_hits(hits, title="password query")
```

Start the server first to watch points land in a real database:

```bash
docker compose up -d
QDRANT_URL=http://localhost:6333 uv run python exercises/03-vector-store/exercise.py
# then open http://localhost:6333/dashboard
```

## Run it

```bash
uv run pytest exercises/03-vector-store -v            # in-memory, no Docker
uv run python exercises/03-vector-store/exercise.py   # demo
```

## Think about it

- HNSW is *approximate*. It can miss a true nearest neighbour. When is that
  acceptable, and what knobs (Qdrant's `hnsw_config`: `m`, `ef_construct`, and
  search-time `ef`) trade recall for speed? Why is "approximate" almost always
  the right call?
- You upserted point id 4 twice (say, after editing the doc). What happened to
  the old vector? Now — how do you handle a *deleted* source document so its
  chunk stops showing up? (Payload-based deletes; exercise 06's filters.)
- The collection's dimension is frozen. You want to upgrade from a 384-dim model
  to a 1536-dim one. Walk through the migration. Why can't it be in-place?
- Cosine vs. Dot: if you L2-normalise your vectors yourself before upserting,
  does the choice still matter? (You proved the answer in exercise 02.)
- Your payload stores the full chunk text — potentially gigabytes across the
  corpus. What are the alternatives (store only an id and fetch text elsewhere),
  and what do they cost you in round trips?

<details>
<summary>Reference solution — try first, seriously</summary>

```python
from __future__ import annotations

from qdrant_client.models import Distance, PointStruct, VectorParams


def create_collection(client, name, dim, distance=Distance.COSINE):
    if client.collection_exists(name):
        client.delete_collection(name)
    client.create_collection(
        collection_name=name,
        vectors_config=VectorParams(size=dim, distance=distance),
    )


def index_documents(client, name, embedder, docs):
    points = [
        PointStruct(
            id=doc.id,
            vector=embedder.embed_query(doc.text),
            payload={
                "text": doc.text,
                "category": doc.category,
                "product": doc.product,
                "year": doc.year,
            },
        )
        for doc in docs
    ]
    client.upsert(collection_name=name, points=points)


def search(client, name, embedder, query, k=3):
    query_vec = embedder.embed_query(query)
    result = client.query_points(
        collection_name=name, query=query_vec, limit=k, with_payload=True
    )
    return result.points
```

</details>

---

Next: [04 — Naive RAG](../04-naive-rag) — connect retrieval to an LLM and answer
a question end-to-end.
