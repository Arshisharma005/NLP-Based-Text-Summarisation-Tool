"""Pure text-processing helpers (no ML / framework dependencies).

Kept free of Streamlit and Transformers imports so the functions are trivial to
unit-test and reuse.
"""

from __future__ import annotations

import re

_WORD_RE = re.compile(r"\b\w[\w'-]*\b")
_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+")
_WHITESPACE_RE = re.compile(r"\s+")


class ValidationError(ValueError):
    """Raised when user input fails validation."""


def count_words(text: str) -> int:
    """Return the number of words in ``text``."""
    if not text:
        return 0
    return len(_WORD_RE.findall(text))


def clean_text(text: str) -> str:
    """Normalise whitespace while preserving sentence content."""
    if not text:
        return ""
    return _WHITESPACE_RE.sub(" ", text).strip()


def validate_input(text: str, min_words: int, max_words: int) -> str:
    """Validate and return cleaned input text.

    Raises:
        ValidationError: If the text is empty, too short, or too long.
    """
    cleaned = clean_text(text)
    if not cleaned:
        raise ValidationError("Please enter some text to summarize.")

    words = count_words(cleaned)
    if words < min_words:
        raise ValidationError(
            f"Input is too short to summarize. Please enter at least {min_words} words "
            f"(you entered {words})."
        )
    if words > max_words:
        raise ValidationError(
            f"Input is too long ({words:,} words). Please keep it under {max_words:,} words."
        )
    return cleaned


def split_sentences(text: str) -> list[str]:
    """Split text into sentences using punctuation boundaries."""
    text = text.strip()
    if not text:
        return []
    return [s.strip() for s in _SENTENCE_RE.split(text) if s.strip()]


def chunk_text(text: str, max_words: int) -> list[str]:
    """Split ``text`` into chunks of at most ``max_words`` words.

    Chunks are built along sentence boundaries where possible so that the model
    never receives a sentence cut in half. Sentences longer than ``max_words``
    are split on word boundaries as a fallback.
    """
    if max_words < 1:
        raise ValueError("max_words must be a positive integer")

    if count_words(text) <= max_words:
        return [text.strip()] if text.strip() else []

    chunks: list[str] = []
    current: list[str] = []
    current_len = 0

    for sentence in split_sentences(text):
        sentence_len = count_words(sentence)

        if sentence_len > max_words:
            if current:
                chunks.append(" ".join(current))
                current, current_len = [], 0
            words = sentence.split()
            for i in range(0, len(words), max_words):
                chunks.append(" ".join(words[i : i + max_words]))
            continue

        if current_len + sentence_len > max_words:
            chunks.append(" ".join(current))
            current, current_len = [sentence], sentence_len
        else:
            current.append(sentence)
            current_len += sentence_len

    if current:
        chunks.append(" ".join(current))

    return chunks
