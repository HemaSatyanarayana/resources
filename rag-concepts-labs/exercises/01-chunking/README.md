# 01 — Chunking

> **Concepts:** the chunk as retrieval unit · fixed-size vs. structure-aware · overlap · the size trade-off · token vs. character budgets

## The idea

A RAG system never retrieves "a document". It retrieves **chunks** — the pieces
you sliced documents into before indexing. Everything downstream inherits that
decision: the embedding represents a chunk, the vector database stores one vector
per chunk, and the LLM is handed whole chunks as context. So the first question
in RAG is not "which model" — it is **"what is one unit of retrieval?"**

Get this wrong and no amount of reranking saves you:

- **Chunks too large** — a single chunk covers three topics. Its embedding is a
  blurry average of all three, so it matches everything weakly and nothing
  strongly. You also burn context-window tokens (and money) shipping the two
  paragraphs the user didn't ask about, and you get *fewer, coarser* vectors, so
  the index discriminates poorly.
- **Chunks too small** — a chunk is one sentence with the subject two sentences
  up. "It costs $12." is useless retrieved alone: *what* costs $12? The chunk no
  longer carries enough context to answer or even to embed meaningfully.

There is no globally correct size. It depends on your documents (dense legal
prose vs. chatty support tickets) and your embedding model's sweet spot. The
skill is knowing the levers and their costs.

### The three strategies you must be able to name

