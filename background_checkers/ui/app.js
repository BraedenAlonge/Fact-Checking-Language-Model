"use strict";

// All page content built from the model or retrieved web pages goes through
// textContent, never innerHTML, so source text cannot inject markup.

const SAMPLE_TEXT =
  "The Eiffel Tower was completed in 1889 for the Exposition Universelle in Paris. " +
  "It is about 500 metres tall. I think it's the most beautiful building in Europe. " +
  "Gustave Eiffel personally designed the tower. You should visit it at night.";
const DEMO_SAMPLE =
  "I love this place. Alder Library opened on May 6, 2014, and its main reading room has 42 seats. " +
  "The Brindle tram carried 1,200,000 riders in 2023. Please use the south door. " +
  "The Morrow Museum completed its roof renovation in 2020.";

const VERDICTS = {
  "Supported": { cls: "supported", label: "Supported" },
  "Contradicted": { cls: "contradicted", label: "Contradicted" },
  "Insufficient Evidence": { cls: "insufficient", label: "Insufficient evidence" },
};

const STANCES = { supports: "supports the claim", contradicts: "contradicts the claim", context: "background only" };

const $ = (id) => document.getElementById(id);
const state = { config: null, jobId: null, timer: null };

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined && text !== null) node.textContent = String(text);
  return node;
}

function safeUrl(value) {
  try {
    const url = new URL(value);
    return url.protocol === "http:" || url.protocol === "https:" ? url.href : null;
  } catch {
    return null;
  }
}

async function api(path, options = {}) {
  const response = await fetch(path, {
    ...options,
    headers: { "Content-Type": "application/json", "X-Background-Checkers": "1", ...(options.headers || {}) },
  });
  const body = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(body.error || `Request failed (${response.status})`);
  return body;
}

function showError(message) {
  const box = $("form-error");
  box.textContent = message || "";
  box.hidden = !message;
}

function updateCount() {
  const max = state.config ? state.config.max_input_chars : 12000;
  const length = $("input-text").value.length;
  const counter = $("char-count");
  counter.textContent = `${length.toLocaleString()} / ${max.toLocaleString()} characters`;
  counter.style.color = length > max ? "var(--contradicted)" : "";
}

async function loadConfig() {
  state.config = await api("/api/config");
  const banner = $("mode-banner");
  banner.hidden = false;
  if (state.config.mode === "demo") {
    banner.className = "banner demo";
    banner.textContent =
      "Demo mode: simple rules and a small set of made-up documents stand in for the model and the web. " +
      "Nothing is paid, and verdicts only illustrate the interface.";
    $("fetch-control").hidden = true;
  } else {
    banner.className = "banner live";
    banner.textContent =
      "Live mode: each check calls the trained model on Tinker and searches the web, which costs money. " +
      "Long texts make more calls.";
  }
  const select = $("provider");
  for (const name of state.config.providers) {
    const option = el("option", null, name === "ddgs" ? "DuckDuckGo (DDGS)" : name === "brave" ? "Brave" : "Demo documents");
    option.value = name;
    select.appendChild(option);
  }
  $("checkpoint-note").textContent = ` Model: ${state.config.checkpoint}.`;
  updateCount();
}

function setBusy(busy) {
  $("check-button").disabled = busy;
  $("check-button").textContent = busy ? "Checking…" : "Check claims";
  $("input-text").readOnly = busy;
  $("cancel-button").hidden = !busy;
  $("clear-button").hidden = busy;
}

const FINISHED = ["complete", "error", "cancelled"];

async function cancelCheck() {
  if (!state.jobId) return;
  $("cancel-button").disabled = true;
  try {
    render(await api(`/api/jobs/${state.jobId}/cancel`, { method: "POST" }));
  } catch (error) {
    showError(error.message);
  } finally {
    $("cancel-button").disabled = false;
  }
}

