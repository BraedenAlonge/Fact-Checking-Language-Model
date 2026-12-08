"""A small local web UI for the Background Checkers pipeline.

Standard library only. The server binds to the loopback interface, accepts
one check at a time, and rejects requests that do not come from its own page
(Host/Origin checks plus a custom header that cross-site forms cannot send),
so another website cannot make the browser start a paid check.
"""

from __future__ import annotations

import asyncio
import json
import os
import re
import threading
import time
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable

from .pipeline import PipelineConfig, PrototypePipeline
from .retrieval import PageRetriever

STATIC = Path(__file__).resolve().parent / "ui"
STATIC_FILES = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
}
MAX_INPUT_CHARS = 12_000
MAX_BODY_BYTES = 64_000
MAX_KEPT_JOBS = 20  # finished checks kept in memory; reports stay on disk
CLIENT_HEADER = "X-Background-Checkers"
JOB_ID = re.compile(r"^/api/jobs/([0-9a-f]{32})(/report)?$")
CANCEL = re.compile(r"^/api/jobs/([0-9a-f]{32})/cancel$")
RUNNING = ("extracting", "checking")
SECURITY_HEADERS = {
    "Content-Security-Policy": (
        "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; "
        "img-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
    ),
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Cache-Control": "no-store",
}


@dataclass
class Job:
    id: str
    text: str
    provider: str
    fetch_pages: bool
    status: str = "extracting"  # extracting -> checking -> complete | error | cancelled
    started: float = field(default_factory=time.time)
    finished: float | None = None
    claims: list[dict[str, Any]] = field(default_factory=list)
    results: list[dict[str, Any] | None] = field(default_factory=list)
    total_generated: int = 0
    report: dict[str, Any] | None = None
    report_path: str | None = None
    error: str | None = None
    future: Any = field(default=None, repr=False)

    def public(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "status": self.status,
            "provider": self.provider,
            "fetch_pages": self.fetch_pages,
            "elapsed_seconds": round((self.finished or time.time()) - self.started, 1),
            "claims": self.claims,
            "results": self.results,
            "truncated": self.total_generated > len(self.claims),
            "error": self.error,
            "report_ready": self.report is not None,
        }


@dataclass
class AppSettings:
    mode: str  # "demo" or "live"
    checkpoint: str
    providers: list[str]
    output_dir: Path
    model_factory: Callable[[], Any]
    provider_factory: Callable[[str], Any]
    pipeline_config: Callable[[bool], PipelineConfig]


class App:
    """Job state shared between HTTP threads and the asyncio worker loop."""

    def __init__(self, settings: AppSettings) -> None:
        self.settings = settings
        self.jobs: dict[str, Job] = {}
        self.lock = threading.Lock()
        self.loop = asyncio.new_event_loop()
        self.thread = threading.Thread(target=self.loop.run_forever, daemon=True)
        self.thread.start()

    def close(self) -> None:
        """Cancel any running check and stop the worker loop."""
        for job in list(self.jobs.values()):
            if job.status in RUNNING and job.future is not None:
                job.future.cancel()

        async def drain() -> None:
            pending = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
            for task in pending:
                task.cancel()
            await asyncio.gather(*pending, return_exceptions=True)

        if self.loop.is_running():
            asyncio.run_coroutine_threadsafe(drain(), self.loop).result(timeout=5)
            self.loop.call_soon_threadsafe(self.loop.stop)
            self.thread.join(timeout=5)
        self.loop.close()

    def active_job(self) -> Job | None:
        return next((j for j in self.jobs.values() if j.status in RUNNING), None)

    def start(self, text: str, provider: str, fetch_pages: bool) -> Job:
        with self.lock:
            if self.active_job():
                raise RuntimeError("A check is already running. Wait for it to finish or cancel it.")
            finished = [j for j in self.jobs.values() if j.status not in RUNNING]
            for old in finished[: max(0, len(finished) - MAX_KEPT_JOBS + 1)]:
                del self.jobs[old.id]
            job = Job(uuid.uuid4().hex, text, provider, fetch_pages)
            self.jobs[job.id] = job
            job.future = asyncio.run_coroutine_threadsafe(self._run(job), self.loop)
        return job

    def cancel(self, job_id: str) -> Job | None:
        with self.lock:
            job = self.jobs.get(job_id)
            if job is None or job.status not in RUNNING:
                return job
            future = job.future
        # Cancelling the concurrent future cancels the asyncio task; any model
        # or search call already in flight finishes but its result is discarded.
        future.cancel()
        with self.lock:
            if job.status in RUNNING:
                job.status, job.finished = "cancelled", time.time()
        return job

    async def _run(self, job: Job) -> None:
        def progress(event: str, payload: dict[str, Any]) -> None:
            with self.lock:
                if event == "claims":
                    job.claims = payload["claims"]
                    job.total_generated = payload["total_generated"]
                    job.results = [None] * len(job.claims)
                    job.status = "checking"
                elif event == "claim":
                    job.results[payload["index"]] = payload["result"]

        try:
            config = self.settings.pipeline_config(job.fetch_pages)
            provider = self.settings.provider_factory(job.provider)
            async with self.settings.model_factory() as model:
                pipeline = PrototypePipeline(model, provider, PageRetriever(), config)
                report = await pipeline.run(job.text, progress=progress)
            report["interface"] = {"mode": self.settings.mode}
            stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            self.settings.output_dir.mkdir(parents=True, exist_ok=True)
            path = self.settings.output_dir / f"ui-report-{stamp}-{job.id[:8]}.json"
            path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            with self.lock:
                job.report, job.report_path = report, str(path)
                job.status, job.finished = "complete", time.time()
        except asyncio.CancelledError:
            with self.lock:
                job.status, job.finished = "cancelled", time.time()
        except Exception as exc:  # surfaced to the page; details stay in the console
            with self.lock:
                job.error = f"{type(exc).__name__}: {exc}"
                job.status, job.finished = "error", time.time()


