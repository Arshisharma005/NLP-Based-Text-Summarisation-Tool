const inputText = document.getElementById("input-text");
const inputCount = document.getElementById("input-count");
const numSentences = document.getElementById("num-sentences");
const summarizeBtn = document.getElementById("summarize-btn");
const summaryOutput = document.getElementById("summary-output");
const reduction = document.getElementById("reduction");

function countWords(text) {
    const matches = text.trim().match(/[A-Za-z']+/g);
    return matches ? matches.length : 0;
}

function updateCount() {
    inputCount.textContent = `${countWords(inputText.value)} words`;
}

inputText.addEventListener("input", updateCount);
updateCount();

async function summarize() {
    const text = inputText.value.trim();
    reduction.textContent = "";
    summaryOutput.classList.remove("error");

    if (!text) {
        summaryOutput.classList.add("error");
        summaryOutput.innerHTML = "<p>Please enter some text to summarise.</p>";
        return;
    }

    summarizeBtn.disabled = true;
    summarizeBtn.textContent = "Summarising...";
    summaryOutput.innerHTML = '<p class="placeholder">Working on it...</p>';

    try {
        const response = await fetch("/api/summarize", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                text,
                num_sentences: parseInt(numSentences.value, 10) || 3,
            }),
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Something went wrong.");
        }

        summaryOutput.innerHTML = `<p>${data.summary.replace(/\n/g, "<br />")}</p>`;
        if (data.stats) {
            reduction.textContent = `${data.stats.reduction_percent}% shorter`;
        }
    } catch (err) {
        summaryOutput.classList.add("error");
        summaryOutput.innerHTML = `<p>${err.message}</p>`;
    } finally {
        summarizeBtn.disabled = false;
        summarizeBtn.textContent = "Summarise";
    }
}

summarizeBtn.addEventListener("click", summarize);
