"""Spec for exercise 04 — naive RAG pipeline. Do not edit — make it pass."""

from __future__ import annotations

import pytest
from qdrant_client import QdrantClient

from labrag import DOCUMENTS, HashingEmbeddings, ScriptedLLM

from exercise import NaiveRAG, build_prompt, format_context


# --- context formatting -----------------------------------------------------


def test_format_context_numbers_each_passage_from_one():
    out = format_context(["alpha", "beta"])
    assert out == "[1] alpha\n[2] beta"


def test_format_context_includes_every_passage():
    ctx = ["first passage", "second passage", "third passage"]
    out = format_context(ctx)
    for passage in ctx:
        assert passage in out


# --- prompt assembly --------------------------------------------------------


def test_build_prompt_contains_question_and_context():
    prompt = build_prompt("What is the refund window?", ["Refunds within 14 days."])
    assert "What is the refund window?" in prompt
    assert "Refunds within 14 days." in prompt


def test_build_prompt_grounds_the_model_with_an_instruction():
    # a naive RAG prompt must tell the model to use only the context and to admit
    # ignorance — this is the first and cheapest hallucination guard.
    prompt = build_prompt("q", ["some context"]).lower()
    assert "only" in prompt
    assert "don't know" in prompt or "do not know" in prompt


# --- the pipeline -----------------------------------------------------------


@pytest.fixture
def rag():
    client = QdrantClient(":memory:")
    embedder = HashingEmbeddings()
    llm = ScriptedLLM(["To reset your password, open Settings > Security."])
    pipe = NaiveRAG(client, embedder, llm)
    pipe.ingest(DOCUMENTS)
    return pipe


def test_answer_returns_answer_contexts_and_prompt(rag):
    result = rag.answer("how do I reset my password")
    assert set(result) >= {"answer", "contexts", "prompt"}


def test_answer_uses_the_scripted_reply(rag):
    result = rag.answer("how do I reset my password")
    assert result["answer"] == "To reset your password, open Settings > Security."


def test_retrieved_context_is_the_relevant_document(rag):
    result = rag.answer("how do I reset my password", k=3)
    # doc 1 (password reset) must be among the retrieved contexts
    doc1 = next(d.text for d in DOCUMENTS if d.id == 1)
    assert doc1 in result["contexts"]


def test_retrieval_feeds_the_prompt_not_just_the_result(rag):
    # the whole point of RAG: the retrieved text must actually reach the LLM.
    rag.answer("how do I reset my password")
    doc1 = next(d.text for d in DOCUMENTS if d.id == 1)
    assert doc1 in rag.llm.last_prompt


def test_answer_respects_k(rag):
    assert len(rag.answer("billing payment invoice", k=2)["contexts"]) == 2


def test_pipeline_is_reusable_across_questions(rag):
    rag.answer("how do I reset my password")
    rag.answer("how do I authenticate api requests")
    assert rag.llm.call_count == 2
    # the second question retrieved the api doc into its prompt
    doc7 = next(d.text for d in DOCUMENTS if d.id == 7)
    assert doc7 in rag.llm.last_prompt
