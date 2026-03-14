// ============================================================
// script.js — Frontend Logic
// Handles all user interactions and API communication
// ============================================================


// ── Get all DOM elements ──────────────────────────────────────
const textTab        = document.getElementById("text-tab");
const urlTab         = document.getElementById("url-tab");
const textInputArea  = document.getElementById("text-input-area");
const urlInputArea   = document.getElementById("url-input-area");
const textInput      = document.getElementById("text-input");
const urlInput       = document.getElementById("url-input");
const summarizeBtn   = document.getElementById("summarize-btn");
const charCount      = document.getElementById("char-count");
const loadingOverlay = document.getElementById("loading-overlay");
const summaryContent = document.getElementById("summary-content");
const errorBox       = document.getElementById("error-box");
const errorMsg       = document.getElementById("error-msg");
const copyBtn        = document.getElementById("copy-btn");
const articleTitle   = document.getElementById("article-title");
const compressionBadge = document.getElementById("compression-badge");

// ── Stats elements ────────────────────────────────────────────
const statOriginalWords  = document.getElementById("stat-original-words");
const statSummaryWords   = document.getElementById("stat-summary-words");
const statCompression    = document.getElementById("stat-compression");
const statOriginalTime   = document.getElementById("stat-original-time");
const statSummaryTime    = document.getElementById("stat-summary-time");
const statTimeSaved      = document.getElementById("stat-time-saved");

// ── Track current mode and length ────────────────────────────
let currentMode   = "text";   // "text" or "url"
let currentLength = "medium"; // "short", "medium", "detailed"
let currentSummary = "";      // stores last summary for copy


// ── Tab Switching (Text / URL) ────────────────────────────────
textTab.addEventListener("click", () => {
    currentMode = "text";
    textTab.classList.add("active");
    urlTab.classList.remove("active");
    textInputArea.style.display = "block";
    urlInputArea.style.display  = "none";
});

urlTab.addEventListener("click", () => {
    currentMode = "url";
    urlTab.classList.add("active");
    textTab.classList.remove("active");
    urlInputArea.style.display  = "block";
    textInputArea.style.display = "none";
});


// ── Length Buttons (Short / Medium / Detailed) ────────────────
document.querySelectorAll(".length-btn").forEach(btn => {
    btn.addEventListener("click", () => {
        document.querySelectorAll(".length-btn").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        currentLength = btn.dataset.length;
    });
});


// ── Live Character Count ──────────────────────────────────────
textInput.addEventListener("input", () => {
    const words = textInput.value.trim().split(/\s+/).filter(w => w.length > 0).length;
    const chars = textInput.value.length;
    charCount.textContent = `${words} words · ${chars} characters`;

    // Warn if text is too short
    if (words > 0 && words < 50) {
        charCount.classList.add("warning");
        charCount.textContent += " (minimum 50 words required)";
    } else {
        charCount.classList.remove("warning");
    }
});


// ── Show Error Message ────────────────────────────────────────
function showError(message) {
    errorMsg.textContent = message;
    errorBox.classList.add("active");
    loadingOverlay.classList.remove("active");
    summaryContent.style.display = "block";
    summarizeBtn.disabled = false;
    summarizeBtn.innerHTML = `<span>✨</span> Summarize`;
}


// ── Hide Error Message ────────────────────────────────────────
function hideError() {
    errorBox.classList.remove("active");
}


// ── Show Loading State ────────────────────────────────────────
function showLoading() {
    hideError();
    summaryContent.style.display   = "none";
    loadingOverlay.classList.add("active");
    summarizeBtn.disabled = true;
    summarizeBtn.innerHTML = `<span class="spinner-inline"></span> Summarizing...`;
    articleTitle.style.display     = "none";
    compressionBadge.style.display = "none";
    copyBtn.style.display          = "none";
}


// ── Update Stats Cards ────────────────────────────────────────
function updateStats(stats) {
    statOriginalWords.textContent = stats.original_words.toLocaleString();
    statSummaryWords.textContent  = stats.summary_words.toLocaleString();
    statCompression.textContent   = stats.compression + "%";
    statOriginalTime.textContent  = stats.original_read_time + " min";
    statSummaryTime.textContent   = stats.summary_read_time + " min";
    statTimeSaved.textContent     = stats.time_saved + " min";
}


// ── Display Summary Result ────────────────────────────────────
function showResult(data) {
    loadingOverlay.classList.remove("active");
    summaryContent.style.display = "block";
    summarizeBtn.disabled        = false;
    summarizeBtn.innerHTML       = `<span>✨</span> Summarize`;

    // Show article title if available (URL mode)
    if (data.title) {
        articleTitle.textContent   = `📰 ${data.title}`;
        articleTitle.style.display = "block";
    }

    // Show summary text
    summaryContent.textContent = data.summary;
    currentSummary = data.summary;

    // Update stats
    updateStats(data.stats);

    // Show compression badge
    compressionBadge.textContent   = `${data.stats.compression}% shorter`;
    compressionBadge.style.display = "block";

    // Show copy button
    copyBtn.style.display = "flex";
}


// ── Main Summarize Function ───────────────────────────────────
async function summarize() {
    showLoading();

    try {
        let response;

        if (currentMode === "text") {
            // ── Text Mode ─────────────────────────────────────
            const text = textInput.value.trim();

            if (!text) {
                showError("Please enter some text first.");
                return;
            }

            response = await fetch("/summarize", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ text, length: currentLength })
            });

        } else {
            // ── URL Mode ──────────────────────────────────────
            const url = urlInput.value.trim();

            if (!url) {
                showError("Please enter a URL first.");
                return;
            }

            response = await fetch("/summarize-url", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ url, length: currentLength })
            });
        }

        // ── Parse response ────────────────────────────────────
        const data = await response.json();

        if (data.success) {
            showResult(data);
        } else {
            showError(data.error || "Something went wrong. Please try again.");
        }

    } catch (error) {
        showError("Could not connect to server. Make sure Flask is running.");
    }
}


// ── Summarize Button Click ────────────────────────────────────
summarizeBtn.addEventListener("click", summarize);


// ── Copy to Clipboard ─────────────────────────────────────────
copyBtn.addEventListener("click", () => {
    if (!currentSummary) return;

    navigator.clipboard.writeText(currentSummary).then(() => {
        copyBtn.innerHTML = `<span>✅</span> Copied!`;
        setTimeout(() => {
            copyBtn.innerHTML = `<span>📋</span> Copy Summary`;
        }, 2000);
    });
});


// ── Allow Ctrl+Enter to Summarize ────────────────────────────
textInput.addEventListener("keydown", (e) => {
    if (e.ctrlKey && e.key === "Enter") {
        summarize();
    }
});