def make_handler(app: App) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        server_version = "BackgroundCheckers"
        sys_version = ""

        def log_message(self, fmt: str, *args) -> None:  # quieter console
            if not getattr(self.server, "quiet", False) and not self.path.startswith("/api/jobs/"):
                super().log_message(fmt, *args)

        def _send(self, status: int, body: bytes, content_type: str, extra: dict | None = None) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            for key, value in {**SECURITY_HEADERS, **(extra or {})}.items():
                self.send_header(key, value)
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)

        def _json(self, status: int, value: Any, extra: dict | None = None) -> None:
            body = json.dumps(value, ensure_ascii=False).encode("utf-8")
            self._send(status, body, "application/json; charset=utf-8", extra)

        def _allowed_hosts(self) -> set[str]:
            port = self.server.server_address[1]
            return {f"127.0.0.1:{port}", f"localhost:{port}"}

        def _trusted(self, *, write: bool) -> bool:
            # Host check blocks DNS rebinding. For writes, the custom header forces a
            # CORS preflight this server never approves, and Origin must be ours.
            if self.headers.get("Host") not in self._allowed_hosts():
                return False
            if write:
                origin = self.headers.get("Origin")
                if origin is not None and origin.removeprefix("http://") not in self._allowed_hosts():
                    return False
                if self.headers.get(CLIENT_HEADER) != "1":
                    return False
            return True

        def do_GET(self) -> None:
            if not self._trusted(write=False):
                return self._json(HTTPStatus.FORBIDDEN, {"error": "Forbidden host."})
            path = self.path.split("?", 1)[0]
            if path in STATIC_FILES:
                name, content_type = STATIC_FILES[path]
                return self._send(HTTPStatus.OK, (STATIC / name).read_bytes(), content_type)
            if path == "/api/config":
                s = app.settings
                return self._json(HTTPStatus.OK, {
                    "mode": s.mode, "checkpoint": s.checkpoint, "providers": s.providers,
                    "max_input_chars": MAX_INPUT_CHARS,
                })
            match = JOB_ID.match(path)
            if match:
                with app.lock:
                    job = app.jobs.get(match.group(1))
                    if job is None:
                        return self._json(HTTPStatus.NOT_FOUND, {"error": "Unknown check."})
                    if match.group(2):
                        if job.report is None:
                            return self._json(HTTPStatus.CONFLICT, {"error": "Report not ready."})
                        body = json.dumps(job.report, indent=2, ensure_ascii=False).encode("utf-8")
                        name = Path(job.report_path or "report.json").name
                        return self._send(HTTPStatus.OK, body, "application/json; charset=utf-8",
                                          {"Content-Disposition": f'attachment; filename="{name}"'})
                    return self._json(HTTPStatus.OK, job.public())
            return self._json(HTTPStatus.NOT_FOUND, {"error": "Not found."})

        def do_POST(self) -> None:
            if not self._trusted(write=True):
                return self._json(HTTPStatus.FORBIDDEN, {"error": "Requests must come from the local page."})
            cancel = CANCEL.match(self.path)
            if cancel:
                job = app.cancel(cancel.group(1))
                if job is None:
                    return self._json(HTTPStatus.NOT_FOUND, {"error": "Unknown check."})
                with app.lock:
                    return self._json(HTTPStatus.OK, job.public())
            if self.path != "/api/check":
                return self._json(HTTPStatus.NOT_FOUND, {"error": "Not found."})
            if not (self.headers.get("Content-Type") or "").startswith("application/json"):
                return self._json(HTTPStatus.UNSUPPORTED_MEDIA_TYPE, {"error": "Send JSON."})
            try:
                length = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                length = -1
            if not 0 < length <= MAX_BODY_BYTES:
                return self._json(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, {"error": "Request too large."})
            try:
                body = json.loads(self.rfile.read(length))
                text = str(body.get("text", "")).strip()
                provider = str(body.get("provider", app.settings.providers[0]))
                fetch_pages = bool(body.get("fetch_pages", True))
            except (ValueError, AttributeError):
                return self._json(HTTPStatus.BAD_REQUEST, {"error": "Malformed request."})
            if not text:
                return self._json(HTTPStatus.BAD_REQUEST, {"error": "Enter some text to check."})
            if len(text) > MAX_INPUT_CHARS:
                return self._json(HTTPStatus.BAD_REQUEST,
                                  {"error": f"Text is limited to {MAX_INPUT_CHARS:,} characters."})
            if provider not in app.settings.providers:
                return self._json(HTTPStatus.BAD_REQUEST, {"error": "Unknown search provider."})
            try:
                job = app.start(text, provider, fetch_pages)
            except RuntimeError as exc:
                return self._json(HTTPStatus.CONFLICT, {"error": str(exc)})
            return self._json(HTTPStatus.ACCEPTED, job.public())

        def do_PUT(self) -> None:
            self._json(HTTPStatus.METHOD_NOT_ALLOWED, {"error": "Method not allowed."})

        do_DELETE = do_PATCH = do_OPTIONS = do_PUT
        do_HEAD = do_GET

    return Handler


