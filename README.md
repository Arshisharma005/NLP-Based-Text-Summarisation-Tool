# NLP-Based-Text-Summarisation-Tool

An AI-powered NLP-based Text Summarization Tool that generates concise summaries from long text using Natural Language Processing.

It provides a small Flask web app with a modern UI where you paste a long
passage and get back an extractive summary. Summaries are produced with a
classic NLP pipeline (sentence/word tokenization, stopword removal, and
normalized word-frequency sentence scoring) built on top of NLTK, with a
regex-based fallback so it also works fully offline.

## Tech stack

- **Python 3.12**
- **Flask** — web server and JSON API
- **NLTK** — tokenization and stopwords
- **pytest** — unit tests

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Download the NLTK data used for tokenization / stopwords
python -m nltk.downloader punkt punkt_tab stopwords
```

## Run (development)

```bash
source .venv/bin/activate
python app.py
```

Then open http://localhost:5000 in your browser.

## API

`POST /api/summarize`

```bash
curl -s -X POST http://localhost:5000/api/summarize \
  -H "Content-Type: application/json" \
  -d '{"text":"<long text here>","num_sentences":3}'
```

Response:

```json
{
  "summary": "...",
  "stats": {"original_words": 70, "summary_words": 25, "reduction_percent": 64.3}
}
```

`GET /health` returns `{"status": "ok"}`.

## Test & lint

```bash
source .venv/bin/activate
python -m pytest -q          # run unit tests
python -m pyflakes app.py summarizer.py tests/test_summarizer.py   # lint
```

## Project layout

```
app.py                 Flask app (routes + JSON API)
summarizer.py          Extractive summarization engine (NLP logic)
templates/index.html   Web UI
static/                CSS + JS
tests/                 pytest unit tests
requirements.txt       Python dependencies
```
