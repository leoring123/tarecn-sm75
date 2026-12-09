import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_mock_render_reports_success(tmp_path):
    plan = {
        "project": "mock",
        "jobs": [{
            "shot_id": "s1",
            "output": str(tmp_path / "s1.mp4"),
            "command": ["tela", "render", "--size", "480x864"],
            "retries": 0,
        }],
    }
    plan_path = tmp_path / "plan.json"
    plan_path.write_text(json.dumps(plan), encoding="utf-8")

    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")
    result = subprocess.run(
        [sys.executable, "-m", "tarecn", "render", "--plan", str(plan_path),
         "--backend", "mock"],
        cwd=ROOT, env=env, capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    summary = json.loads(result.stdout)
    assert summary["ok"] is True
    assert summary["jobs"][0]["status"] == "success"
