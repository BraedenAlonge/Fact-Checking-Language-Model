"""Offline tests for the local web UI (demo mode only; no paid calls)."""

from __future__ import annotations

import asyncio
import http.client
import json
import tempfile
import threading
import time
import unittest
from pathlib import Path

from background_checkers.demo import CorpusSearchProvider, DemoTaskModel
from background_checkers.pipeline import PipelineConfig, PrototypePipeline
from background_checkers.retrieval import PageRetriever
from background_checkers.webui import MAX_INPUT_CHARS, demo_settings, serve

SAMPLE = (
    "I love this place. Alder Library opened on May 6, 2014, and its main reading room has 42 seats. "
    "The Brindle tram carried 1,200,000 riders in 2023. Please use the south door. "
    "The Morrow Museum completed its roof renovation in 2020."
)


class SlowDemoModel(DemoTaskModel):
    async def evaluate_claim(self, claim, evidence):
        await asyncio.sleep(0.5)
        return await super().evaluate_claim(claim, evidence)


class WebUITests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.settings = demo_settings(Path(self.tmp.name))
        self.server = serve(self.settings, 0, quiet=True)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.server.app.close()
        self.tmp.cleanup()

    def request(self, method, path, body=None, headers=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        base = {"Host": f"127.0.0.1:{self.port}"}
        if body is not None:
            base.update({"Content-Type": "application/json", "X-Background-Checkers": "1"})
            body = json.dumps(body)
        connection.request(method, path, body=body, headers={**base, **(headers or {})})
        response = connection.getresponse()
        data = response.read()
        connection.close()
        return response, data

    def wait_for(self, job_id, statuses=("complete", "error", "cancelled")):
        deadline = time.time() + 10
        while time.time() < deadline:
            _, data = self.request("GET", f"/api/jobs/{job_id}")
            job = json.loads(data)
            if job["status"] in statuses:
                return job
            time.sleep(0.05)
        self.fail("job did not finish")

    def test_page_and_assets_have_security_headers(self):
        for path in ("/", "/app.js", "/style.css"):
            response, data = self.request("GET", path)
            self.assertEqual(response.status, 200, path)
            self.assertIn("default-src 'none'", response.getheader("Content-Security-Policy"))
            self.assertEqual(response.getheader("X-Content-Type-Options"), "nosniff")
        head, body = self.request("HEAD", "/")
        self.assertEqual(head.status, 200)
        self.assertEqual(body, b"")

    def test_config_reports_demo_mode(self):
        _, data = self.request("GET", "/api/config")
        config = json.loads(data)
        self.assertEqual(config["mode"], "demo")
        self.assertEqual(config["providers"], ["demo-corpus"])

    def test_cross_site_and_rebinding_requests_are_rejected(self):
        cases = [
            ({"X-Background-Checkers": ""}, "missing client header"),
            ({"Origin": "http://evil.example"}, "foreign origin"),
            ({"Host": f"evil.example:{self.port}"}, "foreign host"),
        ]
        for headers, label in cases:
            response, _ = self.request("POST", "/api/check", {"text": SAMPLE}, headers)
            self.assertEqual(response.status, 403, label)
        response, _ = self.request("GET", "/api/config", headers={"Host": "evil.example"})
        self.assertEqual(response.status, 403)
        response, _ = self.request(
            "POST", "/api/check", None,
            {"Content-Type": "application/x-www-form-urlencoded", "X-Background-Checkers": "1"},
        )
        self.assertIn(response.status, (411, 413, 415))

    def test_input_validation(self):
        for body, status in [
            ({"text": "   "}, 400),
            ({"text": "x" * (MAX_INPUT_CHARS + 1)}, 400),
            ({"text": SAMPLE, "provider": "brave"}, 400),
        ]:
            response, _ = self.request("POST", "/api/check", body)
            self.assertEqual(response.status, status, body)

    def test_full_demo_check_and_report_download(self):
        response, data = self.request("POST", "/api/check", {"text": SAMPLE})
        self.assertEqual(response.status, 202)
        job = self.wait_for(json.loads(data)["id"])
        self.assertEqual(job["status"], "complete")
        texts = [claim["claim_text"] for claim in job["claims"]]
        self.assertIn("Alder Library opened on May 6, 2014.", texts)
        self.assertNotIn("Please use the south door.", texts)
        self.assertIn("Its main reading room has 42 seats.", texts)
        verdicts = {r["claim"]["claim_text"]: r["evaluation"]["label"] for r in job["results"]}
        self.assertEqual(verdicts["Alder Library opened on May 6, 2014."], "Supported")
        self.assertEqual(verdicts["The Brindle tram carried 1,200,000 riders in 2023."], "Contradicted")
        self.assertEqual(
            verdicts["The Morrow Museum completed its roof renovation in 2020."], "Insufficient Evidence"
        )
        response, data = self.request("GET", f"/api/jobs/{job['id']}/report")
        self.assertEqual(response.status, 200)
        self.assertIn("attachment", response.getheader("Content-Disposition"))
        self.assertEqual(json.loads(data)["interface"]["mode"], "demo")
        self.assertEqual(len(list(Path(self.tmp.name).glob("ui-report-*.json"))), 1)

    def test_one_check_at_a_time_and_cancel(self):
        self.settings.model_factory = SlowDemoModel
        _, data = self.request("POST", "/api/check", {"text": SAMPLE})
        job_id = json.loads(data)["id"]
        response, _ = self.request("POST", "/api/check", {"text": SAMPLE})
        self.assertEqual(response.status, 409)
        response, data = self.request("POST", f"/api/jobs/{job_id}/cancel", {})
        self.assertEqual(response.status, 200)
        self.assertEqual(json.loads(data)["status"], "cancelled")
        response, _ = self.request("POST", "/api/check", {"text": SAMPLE})
        self.assertEqual(response.status, 202)

    def test_unknown_job(self):
        response, _ = self.request("GET", "/api/jobs/" + "0" * 32)
        self.assertEqual(response.status, 404)


class ProgressCallbackTests(unittest.TestCase):
    def test_progress_reports_claims_then_each_result(self):
        events = []
        pipeline = PrototypePipeline(
            DemoTaskModel(), CorpusSearchProvider(), PageRetriever(),
            PipelineConfig(checkpoint="demo", fetch_pages=False, search_results_per_attempt=4),
        )
        report = asyncio.run(pipeline.run(SAMPLE, progress=lambda e, p: events.append((e, p))))
        self.assertEqual(events[0][0], "claims")
        claim_events = [p for e, p in events if e == "claim"]
        self.assertEqual([p["index"] for p in claim_events], list(range(len(report["claims"]))))
        self.assertEqual(claim_events[-1]["result"], report["claims"][-1])


if __name__ == "__main__":
    unittest.main()
