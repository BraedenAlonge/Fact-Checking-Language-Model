r"""Build and run a local ChatGPT/Claude-to-Background-Checkers browser sidebar.

The generated Chrome/Edge extension lives in ignored prototype_outputs. It
copies the latest ChatGPT or Claude reply into an editable box. Only clicking
Check sends that text to the local demo or paid live pipeline.

Setup:
    .\.venv\Scripts\python.exe extensionui.py --build
    Load prototype_outputs/browser-extension as an unpacked extension.
    Copy its ID from chrome://extensions (or edge://extensions).
    .\.venv\Scripts\python.exe extensionui.py --execute --extension-id ID
"""

from __future__ import annotations

import argparse
import json
import re
from http import HTTPStatus
from http.server import ThreadingHTTPServer
from pathlib import Path

from background_checkers.model import DEFAULT_CHECKPOINT
from background_checkers.webui import (
    App,
    CLIENT_HEADER,
    demo_settings,
    live_settings,
    make_handler,
)

ROOT = Path(__file__).resolve().parent
EXTENSION_DIR = ROOT / "prototype_outputs" / "browser-extension"
PORT = 8765

MANIFEST = {
    "manifest_version": 3,
    "name": "Background Checkers Sidebar",
    "version": "0.1.0",
    "description": "Review the latest ChatGPT or Claude reply before checking its claims locally.",
    "minimum_chrome_version": "116",
    "permissions": ["sidePanel", "storage", "tabs"],
    "host_permissions": [f"http://127.0.0.1:{PORT}/*"],
    "background": {"service_worker": "background.js"},
    "action": {"default_title": "Open Background Checkers"},
    "side_panel": {"default_path": "panel.html"},
    "content_scripts": [{
        "matches": ["https://chatgpt.com/*", "https://claude.ai/*"],
        "js": ["capture.js"],
        "run_at": "document_idle",
    }],
}

BACKGROUND_JS = r"""
chrome.runtime.onInstalled.addListener(() => {
  chrome.sidePanel.setPanelBehavior({ openPanelOnActionClick: true });
});
chrome.runtime.onStartup.addListener(() => {
  chrome.sidePanel.setPanelBehavior({ openPanelOnActionClick: true });
});
""".strip() + "\n"

CAPTURE_JS = r"""
"use strict";
// Read the assistant body in both older and newer ChatGPT layouts, and Claude.
let lastKey = "";
let timer = null;
function readLatestReply() {
  const claude = location.hostname === "claude.ai";
  let body;
  if (claude) {
    const turns = document.querySelectorAll('[data-testid="assistant-message"]');
    body = turns[turns.length - 1];
    if (!body) {
      const responses = document.querySelectorAll('[role="feed"] .font-claude-response');
      body = responses[responses.length - 1];
    }
  } else {
    const turns = document.querySelectorAll('[data-message-author-role="assistant"]');
    body = turns[turns.length - 1];
    if (!body) {
      const headings = Array.from(document.querySelectorAll("main h4.sr-only"))
        .filter((heading) => /^ChatGPT said\s*:/i.test(heading.textContent || ""));
      body = headings[headings.length - 1]?.nextElementSibling;
    }
    if (!body) {
      const modern = document.querySelectorAll(
        '[data-content-search-unit-key$=":assistant"], [data-conversation-role="assistant"], [data-chatgpt-search-unit-key$=":a"]'
      );
      body = modern[modern.length - 1];
    }
  }
  if (!body) return null;
  const blocks = Array.from(body.querySelectorAll(claude ? ".font-claude-response, .prose" : ".markdown"))
    .filter((block) => !block.parentElement?.closest(claude ? ".font-claude-response, .prose" : ".markdown"));
  const text = (blocks.length
    ? blocks.map((block) => block.innerText || "").filter(Boolean).join("\n\n")
    : body.innerText || "").trim();
  if (!text) return null;
  return {
    text: text.slice(0, 12000),
    truncated: text.length > 12000,
    provider: claude ? "Claude" : "ChatGPT",
    source: location.href,
    updated: Date.now()
  };
}
function captureLatestReply() {
  const reply = readLatestReply();
  if (!reply) return;
  const key = reply.source + "\n" + reply.text;
  if (key === lastKey) return;
  lastKey = key;
  chrome.storage.local.set({ latestReply: reply });
}
chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
  if (message?.type === "GET_LATEST_REPLY") {
    const reply = readLatestReply();
    if (reply) captureLatestReply();
    sendResponse(reply);
  }
});
const observer = new MutationObserver(() => {
  clearTimeout(timer);
  timer = setTimeout(captureLatestReply, 700);
});
observer.observe(document.documentElement, { childList: true, subtree: true, characterData: true });
captureLatestReply();
""".strip() + "\n"

