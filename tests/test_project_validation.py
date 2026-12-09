import pytest

from tarecn.project import validate_project


def base_project():
    return {
        "name": "p",
        "defaults": {"size": "480x864"},
        "assets": [],
        "shots": [
            {"id": "s1", "type": "fl2va", "prompt": "x", "frames": 90,
             "output": "output/s1.mp4"},
        ],
    }


def test_valid_project_passes(tmp_path):
    validate_project(tmp_path, base_project())


def test_bad_size_rejected(tmp_path):
    data = base_project()
    data["defaults"]["size"] = "480"
    with pytest.raises(ValueError):
        validate_project(tmp_path, data)


def test_bad_frames_rejected(tmp_path):
    data = base_project()
    data["shots"][0]["frames"] = 0
    with pytest.raises(ValueError):
        validate_project(tmp_path, data)


def test_unknown_ref_rejected(tmp_path):
    data = base_project()
    data["shots"][0]["refs"] = ["missing"]
    with pytest.raises(ValueError):
        validate_project(tmp_path, data)


def test_unsupported_type_rejected(tmp_path):
    data = base_project()
    data["shots"][0]["type"] = "unknown"
    with pytest.raises(ValueError):
        validate_project(tmp_path, data)


def test_missing_name_rejected(tmp_path):
    data = base_project()
    data.pop("name")
    with pytest.raises(ValueError):
        validate_project(tmp_path, data)
