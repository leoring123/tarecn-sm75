import shutil
from pathlib import Path

from tarecn.models import load_manifest, missing_required_models
from tarecn.paths import ProjectPaths


def gpu_supported(compute_capability):
    """Return True when compute_capability (str|float) is in the officially supported set."""
    return str(compute_capability) in {"8.6", "8.9", "12.0", "12.1"}


def run_doctor(root, gpu_profile=None):
    """Run doctor checks. root: str|Path; gpu_profile: dict with "compute_capability" key, or None."""
    paths = ProjectPaths(Path(root))
    paths.assert_on_d()
    manifest = load_manifest(root)
    missing = missing_required_models(root, manifest)
    warnings = []
    official_supported = True
    if gpu_profile:
        official_supported = gpu_supported(gpu_profile.get("compute_capability", ""))
        if not official_supported:
            warnings.append("GPU compute capability is not officially supported by tela")
    if missing:
        warnings.append(f"missing required models: {', '.join(missing)}")
    return {
        "project_root": str(paths.root),
        "model_root": str(paths.models),
        "tools": {
            "tela": shutil.which("tela"),
            "ffmpeg": shutil.which("ffmpeg"),
            "ffprobe": shutil.which("ffprobe"),
        },
        "official_tela_supported": official_supported,
        "missing_required_models": missing,
        "warnings": warnings,
    }
