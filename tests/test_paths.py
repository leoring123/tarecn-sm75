import pytest

from tarecn.paths import ProjectPaths


def test_resolves_relative_path(tmp_path):
    paths = ProjectPaths(tmp_path)
    resolved = paths.resolve_project_path("output/shot.mp4")
    assert resolved == (tmp_path / "output" / "shot.mp4").resolve()


def test_rejects_escape(tmp_path):
    paths = ProjectPaths(tmp_path)
    with pytest.raises(ValueError):
        paths.resolve_project_path("../outside.mp4")


def test_ensure_dirs(tmp_path):
    ProjectPaths(tmp_path).ensure_dirs()
    for name in ("config", "models", "output", "state", "logs", "tmp"):
        assert (tmp_path / name).is_dir()
