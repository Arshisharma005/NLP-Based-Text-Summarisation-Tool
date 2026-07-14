"""Unit tests for the summarization engine.

These tests avoid downloading a real Transformers model by overriding the
low-level ``_generate`` method, so they exercise the chunking / combining logic
deterministically and dependency-free.
"""

import pytest

from text_summarizer.config import AppConfig
from text_summarizer.summarizer import Summarizer, SummaryResult


@pytest.fixture
def fake_summarizer():
    """A Summarizer whose generation returns the first ``max_tokens`` words."""
    config = AppConfig(chunk_size_words=10)
    summ = Summarizer(config)
    # Mark as loaded so summarize() does not try to download a model.
    summ._model = object()
    summ._tokenizer = object()
    summ._generate = lambda text, min_tokens, max_tokens: " ".join(text.split()[:max_tokens])
    return summ


def test_reduction_percent():
    result = SummaryResult("a b", original_word_count=10, summary_word_count=2, num_chunks=1)
    assert result.reduction_percent == 80.0


def test_reduction_percent_zero_original():
    result = SummaryResult("", 0, 0, 0)
    assert result.reduction_percent == 0.0


def test_summarize_unknown_length(fake_summarizer):
    with pytest.raises(ValueError):
        fake_summarizer.summarize("some text here", length="Enormous")


def test_summarize_single_chunk(fake_summarizer):
    text = "one two three four five six"
    result = fake_summarizer.summarize(text, length="Short")
    assert result.num_chunks == 1
    assert result.original_word_count == 6
    assert result.summary_word_count > 0


def test_summarize_multi_chunk(fake_summarizer):
    # 40 words with chunk size 10 -> multiple chunks.
    text = " ".join(f"word{i}" for i in range(40))
    result = fake_summarizer.summarize(text, length="Medium")
    assert result.num_chunks > 1
    assert result.original_word_count == 40
    assert result.summary


def test_is_loaded_flag():
    summ = Summarizer(AppConfig())
    assert summ.is_loaded is False
    summ._model = object()
    assert summ.is_loaded is True
