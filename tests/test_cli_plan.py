import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_plan_cli_writes_34_jobs(tmp_path):
    out = tmp_path / "plan.json"
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")
    result = subprocess.run(
        [sys.executable, "-m", "tarecn", "plan",
         "--project", "examples/project-ep01-v10.json", "--out", str(out)],
        cwd=ROOT, env=env, capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    plan = json.loads(out.read_text(encoding="utf-8"))
    assert len(plan["jobs"]) == 34
    assert all(job["size"] == "480x864" for job in plan["jobs"])
    assert all(job["frames"] % 17 == 5 for job in plan["jobs"])
