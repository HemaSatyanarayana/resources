"""Shared helpers for the RAG labs.

Already written — scaffolding, not an exercise. Read it; it is short. You import
from it constantly:

    from labrag import HashingEmbeddings, cosine_similarity   # the fake embedder
    from labrag import get_qdrant_client                      # in-memory / server
    from labrag import ScriptedLLM                            # the fake generator
    from labrag import DOCUMENTS, QUERIES                     # the corpus + gold set
    from labrag import get_embeddings, get_chat_model         # real, from .env
    from labrag import TODO                                   # stub marker
"""

from labrag.corpus import BY_ID, DOCUMENTS, QUERIES, Doc, EvalQuery
from labrag.embeddings import (
    HashingEmbeddings,
    OpenAIEmbeddings,
    cosine_similarity,
    embeddings_configured,
    get_embeddings,
    tokenize,
)
from labrag.llm import (
    OpenAIChat,
    ScriptedLLM,
    get_chat_model,
    llm_configured,
)
from labrag.pretty import print_answer, print_chunks, print_hits
from labrag.todo import TODO
from labrag.vectorstore import get_qdrant_client

__all__ = [
    "TODO",
    # embeddings
    "HashingEmbeddings",
    "OpenAIEmbeddings",
    "cosine_similarity",
    "tokenize",
    "get_embeddings",
    "embeddings_configured",
    # llm
    "ScriptedLLM",
    "OpenAIChat",
    "get_chat_model",
    "llm_configured",
    # vector store
    "get_qdrant_client",
    # corpus
    "DOCUMENTS",
    "QUERIES",
    "BY_ID",
    "Doc",
    "EvalQuery",
    # pretty
    "print_chunks",
    "print_hits",
    "print_answer",
]
