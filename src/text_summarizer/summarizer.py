"""Abstractive text summarization powered by Hugging Face Transformers.

The :class:`Summarizer` wraps a seq2seq Transformers model (loaded via
``AutoModelForSeq2SeqLM``) and adds the production concerns a real app needs:
lazy model loading, chunking of long documents to fit the model context window,
beam-search generation, and structured result metadata.

Using the model/tokenizer directly (rather than a task ``pipeline``) keeps the
engine stable across Transformers major versions and gives explicit control over
generation parameters.

This module has no Streamlit dependency so it can be reused from a CLI, an API,
or unit tests. Model instances are expensive, so the calling layer (e.g. the
Streamlit app) is responsible for caching a single instance.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

from .config import LENGTH_PRESETS, AppConfig, get_config
from .text_processing import chunk_text, count_words

logger = logging.getLogger(__name__)

# Maximum number of input tokens fed to the model per chunk. BART-family models
# support 1024 positions; we leave a small margin for special tokens.
MODEL_MAX_INPUT_TOKENS = 1024


@dataclass
class SummaryResult:
    """Structured result returned by :meth:`Summarizer.summarize`."""

    summary: str
    original_word_count: int
    summary_word_count: int
    num_chunks: int

    @property
    def reduction_percent(self) -> float:
        """Percentage reduction in word count (0-100)."""
        if self.original_word_count == 0:
            return 0.0
        ratio = self.summary_word_count / self.original_word_count
        return round(max(0.0, 1.0 - ratio) * 100, 1)


class Summarizer:
    """Load a Transformers seq2seq model and summarize text with it."""

    def __init__(self, config: AppConfig | None = None) -> None:
        self._config = config or get_config()
        self._model = None  # Lazily initialised on first use.
        self._tokenizer = None
        self._torch = None

    @property
    def model_name(self) -> str:
        return self._config.model_name

    @property
    def is_loaded(self) -> bool:
        return self._model is not None

    def load(self) -> None:
        """Eagerly load the tokenizer and model.

        Separated from ``__init__`` so callers can show a loading indicator and
        so model download/initialisation failures surface with a clear message.
        """
        if self._model is not None:
            return

        # Imported lazily so importing this module (e.g. in tests) does not pay
        # the heavy Transformers/torch import cost unless a model is used.
        import torch
        from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

        logger.info("Loading summarization model: %s", self._config.model_name)
        self._tokenizer = AutoTokenizer.from_pretrained(self._config.model_name)
        self._model = AutoModelForSeq2SeqLM.from_pretrained(self._config.model_name)
        self._model.eval()
        self._torch = torch
        logger.info("Model loaded.")

    def _generate(self, text: str, min_tokens: int, max_tokens: int) -> str:
        """Run beam-search generation for a single chunk of input text."""
        inputs = self._tokenizer(
            text,
            return_tensors="pt",
            truncation=True,
            max_length=MODEL_MAX_INPUT_TOKENS,
        )
        with self._torch.no_grad():
            summary_ids = self._model.generate(
                **inputs,
                max_length=max_tokens,
                min_length=min_tokens,
                num_beams=4,
                length_penalty=2.0,
                no_repeat_ngram_size=3,
                early_stopping=True,
            )
        return self._tokenizer.decode(summary_ids[0], skip_special_tokens=True).strip()

    def summarize(self, text: str, length: str) -> SummaryResult:
        """Summarize ``text`` at the requested ``length`` preset.

        Args:
            text: Cleaned input text (see ``text_processing.validate_input``).
            length: One of the keys in :data:`config.LENGTH_PRESETS`.

        Returns:
            A :class:`SummaryResult` with the summary and word-count metadata.
        """
        if length not in LENGTH_PRESETS:
            raise ValueError(f"Unknown summary length '{length}'. Choose from {list(LENGTH_PRESETS)}.")

        self.load()
        preset = LENGTH_PRESETS[length]
        original_words = count_words(text)

        chunks = chunk_text(text, self._config.chunk_size_words)
        if not chunks:
            return SummaryResult("", 0, 0, 0)

        partial_summaries = [
            self._generate(chunk, preset.min_tokens, preset.max_tokens) for chunk in chunks
        ]
        combined = " ".join(partial_summaries).strip()

        # For multi-chunk documents, run a second condensing pass so the final
        # summary reads as one coherent piece rather than concatenated parts.
        if len(chunks) > 1 and count_words(combined) > preset.max_tokens:
            combined = self._generate(combined, preset.min_tokens, preset.max_tokens)

        return SummaryResult(
            summary=combined,
            original_word_count=original_words,
            summary_word_count=count_words(combined),
            num_chunks=len(chunks),
        )
