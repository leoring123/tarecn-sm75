# TARE-CN sm75

**Repository:** <https://github.com/leoring123/tarecn-sm75>

Reproducible **FL2VA** (first-frame + text → video + audio) inference and production
pipeline for legacy NVIDIA **Turing (sm_75)** GPUs. The stack runs the quantized
MiniMax-H3 FL2VA model on a single 8 GB RTX 2060 SUPER by combining capability-aware
kernel lowering with weighted streaming.

This repository is the software artifact accompanying the JOSS submission
`paper/paper.md`. It does **not** ship model weights. The only generated
artifacts are the two EP01 preview videos in `media/`.

## What is inside

| Component | Purpose |
|---|---|
| `src/tarecn/` | Project/plan/render/stitch CLI and job queue |
| `experiments/sm75/fl2va_backend.py` | Translates TARE jobs into `tela` arguments, enforces H3 canvas/frame grids, manages overwrite-safe outputs |
| `patches/tela-sm75.patch` | 10-file patch enabling sm_75 (MMA splitting, dp4a int8 kernels, smem-aware convolution tiles, saturating bf16→f16) |
| `examples/` | 34-shot EP01 project and generator |
| `assets/ep01/` | 34 first-frame images used by the example project |
| `media/` | 2 generated EP01 preview videos (9-shot v10 + 3-shot v11 pilot) on the reference sm_75 GPU |
| `paper/` | JOSS `paper.md`, bibliography and figures |

## Requirements

- Windows 10/11 (the sm_75 engine build is MSVC-only; inference code is Python)
- NVIDIA Turing GPU with 8 GB (tested: RTX 2060 SUPER, 34 SM, 8.6 GB)
- CUDA 12.6, MSVC 2022 BuildTools, CMake ≥ 3.30, Ninja
- Python ≥ 3.10
- Upstream `tela` at commit `d9255cd` plus `patches/tela-sm75.patch`
- Public weights (≈34 GB): MiniMax-H3 FL2VA INT4, Qwen3-VL 32B INT4, video VAE FP16/INT8, audio VAE, 8-step Turbo LoRA

See [docs/INSTALL.md](docs/INSTALL.md) for the full setup and model layout.

## Quick start (no GPU, no weights)

```bash
python -m pip install -e ".[dev]"
pytest
python demo/quickstart.py
```

`demo/quickstart.py` builds the 34-shot plan, verifies H3 canvas/frame constraints,
and prints a ready-to-run `tela` command for the first shot.

## Rendering

```bash
export PYTHONPATH=src            # or use the installed console script
python -m tarecn plan --project examples/project-ep01-v10.json --out plan.json
python -m tarecn render --plan plan.json --backend cli
python -m tarecn stitch --project examples/project-ep01-v10.json
```

The backend expects `TELA_MODELS` (or `models/` in the repository root), a built
`tela` binary under `TELA_BUILD_DIR`, and `ffmpeg` on `PATH`.

## Measured behaviour

On the reference RTX 2060 SUPER, 11 production shots (73–107 frames at 480×864)
took 4,653 s in total (mean 423 s/shot, 118.9 s per output second). DiT sampling
accounts for 61.3%, VAE decoding for 33.7%, and text/first-frame encoding for 3.8%.
See [docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md).

## Generated videos

Two preview MP4s from the first sm_75 production run live under
[`media/`](media/README.md): a 9-shot v10 preview of the EP01 short-drama
and a 3-shot v11 pilot (post prompt-cleanup). Both are 480×864 @ 24 fps,
concatenated from single-shot outputs produced by `python -m tarecn
render --plan output/plans/ep01_v10.json --backend cli` on a 8 GB RTX 2060
SUPER with the patched `tela` engine.

## Design notes

The porting strategy is documented in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md):
instruction-level MMA lowering, custom dp4a INT8 kernels, shared-memory-aware
convolution tiles, saturating bf16→f16 emulation, and 50-block weight streaming.

## License

Our code is MIT-licensed. The upstream `tela` engine is source-available under
the Sfumato Source-Available Community License 1.0 and is **not** redistributed;
only a patch is included. Model weights follow their own licenses.

## Citation

If you use this software, please cite the JOSS paper (see `paper/paper.md`) and
the archived release DOI (to be minted via Zenodo at submission time).
