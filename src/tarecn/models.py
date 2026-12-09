import json
from pathlib import Path

from tarecn.paths import ProjectPaths


def load_manifest(root):
    paths = ProjectPaths(Path(root))
    with (paths.config / "model-manifest.json").open("r", encoding="utf-8") as handle:
        return json.load(handle)


def missing_required_models(root, manifest):
    paths = ProjectPaths(Path(root))
    missing = []
    for item in manifest:
        if not item.get("required"):
            continue
        target = paths.resolve_project_path(item["local_path"])
        if not target.exists():
            missing.append(item["id"])
    return missing


def build_fetch_plan(root, manifest):
    paths = ProjectPaths(Path(root))
    plan = []
    for item in manifest:
        target = paths.resolve_project_path(item["local_path"])
        plan.append({
            "id": item["id"],
            "repo_id": item["repo_id"],
            "remote_path": item["remote_path"],
            "local_path": str(target),
            "required": item.get("required", False),
        })
    return plan
