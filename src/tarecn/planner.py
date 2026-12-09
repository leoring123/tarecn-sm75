import json

from tarecn.project import load_project, validate_project
from tarecn.paths import ProjectPaths


def render_command(
    root,
    shot_id,
    shot_type,
    size,
    frames,
    seed,
    audio,
    output,
    prompt,
    refs,
    first_frame=None,
    narrator_text=None,
    negative_prompt=None,
    character_dialogue=None,
):
    paths = ProjectPaths(root)
    output_path = str(paths.resolve_project_path(output))
    command = ["tela", "render", "--shot-type", shot_type]
    command += ["--size", size]
    command += ["--frames", str(frames)]
    command += ["--seed", str(seed)]
    command += ["--audio", audio]
    command += ["--prompt", prompt]
    for ref in refs:
        command += ["--ref", ref]
    if first_frame:
        command += ["--first-frame", str(paths.resolve_project_path(first_frame))]
    if narrator_text:
        command += ["--narrator-text", narrator_text]
    if negative_prompt:
        command += ["--negative-prompt", negative_prompt]
    if character_dialogue:
        command += ["--dialogue", character_dialogue]
    command += ["--output", output_path]
    return command


def build_plan(root, project_path):
    paths = ProjectPaths(root)
    data = load_project(root, project_path)
    validate_project(root, data)
    defaults = data.get("defaults", {})
    asset_paths = {}
    for asset in data.get("assets", []):
        asset_paths[asset["id"]] = str(paths.resolve_project_path(asset["path"]))
    jobs = []
    for shot in data.get("shots", []):
        size = shot.get("size") or defaults.get("size", "480x864")
        frames = shot.get("frames") or defaults.get("frames", 73)
        seed = shot.get("seed", defaults.get("seed", 0))
        audio = shot.get("audio") or defaults.get("audio", "none")
        output = shot.get("output") or f"output/shots/{shot['id']}.mp4"
        refs = shot.get("refs", [])
        ref_assets = [asset_paths[ref] for ref in refs]
        first_frame = shot.get("first_frame")
        narrator_text = shot.get("narrator_text")
        negative_prompt = shot.get("negative_prompt")
        character_dialogue = shot.get("character_dialogue")
        command = render_command(
            root=root,
            shot_id=shot["id"],
            shot_type=shot["type"],
            size=size,
            frames=frames,
            seed=seed,
            audio=audio,
            output=output,
            prompt=shot.get("prompt", ""),
            refs=ref_assets,
            first_frame=first_frame,
            narrator_text=narrator_text,
            negative_prompt=negative_prompt,
            character_dialogue=character_dialogue,
        )
        jobs.append({
            "shot_id": shot["id"],
            "shot_type": shot["type"],
            "size": size,
            "frames": frames,
            "seed": seed,
            "audio": audio,
            "refs": ref_assets,
            "first_frame": first_frame,
            "narrator_text": narrator_text,
            "negative_prompt": negative_prompt,
            "character_dialogue": character_dialogue,
            "output": str(paths.resolve_project_path(output)),
            "command": command,
            "retries": shot.get("retries", 0),
        })
    return {
        "project": data.get("name"),
        "jobs": jobs,
    }
