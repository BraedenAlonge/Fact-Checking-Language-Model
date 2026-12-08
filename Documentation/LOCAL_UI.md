# Local Web UI

A small local web page for the Background Checkers pipeline. Paste text and each extracted claim appears as a card with:

- a verdict;
- the model's explanation;
- clickable cited sources with their quoted excerpts; and
- the searches that were run.

It uses only the Python standard library and needs no new dependencies.

## Run it

From the repository root, choose a mode explicitly:

```powershell
# Free and offline: simple rules and the synthetic benchmark documents stand in for the model and the web
.\.venv\Scripts\python.exe scripts\run_ui.py --demo --open

# Real model and live web search: every check makes paid Tinker calls
.\.venv\Scripts\python.exe scripts\run_ui.py --execute --open
```

The page opens at `http://127.0.0.1:8765/`. Stop the server with Ctrl+C.

| Option | Default | Meaning |
| --- | --- | --- |
| `--port` | `8765` | Local port |
| `--checkpoint` | runtime default (balanced step 200) | Sampler checkpoint for live mode |
| `--max-claims` | `8` | Claims checked per submission; extra claims are skipped and noted |
| `--output-dir` | `prototype_outputs` | Where each JSON report is saved |
| `--open` | off | Open the default browser |

Live mode offers Brave search only when `BRAVE_SEARCH_API_KEY` is set. The **Read full pages** option fetches result pages. When it is off, the pipeline uses search snippets only, which is faster but gives weaker excerpts.

## Using the page

1. Paste text, open a `.txt` file, or click **Use sample text**. The limit is 12,000 characters. Ctrl+Enter starts the check.
2. Click **Check claims**. A card appears for each claim as soon as extraction finishes, and fills in as that claim is checked.
3. **Cancel** stops a running check. Claims that were already checked stay on screen. A model or search call that is already in progress finishes, but its result is discarded.
4. **Download JSON report** saves the full audit report. Each report is also written to `prototype_outputs/ui-report-*.json`, which is git-ignored.

Verdict colours: green **Supported**, red **Contradicted**, amber **Insufficient evidence**. Open "How this claim was checked" on a card to see the search queries, any refinements and search errors.

The demo-mode verdicts come from simple word and number matching, not the trained model. The page says so in a banner and in every explanation.

## Design and safety

- **Local only.** The server binds to `127.0.0.1` and rejects requests whose `Host` is not the local address and port. This blocks DNS-rebinding attacks.
- **No cross-site triggering.** Starting or cancelling a check requires a JSON body and an `X-Background-Checkers: 1` header. A page from another site cannot send that header without a CORS preflight, which the server never approves. A foreign `Origin` is rejected.
- **Untrusted web text stays text.** The page builds everything with `textContent`, never `innerHTML`. Links open only `http` and `https` URLs, in a new tab, with `noopener noreferrer`. A strict Content Security Policy allows only the page's own script and stylesheet.
- **Bounded spending.** One check runs at a time, and a second check receives `409`. The input and request size are capped. The last 20 finished checks are kept in memory; reports remain on disk.

### HTTP API

| Method and path | Purpose |
| --- | --- |
| `GET /api/config` | Mode, checkpoint, search providers, input limit |
| `POST /api/check` | `{text, provider, fetch_pages}` → `202` with the job (`409` if busy, `400` for bad input) |
| `GET /api/jobs/<id>` | Status (`extracting`, `checking`, `complete`, `error`, `cancelled`), claims, and results as they arrive |
| `POST /api/jobs/<id>/cancel` | Cancel a running check |
| `GET /api/jobs/<id>/report` | Download the JSON report |

### Code

| File | Role |
| --- | --- |
| `background_checkers/webui.py` | Server, job management, request checks, demo and live settings |
| `background_checkers/ui/` | `index.html`, `style.css`, `app.js` (light and dark themes, works at phone width) |
| `background_checkers/demo.py` | Offline stand-in model and search over the synthetic documents |
| `background_checkers/pipeline.py` | `run(text, progress=...)` reports claims and each result as they finish |
| `scripts/run_ui.py` | Launcher |
| `tests/test_webui.py` | Offline tests: rejected requests, validation, a full demo check, report download, busy and cancel, progress callback |

## Possible next steps

- Highlight each claim's span in the original text.
- Choose a checkpoint on the page once the balanced candidate is evaluated.
- Browse past reports from `prototype_outputs/`.
- Show a cost estimate before each live check.
