import os
try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    import tomli as tomllib
from dataclasses import dataclass
from pathlib import Path

from tarecn.paths import ProjectPaths


@dataclass
class Config:
    project_root: Path
    backend: str
    vram_budget: str
    server_host: str
    server_port: int


def load_config(root):
    root = Path(root)
    paths = ProjectPaths(root)
    config_path = paths.config / "tarecn.toml"
    data = {}
    if config_path.exists():
        with config_path.open("rb") as handle:
            data = tomllib.load(handle)
    general = data.get("general", {})
    server = data.get("server", {})
    return Config(
        project_root=root,
        backend=general.get("backend", "cli"),
        vram_budget=general.get("vram_budget", "8gb"),
        server_host=server.get("host", "127.0.0.1"),
        server_port=int(server.get("port", 8765)),
    )


def config_to_env(config):
    root = config.project_root
    existing_path = os.environ.get("PATH", "")
    path_entries = [
        str(root / "tools" / "tela" / "bin"),
        str(root / "tools" / "ffmpeg" / "bin"),
        existing_path,
    ]
    return {
        "TELA_MODELS": str(root / "models"),
        "H3_MODELS": str(root / "models"),
        "TELA_CACHE": str(root / "cache" / "tela"),
        "TELA_OUTPUT_DIR": str(root / "output"),
        "HF_HOME": str(root / "cache" / "huggingface"),
        "HUGGINGFACE_HUB_CACHE": str(root / "cache" / "huggingface" / "hub"),
        "TMP": str(root / "tmp"),
        "TEMP": str(root / "tmp"),
        "PATH": os.pathsep.join(path_entries),
    }
