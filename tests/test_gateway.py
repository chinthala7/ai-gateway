import tempfile
import unittest
from pathlib import Path
from ai_gateway.server import Gateway

class GatewayTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.gateway = Gateway(Path(self.tmp.name)/"test.db")
    def tearDown(self):
        self.tmp.cleanup()
    def test_routing(self):
        self.assertEqual(self.gateway.generate("Analyze this", task="analysis")["provider"], "anthropic")
    def test_fallback(self):
        result = self.gateway.generate("Hello", provider="openai", simulate_failure=True)
        self.assertEqual(result["provider"], "anthropic")
        self.assertEqual(result["attempts"][0]["status"], "unavailable")
    def test_metrics(self):
        self.gateway.generate("Hello")
        self.assertEqual(self.gateway.metrics()["requests"], 1)
        self.assertEqual(self.gateway.history()[0]["provider"], "openai")
    def test_invalid(self):
        with self.assertRaises(ValueError):
            self.gateway.generate("")
        with self.assertRaises(ValueError):
            self.gateway.generate("hello", provider="unknown")

if __name__ == "__main__":
    unittest.main()
