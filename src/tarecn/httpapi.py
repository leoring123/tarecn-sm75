import json
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

from tarecn.config import load_config, config_to_env
from tarecn.state import JobState


class App:
    def __init__(self, root):
        self.root = root
        self.config = load_config(root)
        db_dir = self.config.project_root / "state"
        db_dir.mkdir(parents=True, exist_ok=True)
        self.state = JobState(db_dir / "tarecn.sqlite3")

    def build_server(self, host, port):
        app = self

        class Handler(BaseHTTPRequestHandler):
            def _json(self, code, payload):
                body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                if self.path == "/health":
                    self._json(200, {"status": "ok"})
                elif self.path == "/v1/config":
                    env = config_to_env(app.config)
                    payload = {k: v for k, v in env.items() if k not in ("PATH",)}
                    payload["models"] = env.get("TELA_MODELS", "")
                    self._json(200, payload)
                elif self.path == "/v1/jobs":
                    jobs = []
                    for status in ("pending", "running", "success", "failed"):
                        jobs.extend(app.state.list_by_status(status))
                    self._json(200, {"jobs": jobs})
                else:
                    self._json(404, {"error": "not found"})

            def do_POST(self):
                length = int(self.headers.get("Content-Length", 0))
                body = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
                if self.path == "/v1/jobs":
                    job_id = body.get("job_id", "unknown")
                    app.state.upsert(job_id, "pending", body.get("payload", {}))
                    self._json(201, {"job_id": job_id, "status": "pending"})
                elif self.path.endswith("/cancel"):
                    job_id = self.path.split("/")[-2]
                    app.state.update_status(job_id, "cancelled")
                    self._json(200, {"job_id": job_id, "status": "cancelled"})
                elif self.path.endswith("/retry"):
                    job_id = self.path.split("/")[-2]
                    app.state.update_status(job_id, "pending")
                    self._json(200, {"job_id": job_id, "status": "pending"})
                elif self.path == "/v1/stitch":
                    self._json(501, {"error": "not implemented in http layer"})
                elif self.path == "/v1/free":
                    self._json(501, {"error": "not implemented in http layer"})
                else:
                    self._json(404, {"error": "not found"})

        return ThreadingHTTPServer((host, port), Handler)


def create_app(root):
    return App(root)
