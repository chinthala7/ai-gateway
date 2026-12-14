"""Exercise the HTTP API on an ephemeral local port."""
import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from ai_gateway.server import Gateway, handler_for


class HTTPTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.server = ThreadingHTTPServer(
            ("127.0.0.1", 0),
            handler_for(Gateway(Path(self.tmp.name) / "test.db")),
        )
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.base = f"http://127.0.0.1:{self.server.server_port}"

    def request(self, path, payload=None):
        data = None if payload is None else json.dumps(payload).encode()
        request = Request(self.base + path, data=data, headers={"Content-Type": "application/json"})
        with urlopen(request, timeout=5) as response:
            return json.load(response)

    def test_health_and_providers(self):
        self.assertEqual(self.request("/health")["status"], "ok")
        self.assertEqual(set(self.request("/api/providers")), {"openai", "anthropic", "gemini"})

    def test_dashboard(self):
        with urlopen(self.base + "/", timeout=5) as response:
            self.assertIn(b"AI Gateway", response.read())

    def test_fallback_and_metrics(self):
        result = self.request("/api/generate", {
            "prompt": "CI smoke test", "provider": "gemini", "simulate_failure": True
        })
        self.assertEqual(result["provider"], "openai")
        self.assertTrue(result["simulated"])
        self.assertEqual(self.request("/api/metrics")["requests"], 1)
        self.assertEqual(self.request("/api/history")[0]["id"], result["id"])

    def test_reject_invalid(self):
        with self.assertRaises(HTTPError) as error:
            self.request("/api/generate", {"prompt": ""})
        self.assertEqual(error.exception.code, 400)
