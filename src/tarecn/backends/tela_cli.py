import os
import subprocess

from tarecn.backends.base import Backend, RenderResult


class TelaCliBackend(Backend):
    def render(self, command, output, env=None):
        proc = subprocess.run(
            command,
            env=env or os.environ.copy(),
            capture_output=True,
            text=True,
        )
        if proc.returncode == 0:
            return RenderResult(status="success", output=output, message=proc.stdout.strip())
        return RenderResult(status="error", output=output, message=proc.stderr.strip() or proc.stdout.strip())
