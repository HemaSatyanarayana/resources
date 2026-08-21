# 04 — Naive RAG

> **Concepts:** the R-A-G anatomy · prompt assembly · grounding instructions · the cheapest hallucination guard · dependency injection · testing *which context reached the model*

## The idea

You have all three parts: chunking (01), embeddings (02), a vector store (03).
This exercise wires them into the loop that gives RAG its name:

```
                 ingest (once)                    query (every question)
  ┌──────────┐   embed    ┌─────────┐    ┌──────────┐  embed  ┌─────────┐
  │ documents├───────────►│ Qdrant  │    │ question ├────────►│ Qdrant  │
  └──────────┘            └─────────┘    └──────────┘         └────┬────┘
                                                                   │ top-k chunks
                                              ┌────────────────────▼───┐
                                              │ prompt = instructions  │
                                              │        + context       │
                                              │        + question      │
                                              └────────────┬───────────┘
                                                           ▼
                                                       ┌───────┐
                                                       │  LLM  │──► answer
                                                       └───────┘
```

**R**etrieve the nearest chunks, **A**ugment the prompt with them, **G**enerate
an answer. That is the whole trick: the model is not fine-tuned, not connected
to your database, not "taught" anything. It answers from whatever text you paste
into its prompt. RAG is a *prompt construction strategy* with a search engine in
front of it.

This version is called **naive RAG** for a reason — it is the baseline every
later exercise improves on, and you should be able to rattle off its failure
modes in an interview:

| Failure | What it looks like | Which exercise fixes it |
|---|---|---|
| Retrieval misses the right chunk | synonym queries return junk | 07 hybrid, 09 rewriting |
| Right chunk retrieved, ranked 7th | k=3 cuts it off | 08 reranking |
| Redundant chunks fill the context | 3 near-duplicates, 1 useful | 08 deduplication |
| Chunk lacks context to be found | "It costs $12" — what does? | 10 contextual retrieval |
| No way to know any of this happened | vibes-based debugging | 05 evaluation |
| Model answers *anyway* when context is wrong | hallucination | the prompt, below |

### The prompt is the contract

The generation step has one job: **stop the model from using what it already
"knows".** An LLM asked "what is your refund policy?" will happily invent a
plausible refund policy. The grounding instruction —

> *Answer using ONLY the context below. If the answer is not in the context, say
> you don't know.*

— is the first and cheapest hallucination guard. It is not perfect (models still
leak prior knowledge), but interviewers expect you to name it before you name
anything fancier: it costs zero tokens of engineering and removes the most
embarrassing failure class. The escalation ladder after it: citing sources
inline, answer-verification ("does the context entail this answer?"), and
abstention thresholds on retrieval score.

Numbering each passage `[1]`, `[2]`, … matters too: it gives the model stable
handles for citation ("according to [2]…") and gives *you* a way to trace which
chunk an answer leaned on.

### Testing RAG without an API key

The pipeline takes its three collaborators — Qdrant client, embedder, LLM — as
constructor arguments. That is plain **dependency injection**, and it is why the
spec can run offline: it injects an in-memory Qdrant, the deterministic
`HashingEmbeddings`, and a `ScriptedLLM` that replays canned replies *and
records every prompt it receives*.

That last part is the insight worth keeping: the interesting assertion about a
RAG pipeline is not "was the answer good" (that tests the model, not your code)
— it is **"did the retrieved chunk actually reach the prompt?"** A pipeline can
retrieve perfectly and then drop the context on the floor while formatting; the
`llm.last_prompt` assertion catches exactly that.

## The imports you need

```python
from __future__ import annotations

from qdrant_client.models import Distance, PointStruct, VectorParams
```

- `VectorParams`, `Distance` — collection config, exactly as in exercise 03:
  vector size must match `embedder.dim`, distance is cosine.
- `PointStruct` — one point = id + vector + payload. The payload carries the
  chunk text so a search result can hand it straight to the prompt.

No LLM import — the model arrives as a constructor argument, already built.
That is the dependency-injection point above, in code form.

## What to build

### 1. `SYSTEM` — the grounding instruction

A module-level string constant. It must tell the model to answer using **only**
the provided context, and to say it **doesn't know** when the context lacks the
answer. The spec checks (case-insensitively) that the assembled prompt contains
the word `only` and the phrase `don't know` (or `do not know`).

### 2. `format_context(contexts) -> str`

Join a list of passage strings into one block, one passage per line, numbered
from **1** in square brackets:

```
[1] first passage
[2] second passage
```

Exactly `"[1] alpha\n[2] beta"` for `["alpha", "beta"]` — the spec matches the
string verbatim. (`enumerate(contexts, start=1)` is your friend.)

### 3. `build_prompt(question, contexts) -> str`

Assemble the full prompt: the `SYSTEM` instruction, the formatted context block,
then the question. A layout that reads well (and passes):

```
{SYSTEM}

Context:
{formatted context}

Question: {question}
Answer:
```

The spec only requires that the question and every context passage appear in the
prompt and that the grounding words are present — the exact layout is yours.
Ending with `Answer:` is a completion-style nudge that costs nothing.

### 4. `class NaiveRAG` — the pipeline

```python
NaiveRAG(client, embedder, llm, collection="rag")
```

