import json
from pathlib import Path

from tarecn.paths import ProjectPaths

SHOT_TYPES = {"h3image", "ref2va", "fl2va", "pi_h3"}
AUDIO_MODES = {"none", "generate", "keep"}
SIZE_PATTERN = "WxH"


def load_project(root, relative_path):
    paths = ProjectPaths(Path(root))
    project_path = paths.resolve_project_path(relative_path)
    with project_path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def validate_project(root, data):
    paths = ProjectPaths(Path(root))
    if not data.get("name"):
        raise ValueError("project.name is required")
    defaults = data.get("defaults", {})
    _validate_size(defaults.get("size", "480x864"), "defaults.size")
    asset_ids = {item["id"] for item in data.get("assets", [])}
    for asset in data.get("assets", []):
        if "id" not in asset or "type" not in asset or "path" not in asset:
            raise ValueError("asset must have id/type/path")
        paths.resolve_project_path(asset["path"])
    for shot in data.get("shots", []):
        if "id" not in shot:
            raise ValueError("shot.id is required")
        shot_type = shot.get("type")
        if shot_type not in SHOT_TYPES:
            raise ValueError(f"shot {shot.get('id')}: unsupported type {shot_type!r}")
        size = shot.get("size") or defaults.get("size", "480x864")
        _validate_size(size, f"shot {shot.get('id')}.size")
        audio = shot.get("audio", defaults.get("audio", "none"))
        if audio not in AUDIO_MODES:
            raise ValueError(f"shot {shot.get('id')}: unsupported audio mode {audio!r}")
        frames = shot.get("frames", defaults.get("frames", 73))
        if not isinstance(frames, int) or frames <= 0:
            raise ValueError(f"shot {shot.get('id')}: frames must be positive integer")
        for ref in shot.get("refs", []):
            if ref not in asset_ids:
                raise ValueError(f"shot {shot.get('id')}: unknown ref {ref!r}")
        output = shot.get("output", f"output/shots/{shot['id']}.mp4")
        paths.resolve_project_path(output)
    return data


def _validate_size(size, where):
    if not isinstance(size, str):
        raise ValueError(f"{where}: size must be a string like WxH")
    parts = size.split("x")
    if len(parts) != 2 or not parts[0].strip() or not parts[1].strip():
        raise ValueError(f"{where}: size must look like WxH")
    try:
        width = int(parts[0].strip())
        height = int(parts[1].strip())
    except ValueError as exc:
        raise ValueError(f"{where}: size must be numeric WxH") from exc
    if width <= 0 or height <= 0:
        raise ValueError(f"{where}: size dimensions must be positive")
