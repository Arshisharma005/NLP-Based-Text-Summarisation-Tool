# NLP-Based Text Summarization Tool

An AI-powered, production-quality text summarization application built with
**Python**, **Streamlit**, and **Hugging Face Transformers**. Paste a long
article, report, or document and instantly get a clear, concise abstractive
summary — with configurable length, live word counts, and one-click copying.

---

## Overview

Reading long documents is time-consuming. This tool uses a fine-tuned
sequence-to-sequence transformer model (BART, distilled on the CNN/DailyMail
corpus) to generate fluent, human-readable summaries. Unlike naive extractive
approaches that only copy sentences, the model performs **abstractive
summarization** — it rewrites the key ideas in new words.

The project is structured as a real software product: a thin Streamlit
presentation layer on top of a well-tested, framework-agnostic summarization
engine that handles model loading, input validation, and automatic chunking of
large documents.

## Features

- **Abstractive summarization** powered by Hugging Face Transformers.
- **Selectable summary length** — Short, Medium, or Long.
- **Live word count** for both the input text and the generated summary.
- **Reduction metric** showing how much the text was condensed.
- **Handles large inputs** by automatically chunking long documents to fit the
  model context window and condensing the result.
- **Input validation** with clear, user-friendly error messages.
- **Loading spinner** while the summary is generated.
- **Success and error notifications** (toasts + inline banners).
- **Copy Summary** button (Clipboard API) and **Clear Text** button.
- **Modern, responsive UI** with a custom theme.
- **Fully configurable** via environment variables (model, limits, chunk size).
- **Unit-tested** core logic and **PEP 8**-friendly, modular code.

## Technologies Used

| Layer            | Technology                                   |
| ---------------- | -------------------------------------------- |
| UI / Web app     | [Streamlit](https://streamlit.io)            |
| NLP model        | [Hugging Face Transformers](https://huggingface.co/docs/transformers) |
| Deep learning    | [PyTorch](https://pytorch.org)               |
| Tokenization     | SentencePiece / Hugging Face Tokenizers      |
| Testing          | [pytest](https://pytest.org)                 |
| Language         | Python 3.10+                                 |

Default model: [`sshleifer/distilbart-cnn-12-6`](https://huggingface.co/sshleifer/distilbart-cnn-12-6)

## Folder Structure

```
.
├── app.py                              # Streamlit entry point (presentation layer)
├── src/
│   └── text_summarizer/
│       ├── __init__.py                 # Public package API
│       ├── config.py                   # App configuration & length presets
│       ├── summarizer.py               # Transformers-based summarization engine
│       ├── text_processing.py          # Validation, word count, chunking (pure functions)
│       └── ui/
│           ├── __init__.py
│           └── styles.py               # Custom CSS for the UI
├── tests/
│   ├── conftest.py
│   ├── test_text_processing.py         # Tests for pure helpers
│   └── test_summarizer.py              # Tests for the engine (model-free)
├── .streamlit/
│   └── config.toml                     # Streamlit theme & server settings
├── requirements.txt                    # Pinned dependencies
├── .gitignore
└── README.md
```

## Installation

Requires **Python 3.10+**.

```bash
# 1. Clone the repository
git clone https://github.com/Arshisharma005/NLP-Based-Text-Summarisation-Tool.git
cd NLP-Based-Text-Summarisation-Tool

# 2. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate         # On Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

> The summarization model (~1.2 GB) is downloaded automatically from the
> Hugging Face Hub the first time you generate a summary and cached locally for
> subsequent runs.

## Usage

```bash
streamlit run app.py
```

Then open the URL Streamlit prints (default http://localhost:8501), paste your
text, choose a summary length, and click **Summarize**.

### Configuration (optional)

All settings can be overridden with environment variables:

| Variable                | Default                        | Description                          |
| ----------------------- | ------------------------------ | ------------------------------------ |
| `SUMMARIZER_MODEL`      | `sshleifer/distilbart-cnn-12-6`| Hugging Face model id                |
| `SUMMARIZER_MIN_WORDS`  | `20`                           | Minimum input words                  |
| `SUMMARIZER_MAX_WORDS`  | `100000`                       | Maximum input words                  |
| `SUMMARIZER_CHUNK_WORDS`| `600`                          | Words per chunk for long documents   |

## Testing

The pure logic (validation, chunking, word counting, result metadata) is unit
tested and runs without downloading any model:

```bash
pytest -q
```

## Screenshots

> _Add screenshots or a short demo GIF here._

| Home / input | Generated summary |
| ------------ | ----------------- |
| _screenshot_ | _screenshot_      |

## Deployment

The app is a standard Streamlit application and can be deployed to:

- **Streamlit Community Cloud** — point it at `app.py`.
- **Docker / any container host** — install `requirements.txt` and run
  `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`.
- **Hugging Face Spaces** (Streamlit SDK).

For production, pre-download the model during the image build so the first
request is fast, and consider setting `HF_TOKEN` for higher Hub rate limits.

## Future Improvements

- Support for uploading `.pdf`, `.docx`, and `.txt` files.
- Multi-language summarization with language auto-detection.
- Selectable models (e.g. Pegasus, T5, LED for very long documents).
- Batch summarization and downloadable results.
- Optional extractive mode for fully offline use.
- API endpoint (FastAPI) alongside the Streamlit UI.

## License

Released under the MIT License.