Store all four on `self` (the spec reaches into `rag.llm` to inspect recorded
prompts — keep the attribute names `client`, `embedder`, `llm`, `collection`).

- **`ingest(docs)`** — (re)create the collection and upsert one point per doc.
  Drop the collection first if it exists (idempotent re-ingest), create it with
  `size=self.embedder.dim` and cosine distance, then upsert
  `PointStruct(id=doc.id, vector=embed(doc.text), payload={"text": doc.text})`
  for each doc. `docs` are `labrag.Doc` objects — `doc.id` and `doc.text`.
- **`retrieve(question, k=3)`** — embed the question, `query_points` with
  `limit=k` and `with_payload=True`, return the `.points`.
- **`answer(question, k=3)`** — the full loop: retrieve, pull each hit's
  `payload["text"]` into a `contexts` list *in retrieval order*, build the
  prompt, call `self.llm.complete(prompt)`, and return a dict with at least
  the keys `"answer"`, `"contexts"`, `"prompt"` (returning `"hits"` too is
  handy for debugging).

### 5. Optional: a runnable demo

```python
if __name__ == "__main__":
    from qdrant_client import QdrantClient
    from labrag import DOCUMENTS, HashingEmbeddings, ScriptedLLM, print_answer

    rag = NaiveRAG(QdrantClient(":memory:"), HashingEmbeddings(), ScriptedLLM())
    rag.ingest(DOCUMENTS)
    result = rag.answer("how do I reset my password")
    print_answer(result["answer"], result["contexts"])
```

The unscripted `ScriptedLLM` echoes the prompt back, so you literally see what
the model would have been asked. To run against a *real* stack: start Qdrant
with `docker compose up -d`, fill in `.env`, and swap in
`labrag.get_qdrant_client()`, `labrag.get_embeddings()`,
`labrag.get_chat_model()` — the pipeline code does not change. That is the
payoff of injecting the collaborators.

## Run it

```bash
uv run pytest exercises/04-naive-rag -v
uv run python exercises/04-naive-rag/exercise.py
```

Until you write the file, pytest reports a **collection error**
(`cannot import name 'NaiveRAG'`), not failures. That is the correct starting
point.

## Think about it

- `answer()` returns the contexts and the prompt alongside the answer. Why does
  a production RAG API almost always do the same? (Citations, debugging, evals —
  and 05 needs exactly this.)
- The grounding instruction says "say you don't know". What retrieval signal
  could let you *skip the LLM call entirely* and answer "I don't know" for free?
  (Look at the hit scores you are already getting back.)
- `ingest` embeds whole documents — this corpus is pre-chunked by design. Where
  would exercise 01's chunkers slot into `ingest` for real documents, and what
  new question does that raise about `payload`? (Chunk text vs. parent doc — held
  until exercise 10.)
- If two of your top-3 chunks say the same thing, you paid for the redundant
  tokens twice and displaced a chunk that might have helped. What would you
  overfetch-then-filter to fix it? (That is exercise 08.)
- Interview classic: *"Why RAG instead of fine-tuning?"* — fresh data without
  retraining, per-answer provenance, per-user access control on the index, and
  removing data actually removes it. Know the reverse too: fine-tuning wins for
  *style/format/skills*, not for *facts that change*.

<details>
<summary>Reference solution — try first, seriously</summary>

```python
from __future__ import annotations

from qdrant_client.models import Distance, PointStruct, VectorParams

SYSTEM = (
    "You are a helpful assistant. Answer the question using ONLY the context "
    "below. If the answer is not in the context, say you don't know."
)


def format_context(contexts):
    return "\n".join(f"[{i}] {text}" for i, text in enumerate(contexts, start=1))


def build_prompt(question, contexts):
    context_block = format_context(contexts)
    return (
        f"{SYSTEM}\n\n"
        f"Context:\n{context_block}\n\n"
        f"Question: {question}\n"
        f"Answer:"
    )


class NaiveRAG:
    def __init__(self, client, embedder, llm, collection="rag"):
        self.client = client
        self.embedder = embedder
        self.llm = llm
        self.collection = collection

    def ingest(self, docs):
        if self.client.collection_exists(self.collection):
            self.client.delete_collection(self.collection)
        self.client.create_collection(
            collection_name=self.collection,
            vectors_config=VectorParams(size=self.embedder.dim, distance=Distance.COSINE),
        )
        points = [
            PointStruct(
                id=doc.id,
                vector=self.embedder.embed_query(doc.text),
                payload={"text": doc.text},
            )
            for doc in docs
        ]
        self.client.upsert(collection_name=self.collection, points=points)

    def retrieve(self, question, k=3):
        query_vec = self.embedder.embed_query(question)
        return self.client.query_points(
            collection_name=self.collection, query=query_vec, limit=k, with_payload=True
        ).points

    def answer(self, question, k=3):
        hits = self.retrieve(question, k)
        contexts = [h.payload["text"] for h in hits]
        prompt = build_prompt(question, contexts)
        answer = self.llm.complete(prompt)
        return {"answer": answer, "contexts": contexts, "prompt": prompt, "hits": hits}
```

</details>

---

Next: [05 — Evaluation](../05-evaluation) — you now have a pipeline; before you
"improve" it, learn to measure it. Hit rate, MRR, and the gold query set.
