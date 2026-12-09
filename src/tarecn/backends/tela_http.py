import json
import os
import urllib.request

from tarecn.backends.base import Backend, RenderResult


class TelaHttpBackend(Backend):
    def __init__(self, root=None):
        self.base_url = os.environ.get("TELA_HTTP_URL", "http://127.0.0.1:8765")

    def render(self, command, output, payload=None):
        body = json.dumps(payload or {}).encode("utf-8")
        request = urllib.request.Request(
            self.base_url + "/render",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=300) as response:
            data = json.loads(response.read().decode("utf-8"))
        status = data.get("status", "success")
        return RenderResult(status=status, output=output, message=data.get("message", ""))

    def free(self):
        request = urllib.request.Request(
            self.base_url + "/free",
            data=b"{}",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
