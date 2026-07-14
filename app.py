"""Flask web application for the NLP-Based Text Summarisation Tool."""

from __future__ import annotations

from flask import Flask, jsonify, render_template, request

from summarizer import summarize, summary_stats

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/summarize", methods=["POST"])
def api_summarize():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    num_sentences = data.get("num_sentences", 3)

    if not text:
        return jsonify({"error": "Please provide some text to summarize."}), 400

    try:
        num_sentences = int(num_sentences)
    except (TypeError, ValueError):
        return jsonify({"error": "num_sentences must be an integer."}), 400

    if num_sentences < 1:
        return jsonify({"error": "num_sentences must be at least 1."}), 400

    summary = summarize(text, num_sentences=num_sentences)
    return jsonify({"summary": summary, "stats": summary_stats(text, summary)})


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
