from __future__ import annotations

import asyncio
import sys
import types
import unittest
from unittest import mock

from background_checkers.search import DDGSSearchProvider, SearchError, ddgs_engine_order


def fake_ddgs(responses, calls):
    """responses maps engine name to a list of rows or an exception."""

    class FakeDDGS:
        def __init__(self, timeout=None):
            pass

        def text(self, query, **kwargs):
            engine = kwargs["backend"]
            calls.append(engine)
            response = responses.get(engine, [])
            if isinstance(response, Exception):
                raise response
            return response

    return types.SimpleNamespace(DDGS=FakeDDGS)


GOOD = [{"title": "T", "href": "https://example.org/a?utm_source=x", "body": "B"}]
RELATIVE = [{"title": "T", "href": "/go/v1/AbC", "body": "B"}]


class DDGSProviderTests(unittest.TestCase):
    def search(self, responses, order, provider=None):
        calls = []
        with mock.patch.dict(sys.modules, {"ddgs": fake_ddgs(responses, calls)}), \
                mock.patch("background_checkers.search.ddgs_engine_order", return_value=order):
            result = asyncio.run((provider or DDGSSearchProvider()).search("q", 5))
        return result, calls

    def test_engine_order_matches_auto(self):
        order = ddgs_engine_order()
        self.assertTrue(order)
        self.assertEqual(len(order), len(set(order)))
        if "wikipedia" in order:
            self.assertEqual(order[0], "wikipedia")

    def test_skips_engines_with_errors_or_relative_links(self):
        responses = {"a": RuntimeError("No results found."), "b": RELATIVE, "c": GOOD, "d": GOOD}
        result, calls = self.search(responses, ["a", "b", "c", "d"])
        self.assertEqual(calls, ["a", "b", "c"])
        self.assertEqual([r.url for r in result], ["https://example.org/a"])

    def test_reports_every_failure_when_nothing_usable(self):
        responses = {"a": RuntimeError("No results found."), "b": RELATIVE}
        with self.assertRaises(SearchError) as caught:
            self.search(responses, ["a", "b", "c"])
        message = str(caught.exception)
        self.assertIn("a: No results found.", message)
        self.assertIn("b: results without usable http(s) links", message)
        self.assertIn("c: no results", message)

    def test_explicit_backend_is_used_alone(self):
        result, calls = self.search({"yahoo": GOOD}, ["a", "b"], DDGSSearchProvider(backend="yahoo"))
        self.assertEqual(calls, ["yahoo"])
        self.assertEqual(len(result), 1)


if __name__ == "__main__":
    unittest.main()
