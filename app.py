"""Streamlit entry point for the NLP-Based Text Summarization Tool.

Run locally with::

    streamlit run app.py

The heavy lifting (model loading, chunking, summarization) lives in
``src/text_summarizer``; this module is a thin presentation layer.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

# Make the ``src`` layout importable without requiring an editable install.
SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from text_summarizer import LENGTH_PRESETS, Summarizer, get_config  # noqa: E402
from text_summarizer.config import DEFAULT_LENGTH  # noqa: E402
from text_summarizer.text_processing import ValidationError, count_words, validate_input  # noqa: E402
from text_summarizer.ui import CUSTOM_CSS  # noqa: E402

CONFIG = get_config()

st.set_page_config(
    page_title="NLP Text Summarizer",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource(show_spinner=False)
def get_summarizer() -> Summarizer:
    """Load (and cache across reruns/sessions) a single Summarizer instance."""
    summarizer = Summarizer(CONFIG)
    summarizer.load()
    return summarizer


def _init_state() -> None:
    st.session_state.setdefault("input_text", "")
    st.session_state.setdefault("result", None)


def _clear_text() -> None:
    st.session_state.input_text = ""
    st.session_state.result = None


def _render_copy_button(text: str) -> None:
    """Render a client-side 'Copy summary' button using the Clipboard API."""
    payload = json.dumps(text)
    components.html(
        f"""
        <button id="copy-btn" style="
            background: linear-gradient(90deg,#6366f1,#a855f7);
            color:#fff;border:none;border-radius:10px;padding:9px 18px;
            font-size:0.9rem;font-weight:600;cursor:pointer;font-family:inherit;">
            Copy summary
        </button>
        <span id="copy-msg" style="margin-left:10px;color:#10b981;font-weight:600;
            font-family:inherit;font-size:0.9rem;"></span>
        <script>
            const btn = document.getElementById("copy-btn");
            btn.addEventListener("click", async () => {{
                try {{
                    await navigator.clipboard.writeText({payload});
                    document.getElementById("copy-msg").textContent = "Copied!";
                }} catch (e) {{
                    document.getElementById("copy-msg").textContent = "Press Ctrl+C to copy.";
                }}
            }});
        </script>
        """,
        height=48,
    )


def _render_sidebar() -> str:
    with st.sidebar:
        st.header("Settings")
        length = st.radio(
            "Summary length",
            options=list(LENGTH_PRESETS.keys()),
            index=list(LENGTH_PRESETS.keys()).index(DEFAULT_LENGTH),
            help="Controls how concise the generated summary is.",
        )
        st.caption(LENGTH_PRESETS[length].description)

        st.divider()
        st.subheader("Model")
        st.write(f"`{CONFIG.model_name}`")
        st.caption(
            "Abstractive summarization with Hugging Face Transformers. "
            "Long documents are automatically chunked to fit the model context."
        )

        st.divider()
        st.caption(
            f"Input limits: {CONFIG.min_input_words}-{CONFIG.max_input_words:,} words."
        )
    return length


def main() -> None:
    _init_state()
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    st.markdown(
        """
        <div class="app-hero">
            <h1>NLP Text Summarizer</h1>
            <p>Turn long articles, reports, and documents into clear, concise summaries
            using state-of-the-art natural language processing.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    length = _render_sidebar()

    input_col, output_col = st.columns(2, gap="large")

    with input_col:
        st.subheader("Input text")
        st.text_area(
            "Paste the text you want to summarize",
            key="input_text",
            height=340,
            placeholder="Paste an article, essay, or report here...",
            label_visibility="collapsed",
        )
        input_words = count_words(st.session_state.input_text)
        st.metric("Word count", f"{input_words:,}")

        btn_col1, btn_col2 = st.columns([1, 1])
        summarize_clicked = btn_col1.button(
            "Summarize", type="primary", use_container_width=True
        )
        btn_col2.button(
            "Clear text", on_click=_clear_text, use_container_width=True
        )

    if summarize_clicked:
        try:
            cleaned = validate_input(
                st.session_state.input_text,
                CONFIG.min_input_words,
                CONFIG.max_input_words,
            )
        except ValidationError as exc:
            st.session_state.result = None
            st.toast(str(exc), icon="⚠️")
            st.session_state.error = str(exc)
        else:
            st.session_state.error = None
            try:
                with st.spinner("Generating summary… this can take a moment on first run."):
                    summarizer = get_summarizer()
                    st.session_state.result = summarizer.summarize(cleaned, length)
                st.toast("Summary generated!", icon="✅")
            except Exception as exc:  # noqa: BLE001 - surface any runtime error to the user
                st.session_state.result = None
                st.session_state.error = f"Summarization failed: {exc}"
                st.toast("Summarization failed.", icon="❌")

    with output_col:
        st.subheader("Summary")
        error = st.session_state.get("error")
        result = st.session_state.get("result")

        if error:
            st.error(error)
        elif result and result.summary:
            st.success("Summary ready.")
            st.markdown(
                f'<div class="summary-card">{result.summary}</div>',
                unsafe_allow_html=True,
            )
            st.write("")
            m1, m2, m3 = st.columns(3)
            m1.metric("Original words", f"{result.original_word_count:,}")
            m2.metric("Summary words", f"{result.summary_word_count:,}")
            m3.metric("Reduction", f"{result.reduction_percent}%")
            st.write("")
            _render_copy_button(result.summary)
        else:
            st.info("Your summary will appear here after you click **Summarize**.")

    st.markdown(
        '<div class="app-footer">Built with Streamlit &amp; Hugging Face Transformers</div>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
