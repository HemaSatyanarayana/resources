"""Spec for exercise 03 — vector store (Qdrant). Do not edit — make it pass.

These tests run against an *in-memory* Qdrant embedded in the client library —
no Docker, no network. The exact same calls work against the docker-compose
server; only the client construction differs (see labrag.get_qdrant_client).
"""

from __future__ import annotations

import pytest
from qdrant_client import QdrantClient
from qdrant_client.models import Distance

from labrag import DOCUMENTS, HashingEmbeddings

from exercise import create_collection, index_documents, search

COLLECTION = "labs"


@pytest.fixture
def embedder():
    return HashingEmbeddings()


@pytest.fixture
def client(embedder):
    c = QdrantClient(":memory:")
    create_collection(c, COLLECTION, dim=embedder.dim)
    return c


@pytest.fixture
def indexed(client, embedder):
    index_documents(client, COLLECTION, embedder, DOCUMENTS)
    return client


# --- collection lifecycle ---------------------------------------------------


def test_create_collection_makes_it_exist(client):
    assert client.collection_exists(COLLECTION)


def test_create_collection_sets_dimension_and_metric(client, embedder):
    info = client.get_collection(COLLECTION)
    params = info.config.params.vectors
    assert params.size == embedder.dim
    assert params.distance == Distance.COSINE


def test_create_collection_is_idempotent(client, embedder):
    # calling it again must not raise and must leave an empty collection
    create_collection(client, COLLECTION, dim=embedder.dim)
    assert client.count(COLLECTION).count == 0


# --- indexing ---------------------------------------------------------------


def test_index_documents_upserts_one_point_per_doc(indexed):
    assert indexed.count(COLLECTION).count == len(DOCUMENTS)


def test_index_documents_uses_doc_id_as_point_id(indexed):
    got = indexed.retrieve(COLLECTION, ids=[1], with_payload=True)
    assert len(got) == 1 and got[0].id == 1


def test_index_documents_stores_text_and_metadata_in_payload(indexed):
    point = indexed.retrieve(COLLECTION, ids=[4], with_payload=True)[0]
    assert point.payload["text"] == next(d.text for d in DOCUMENTS if d.id == 4)
    assert point.payload["category"] == "billing"
    assert point.payload["year"] == 2024


# --- search -----------------------------------------------------------------


def test_search_returns_scored_points_best_first(indexed, embedder):
    hits = search(indexed, COLLECTION, embedder, "how do I reset my password", k=3)
    assert len(hits) == 3
    scores = [h.score for h in hits]
    assert scores == sorted(scores, reverse=True)


def test_search_top_hit_is_the_relevant_document(indexed, embedder):
    hits = search(indexed, COLLECTION, embedder, "how do I reset my password", k=3)
    assert hits[0].id == 1


def test_search_hit_carries_its_payload(indexed, embedder):
    hits = search(indexed, COLLECTION, embedder, "authenticate api requests", k=1)
    assert hits[0].payload["category"] == "api"
    assert "text" in hits[0].payload


def test_search_respects_the_limit(indexed, embedder):
    assert len(search(indexed, COLLECTION, embedder, "payment invoice", k=2)) == 2


def test_scores_are_cosine_in_zero_to_one(indexed, embedder):
    # normalised vectors + cosine distance -> Qdrant reports similarity in [-1, 1]
    hits = search(indexed, COLLECTION, embedder, "billing refund payment", k=5)
    assert all(-1.0001 <= h.score <= 1.0001 for h in hits)
