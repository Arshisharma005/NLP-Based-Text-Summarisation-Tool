"""NLP-based extractive text summarization engine.

The summarizer scores sentences using normalized word-frequency weights
(a classic extractive NLP technique) and returns the top ranked sentences
in their original order.

It uses NLTK for tokenization and stopword removal when the corresponding
data packages are available, and transparently falls back to lightweight
regex-based tokenization so summaries can still be produced fully offline.
"""

from __future__ import annotations

import re
from heapq import nlargest

try:  # NLTK is optional at runtime; we degrade gracefully without its data.
    import nltk
    from nltk.corpus import stopwords as _nltk_stopwords
    from nltk.tokenize import sent_tokenize as _nltk_sent_tokenize
    from nltk.tokenize import word_tokenize as _nltk_word_tokenize
except Exception:  # pragma: no cover - only hit when nltk is not installed
    nltk = None


# A compact English stopword list used when NLTK's corpus is unavailable.
_FALLBACK_STOPWORDS = {
    "a", "about", "above", "after", "again", "all", "am", "an", "and", "any",
    "are", "as", "at", "be", "because", "been", "before", "being", "below",
    "between", "both", "but", "by", "can", "did", "do", "does", "doing",
    "down", "during", "each", "few", "for", "from", "further", "had", "has",
    "have", "having", "he", "her", "here", "hers", "herself", "him", "himself",
    "his", "how", "i", "if", "in", "into", "is", "it", "its", "itself", "just",
    "me", "more", "most", "my", "myself", "no", "nor", "not", "now", "of",
    "off", "on", "once", "only", "or", "other", "our", "ours", "ourselves",
    "out", "over", "own", "s", "same", "she", "should", "so", "some", "such",
    "t", "than", "that", "the", "their", "theirs", "them", "themselves",
    "then", "there", "these", "they", "this", "those", "through", "to", "too",
    "under", "until", "up", "very", "was", "we", "were", "what", "when",
    "where", "which", "while", "who", "whom", "why", "will", "with", "you",
    "your", "yours", "yourself", "yourselves",
}

_WORD_RE = re.compile(r"[A-Za-z']+")
_SENT_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")


def _nltk_data_available() -> bool:
    """Return True when the NLTK tokenizer/stopword data can be loaded."""
    if nltk is None:
        return False
    try:
        _nltk_stopwords.words("english")
        _nltk_sent_tokenize("A test. Another test.")
        return True
    except Exception:
        return False


def _get_stopwords() -> set[str]:
    if _nltk_data_available():
        try:
            return set(_nltk_stopwords.words("english"))
        except Exception:
            pass
    return set(_FALLBACK_STOPWORDS)


def _split_sentences(text: str) -> list[str]:
    if _nltk_data_available():
        try:
            return _nltk_sent_tokenize(text)
        except Exception:
            pass
    sentences = _SENT_SPLIT_RE.split(text.strip())
    return [s for s in sentences if s.strip()]


def _tokenize_words(text: str) -> list[str]:
    if _nltk_data_available():
        try:
            return [w.lower() for w in _nltk_word_tokenize(text)]
        except Exception:
            pass
    return [w.lower() for w in _WORD_RE.findall(text)]


def summarize(text: str, num_sentences: int = 3) -> str:
    """Return an extractive summary of ``text``.

    Args:
        text: The input document to summarize.
        num_sentences: Maximum number of sentences to keep in the summary.

    Returns:
        The summary as a single string. If the input already has fewer
        sentences than ``num_sentences`` the (trimmed) original is returned.
    """
    if not text or not text.strip():
        return ""
    if num_sentences < 1:
        raise ValueError("num_sentences must be a positive integer")

    sentences = _split_sentences(text)
    if len(sentences) <= num_sentences:
        return " ".join(s.strip() for s in sentences)

    stop_words = _get_stopwords()

    frequencies: dict[str, float] = {}
    for word in _tokenize_words(text):
        if word.isalpha() and word not in stop_words:
            frequencies[word] = frequencies.get(word, 0.0) + 1.0

    if not frequencies:
        return " ".join(s.strip() for s in sentences[:num_sentences])

    max_freq = max(frequencies.values())
    for word in frequencies:
        frequencies[word] /= max_freq

    sentence_scores: dict[int, float] = {}
    for index, sentence in enumerate(sentences):
        for word in _tokenize_words(sentence):
            if word in frequencies:
                sentence_scores[index] = sentence_scores.get(index, 0.0) + frequencies[word]

    if not sentence_scores:
        return " ".join(s.strip() for s in sentences[:num_sentences])

    top_indices = nlargest(num_sentences, sentence_scores, key=sentence_scores.get)
    ordered = sorted(top_indices)
    return " ".join(sentences[i].strip() for i in ordered)


def summary_stats(original: str, summary: str) -> dict[str, int | float]:
    """Return simple word-count statistics comparing input and summary."""
    original_words = len(_WORD_RE.findall(original))
    summary_words = len(_WORD_RE.findall(summary))
    ratio = (summary_words / original_words * 100) if original_words else 0.0
    return {
        "original_words": original_words,
        "summary_words": summary_words,
        "reduction_percent": round(100 - ratio, 1),
    }
