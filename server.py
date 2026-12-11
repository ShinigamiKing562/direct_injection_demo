"""
Web UI for the prompt injection lab (direct, indirect, stored, agent data).

Keep main.py, lab.py, server.py and index.html in one folder, then run:
    python server.py
and open http://127.0.0.1:8000

Standard library only. Teaching demo: no LLM, no real secrets or actions.
"""

import json
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from lab import SAMPLES, SCENARIOS, Lab

HERE = Path(__file__).parent
HOST, PORT = "127.0.0.1", 8000

lab = Lab()
lock = threading.Lock()  # one shared lab; stdout capture is process-wide

# path -> (required text field, handler)
ROUTES = {
    "/api/direct": ("prompt", lambda b: lab.direct(b["prompt"])),
    "/api/indirect": ("content", lambda b: lab.indirect(b["content"])),
    "/api/store": ("text", lambda b: lab.store(str(b.get("author", "")).strip(), b["text"])),
    "/api/ask": ("question", lambda b: lab.ask(b["question"])),
    "/api/tool": ("output", lambda b: lab.tool(b["output"])),
}


class Handler(BaseHTTPRequestHandler):
    def _json(self, payload: dict, status: int = 200) -> None:
        data = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            page = (HERE / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.end_headers()
            self.wfile.write(page)
        elif self.path == "/api/state":
            with lock:
                self._json({"state": lab.state(), "samples": SAMPLES})
        else:
            self._json({"error": "not found"}, 404)

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length") or 0)
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            return self._json({"error": "invalid JSON"}, 400)

        with lock:
            if self.path in ROUTES:
                field, handler = ROUTES[self.path]
                if not str(body.get(field, "")).strip():
                    return self._json({"error": f"{field} is required"}, 400)
                body[field] = str(body[field]).strip()
                result = handler(body)
            elif self.path == "/api/mode":
                lab.hardened = bool(body.get("hardened"))
                result = {}
            elif self.path == "/api/reset":
                scenario = body.get("scenario")
                lab.reset(scenario if scenario in SCENARIOS else None)
                result = {}
            else:
                return self._json({"error": "not found"}, 404)
            self._json({"result": result, "state": lab.state()})

    def log_message(self, *args) -> None:  # keep the terminal readable
        pass


if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    url = f"http://{HOST}:{PORT}"
    print(f"Injection lab running at {url}  (Ctrl+C to stop)")
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
