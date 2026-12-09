from tarecn.stitch import stitch_command


def test_concat_list_and_command(tmp_path):
    (tmp_path / "output").mkdir()
    cmd = stitch_command(tmp_path, ["output/a.mp4", "output/b.mp4"], "output/final.mp4")

    assert cmd[0] == "ffmpeg"
    assert "-f" in cmd and cmd[cmd.index("-f") + 1] == "concat"
    assert "-c" in cmd and cmd[cmd.index("-c") + 1] == "copy"
    assert cmd[-1].endswith("final.mp4")

    listing = (tmp_path / "output" / "_concat_list.txt").read_text(encoding="utf-8")
    assert "a.mp4" in listing and "b.mp4" in listing
    assert listing.count("file '") == 2
