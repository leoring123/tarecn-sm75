# EP01 generated videos

These are the first videos rendered on the reference **RTX 2060 SUPER
(sm_75, 8 GB)** through the `tela` sm_75 port in this repository. They are
the only generated outputs shipped here, so that "show me the results" can
be verified directly from the repository.

| File | Shots | Spec | Size |
|---|---|---|---|
| `EP01_v10_preview_01-09.mp4` | EP01 shots 01–09 (9-shot preview, v10 prompts) | 480×864, 24 fps | 13.57 MB |
| `EP01_v11_pilot_01-07-24.mp4` | EP01 shots 01, 07, 24 (v11 prompt cleanup pilot) | 480×864, 24 fps | 4.99 MB |

The remaining 23 shots of the 34-shot project were not part of this first
batch. Each shot is ~1–2 s of generated video from the quantized
MiniMax-H3 FL2VA INT4 model, with 8-step Turbo LoRA sampling.

## How these were produced

- Plan: `examples/build_ep01_v10.py` (shot list, first-frame images, prompts).
- Renderer: `experiments/sm75/fl2va_backend.py` drives the `tela` binary
  (`TELA_EXE`) with the `--first-frame` I2V mode and H3 canvas/frame
  constraints enforced by `src/tarecn/h3grid.py`.
- Outputs: 11 single-shot MP4s in `D:\telah3\output\shots_v10\`
  (ep01_shot01.mp4 … ep01_shot11.mp4), 3 single-shot MP4s in
  `D:\telah3\output\pilot_v11\`, then concatenated into the two preview
  files above with `ffmpeg` (`-filter_complex concat`).

## Licensing

The video files are MIT-licensed as part of this repository (same license as
the code). The model weights used to generate them are **not** redistributed
here and follow their own licenses (see `LICENSE`).
