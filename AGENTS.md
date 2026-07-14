# AGENTS.md

## Cursor Cloud specific instructions

This repo is a single Python/Flask app (an NLP text-summarization tool). Standard
setup, run, test, and lint commands live in `README.md` — use those rather than
duplicating them here.

Non-obvious notes for working in the cloud environment:

- **Use the project virtualenv.** Dependencies are installed into `.venv` (created
  by the update script). Activate it before running anything: `source .venv/bin/activate`.
  Creating a venv requires the system package `python3.12-venv` (already installed).
- **NLTK data must exist.** `summarizer.py` uses NLTK `punkt`, `punkt_tab`, and
  `stopwords`. The update script downloads them (to `~/nltk_data`). If that data is
  missing, the summarizer still works via a built-in regex/stopword fallback, so a
  missing-data situation degrades quality but does not crash.
- **Run the dev server with `python app.py`** (Flask debug server on port `5000`,
  host `0.0.0.0`). Do not use a production WSGI server for development.
- **Flask debug reloader watches Python/template/static files**, but it does NOT
  pick up newly installed dependencies or newly downloaded NLTK data — restart the
  server after changing `requirements.txt` or re-running the NLTK downloader.
