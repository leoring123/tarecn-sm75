# Architecture

## Pipeline

![Pipeline](paper/figures/fig1_pipeline.png)

A render job goes through five stages:

1. **Text encoding** — Qwen3-VL 32B INT4, mmap-loaded (13.95 GB) and evicted after encoding.
2. **First-frame encoding** — video VAE FP16 at 480×864.
3. **DiT sampling** — FL2VA INT4 W4A8, 8 steps with the Turbo LoRA attached as a runtime branch.
4. **Video decoding** — INT8 VAE decoder.
5. **Audio and mux** — FP32 audio VAE, then ffmpeg mux/stitch.

`tarecn` owns project parsing, plan generation, retries, state and stitching.
`experiments/sm75/fl2va_backend.py` owns the translation to engine arguments and
all H3-specific constraints.

## Four lowering layers

![Porting stack](paper/figures/fig2_porting.png)

| Layer | Change | Why |
|---|---|---|
| ISA | `m16n8k16` → 2×`m16n8k8`; int8 `m16n8k32` → 4×`m8n8k16`; `cp.async` → synchronous copies | Turing lacks bf16, half `m16n8k16`, `cp.async` |
| Kernel | custom dp4a INT8 GEMM/SwiGLU; non-fused SwiGLU; 128×128 convolution tiles | sm_80-only CUTLASS paths and the 64 KB shared-memory cap |
| Memory | 50-block DiT streaming; text-encoder mmap + eviction | 11 GB DiT in an 8 GB device |
| Pipeline | first-frame-only I2V; overwrite-safe outputs; canvas/frame snapping | `--first-frame`/`--ref` exclusion and unattended batch runs |

## Key design decisions

**Patch upstream instead of forking.** The sm_75 work is maintained as a 10-file
patch against `tela` (commit `d9255cd`). This keeps the upstream license intact,
makes review diffs small, and allows rebasing when upstream advances. The Python
production layer is independent and MIT-licensed.

**Stream weights; do not offload the whole model.** The engine keeps 15 of 50
DiT blocks resident and streams the other 35 under an 8 GB budget. Sampling peaks
at about 4.7 GB of 8.6 GB. This is slower than a full-residency run on a 24 GB
card but avoids host-device swap thrash.

**Delegate identity to first frames.** Because `--first-frame` and `--ref` are
mutually exclusive in the engine, character consistency cannot be corrected at
video time. The pipeline therefore treats the first frame as the identity anchor
and keeps `refs` empty for `fl2va` shots.

**Snap grids at the backend boundary.** H3 requires a 32-pixel canvas and
`n % 17 == 5` frames. Snapping lives in `experiments/sm75/fl2va_backend.py`
(`tarecn.h3grid`) rather than the planner, so plans remain human-readable while
every command sent to the engine is valid.

**Overwrite-safe batch rendering.** `tela` refuses to overwrite and appends
`_00001`. The backend sets `TELA_OVERWRITE=1`, checks file mtime, and adopts a
fresh suffixed clip if necessary. Without this, stale outputs produce false
successes in long unattended queues.

## Code map

| Path | Role |
|---|---|
| `src/tarecn/cli.py` | CLI entry point |
| `src/tarecn/project.py` | Project schema validation |
| `src/tarecn/planner.py` | Job and command construction |
| `src/tarecn/h3grid.py` | Canvas and frame-grid snapping |
| `src/tarecn/stitch.py` | ffmpeg concat list |
| `src/tarecn/backend…` | Pluggable render backends (mock, tela CLI) |
| `experiments/sm75/fl2va_backend.py` | Engine argument translation and execution |
| `patches/tela-sm75.patch` | Engine modifications |
| `examples/build_ep01_v10.py` | 34-shot production example |

## Known constraints

- Windows-only engine build (MSVC); the Python layer is portable.
- One GPU and one model have been validated (RTX 2060 SUPER, MiniMax-H3 FL2VA).
- Audio quality from the 8-step quantized model is limited; production use
  should post-process or replace the generated speech with external TTS.
