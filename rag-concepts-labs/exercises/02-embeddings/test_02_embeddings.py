"""Spec for exercise 02 — embeddings & similarity. Do not edit — make it pass."""

from __future__ import annotations

import math

import pytest

from labrag import DOCUMENTS, HashingEmbeddings
from labrag import cosine_similarity as reference_cosine

from exercise import cosine, l2_normalize, search, top_k


# --- cosine similarity ------------------------------------------------------


def test_cosine_of_identical_vectors_is_one():
    assert cosine([1.0, 2.0, 3.0], [1.0, 2.0, 3.0]) == pytest.approx(1.0)


def test_cosine_of_orthogonal_vectors_is_zero():
    assert cosine([1.0, 0.0], [0.0, 1.0]) == pytest.approx(0.0)


def test_cosine_ignores_magnitude_only_direction_matters():
    # same direction, different length -> still 1.0
    assert cosine([1.0, 1.0], [5.0, 5.0]) == pytest.approx(1.0)


def test_cosine_of_zero_vector_is_zero_not_nan():
    result = cosine([0.0, 0.0], [1.0, 2.0])
    assert result == 0.0 and not math.isnan(result)


def test_cosine_matches_reference_on_real_embeddings():
    e = HashingEmbeddings()
    a = e.embed_query(DOCUMENTS[0].text)
    b = e.embed_query(DOCUMENTS[1].text)
    assert cosine(a, b) == pytest.approx(reference_cosine(a, b))


# --- L2 normalisation -------------------------------------------------------


def test_l2_normalize_gives_unit_length():
    v = l2_normalize([3.0, 4.0])
    assert math.sqrt(sum(x * x for x in v)) == pytest.approx(1.0)
    assert v == pytest.approx([0.6, 0.8])


def test_l2_normalize_preserves_direction():
    # after normalising, cosine with the original is 1.0
    original = [2.0, 1.0, 0.5]
    assert cosine(original, l2_normalize(original)) == pytest.approx(1.0)


def test_l2_normalize_of_zero_vector_stays_zero():
    assert l2_normalize([0.0, 0.0, 0.0]) == [0.0, 0.0, 0.0]


# --- top-k ------------------------------------------------------------------


def test_top_k_returns_indices_and_scores_sorted_desc():
    q = [1.0, 0.0]
    docs = [
        [0.0, 1.0],   # 0: orthogonal, score 0
        [1.0, 0.0],   # 1: identical, score 1
        [1.0, 1.0],   # 2: 45 degrees, score ~0.707
    ]
    result = top_k(q, docs, k=3)
    assert [i for i, _ in result] == [1, 2, 0]
    assert result[0][1] == pytest.approx(1.0)


def test_top_k_limits_to_k():
    q = [1.0, 0.0]
    docs = [[1.0, 0.0]] * 5
    assert len(top_k(q, docs, k=2)) == 2


def test_top_k_breaks_ties_by_index():
    q = [1.0, 0.0]
    docs = [[1.0, 0.0], [1.0, 0.0]]  # identical scores
    assert [i for i, _ in top_k(q, docs, k=2)] == [0, 1]


# --- end-to-end brute-force semantic search --------------------------------


@pytest.fixture
def embedder():
    return HashingEmbeddings()


def test_search_finds_the_lexically_matching_document(embedder):
    texts = [d.text for d in DOCUMENTS]
    result = search(embedder, "how do I reset my password", texts, k=3)
    top_index = result[0][0]
    assert DOCUMENTS[top_index].id == 1, "doc 1 is the password-reset doc"


def test_search_respects_k(embedder):
    texts = [d.text for d in DOCUMENTS]
    assert len(search(embedder, "billing invoice payment", texts, k=2)) == 2


def test_search_misses_pure_synonyms_the_lexical_blind_spot(embedder):
    # "get my money back" means 'refund' (doc 6) but shares no words with it.
    # A lexical embedder cannot bridge that gap — this is *why* real embeddings
    # and hybrid search exist. Lock the lesson in.
    texts = [d.text for d in DOCUMENTS]
    result = search(embedder, "how do I get my money back", texts, k=1)
    assert DOCUMENTS[result[0][0]].id != 6
