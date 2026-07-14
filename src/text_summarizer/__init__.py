"""NLP-Based Text Summarization Tool package."""

from .config import LENGTH_PRESETS, AppConfig, get_config
from .summarizer import Summarizer, SummaryResult

__all__ = ["AppConfig", "get_config", "LENGTH_PRESETS", "Summarizer", "SummaryResult"]

__version__ = "1.0.0"
