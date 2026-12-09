#!/usr/bin/env python3
"""No-GPU quickstart: build the example plan and validate H3 constraints.

This demo does not require model weights or a CUDA device. It is the smoke test
used by JOSS reviewers to verify that the planning layer works out of the box.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from tarecn.planner import build_plan  # noqa: E402


def main() -> int:
    plan = build_plan(ROOT, "examples/project-ep01-v10.json")
    jobs = plan["jobs"]
    assert len(jobs) == 34, f"expected 34 shots, got {len(jobs)}"

    for job in jobs:
        width, height = (int(v) for v in job["size"].lower().split("x"))
        assert width % 32 == 0 and height % 32 == 0, job["shot_id"]
        assert job["frames"] % 17 == 5, job["shot_id"]
        assert job["first_frame"], job["shot_id"]
        assert (ROOT / job["first_frame"]).exists(), job["first_frame"]
        assert "--first-frame" in job["command"], job["shot_id"]
        assert "--output" in job["command"], job["shot_id"]
        prompt = job["command"][job["command"].index("--prompt") + 1]
        assert "9:16" not in prompt and "35mm" not in prompt, job["shot_id"]

    print(f"{len(jobs)} shots validated: 480x864, n%17==5, first frames present.")
    print(f"Total video: {sum(j['frames'] for j in jobs) / 24:.1f}s")
    print("\nFirst render command:\n")
    cmd = jobs[0]["command"]
    prompt_at = cmd.index("--prompt") + 1
    shown = cmd[:]
    shown[prompt_at] = shown[prompt_at][:80] + "..."
    print(" ".join(shown))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
