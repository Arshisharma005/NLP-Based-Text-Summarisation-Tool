"""Unit tests for the pure text-processing helpers."""

import pytest

from text_summarizer.text_processing import (
    ValidationError,
    chunk_text,
    clean_text,
    count_words,
    split_sentences,
    validate_input,
)


def test_count_words():
    assert count_words("") == 0
    assert count_words("hello world") == 2
    # "well-being" and "isn't" each count as a single token.
    assert count_words("well-being isn't one word... or two?") == 6


def test_clean_text_collapses_whitespace():
    assert clean_text("  hello   \n world \t ") == "hello world"
    assert clean_text("") == ""


def test_split_sentences():
    sentences = split_sentences("First sentence. Second one! Third? ")
    assert sentences == ["First sentence.", "Second one!", "Third?"]


def test_validate_input_empty():
    with pytest.raises(ValidationError):
        validate_input("   ", min_words=5, max_words=100)


def test_validate_input_too_short():
    with pytest.raises(ValidationError):
        validate_input("only three words here", min_words=10, max_words=100)


def test_validate_input_too_long():
    text = " ".join(["word"] * 50)
    with pytest.raises(ValidationError):
        validate_input(text, min_words=5, max_words=10)


def test_validate_input_returns_cleaned():
    text = "  This   is a   perfectly valid   input sentence here  "
    cleaned = validate_input(text, min_words=3, max_words=100)
    assert cleaned == "This is a perfectly valid input sentence here"


def test_chunk_text_no_split_when_small():
    text = "One two three four five."
    assert chunk_text(text, max_words=100) == [text]


def test_chunk_text_splits_by_sentence():
    sentence = "This sentence has exactly six words here."  # 7 words incl. "here"
    text = " ".join([sentence] * 4)
    chunks = chunk_text(text, max_words=10)
    assert len(chunks) > 1
    # Every chunk respects the word budget.
    assert all(count_words(c) <= 10 for c in chunks)
    # No content is lost.
    assert count_words(" ".join(chunks)) == count_words(text)


def test_chunk_text_handles_oversized_sentence():
    long_sentence = " ".join(["word"] * 25)  # single "sentence", no punctuation
    chunks = chunk_text(long_sentence, max_words=10)
    assert all(count_words(c) <= 10 for c in chunks)
    assert count_words(" ".join(chunks)) == 25


def test_chunk_text_invalid_max():
    with pytest.raises(ValueError):
        chunk_text("some text", max_words=0)
