/* ── Nexus Search — app.js ───────────────────────────────────────────── */
"use strict";

// ── DOM refs ──────────────────────────────────────────────────────────────
const $ = id => document.getElementById(id);

const screenHome    = $("screen-home");
const screenResults = $("screen-results");
const homeInput     = $("home-input");
const homeBtn       = $("home-btn");
const sidebarInput  = $("sidebar-input");
const sidebarBtn    = $("sidebar-btn");
const queryLabel    = $("query-label");
const loadingState  = $("loading-state");
const answerContent = $("answer-content");
const answerBody    = $("answer-body");
const errorState    = $("error-state");
const errorMsg      = $("error-msg");
const retryBtn      = $("retry-btn");
const sourcesList   = $("sources-list");
const sourcesPanel  = $("sources-panel");
const btnCopy       = $("btn-copy");
const btnNew        = $("btn-new");
const stepSearch    = $("step-search");
const stepScrape    = $("step-scrape");
const stepAnswer    = $("step-answer");

// ── State ─────────────────────────────────────────────────────────────────
let currentQuery = "";
let currentAnswer = "";

// ── Helpers ───────────────────────────────────────────────────────────────
function showScreen(name) {
  screenHome.classList.toggle("hidden", name !== "home");
  screenResults.classList.toggle("hidden", name !== "results");
  if (name === "home") homeInput.focus();
}

function showLoading() {
  loadingState.classList.remove("hidden");
  answerContent.classList.add("hidden");
  errorState.classList.add("hidden");
  // Reset steps
  [stepSearch, stepScrape, stepAnswer].forEach(s => {
    s.classList.remove("active", "done");
  });
  stepSearch.classList.add("active");
}

function advanceStep(current, next) {
  current.classList.remove("active");
  current.classList.add("done");
  if (next) next.classList.add("active");
}

function showAnswer(html) {
  loadingState.classList.add("hidden");
  answerContent.classList.remove("hidden");
  errorState.classList.add("hidden");
  answerBody.innerHTML = html;
}

function showError(msg) {
  loadingState.classList.add("hidden");
  answerContent.classList.add("hidden");
  errorState.classList.remove("hidden");
  errorMsg.textContent = msg || "Something went wrong. Please try again.";
}

function renderSources(sources) {
  sourcesList.innerHTML = "";
  if (!sources || sources.length === 0) {
    sourcesPanel.classList.add("hidden");
    return;
  }
  sourcesPanel.classList.remove("hidden");
  sources.forEach((src, i) => {
    const a = document.createElement("a");
    a.className = "source-card";
    a.href = src.url;
    a.target = "_blank";
    a.rel = "noopener noreferrer";

    let hostname = "";
    try { hostname = new URL(src.url).hostname.replace("www.", ""); } catch {}

    a.innerHTML = `
      <div class="source-num">[ ${i + 1} ]</div>
      <div class="source-title">${escapeHtml(src.title || "Untitled")}</div>
      <div class="source-url">${escapeHtml(hostname)}</div>
    `;
    sourcesList.appendChild(a);
  });
}

function escapeHtml(str) {
  const d = document.createElement("div");
  d.textContent = str;
  return d.innerHTML;
}

// ── Search pipeline ───────────────────────────────────────────────────────
async function runSearch(query) {
  query = query.trim();
  if (!query) return;

  currentQuery = query;
  queryLabel.textContent = query;
  sidebarInput.value = query;

  showScreen("results");
  showLoading();
  sourcesList.innerHTML = "";

  // Simulate step animations (real steps happen server-side)
  const t1 = setTimeout(() => advanceStep(stepSearch, stepScrape), 1800);
  const t2 = setTimeout(() => advanceStep(stepScrape, stepAnswer), 3800);

  try {
    const res = await fetch("/api/search", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query }),
    });

    clearTimeout(t1);
    clearTimeout(t2);
    advanceStep(stepSearch, null);
    stepSearch.classList.add("done");
    advanceStep(stepScrape, null);
    stepScrape.classList.add("done");
    advanceStep(stepAnswer, null);
    stepAnswer.classList.add("done");

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      showError(err.error || `Server error ${res.status}`);
      return;
    }

    const data = await res.json();
    if (data.error) { showError(data.error); return; }

    currentAnswer = data.answer || "";

    // Render markdown
    const html = marked.parse(currentAnswer, { breaks: true });
    renderSources(data.sources);
    showAnswer(html);

  } catch (err) {
    clearTimeout(t1);
    clearTimeout(t2);
    showError("Network error — is the server running?");
    console.error(err);
  }
}

// ── Event wiring ──────────────────────────────────────────────────────────
function bindSearch(inputEl, btnEl) {
  btnEl.addEventListener("click", () => runSearch(inputEl.value));
  inputEl.addEventListener("keydown", e => {
    if (e.key === "Enter") runSearch(inputEl.value);
  });
}

bindSearch(homeInput, homeBtn);
bindSearch(sidebarInput, sidebarBtn);

// Suggestion chips
document.querySelectorAll(".chip").forEach(chip => {
  chip.addEventListener("click", () => {
    const q = chip.dataset.q;
    homeInput.value = q;
    runSearch(q);
  });
});

// Copy answer
btnCopy.addEventListener("click", () => {
  if (!currentAnswer) return;
  navigator.clipboard.writeText(currentAnswer).then(() => {
    const orig = btnCopy.innerHTML;
    btnCopy.innerHTML = `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg> Copied!`;
    setTimeout(() => { btnCopy.innerHTML = orig; }, 1800);
  });
});

// New search — go back to home
btnNew.addEventListener("click", () => {
  homeInput.value = "";
  showScreen("home");
});

// Retry
retryBtn.addEventListener("click", () => runSearch(currentQuery));