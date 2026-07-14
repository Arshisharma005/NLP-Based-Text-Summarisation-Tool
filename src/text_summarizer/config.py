"""Central application configuration.

All tunable settings live here so the rest of the codebase never hard-codes
model names, limits, or generation parameters. Values can be overridden with
environment variables to make deployment (Docker, Streamlit Cloud, etc.) easy.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field


@dataclass(frozen=True)
class LengthPreset:
    """Generation bounds (in tokens) for a summary length option."""

    label: str
    min_tokens: int
    max_tokens: int
    description: str


# User-selectable summary lengths shown in the UI.
LENGTH_PRESETS: dict[str, LengthPreset] = {
    "Short": LengthPreset("Short", min_tokens=20, max_tokens=60, description="A quick 1-2 sentence gist."),
    "Medium": LengthPreset("Medium", min_tokens=40, max_tokens=130, description="A balanced paragraph summary."),
    "Long": LengthPreset("Long", min_tokens=90, max_tokens=250, description="A detailed multi-paragraph summary."),
}

DEFAULT_LENGTH = "Medium"


@dataclass(frozen=True)
class AppConfig:
    """Runtime configuration for the summarization application."""

    # Hugging Face model used for abstractive summarization. distilbart-cnn is a
    # distilled BART model fine-tuned on CNN/DailyMail; it is a good CPU-friendly
    # default that balances quality and speed.
    model_name: str = field(
        default_factory=lambda: os.getenv("SUMMARIZER_MODEL", "sshleifer/distilbart-cnn-12-6")
    )

    # Minimum number of words required before we attempt summarization.
    min_input_words: int = field(default_factory=lambda: int(os.getenv("SUMMARIZER_MIN_WORDS", "20")))

    # Hard upper bound on input size to protect memory / latency (words).
    max_input_words: int = field(default_factory=lambda: int(os.getenv("SUMMARIZER_MAX_WORDS", "100000")))

    # Long documents are split into chunks of at most this many words so they
    # fit within the model's context window; each chunk is summarized and the
    # partial summaries are combined.
    chunk_size_words: int = field(default_factory=lambda: int(os.getenv("SUMMARIZER_CHUNK_WORDS", "600")))


def get_config() -> AppConfig:
    """Return the application configuration."""
    return AppConfig()
