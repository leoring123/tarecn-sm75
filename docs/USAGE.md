# Usage

## Project format

A project is a JSON document with `name`, optional `defaults`, optional `assets`,
and a list of `shots`:

```json
{
  "name": "demo",
  "root": ".",
  "defaults": {"size": "480x864", "frames": 90, "seed": 1489, "audio": "generate"},
  "assets": [],
  "shots": [
    {
      "id": "shot01",
      "type": "fl2va",
      "prompt": "a close-up of a hand resting on a closed ledger",
      "negative_prompt": "subtitles, watermark, text",
      "refs": [],
      "first_frame": "assets/ep01/ep01_shot01.jpg",
      "narrator_text": "narration line",
      "character_dialogue": "",
      "output": "output/shots/shot01.mp4",
      "retries": 1
    }
  ]
}
```

`type` must be one of `h3image`, `ref2va`, `fl2va`, `pi_h3`; `audio` must be
`none`, `generate`, or `keep`. Sizes use `WxH`. All paths are resolved relative
to the project root and may not escape it.

> **Note.** The current sm_75 engine supports first-frame I2V only:
> `--first-frame` cannot be combined with `--ref`. Keep `refs` empty for video
> shots and enforce character identity when generating the first frames.

## Commands

```bash
# 1. Build a render plan
python -m tarecn plan --project examples/project-ep01-v10.json --out plan.json

# 2. Render (serial, retry-aware)
python -m tarecn render --plan plan.json --backend cli
#    mock backend for CI / dry runs:
python -m tarecn render --plan plan.json --backend mock

# 3. Stitch shots in plan order
python -m tarecn stitch --project examples/project-ep01-v10.json

# 4. Inspect jobs
python -m tarecn jobs list
python -m tarecn jobs show <job_id>
```

## Backend environment

`experiments/sm75/fl2va_backend.py` reads:

| Variable | Meaning | Default |
|---|---|---|
| `TARECN_ROOT` | project root | repository root |
| `TELA_MODELS` | model directory | `<root>/models` |
| `TELA_BUILD_DIR` | directory containing `tela.exe` | `<root>/tools/tela-official/build-sm75` |
| `FFMPEG_BIN` | directory containing `ffmpeg` | `<root>/tools/ffmpeg/bin` |

The backend snaps width/height down to multiples of 32 and frame counts to
`n % 17 == 5`, sets `TELA_OVERWRITE=1`, and validates that the output file is
newer than the render start time.

## Prompt hygiene

Two production issues are worth calling out:

1. **Do not put metadata tokens such as `9:16`, `35mm`, or `4K` in the prompt.**
   Quantized video models can render them as on-screen text.
2. **Avoid close-ups of paper, phone UIs, badges, or hands.** Ask for closed
   books, screens with only a glow, over-the-shoulder framing, or hands partly
   out of frame. This reduces both text artifacts and malformed fingers.

Subtitles and any other on-screen text should be added in post-production.
