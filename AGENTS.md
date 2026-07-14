# AGENTS.md

## Cursor Cloud specific instructions

This repo is a single Python app: a Streamlit + Hugging Face Transformers text
summarization tool. Standard setup/run/test commands live in `README.md` — use
those rather than duplicating them here.

Architecture: `app.py` is a thin Streamlit presentation layer; the real logic
lives in `src/text_summarizer/` (`config.py`, `summarizer.py`,
`text_processing.py`, `ui/`). The `src` dir is added to `sys.path` at runtime
(see the top of `app.py` and `tests/conftest.py`) — there is no editable install.

Non-obvious caveats discovered during setup:

- **Use the project virtualenv** (`source .venv/bin/activate`), created by the
  update script from `requirements.txt`. Creating a venv needs the system
  package `python3.12-venv` (already installed on the image).
- **Run the app with `streamlit run app.py`** (default port 8501). Do NOT run
  `python app.py` — it imports fine but Streamlit widgets only work under the
  `streamlit run` server.
- **Bind address matters for port-forwarding.** `.streamlit/config.toml` sets
  `server.address = "0.0.0.0"` on purpose: by default Streamlit may bind IPv6-only
  (`tcp6 :::8501`), which port-forwarders that dial `127.0.0.1` (IPv4) cannot reach,
  producing `ERR_CONNECTION_REFUSED` in the browser even though the server is up.
  Keep that setting. Verify a healthy IPv4 bind with
  `netstat -ltn | grep 8501` (expect `0.0.0.0:8501`) and
  `curl 127.0.0.1:8501/_stcore/health` (expect `200`).
- **Model download on first summary.** The default model
  `sshleifer/distilbart-cnn-12-6` (~1.2 GB) is fetched from the Hugging Face Hub
  the first time `Summarizer.summarize()` runs and cached under `~/.cache/huggingface`.
  The first summary in a fresh environment is therefore slow / network-dependent;
  later runs are fast. Override the model with the `SUMMARIZER_MODEL` env var.
- **Transformers 5.x removed the `pipeline("summarization")` task.** The engine
  intentionally uses `AutoModelForSeq2SeqLM` + `model.generate()` directly
  (in `summarizer.py`) so it is stable across Transformers major versions. Do not
  "simplify" it back to a summarization pipeline.
- **Tests are model-free.** `tests/` never downloads a model — the summarizer
  tests override the low-level `_generate` method. `pytest -q` runs in seconds.
- **Streamlit hot-reload** picks up source edits, but newly installed
  dependencies or a changed model require restarting the `streamlit run` process.