async function startCheck() {
  showError("");
  const text = $("input-text").value.trim();
  if (!text) return showError("Enter some text to check.");
  if (text.length > state.config.max_input_chars) {
    return showError(`Text is limited to ${state.config.max_input_chars.toLocaleString()} characters.`);
  }
  setBusy(true);
  try {
    const job = await api("/api/check", {
      method: "POST",
      body: JSON.stringify({ text, provider: $("provider").value, fetch_pages: $("fetch-pages").checked }),
    });
    state.jobId = job.id;
    render(job);
    state.timer = setInterval(poll, 1000);
  } catch (error) {
    setBusy(false);
    showError(error.message);
  }
}

async function poll() {
  try {
    const job = await api(`/api/jobs/${state.jobId}`);
    render(job);
    if (FINISHED.includes(job.status)) {
      clearInterval(state.timer);
      setBusy(false);
    }
  } catch (error) {
    clearInterval(state.timer);
    setBusy(false);
    showError(`Lost contact with the local server: ${error.message}`);
  }
}

function statusText(job) {
  const seconds = `${Math.round(job.elapsed_seconds)}s`;
  const done = job.results.filter(Boolean).length;
  switch (job.status) {
    case "extracting": return `Finding checkable claims… ${seconds}`;
    case "checking": return `Checked ${done} of ${job.claims.length} claims… ${seconds}`;
    case "complete":
      return job.claims.length
        ? `Checked ${job.claims.length} claim${job.claims.length === 1 ? "" : "s"} in ${seconds}.` +
          (job.truncated ? " Some claims were skipped because of the per-check limit." : "")
        : `No independently checkable factual claims were found (${seconds}).`;
    case "cancelled": return `Cancelled after ${seconds}. Claims already checked are shown below.`;
    default: return `The check failed after ${seconds}.`;
  }
}

function render(job) {
  $("results").hidden = false;
  const status = $("status-line");
  status.textContent = statusText(job);
  status.classList.toggle("working", job.status === "extracting" || job.status === "checking");

  const download = $("download-link");
  download.hidden = !job.report_ready;
  if (job.report_ready) download.href = `/api/jobs/${job.id}/report`;

  renderSummary(job);
  const list = $("claim-list");
  list.replaceChildren();
  if (job.status === "error") {
    const item = el("li", "claim error");
    item.appendChild(el("p", "claim-text", "The check could not be completed."));
    item.appendChild(el("p", "error-text", job.error));
    list.appendChild(item);
    return;
  }
  if (job.status === "complete" && !job.claims.length) {
    list.appendChild(el("li", "empty-state",
      "Nothing to verify: the text looks like opinions, requests, instructions or creative writing."));
    return;
  }
  const stopped = job.status === "cancelled";
  job.claims.forEach((claim, index) => list.appendChild(renderClaim(claim, job.results[index], stopped)));
}

function renderSummary(job) {
  const summary = $("summary");
  summary.replaceChildren();
  const counts = {};
  for (const result of job.results) {
    const label = result && result.evaluation && result.evaluation.label;
    if (label) counts[label] = (counts[label] || 0) + 1;
  }
  for (const [label, info] of Object.entries(VERDICTS)) {
    if (counts[label]) summary.appendChild(el("span", `chip ${info.cls}-badge`, `${counts[label]} ${info.label}`));
  }
}

