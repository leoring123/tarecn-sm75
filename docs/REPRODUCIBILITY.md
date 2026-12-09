# Reproducibility

## Reference environment

| Item | Value |
|---|---|
| GPU | NVIDIA RTX 2060 SUPER, 8 GB, sm_75, 34 SM |
| Driver / CUDA | CUDA 12.6 |
| Compiler | MSVC 2022 BuildTools 14.44 |
| Build | CMake 3.30.6 + Ninja |
| Python | 3.10 |
| PyTorch (tooling only) | 2.14.1+cu126 |
| tela | `d9255cd` + `patches/tela-sm75.patch` |
| Sampling | 8 steps, Turbo LoRA branch, seed 1489 |
| Canvas | 480×864, 24 fps, 73–107 frames per shot |

## Commands

```bash
python tools/build_h3.py 8
python -m tarecn plan --project examples/project-ep01-v10.json --out plan.json
python -m tarecn render --plan plan.json --backend cli
```

A single shot can be reproduced by extracting its command from the plan:

```bash
python - <<'PY'
import json
plan = json.load(open("plan.json", encoding="utf-8"))
print(" ".join(plan["jobs"][0]["command"]))
PY
```

## Measured latency

Logs for all 11 completed shots are in `docs/logs/` (copied from the production
run). Stage timings in seconds:

| Shot | Text + first frame | DiT sampling | VAE decode | Total |
|---|---:|---:|---:|---:|
| 01 | 15.8 | 287.6 | 157.8 | 466 |
| 02 | 15.6 | 226.6 | 121.1 | 368 |
| 03 | 16.6 | 224.4 | 118.8 | 365 |
| 04 | 16.9 | 319.3 | 179.4 | 521 |
| 05 | 16.5 | 269.4 | 149.6 | 440 |
| 06 | 16.5 | 269.1 | 150.4 | 441 |
| 07 | 16.6 | 269.0 | 151.0 | 441 |
| 08 | 15.9 | 222.8 | 119.0 | 363 |
| 09 | 15.4 | 223.0 | 118.8 | 362 |
| 10 | 15.8 | 271.2 | 149.8 | 442 |
| 11 | 16.7 | 271.6 | 150.9 | 444 |

Aggregate: 39.12 s of video, 4,653 s wall time, mean 423 s/shot,
118.9 s per output second; DiT 61.3%, VAE decode 33.7%, encoding 3.8%.

Peak sampling memory reported by the engine: ~4.7 GB of 8.6 GB, with 15/50
DiT blocks resident, a 1.70 GB arena and a 388 MB streaming ring.

## What is and is not reproducible

- **Reproducible:** project/plan generation, engine build, canvas/frame snapping,
  command translation, output naming, stitching, and the qualitative failure
  modes listed in the paper.
- **Environment-dependent:** exact latency (depends on GPU clocks, driver, disk
  speed) and generated pixels (diffusion sampling is stochastic; seed 1489
  fixes the initial noise but not low-level nondeterminism).
- **Not included:** model weights (≈34 GB) and generated MP4s. Obtain weights
  from the public repositories and use `examples/` to regenerate outputs.

## Seeds and scheduling

All example shots use seed 1489. The backend renders jobs serially to avoid
VRAM contention. Retries are controlled per shot (`retries` field).
