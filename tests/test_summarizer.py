"""Unit tests for the extractive summarization engine."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

from summarizer import summarize, summary_stats

SAMPLE = (
    "Natural language processing is a field of artificial intelligence. "
    "It focuses on the interaction between computers and human language. "
    "Text summarization is a common NLP task. "
    "Extractive summarization selects the most important sentences. "
    "Abstractive summarization generates new sentences instead. "
    "Both approaches aim to reduce the length of a document while keeping meaning. "
    "Modern tools combine these techniques to produce concise summaries."
)


def test_empty_text_returns_empty():
    assert summarize("") == ""
    assert summarize("   ") == ""


def test_summary_is_shorter_than_input():
    summary = summarize(SAMPLE, num_sentences=2)
    assert 0 < len(summary) < len(SAMPLE)


def test_summary_respects_sentence_count():
    summary = summarize(SAMPLE, num_sentences=2)
    # Count sentence-ending punctuation marks.
    endings = sum(summary.count(p) for p in ".!?")
    assert endings <= 2


def test_short_input_returned_intact():
    short = "Only one sentence here."
    assert summarize(short, num_sentences=3) == short


def test_invalid_sentence_count_raises():
    with pytest.raises(ValueError):
        summarize(SAMPLE, num_sentences=0)


def test_summary_sentences_come_from_source():
    summary = summarize(SAMPLE, num_sentences=3)
    for sentence in summary.split(". "):
        cleaned = sentence.strip().rstrip(".")
        if cleaned:
            assert cleaned in SAMPLE


def test_summary_stats():
    summary = summarize(SAMPLE, num_sentences=2)
    stats = summary_stats(SAMPLE, summary)
    assert stats["original_words"] > stats["summary_words"] > 0
    assert 0 <= stats["reduction_percent"] <= 100
