from tarecn.backends.base import Backend, RenderResult


class MockBackend(Backend):
    def __init__(self):
        self.calls = []

    def render(self, command, output):
        self.calls.append({"command": list(command), "output": output})
        return RenderResult(status="success", output=output, message="mock render")
