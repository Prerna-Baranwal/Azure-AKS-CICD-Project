import json
import os
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path

TASKS = []
STATIC_FILE = Path(__file__).with_name("index.html")

class Handler(BaseHTTPRequestHandler):
    def respond(self, code, body, ctype="application/json"):
        payload = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if self.path in ("/healthz", "/readyz"):
            self.respond(200, json.dumps({"status":"ok"}))
        elif self.path == "/api/tasks":
            self.respond(200, json.dumps(TASKS))
        elif self.path == "/":
            self.respond(200, STATIC_FILE.read_bytes(), "text/html; charset=utf-8")
        else:
            self.respond(404, json.dumps({"error":"not found"}))

    def do_POST(self):
        if self.path != "/api/tasks":
            return self.respond(404, json.dumps({"error":"not found"}))
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length > 2048 or length <= 0:
                return self.respond(413, json.dumps({"error":"invalid request size"}))
            data = json.loads(self.rfile.read(length))
            title = data.get("title", "")
            if not isinstance(title, str) or not (1 <= len(title.strip()) <= 100):
                return self.respond(400, json.dumps({"error":"title must be 1-100 characters"}))
            task = {"id": len(TASKS)+1, "title":title.strip()}
            TASKS.append(task)
            self.respond(201, json.dumps(task))
        except (ValueError, TypeError, json.JSONDecodeError):
            self.respond(400, json.dumps({"error":"invalid JSON"}))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    print(f"TaskBoard listening on :{port}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