def serve(
    settings: AppSettings, port: int, ready: Callable[[str], None] | None = None, *, quiet: bool = False,
) -> ThreadingHTTPServer:
    """Bind to loopback. ``port=0`` picks a free port (used by the tests)."""
    app = App(settings)
    server = ThreadingHTTPServer(("127.0.0.1", port), make_handler(app))
    server.daemon_threads = True
    server.quiet = quiet  # type: ignore[attr-defined]
    server.app = app  # type: ignore[attr-defined]
    if ready:
        ready(f"http://127.0.0.1:{server.server_address[1]}/")
    return server


def live_providers() -> list[str]:
    providers = ["ddgs"]
    if os.environ.get("BRAVE_SEARCH_API_KEY"):
        providers.append("brave")
    return providers


def demo_settings(output_dir: Path, max_claims: int = 8) -> AppSettings:
    """Free, offline settings: rule-based model and synthetic documents."""
    from .demo import CorpusSearchProvider, DemoTaskModel

    return AppSettings(
        mode="demo", checkpoint="demo rules (no model)", providers=["demo-corpus"],
        output_dir=output_dir, model_factory=DemoTaskModel,
        provider_factory=lambda _name: CorpusSearchProvider(),
        pipeline_config=lambda _fetch: PipelineConfig(
            checkpoint="demo", max_claims=max_claims, fetch_pages=False, search_results_per_attempt=4,
        ),
    )


def live_settings(output_dir: Path, checkpoint: str, max_claims: int = 8) -> AppSettings:
    """Paid settings: the Tinker checkpoint and live web search."""
    from .model import TinkerTaskModel
    from .search import create_search_provider

    return AppSettings(
        mode="live", checkpoint=checkpoint, providers=live_providers(), output_dir=output_dir,
        model_factory=lambda: TinkerTaskModel(checkpoint=checkpoint),
        provider_factory=create_search_provider,
        pipeline_config=lambda fetch: PipelineConfig(
            checkpoint=checkpoint, max_claims=max_claims, fetch_pages=fetch,
        ),
    )
