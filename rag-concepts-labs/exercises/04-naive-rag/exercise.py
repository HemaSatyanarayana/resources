"""Exercise 04 — Naive RAG: retrieve, augment, generate.

Chunks (01), vectors (02), and a vector store (03) become a question-answering
pipeline: embed the question, fetch the nearest chunks, paste them into a
prompt with a grounding instruction, and let the LLM write the answer from
*that* — not from whatever it half-remembers about the world.

WRITE THIS FILE YOURSELF, from scratch. It is empty on purpose.

The README teaches the concepts and the exact contract:

    exercises/04-naive-rag/README.md

The spec imports these names — they must exist with these exact spellings:

    SYSTEM              the grounding instruction ("ONLY the context", "don't know")
    format_context      passages -> "[1] ...\n[2] ..." numbered block
    build_prompt        instruction + context + question, assembled
    NaiveRAG            the pipeline: __init__(client, embedder, llm, collection="rag")
                        with .ingest(docs), .retrieve(question, k=3),
                        .answer(question, k=3) -> {"answer", "contexts", "prompt"}

The tests inject an in-memory Qdrant, `labrag.HashingEmbeddings`, and
`labrag.ScriptedLLM` — which records every prompt, so the spec can assert the
retrieved chunk actually *reached the model*, the one thing worth testing here.

Then:

    uv run pytest exercises/04-naive-rag -v
"""
