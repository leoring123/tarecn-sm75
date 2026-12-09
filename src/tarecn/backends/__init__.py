from tarecn.backends.base import RenderResult
from tarecn.backends.mock import MockBackend
from tarecn.backends.tela_cli import TelaCliBackend
from tarecn.backends.tela_http import TelaHttpBackend


BACKENDS = {
    "mock": MockBackend,
    "cli": TelaCliBackend,
    "http": TelaHttpBackend,
}


def get_backend(name, root=None):
    cls = BACKENDS.get(name)
    if cls is None:
        raise ValueError(f"unknown backend {name!r}")
    if name == "http":
        return cls(root)
    return cls()
