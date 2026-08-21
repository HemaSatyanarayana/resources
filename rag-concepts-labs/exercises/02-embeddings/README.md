# 02 — Embeddings & similarity

> **Concepts:** embedding vectors · cosine similarity · normalisation · dot vs. cosine vs. Euclidean · brute-force kNN · the lexical-vs-semantic gap

## The idea

An **embedding model** maps text to a point in high-dimensional space (typically
384–3072 dimensions) such that *semantically similar text lands nearby*. That is
the entire premise of dense retrieval: if "reset my password" and "recover my
login" sit close together, you can find the second by searching for the first —
even though they share almost no words.

Retrieval is then a geometry problem with three steps:

1. Embed every chunk once, at index time. Store the vectors.
2. Embed the query at search time.
3. Return the chunks whose vectors are **nearest** the query's.

This exercise builds step 3 by hand, over a handful of chunks, comparing the
query against *every* document (brute force, O(N)). That is genuinely how search
works — a vector database (exercise 03) only adds an index so it can skip most of
the comparisons at scale. Understand the brute-force version and the database
holds no mysteries.

### What "nearest" means: three distance metrics

You must be able to name these and say when each applies — it is a standard
interview question and a real Qdrant configuration choice.

| Metric | Measures | Range | Use when |
|---|---|---|---|
| **Cosine similarity** | angle between vectors (direction) | −1 … 1 (higher = closer) | the default for text embeddings; ignores length |
| **Dot product** | direction *and* magnitude | unbounded | vectors are already normalised (then it equals cosine), or magnitude carries meaning |
| **Euclidean (L2)** | straight-line distance | 0 … ∞ (lower = closer) | when absolute position matters, e.g. some image embeddings |

For text you almost always want **cosine**, because you care that two chunks are
*about the same thing*, not that one is longer than the other. Magnitude in a
text embedding often just reflects length or word count — noise you want to
divide out. That "divide out the length" is exactly what cosine does, and it is
why cosine, dot product, and Euclidean **all rank identically once vectors are
L2-normalised**. Normalise up front and the three metrics stop disagreeing;
that's why production pipelines normalise and then use the cheapest one (dot).

### The formula, and why normalisation matters

Cosine similarity is the dot product divided by both magnitudes:

```
cos(a, b) = (a · b) / (‖a‖ · ‖b‖)       where  a · b = Σ aᵢbᵢ,  ‖a‖ = √(Σ aᵢ²)
```

**L2-normalising** a vector means dividing it by its own magnitude so `‖v‖ = 1`.
Do that to both vectors and the denominator becomes `1 · 1`, so cosine collapses
to a plain dot product — cheaper to compute and the reason vector databases
often store normalised vectors and use dot-product distance internally.

### The lesson baked into the fake embedder

The tests run on `labrag.HashingEmbeddings`, which is **lexical**: it scores text
by shared *words*, not shared *meaning*. So "reset my password" finds the
password doc (they share words) but "get my money back" **cannot** find the
refund doc (zero shared words). One of the specs asserts that miss on purpose.

That gap — lexical retrieval blind to synonyms — is the reason real embedding
models exist, and the reason exercises 07 (hybrid), 08 (reranking), and 09 (query
rewriting) exist. A real embedding model narrows the gap by understanding that
"money back" ≈ "refund". Keep this failure in your pocket; the rest of the course
is largely about closing it.

## The imports you need

```python
from __future__ import annotations

import math
```

That's all. `math.sqrt` for the magnitudes; everything else is comprehensions
and `sorted`. You are implementing the geometry yourself — do **not** import
`cosine_similarity` from `labrag`; the spec cross-checks your version against it.

For the optional demo:

```python
from labrag import HashingEmbeddings, DOCUMENTS, print_hits
```

## What to build

### 1. `cosine(a, b) -> float`

The formula above. Compute the dot product and both magnitudes; return
`dot / (‖a‖·‖b‖)`. **If either vector has zero magnitude, return `0.0`** — never
divide by zero (an all-zero embedding, e.g. of empty text, must not crash the
search or return `NaN`).

