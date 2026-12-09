import subprocess
from pathlib import Path

from tarecn.paths import ProjectPaths


def stitch_command(root, inputs, output):
    if not inputs:
        raise ValueError("at least one input required")
    paths = ProjectPaths(root)
    output_path = str(paths.resolve_project_path(output))
    input_paths = [str(paths.resolve_project_path(i)) for i in inputs]

    # Write a ffmpeg concat demuxer file list (side effect, relative to root)
    file_list = paths.output / "_concat_list.txt"
    file_list.parent.mkdir(parents=True, exist_ok=True)
    with file_list.open("w", encoding="utf-8") as handle:
        for resolved in input_paths:
            handle.write("file '%s'\n" % resolved)
    file_list_str = str(file_list)

    cmd = [
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0",
        "-i", file_list_str,
        "-c", "copy",
        output_path,
    ]
    return cmd


def probe_duration(root, video_path):
    paths = ProjectPaths(root)
    resolved = str(paths.resolve_project_path(video_path))
    proc = subprocess.run(
        ["ffprobe", "-v", "quiet", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", resolved],
        capture_output=True, text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"ffprobe failed for {resolved}: {proc.stderr.strip()}")
    return float(proc.stdout.strip())