| Strategy | How it cuts | Pro | Con |
|---|---|---|---|
| **Fixed-size** | every N characters/tokens | trivial, uniform, predictable | slices mid-sentence, mid-word — ignores meaning entirely |
| **Structure-aware** | on real boundaries (paragraph, heading, `\n\n`) | chunks are coherent units | sizes vary wildly; one paragraph may be huge |
| **Recursive / semantic** | try big separators, fall back to smaller, respect a size cap | best of both | more code; the production default (LangChain's `RecursiveCharacterTextSplitter`) |

This exercise builds the first two by hand. Once you have felt fixed-size
shattering a word and structure-aware producing one 4000-char monster paragraph,
the recursive splitter — "split on `\n\n`, and if a piece is still too big split
*it* on `\n`, then on spaces" — is obviously just these two composed.

### Overlap: the seam-repair trick

Fixed-size cutting will eventually put the question and its answer in *different*
chunks. **Overlap** fights this: each chunk repeats the last few units of the
previous one, so a fact straddling a boundary survives whole in at least one
chunk.

```
size=10, overlap=3     "the quick brown fox jumps over"
chunk 0:  |the quick |
chunk 1:         |ck brown f|      <- 'ck ' repeated from chunk 0
chunk 2:               |wn fox jum|
```

The cost is duplication: overlap of 20% means ~20% more chunks, more vectors,
more storage, and the same sentence can be retrieved twice. Typical production
values are 10–20% of chunk size. Zero overlap is fine for structure-aware
cutting (you're already on clean boundaries); it is risky for fixed-size.

### Characters vs. tokens — the honest footnote

Real systems chunk by **tokens**, not characters, because the embedding model
and the LLM both have *token* budgets, and 1 token ≈ 4 characters in English but
varies by language and content. This exercise uses characters and words to stay
dependency-free and deterministic — the *logic* of windowing is identical; only
the unit changes. In production you'd count tokens with the model's tokenizer
(`tiktoken` for OpenAI models). Keep that distinction crisp for interviews.

## The imports you need

You need **nothing** but the standard library — this exercise is pure string
handling, which is the point: chunking is not AI, it is text processing that
happens to matter enormously.

```python
from __future__ import annotations
```

That single line is the whole import section. `str.split()` and slicing do the
rest.

For the optional demo at the bottom:

```python
from labrag import print_chunks
```

## What to build

### 1. `chunk_fixed(text, size, overlap) -> list[str]`

Slide a window of `size` **characters** across `text`, stepping forward by
`size - overlap` each time.

- Start at index 0; append `text[start:start+size]`; advance `start` by the
  step; stop once `start` is past the end of the text.
- Adjacent chunks therefore share exactly `overlap` characters.
- If `text` is shorter than `size`, you get a single chunk (the whole text).
- **Guard the inputs:** raise `ValueError` if `overlap >= size` (the step would
  be zero or negative — an infinite loop or backwards walk) and if `size <= 0`.

Worked example — `chunk_fixed("abcdefghij", size=4, overlap=1)`: step is 3, so
starts are 0, 3, 6, 9, giving `["abcd", "defg", "ghij", "j"]`. Yes, the last
chunk is a stub `"j"` — a real and visible property of naive fixed windowing.

### 2. `chunk_words(text, size, overlap) -> list[str]`

The same sliding window, but the unit is a **word**, not a character. This is a
stand-in for token-based chunking (words are a rough proxy for tokens).

- Split on whitespace with `text.split()` — note this *collapses* runs of
  whitespace and drops empties, so `"a   b"` yields two words.
- Window `size` words, step `size - overlap` words, and `" ".join(...)` each
  window back into a string.
- Same `ValueError` guard on `overlap >= size`.

`chunk_words("one two three four five", size=2, overlap=0)` →
`["one two", "three four", "five"]`.

### 3. `chunk_by_separator(text, separator="\n\n") -> list[str]`

Structure-aware cutting. Split `text` on `separator`, `.strip()` each piece, and
**drop any piece that is empty after stripping** (blank lines between paragraphs
create empty segments you don't want as chunks).

`chunk_by_separator("First para.\n\n  Second.  \n\nThird.")` →
`["First para.", "Second.", "Third."]`.

### 4. Optional: a runnable demo

```python
if __name__ == "__main__":
    from labrag import print_chunks

    doc = (
        "Retrieval augmented generation grounds an LLM in your data.\n\n"
        "First you chunk documents. Then you embed each chunk into a vector.\n\n"
        "At query time you embed the question and fetch the nearest chunks."
    )
    print_chunks(chunk_by_separator(doc), title="by paragraph")
    print_chunks(chunk_fixed(doc, size=60, overlap=15), title="fixed 60/15")
    print_chunks(chunk_words(doc, size=8, overlap=2), title="words 8/2")
```

## Run it

```bash
uv run pytest exercises/01-chunking -v
uv run python exercises/01-chunking/exercise.py
```

While `exercise.py` has no functions in it yet, pytest reports a **collection
error** (`cannot import name 'chunk_fixed'`), not failures. That is the correct
starting point.

## Think about it

- Your embedding model was trained on ~256-token passages. What goes wrong if
  your chunks are 2000 tokens? What goes wrong if they are 20?
- Overlap duplicates text. When the *same* sentence gets retrieved as part of
  two adjacent chunks, what does that do to a top-k result list — and how might
  that hurt the answer? (This is a real failure mode; exercise 08 reranking and
  deduplication address it.)
- Structure-aware chunking gave you coherent paragraphs but wildly uneven sizes.
  How would you cap the giant ones without shattering the small ones? (You just
  described the recursive splitter.)
- A Markdown table or a code block spans many lines. What does `\n\n` splitting
  do to it, and why is "structure-aware" harder than it first looks?
- Where should a document's **title** or section heading go? If it's its own
  chunk, it's uselessly short; if it's only in chunk 0, chunks 3–9 lost their
  context. (Hold that thought — it is exactly what exercise 10's contextual /
  parent-document retrieval fixes.)

<details>
<summary>Reference solution — try first, seriously</summary>

```python
from __future__ import annotations


def chunk_fixed(text, size, overlap):
    if size <= 0:
        raise ValueError("size must be positive")
    if overlap >= size:
        raise ValueError("overlap must be smaller than size")
    step = size - overlap
    chunks = []
    start = 0
    while start < len(text):
        chunks.append(text[start:start + size])
        start += step
    return chunks


def chunk_words(text, size, overlap):
    if overlap >= size:
        raise ValueError("overlap must be smaller than size")
    words = text.split()
    step = size - overlap
    chunks = []
    start = 0
    while start < len(words):
        chunks.append(" ".join(words[start:start + size]))
        start += step
    return chunks


def chunk_by_separator(text, separator="\n\n"):
    return [part.strip() for part in text.split(separator) if part.strip()]
```

</details>

---

Next: [02 — Embeddings](../02-embeddings) — turning each chunk into a vector, and
what "nearest" means.