PANEL_HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Background Checkers</title>
  <link rel="stylesheet" href="panel.css">
  <script src="panel.js" defer></script>
</head>
<body>
  <header>
    <h1>Background Checkers</h1>
    <p>Review a chatbot reply, then check its factual claims.</p>
  </header>
  <main>
    <p id="mode" class="mode">Connecting to local server…</p>
    <label for="reply">Chatbot reply</label>
    <textarea id="reply" rows="11" placeholder="Open a ChatGPT or Claude conversation, or paste text here."></textarea>
    <div class="input-meta">
      <span id="count">0 / 12,000 characters</span>
      <button id="load-latest" class="quiet" type="button">Load latest reply</button>
    </div>
    <p id="source" class="hint">ChatGPT and Claude replies appear here automatically. You can edit the text before checking.</p>
    <label class="option"><input id="fetch-pages" type="checkbox" checked> Read full source pages</label>
    <div class="actions">
      <button id="check" type="button" disabled>Check claims</button>
      <button id="cancel" class="secondary" type="button" hidden>Cancel</button>
    </div>
    <p id="error" class="error" role="alert" hidden></p>
    <section id="results" aria-live="polite" hidden>
      <h2>Results</h2>
      <p id="status"></p>
      <div id="verdict-summary" class="verdict-summary"></div>
      <p class="hint">Supported means sources support the claim. Contradicted means sources conflict with it. Insufficient evidence means the available sources do not settle it.</p>
      <ol id="claims"></ol>
    </section>
    <section id="history" aria-labelledby="history-heading">
      <div class="history-heading">
        <h2 id="history-heading">Previous checks</h2>
        <button id="clear-history" class="quiet" type="button">Clear history</button>
      </div>
      <p class="hint">Saved in this browser. Select a check to review its input and results.</p>
      <p id="history-empty" class="hint">No previous checks yet.</p>
      <ol id="history-list" class="history-list"></ol>
    </section>
  </main>