function renderClaim(claim, result, stopped = false) {
  const verdict = result && result.evaluation ? VERDICTS[result.evaluation.label] : null;
  const kind = !result ? "pending" : result.status === "error" ? "error" : verdict ? verdict.cls : "pending";
  const item = el("li", `claim ${kind}`);

  const top = el("div", "claim-top");
  const heading = el("div");
  heading.appendChild(el("p", "claim-text", claim.claim_text));
  if (claim.context) heading.appendChild(el("p", "claim-context", `Context: ${claim.context}`));
  top.appendChild(heading);
  const badgeText = !result ? (stopped ? "Not checked" : "Checking…") : result.status === "error" ? "Error" : verdict ? verdict.label : "No verdict";
  top.appendChild(el("span", `badge ${verdict ? verdict.cls : "pending"}-badge`, badgeText));
  item.appendChild(top);

  if (!result) return item;
  if (result.status === "error" || !result.evaluation) {
    const message = result.error || "No verdict was produced.";
    const short = message.split(/[;:]\s/)[0];
    item.appendChild(el("p", "error-text", `This claim could not be checked (${short}).`));
    if (message.length > short.length) {
      const details = el("details", "trace");
      details.appendChild(el("summary", null, "Error details"));
      details.appendChild(el("pre", "error-detail", message));
      item.appendChild(details);
    }
    return item;
  }
  item.appendChild(el("p", "explanation", result.evaluation.explanation));

  const evidence = (result.evidence_selection && result.evidence_selection.evidence) || [];
  const byId = Object.fromEntries(evidence.map((entry) => [entry.source_id, entry]));
  if (result.citations.length) {
    const sources = el("ul", "sources");
    for (const citation of result.citations) {
      const entry = byId[citation.source_id] || {};
      const row = el("li", "source");
      const href = safeUrl(citation.url);
      const title = citation.title || citation.url || citation.source_id;
      if (href) {
        const link = el("a", null, title);
        link.href = href;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        row.appendChild(link);
      } else {
        row.appendChild(el("strong", null, title));
      }
      const stance = STANCES[entry.stance] || entry.stance;
      const meta = [stance, entry.quality && `${entry.quality}-quality source`].filter(Boolean).join(" · ");
      if (meta) row.appendChild(el("span", "source-meta", meta));
      if (entry.excerpt) row.appendChild(el("p", "excerpt", entry.excerpt));
      sources.appendChild(row);
    }
    item.appendChild(sources);
  } else {
    item.appendChild(el("p", "no-sources", "No source was cited for this verdict."));
  }

  if (result.search_attempts && result.search_attempts.length) {
    const trace = el("details", "trace");
    trace.appendChild(el("summary", null, "How this claim was checked"));
    const steps = el("ul");
    for (const attempt of result.search_attempts) {
      const found = (attempt.new_source_ids || []).length;
      let line = `Search ${attempt.attempt}: "${attempt.query}" (${found} new result${found === 1 ? "" : "s"})`;
      if (attempt.search_error) line += ` — search error: ${attempt.search_error}`;
      if (attempt.needs_refinement && attempt.refinement_reason) line += ` — refined because: ${attempt.refinement_reason}`;
      steps.appendChild(el("li", null, line));
    }
    steps.appendChild(el("li", null, `${(result.retrieved_sources || []).length} sources read; ${evidence.length} kept as evidence.`));
    trace.appendChild(steps);
    item.appendChild(trace);
  }
  return item;
}

function clearAll() {
  if ($("check-button").disabled) return; // a check is still running
  $("input-text").value = "";
  $("results").hidden = true;
  $("claim-list").replaceChildren();
  showError("");
  updateCount();
}

function readFile(event) {
  const file = event.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {
    $("input-text").value = String(reader.result || "");
    updateCount();
  };
  reader.onerror = () => showError("That file could not be read.");
  reader.readAsText(file);
  event.target.value = "";
}

document.addEventListener("DOMContentLoaded", () => {
  $("input-text").addEventListener("input", updateCount);
  $("check-button").addEventListener("click", startCheck);
  $("clear-button").addEventListener("click", clearAll);
  $("cancel-button").addEventListener("click", cancelCheck);
  $("file-input").addEventListener("change", readFile);
  $("sample-button").addEventListener("click", () => {
    $("input-text").value = state.config && state.config.mode === "demo" ? DEMO_SAMPLE : SAMPLE_TEXT;
    updateCount();
  });
  $("input-text").addEventListener("keydown", (event) => {
    if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) startCheck();
  });
  loadConfig().catch((error) => showError(`Could not reach the local server: ${error.message}`));
});