### 2. `l2_normalize(vec) -> list[float]`

Return `vec` scaled to unit length: each component divided by the magnitude. A
zero vector has no direction — return it unchanged (all zeros) rather than
dividing by zero.

`l2_normalize([3.0, 4.0])` → `[0.6, 0.8]` (magnitude was 5).

### 3. `top_k(query_vec, doc_vecs, k) -> list[tuple[int, float]]`

Brute-force nearest-neighbour. For each document vector, score it against
`query_vec` with your `cosine`. Return the `k` highest as `(index, score)` pairs,
**sorted by score descending**, and break ties by **lower index first** (so the
result is deterministic). Return at most `k` pairs.

The index is the document's position in `doc_vecs` — the caller uses it to look
up which chunk won.

### 4. `search(embedder, query, texts, k=3) -> list[tuple[int, float]]`

The whole pipeline in four lines:

1. `query_vec = embedder.embed_query(query)`
2. `doc_vecs = embedder.embed_documents(texts)`
3. `return top_k(query_vec, doc_vecs, k)`

Note the embedder is **injected**, not imported. That is the pattern the entire
course rests on: your code depends on the *interface* (`embed_query` /
`embed_documents`), so the deterministic fake drives it in tests and a real model
drives it in production — same code.

### 5. Optional: a runnable demo

```python
if __name__ == "__main__":
    from labrag import HashingEmbeddings, DOCUMENTS, print_hits

    embedder = HashingEmbeddings()
    texts = [d.text for d in DOCUMENTS]
    for q in ["how do I reset my password", "how do I get my money back"]:
        hits = search(embedder, q, texts, k=3)
        print_hits([(score, texts[i]) for i, score in hits], title=q)
```

Run it and watch the second query fail to find the refund doc. That is the
lexical blind spot, live.

## Run it

```bash
uv run pytest exercises/02-embeddings -v
uv run python exercises/02-embeddings/exercise.py
```

## Think about it

- Cosine ignores magnitude; dot product doesn't. For L2-normalised vectors they
  return the same ranking. Prove that to yourself — then explain why a vector DB
  would rather store normalised vectors and use dot product.
- Brute-force search is O(N) per query. At 10 million chunks that's 10M cosine
  computations *per request*. What has to change? (That is the entire reason
  approximate-nearest-neighbour indexes like HNSW — and Qdrant — exist. Ex 03.)
- A real embedding of "great" and "terrible" can be fairly *close*, because both
  are strong sentiment words about quality. When would that surprise you in a RAG
  system, and how is it different from the lexical fake's failures?
- Your query is one sentence; your chunks are paragraphs. Is it fair to compare
  their embeddings directly? What does that asymmetry suggest about how the
  *query* might be transformed before searching? (Exercise 09.)
- Embeddings are frozen at index time. What breaks if you swap embedding models
  but *don't* re-embed the whole corpus? Why can you never mix vectors from two
  models in one collection?

<details>
<summary>Reference solution — try first, seriously</summary>

```python
from __future__ import annotations

import math


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return dot / (na * nb)


def l2_normalize(vec):
    norm = math.sqrt(sum(x * x for x in vec))
    if norm == 0.0:
        return list(vec)
    return [x / norm for x in vec]


def top_k(query_vec, doc_vecs, k):
    scored = [(i, cosine(query_vec, dv)) for i, dv in enumerate(doc_vecs)]
    scored.sort(key=lambda pair: (-pair[1], pair[0]))   # score desc, index asc
    return scored[:k]


def search(embedder, query, texts, k=3):
    query_vec = embedder.embed_query(query)
    doc_vecs = embedder.embed_documents(texts)
    return top_k(query_vec, doc_vecs, k)
```

</details>

---

Next: [03 — Vector store](../03-vector-store) — hand the vectors to Qdrant and
let an index do the search.