</body>
</html>
"""

PANEL_CSS = r"""
:root { font: 14px/1.45 system-ui, sans-serif; color: #1d2330; background: #f5f7fb; }
* { box-sizing: border-box; }
body { margin: 0; }
header { padding: 18px 18px 13px; background: #fff; border-bottom: 1px solid #dbe1eb; }
h1 { margin: 0; font-size: 19px; }
header p, .hint, #status, .input-meta { color: #566174; }
header p { margin: 4px 0 0; }
main { padding: 16px 18px 28px; }
.mode { margin: 0 0 15px; padding: 10px 12px; border-radius: 8px; background: #e8edf8; }
.mode.live { background: #fff0d1; }
label { display: block; font-weight: 600; margin: 0 0 6px; }
textarea { width: 100%; min-height: 175px; resize: vertical; padding: 10px; border: 1px solid #b7c1d2; border-radius: 8px; font: inherit; color: inherit; background: #fff; }
.input-meta { display: flex; justify-content: space-between; gap: 8px; align-items: center; font-size: 12px; }
.hint { margin: 8px 0 14px; font-size: 12px; }
.option { display: flex; gap: 8px; align-items: center; font-weight: 400; }
.actions { display: flex; gap: 8px; margin-top: 14px; }
.actions button { flex: 1; }
button { font: inherit; padding: 8px 12px; border: 1px solid #315dd3; border-radius: 8px; background: #315dd3; color: #fff; cursor: pointer; }
button:disabled { opacity: .5; cursor: default; }
button.secondary { background: #fff; color: #25304a; border-color: #b7c1d2; }
button.quiet { padding: 2px; border: 0; background: none; color: #315dd3; font-size: 12px; }
.error { color: #a72323; white-space: pre-wrap; overflow-wrap: anywhere; }
#results { margin-top: 22px; border-top: 1px solid #dbe1eb; padding-top: 14px; }
#history { margin-top: 24px; border-top: 1px solid #dbe1eb; padding-top: 14px; }
.history-heading { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
h2 { font-size: 16px; margin: 0 0 6px; }
ol { list-style: none; padding: 0; display: grid; gap: 10px; }
li { background: #fff; border: 1px solid #dbe1eb; border-radius: 8px; padding: 11px; }
li strong { display: block; }
li p { margin: 6px 0; }
.claim-card { border-left: 6px solid #8b98ac; }
.claim-card.supported { border-left-color: #167547; }
.claim-card.contradicted { border-left-color: #b42318; }
.claim-card.insufficient { border-left-color: #a36500; }
.verdict-summary { display: flex; flex-wrap: wrap; gap: 6px; margin: 10px 0; }
.verdict { display: inline-block; margin-top: 7px; padding: 3px 9px; border-radius: 6px; font-weight: 800; }
.verdict.supported, .summary-chip.supported { color: #07592e; background: #d9f3e5; }
.verdict.contradicted, .summary-chip.contradicted { color: #912018; background: #ffe4df; }
.verdict.insufficient, .summary-chip.insufficient { color: #754700; background: #fff0c9; }
.summary-chip { padding: 3px 9px; border-radius: 999px; font-weight: 700; font-size: 12px; }
.source-link { display: block; margin-top: 7px; color: #315dd3; overflow-wrap: anywhere; }
.history-list { max-height: 330px; overflow-y: auto; gap: 7px; }
.history-list li { padding: 0; }
.history-entry { display: block; width: 100%; border: 0; background: transparent; color: inherit; text-align: left; font-weight: 400; }
.history-entry strong { font-size: 12px; color: #566174; }
.history-entry span { display: block; margin-top: 3px; overflow-wrap: anywhere; }
.history-entry:hover { background: #e8edf8; }
[hidden] { display: none !important; }
@media (prefers-color-scheme: dark) {
  :root { color: #edf0f6; background: #171b23; }
  header, li { background: #222936; border-color: #3d4655; }
  header p, .hint, #status, .input-meta { color: #acb7c9; }
  .mode { background: #2a3549; }
  .mode.live { background: #493a20; }
  textarea, button.secondary { color: #edf0f6; background: #222936; border-color: #657187; }
  #results, #history { border-color: #3d4655; }
  button.quiet, .source-link { color: #9db4ff; }
  .history-entry strong { color: #acb7c9; }
  .history-entry:hover { background: #2a3549; }
  .verdict.supported, .summary-chip.supported { color: #a9f1c8; background: #17432d; }
  .verdict.contradicted, .summary-chip.contradicted { color: #ffb5ad; background: #5a2824; }
  .verdict.insufficient, .summary-chip.insufficient { color: #ffe1a1; background: #5b431c; }
}
""".strip() + "\n"

PANEL_JS = r"""
"use strict";
const API = "http://127.0.0.1:8765";
const $ = (id) => document.getElementById(id);
let config = null;
let jobId = null;
let capturedText = "";
let busy = false;
let checkedInput = "";
let checkHistory = [];
function providerFromUrl(url) {
  try {
    const origin = new URL(url).origin;
    if (origin === "https://chatgpt.com") return "ChatGPT";
    if (origin === "https://claude.ai") return "Claude";
  } catch { /* Ignore tabs without a web URL. */ }
  return null;
}
function setError(message) {
  $("error").textContent = message || "";
  $("error").hidden = !message;
}
function clearResults() {
  $("results").hidden = true;
  $("status").textContent = "";
  $("claims").replaceChildren();
  $("verdict-summary").replaceChildren();
}
function updateCount() {
  const size = $("reply").value.length;
  $("count").textContent = size > 12000
    ? `First 12,000 of ${size.toLocaleString()} characters will be checked`
    : `${size.toLocaleString()} / 12,000 characters`;
  $("check").disabled = busy || !config || !$("reply").value.trim();
  $("load-latest").disabled = busy;
  $("reply").readOnly = busy;
  for (const button of $("history-list").querySelectorAll("button")) button.disabled = busy;
}
function loadReply(reply, force = false) {
  if (!reply || !reply.text || busy) return;
  const provider = providerFromUrl(reply.source) || reply.provider || "Chatbot";
  const input = $("reply");
  const canAutoReplace = !input.value || (input.value === capturedText && $("results").hidden);
  if (force || canAutoReplace) {
    if (force || input.value !== reply.text) clearResults();
    input.value = reply.text;
    capturedText = reply.text;
    $("source").textContent = reply.truncated
      ? `Latest ${provider} reply was clipped to 12,000 characters. Review it before checking.`
      : `Latest ${provider} reply loaded. Review or edit it before checking.`;
    updateCount();
  } else {
    $("source").textContent = `A newer ${provider} reply is available. Choose Load latest reply to replace your edits.`;
  }
}
async function loadFromActiveTab(force = false, showErrors = true) {
  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    const provider = providerFromUrl(tab?.url);
    if (!provider) {
      if (showErrors) setError("Open a ChatGPT or Claude conversation in the active tab, then try again.");
      return;
    }
    const reply = await chrome.tabs.sendMessage(tab.id, { type: "GET_LATEST_REPLY" });
    if (!reply?.text) {
      if (showErrors) setError(`No ${provider} reply was found in this tab. Wait for a reply, then try again.`);
      return;
    }
    loadReply(reply, force);
    setError("");
  } catch (error) {
    if (showErrors) setError(`Could not read the chat tab. Refresh that tab and try again. ${error.message}`);
  }
}
async function api(path, options = {}) {
  const response = await fetch(API + path, {
    ...options,
    headers: { "X-Background-Checkers": "1", ...(options.headers || {}) }
  });
  const body = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(body.error || `Local server returned ${response.status}`);
  return body;
}
function append(tag, parent, value, className) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  node.textContent = String(value || "");
  parent.appendChild(node);
  return node;
}
function verdictClass(label) {
  if (label === "Supported") return "supported";
  if (label === "Contradicted") return "contradicted";
  if (label === "Insufficient Evidence") return "insufficient";
  return "";
}
function render(job) {
  $("results").hidden = false;
  $("status").textContent = job.status === "extracting" ? "Extracting claims…" :
    job.status === "checking" ? `Checking ${job.results.filter(Boolean).length} of ${job.claims.length} claims…` :
    job.status === "complete" ? `Finished: ${job.claims.length} claims.` :
    job.status === "error" ? "Check failed." : "Check cancelled.";
  const list = $("claims");
  list.replaceChildren();
  const summary = $("verdict-summary");
  summary.replaceChildren();
  for (const label of ["Supported", "Contradicted", "Insufficient Evidence"]) {
    const count = job.results.filter((result) => result?.evaluation?.label === label).length;
    if (count) append("span", summary, `${count} ${label}`, `summary-chip ${verdictClass(label)}`);
  }
  if (job.error) append("li", list, job.error, "error");
  for (let index = 0; index < job.claims.length; index++) {
    const claim = job.claims[index];
    const result = job.results[index];
    const label = result?.evaluation?.label;
    const item = document.createElement("li");
    item.className = `claim-card ${verdictClass(label)}`;
    append("strong", item, claim.claim_text);
    if (!result) append("p", item, "Waiting for evidence…");
    else if (result.error) append("p", item, result.error, "error");
    else {
      append("span", item, label || "No verdict", `verdict ${verdictClass(label)}`);
      append("p", item, result.evaluation?.explanation || "");
      for (const citation of result.citations || []) {
        try {
          const url = new URL(citation.url);
          if (!["http:", "https:"].includes(url.protocol)) continue;
          const link = append("a", item, citation.title || url.href, "source-link");
          link.href = url.href;
          link.target = "_blank";
          link.rel = "noopener noreferrer";
        } catch { /* Ignore malformed citation URLs. */ }
      }
    }
    list.appendChild(item);
  }
}
function renderHistory() {
  const list = $("history-list");
  list.replaceChildren();
  $("history-empty").hidden = checkHistory.length > 0;
  for (const entry of checkHistory) {
    const item = document.createElement("li");
    const button = document.createElement("button");
    button.type = "button";
    button.className = "history-entry";
    button.disabled = busy;
    append("strong", button, new Date(entry.savedAt).toLocaleString());
    append("span", button, entry.input.slice(0, 110) + (entry.input.length > 110 ? "…" : ""));
    button.addEventListener("click", () => restoreHistory(entry));
    item.appendChild(button);
    list.appendChild(item);
  }
}
function restoreHistory(entry) {
  if (busy) return;
  clearResults();
  $("reply").value = entry.input;
  capturedText = "";
  $("source").textContent = `Saved check from ${new Date(entry.savedAt).toLocaleString()}.`;
  render(entry.job);
  updateCount();
  $("results").scrollIntoView({ behavior: "smooth", block: "start" });
}
async function saveHistory(job) {
  const entry = {
    id: job.id,
    savedAt: Date.now(),
    input: checkedInput,
    job: {
      status: job.status,
      error: job.error || null,
      claims: job.claims.map((claim) => ({ claim_text: claim.claim_text })),
      results: job.results.map((result) => result ? {
        error: result.error || null,
        evaluation: result.evaluation ? {
          label: result.evaluation.label,
          explanation: result.evaluation.explanation,
        } : null,
        citations: (result.citations || []).map((citation) => ({
          title: citation.title,
          url: citation.url,
        })),
      } : null),
    },
  };
  try {
    const stored = await chrome.storage.local.get("checkHistory");
    const previous = Array.isArray(stored.checkHistory) ? stored.checkHistory : [];
    checkHistory = [entry, ...previous.filter((item) => item.id !== entry.id)].slice(0, 10);
    await chrome.storage.local.set({ checkHistory });
    renderHistory();
  } catch (error) {
    setError(`Results are shown, but history could not be saved: ${error.message}`);
  }
}
async function poll() {
  if (!jobId) return;
  try {
    const job = await api(`/api/jobs/${jobId}`);
    render(job);
    if (["complete", "error", "cancelled"].includes(job.status)) {
      busy = false;
      jobId = null;
      $("cancel").hidden = true;
      updateCount();
      await saveHistory(job);
    } else setTimeout(poll, 1000);
  } catch (error) {
    busy = false;
    $("cancel").hidden = true;
    updateCount();
    setError(error.message);
  }
}
async function startCheck() {
  const text = $("reply").value.slice(0, 12000);
  if (!config || !text.trim() || busy) return;
  setError("");
  busy = true;
  updateCount();
  try {
    const job = await api("/api/check", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, provider: config.providers[0], fetch_pages: $("fetch-pages").checked })
    });
    jobId = job.id;
    checkedInput = text;
    $("cancel").hidden = false;
    render(job);
    setTimeout(poll, 1000);
  } catch (error) {
    busy = false;
    updateCount();
    setError(error.message);
  }
}
async function cancelCheck() {
  if (!jobId) return;
  try { render(await api(`/api/jobs/${jobId}/cancel`, { method: "POST" })); }
  catch (error) { setError(error.message); }
}
document.addEventListener("DOMContentLoaded", async () => {
  $("reply").addEventListener("input", () => {
    clearResults();
    updateCount();
  });
  $("check").addEventListener("click", startCheck);
  $("cancel").addEventListener("click", cancelCheck);
  $("load-latest").addEventListener("click", () => loadFromActiveTab(true));
  $("clear-history").addEventListener("click", async () => {
    try {
      await chrome.storage.local.remove("checkHistory");
      checkHistory = [];
      renderHistory();
      setError("");
    } catch (error) {
      setError(`History could not be cleared: ${error.message}`);
    }
  });
  chrome.storage.onChanged.addListener((changes, area) => {
    if (area === "local" && changes.latestReply) {
      const reply = changes.latestReply.newValue;
      chrome.tabs.query({ active: true, currentWindow: true }).then(([tab]) => {
        if (reply?.source === tab?.url) loadReply(reply);
      }).catch(() => {});
    }
    if (area === "local" && changes.checkHistory) {
      checkHistory = Array.isArray(changes.checkHistory.newValue) ? changes.checkHistory.newValue : [];
      renderHistory();
    }
  });
  chrome.tabs.onActivated.addListener(() => loadFromActiveTab(false, false));
  try {
    const stored = await chrome.storage.local.get("checkHistory");
    checkHistory = Array.isArray(stored.checkHistory) ? stored.checkHistory : [];
    renderHistory();
  } catch (error) {
    setError(`Previous checks could not be loaded: ${error.message}`);
  }
  await loadFromActiveTab(false, false);
  try {
    config = await api("/api/config");
    $("mode").className = `mode ${config.mode}`;
    $("mode").textContent = config.mode === "live"
      ? "Live mode: clicking Check sends text to Tinker and live web search. Tinker calls cost money."
      : "Free demo: checks use sample documents and simple rules, not the trained model.";
    updateCount();
  } catch (error) {
    $("mode").textContent = "Start extensionui.py with the extension ID shown on your browser's Extensions page.";
    setError(`Cannot reach the local server: ${error.message}`);
  }
});
""".strip() + "\n"


def build_extension() -> Path:
    EXTENSION_DIR.mkdir(parents=True, exist_ok=True)
    (EXTENSION_DIR / "manifest.json").write_text(
        json.dumps(MANIFEST, indent=2) + "\n", encoding="utf-8"
    )
    for name, contents in {
        "background.js": BACKGROUND_JS,
        "capture.js": CAPTURE_JS,
        "panel.html": PANEL_HTML,
        "panel.css": PANEL_CSS,
        "panel.js": PANEL_JS,
    }.items():
        (EXTENSION_DIR / name).write_text(contents, encoding="utf-8")
    return EXTENSION_DIR


def make_extension_handler(app: App, extension_id: str):
    """Allow only one installed extension to reach the local API."""
    base = make_handler(app)
    extension_origin = f"chrome-extension://{extension_id}"

    class ExtensionHandler(base):
        def _trusted(self, *, write: bool) -> bool:
            if self.headers.get("Host") not in self._allowed_hosts():
                return False
            if write:
                origin = self.headers.get("Origin")
                if origin is not None and origin.removeprefix("http://") not in self._allowed_hosts() and origin != extension_origin:
                    return False
                if self.headers.get(CLIENT_HEADER) != "1":
                    return False
            return True

        def _send(self, status, body, content_type, extra=None):
            headers = dict(extra or {})
            if self.path.startswith("/api/") and self.headers.get("Origin") == extension_origin:
                headers.update({"Access-Control-Allow-Origin": extension_origin, "Vary": "Origin"})
            return super()._send(status, body, content_type, headers)

        def do_OPTIONS(self) -> None:
            origin = self.headers.get("Origin")
            method = self.headers.get("Access-Control-Request-Method")
            requested = {
                part.strip().lower()
                for part in self.headers.get("Access-Control-Request-Headers", "").split(",")
                if part.strip()
            }
            if (
                self.headers.get("Host") not in self._allowed_hosts()
                or not self.path.startswith("/api/")
                or origin != extension_origin
                or method not in {"GET", "POST"}
                or not requested <= {"content-type", "x-background-checkers"}
            ):
                return self._json(HTTPStatus.FORBIDDEN, {"error": "Extension origin not allowed."})
            return self._send(HTTPStatus.NO_CONTENT, b"", "text/plain", {
                "Access-Control-Allow-Methods": "GET, POST",
                "Access-Control-Allow-Headers": "Content-Type, X-Background-Checkers",
                "Access-Control-Allow-Private-Network": "true",
                "Access-Control-Max-Age": "600",
            })

    return ExtensionHandler


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--build", action="store_true", help="Write browser extension files and exit.")
    mode.add_argument("--demo", action="store_true", help="Serve free offline demo checks.")
    mode.add_argument("--execute", action="store_true", help="Serve paid Tinker and web checks.")
    parser.add_argument("--extension-id", help="32-character ID from chrome://extensions or edge://extensions")
    parser.add_argument("--checkpoint", default=DEFAULT_CHECKPOINT)
    args = parser.parse_args()

    folder = build_extension()
    print(f"Extension folder: {folder}")
    if args.build:
        print("Load this folder as an unpacked extension, then copy its ID.")
        return
    if not args.extension_id or not re.fullmatch(r"[a-p]{32}", args.extension_id):
        parser.error("--extension-id must be the 32-character ID shown on your browser's Extensions page")

    settings = demo_settings(ROOT / "prototype_outputs") if args.demo else live_settings(
        ROOT / "prototype_outputs", args.checkpoint
    )
    app = App(settings)
    server = ThreadingHTTPServer(("127.0.0.1", PORT), make_extension_handler(app, args.extension_id))
    server.daemon_threads = True
    print(f"Extension server ({settings.mode}) running at http://127.0.0.1:{PORT}/")
    print(f"Allowed extension: {args.extension_id}")
    if args.execute:
        print("Clicking Check in the sidebar makes paid Tinker calls and live web searches.")
    print("Press Ctrl+C to stop.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()
        app.close()


if __name__ == "__main__":
    main()
