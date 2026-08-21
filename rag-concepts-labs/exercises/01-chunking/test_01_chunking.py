"""Spec for exercise 01 — chunking. Do not edit — make it pass."""

from __future__ import annotations

import pytest

from exercise import chunk_by_separator, chunk_fixed, chunk_words


# --- fixed-size character windows ------------------------------------------


def test_fixed_no_overlap_tiles_the_text():
    assert chunk_fixed("abcdefghij", size=5, overlap=0) == ["abcde", "fghij"]


def test_fixed_windows_step_by_size_minus_overlap():
    # size 4, overlap 1 -> step 3 -> starts at 0, 3, 6, 9
    assert chunk_fixed("abcdefghij", size=4, overlap=1) == ["abcd", "defg", "ghij", "j"]


def test_fixed_adjacent_chunks_share_overlap_characters():
    chunks = chunk_fixed("abcdefghij", size=4, overlap=2)
    # each chunk shares its last `overlap` chars with the next chunk's first
    for a, b in zip(chunks, chunks[1:]):
        assert a[-2:] == b[:2]


def test_fixed_short_text_is_a_single_chunk():
    assert chunk_fixed("hi", size=10, overlap=2) == ["hi"]


def test_fixed_rejects_overlap_not_smaller_than_size():
    with pytest.raises(ValueError):
        chunk_fixed("whatever", size=4, overlap=4)


def test_fixed_reconstructs_text_when_no_overlap():
    text = "the quick brown fox jumps"
    assert "".join(chunk_fixed(text, size=6, overlap=0)) == text


# --- word windows ----------------------------------------------------------


def test_words_no_overlap():
    text = "one two three four five"
    assert chunk_words(text, size=2, overlap=0) == ["one two", "three four", "five"]


def test_words_with_overlap_repeats_boundary_words():
    text = "one two three four five"
    # size 3, overlap 1 -> step 2 -> starts 0,2,4
    assert chunk_words(text, size=3, overlap=1) == [
        "one two three",
        "three four five",
        "five",
    ]


def test_words_collapses_runs_of_whitespace():
    assert chunk_words("a   b\n\nc", size=2, overlap=0) == ["a b", "c"]


# --- structure-aware: split on a separator ---------------------------------


def test_separator_splits_paragraphs_and_strips():
    text = "First para.\n\n  Second para.  \n\nThird."
    assert chunk_by_separator(text) == ["First para.", "Second para.", "Third."]


def test_separator_drops_empty_segments():
    text = "a\n\n\n\nb"  # the doubled blank line creates an empty middle segment
    assert chunk_by_separator(text) == ["a", "b"]


def test_separator_is_configurable():
    assert chunk_by_separator("a;b;c", separator=";") == ["a", "b", "c"]
