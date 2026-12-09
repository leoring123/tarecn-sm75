from dataclasses import dataclass


@dataclass
class RenderResult:
    status: str
    output: str
    message: str = ""


class Backend:
    def render(self, command, output):
        raise NotImplementedError
