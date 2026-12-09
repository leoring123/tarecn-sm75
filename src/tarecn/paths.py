from dataclasses import dataclass
from pathlib import Path, PureWindowsPath


def path_is_on_drive(value, drive="D:"):
    path = PureWindowsPath(str(value))
    return path.drive.upper() == drive.upper()


@dataclass(frozen=True)
class ProjectPaths:
    root: Path

    @property
    def config(self):
        return self.root / "config"

    @property
    def models(self):
        return self.root / "models"

    @property
    def cache(self):
        return self.root / "cache"

    @property
    def output(self):
        return self.root / "output"

    @property
    def state(self):
        return self.root / "state"

    @property
    def logs(self):
        return self.root / "logs"

    @property
    def tmp(self):
        return self.root / "tmp"

    @property
    def tools(self):
        return self.root / "tools"

    @property
    def sqlite(self):
        return self.state / "tarecn.sqlite3"

    def resolve_project_path(self, relative):
        candidate = (self.root / relative).resolve()
        root = self.root.resolve()
        try:
            candidate.relative_to(root)
        except ValueError as exc:
            raise ValueError("path escapes project root") from exc
        return candidate

    def ensure_dirs(self):
        for path in [
            self.config,
            self.models,
            self.cache,
            self.output,
            self.state,
            self.logs,
            self.tmp,
            self.tools,
            self.models / "diffusion_models",
            self.models / "text_encoders",
            self.models / "vae",
            self.models / "loras",
            self.models / "calibration",
            self.cache / "huggingface",
            self.cache / "tela",
            self.output / "shots",
            self.output / "assets",
            self.output / "final",
        ]:
            path.mkdir(parents=True, exist_ok=True)

    def assert_on_d(self):
        if not path_is_on_drive(self.root, "D:"):
            raise ValueError("project root must be on D:")
