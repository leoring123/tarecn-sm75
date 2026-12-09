import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_quickstart_runs_without_gpu():
    result = subprocess.run(
        [sys.executable, str(ROOT / "demo" / "quickstart.py")],
        cwd=ROOT, capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    assert "34 shots validated" in result.stdout
    assert "tela render" in result.stdout
