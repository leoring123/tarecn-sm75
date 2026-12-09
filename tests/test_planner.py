import json

from tarecn.planner import build_plan


def write_project(tmp_path):
    project = {
        "name": "unit",
        "defaults": {"size": "480x864", "frames": 90, "seed": 7, "audio": "generate"},
        "assets": [],
        "shots": [
            {
                "id": "s1",
                "type": "fl2va",
                "prompt": "a quiet room",
                "negative_prompt": "subtitles, text",
                "refs": [],
                "first_frame": "assets/f.jpg",
                "narrator_text": "narration",
                "character_dialogue": "dialogue",
                "output": "output/s1.mp4",
            },
            {
                "id": "s2",
                "type": "fl2va",
                "prompt": "a close-up",
                "frames": 73,
                "output": "output/s2.mp4",
            },
        ],
    }
    path = tmp_path / "examples" / "p.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(project), encoding="utf-8")
    return "examples/p.json"


def test_plan_shape_and_defaults(tmp_path):
    plan = build_plan(tmp_path, write_project(tmp_path))
    assert plan["project"] == "unit"
    assert len(plan["jobs"]) == 2
    first, second = plan["jobs"]
    assert first["size"] == "480x864"
    assert first["frames"] == 90
    assert second["frames"] == 73
    assert second["seed"] == 7
    assert second["audio"] == "generate"


def test_command_contains_expected_flags(tmp_path):
    plan = build_plan(tmp_path, write_project(tmp_path))
    cmd = plan["jobs"][0]["command"]
    assert cmd[:3] == ["tela", "render", "--shot-type"]
    assert cmd[cmd.index("--size") + 1] == "480x864"
    assert cmd[cmd.index("--frames") + 1] == "90"
    assert cmd[cmd.index("--narrator-text") + 1] == "narration"
    assert cmd[cmd.index("--dialogue") + 1] == "dialogue"
    assert cmd[cmd.index("--negative-prompt") + 1] == "subtitles, text"
    assert cmd[cmd.index("--first-frame") + 1].endswith("assets\\f.jpg") or \
        cmd[cmd.index("--first-frame") + 1].endswith("assets/f.jpg")
    assert cmd[-2] == "--output"
    assert cmd[-1].endswith("output\\s1.mp4") or cmd[-1].endswith("output/s1.mp4")
