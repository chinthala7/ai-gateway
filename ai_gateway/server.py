"""Dependency-free, local-only gateway demonstration."""
import json
import sqlite3
import time
import uuid
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = Path(__file__).resolve().parent
PROVIDERS = {
    "openai": {"label": "OpenAI (mock)", "specialty": "general"},
    "anthropic": {"label": "Anthropic (mock)", "specialty": "analysis"},
    "gemini": {"label": "Gemini (mock)", "specialty": "multimodal"},
}

class Gateway:
    def __init__(self, database):
        self.database = str(database)
        with sqlite3.connect(self.database) as db:
            db.execute("CREATE TABLE IF NOT EXISTS requests (id TEXT PRIMARY KEY, created REAL, requested TEXT, provider TEXT, status TEXT, latency REAL, tokens INTEGER, attempts TEXT)")

    def generate(self, prompt, provider="auto", task="general", simulate_failure=False):
        if not isinstance(prompt, str) or not prompt.strip() or len(prompt) > 10000:
            raise ValueError("Prompt must contain 1–10000 characters")
        if provider not in (*PROVIDERS, "auto"):
            raise ValueError("Unknown provider")
        chosen = next((p for p, v in PROVIDERS.items() if v["specialty"] == task), "openai") if provider == "auto" else provider
        order = [chosen] + [p for p in PROVIDERS if p != chosen]
        start = time.perf_counter()
        attempts = []
        request_id = str(uuid.uuid4())
        for index, current in enumerate(order):
            if simulate_failure and index == 0:
                attempts.append({"provider": current, "status": "unavailable"})
                continue
            attempts.append({"provider": current, "status": "success"})
            output = f"Simulated response from {PROVIDERS[current]['label']}. Received: {prompt}"
            tokens = len(prompt.split()) + len(output.split())
            latency = round((time.perf_counter()-start)*1000, 3)
            with sqlite3.connect(self.database) as db:
                db.execute("INSERT INTO requests VALUES (?, ?, ?, ?, ?, ?, ?, ?)", (request_id, time.time(), provider, current, "success", latency, tokens, json.dumps(attempts)))
            return {"id": request_id, "provider": current, "output": output, "latency_ms": latency, "estimated_tokens": tokens, "attempts": attempts, "simulated": True}
        raise RuntimeError("All providers unavailable")

    def history(self):
        with sqlite3.connect(self.database) as db:
            db.row_factory = sqlite3.Row
            rows = [dict(row) for row in db.execute("SELECT * FROM requests ORDER BY created DESC LIMIT 100")]
        for row in rows:
            row["attempts"] = json.loads(row["attempts"])
        return rows

    def metrics(self):
        with sqlite3.connect(self.database) as db:
            count, latency, tokens = db.execute("SELECT COUNT(*), AVG(latency), SUM(tokens) FROM requests").fetchone()
        return {"requests": count, "average_latency_ms": round(latency or 0, 3), "estimated_tokens": tokens or 0, "actual_cost_usd": 0, "simulated": True}

def handler_for(gateway):
    class Handler(BaseHTTPRequestHandler):
        def send_json(self, value, status=200):
            body = json.dumps(value).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            routes = {"/health": lambda: {"status": "ok", "mode": "mock"}, "/api/providers": lambda: PROVIDERS, "/api/history": gateway.history, "/api/metrics": gateway.metrics}
            if self.path == "/":
                body = (ROOT / "dashboard.html").read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            elif self.path in routes:
                self.send_json(routes[self.path]())
            else:
                self.send_json({"error": "Not found"}, 404)

        def do_POST(self):
            if self.path != "/api/generate":
                return self.send_json({"error": "Not found"}, 404)
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 65536:
                    raise ValueError("Invalid request size")
                data = json.loads(self.rfile.read(size))
                if not isinstance(data, dict):
                    raise ValueError("Expected a JSON object")
                failure = data.get("simulate_failure", False)
                if not isinstance(failure, bool):
                    raise ValueError("simulate_failure must be boolean")
                if not isinstance(data.get("provider", "auto"), str) or not isinstance(data.get("task", "general"), str):
                    raise ValueError("Provider and task must be strings")
                result = gateway.generate(data.get("prompt"), data.get("provider", "auto"), data.get("task", "general"), failure)
                self.send_json(result)
            except (ValueError, UnicodeError) as exc:
                self.send_json({"error": str(exc)}, 400)
    return Handler

if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8765), handler_for(Gateway(ROOT / "gateway.db")))
    print("AI Gateway: http://127.0.0.1:8765", flush=True)
    server.serve_forever()
