---
title: 'TARE-CN sm75: Reproducible FL2VA Video Generation on Legacy Turing GPUs'
tags:
  - Python
  - video generation
  - diffusion models
  - CUDA
  - quantization
  - legacy GPUs
authors:
  - name: Qin Yuan
    affiliation: 1
    email: 61167448@qq.com
  - name: Youbin Zhang
    affiliation: 2
affiliations:
  - name: Changde Branch, China Construction Bank Corporation, Changde, Hunan, China
    index: 1
  - name: Hunan College for Preschool Education, Changde, Hunan, China
    index: 2
date: 9 December 2026
bibliography: paper.bib
---

# Summary

`TARE-CN sm75` is a reproducible inference and production stack for quantized
FL2VA video generation—first frame plus text to synchronized video and audio—on
NVIDIA Turing (sm_75) GPUs with 8 GB of memory. It combines a Python planning and
rendering layer with a small patch set for the open `tela` engine [@tela] and the
public MiniMax-H3 weights [@minimaxh3]. On a single RTX 2060 SUPER it renders
480×864 clips of 73–107 frames in 362–521 s per shot, with a mean of 423 s
(118.9 s per output second). The software is intended for researchers who need to
run or replicate diffusion-based video generation on hardware that mainstream
inference stacks no longer support.

# Statement of need

Video diffusion models are usually deployed on Ampere or newer GPUs. Turing
tensor cores lack bf16 matrix multiplication, half-precision `m16n8k16`
instructions, `cp.async`, and more than 64 KB of shared memory per block
[@turing2018], so engines built on CUTLASS [@cutlass] fail to compile or launch
on sm_75. Users with 8 GB consumer cards therefore cannot reproduce published
video-generation pipelines or study their behaviour under tight memory budgets.

`TARE-CN sm75` addresses this gap by making a quantized FL2VA engine runnable on
sm_75 and by packaging the surrounding production workflow: project schema,
render plans, retry-aware execution, overwrite-safe outputs, and stitching. The
target audience includes systems researchers studying legacy accelerators,
practitioners producing small batches of video locally, and reproducibility
studies that require exact command lines rather than web interfaces.

# State of the field

The upstream `tela` engine [@tela] supports sm_86/89/120 and does not provide
sm_75 lowering. ComfyUI exposes H3 through node graphs but delegates execution to
the same engine, inheriting its hardware requirements. `diffusers` [@pytorch]
provides model definitions and PyTorch kernels, but quantized W4A8 inference on
Turing requires custom kernels that are not part of that ecosystem. Vendor
inference runtimes likewise target sm_80+ instruction sets.

Rather than fork `tela`, this project contributes a narrow, auditable patch
(10 files, ~450 lines) that adds missing instructions and shared-memory-aware
dispatch, plus an independent MIT-licensed Python layer. The patch keeps the
upstream license intact and can be rebased when upstream advances; the Python
layer provides planning, validation, and reproducibility that the engine does
not attempt to provide. This “patch plus thin production layer” design avoids a
competing fork while making the capability available to the community.

# Software design

The stack is organized around four lowering layers, each gated by runtime
device capabilities:

1. **Instruction level.** Half-precision `m16n8k16` is split into two
   `m16n8k8` operations for both F16 and F32 accumulators; int8 `m16n8k32` is
   split into four `m8n8k16` operations; `cp.async` becomes synchronous copies.
2. **Kernel level.** Custom dp4a INT8 GEMM and SwiGLU kernels replace CUTLASS
   paths that assume sm_80. Fused SwiGLU is disabled because it exceeds the
   Turing shared-memory limit, and convolution tiles are lowered from 128×256
   to 128×128 when they would request more than 64 KB.
3. **Memory level.** The 11 GB DiT is partitioned into 50 blocks; 15 stay
   resident and 35 stream under an 8 GB budget. The 13.95 GB text encoder is
   mmap-loaded and evicted immediately after encoding. Sampling peaks at about
   4.7 GB of 8.6 GB.
4. **Pipeline level.** Canvas and frame grids are snapped at the backend
   boundary (multiples of 32; `n % 17 == 5`), outputs are overwrite-safe, and
   rendering is serialized with per-shot retries.

![The four lowering layers. Each layer is gated by runtime capability queries, so a single source tree serves both sm_75 and newer architectures.](figures/fig2_porting.png)

Two trade-offs are deliberate. First, identity is delegated to externally
generated first frames because the engine's `--first-frame` and `--ref` options
are mutually exclusive; the software therefore enforces first-frame-only I2V and
documents the consequences. Second, weights are streamed instead of fully
offloaded, which is slower than a 24 GB card but avoids host-device swap thrash
and keeps a single 8 GB device usable.

The Python package exposes a project schema, a planner that emits explicit
`tela` command lines, a pluggable backend interface (mock and CLI), a job queue,
and an ffmpeg concat helper. `demo/quickstart.py` builds the 34-shot example plan
and verifies H3 constraints without a GPU or model weights; `pytest` covers grid
snapping, planning, validation, path safety, configuration, stitching, and CLI
behaviour.

# Research impact statement

The software is used in the authors' research workflow: it produced 11
production shots (39.12 s of video) for a short drama and a three-shot prompt
ablations pilot. Stage-level timings and logs are archived with the repository,
and a systems manuscript describing the porting methodology and measurements is
in preparation. The immediate significance is reproducibility: the repository
records the exact engine commit, patches, command lines, seeds, and measured
latency needed to re-run the pipeline on the same class of hardware. We expect
the software to be most useful to researchers who study inference under memory
constraints or who need a documented baseline for legacy-GPU video generation.

# AI usage disclosure

Generative AI assistants were used to draft and refactor parts of the Python
code, documentation, and this manuscript, and to help prepare figures. All
AI-assisted output was reviewed, executed, and validated by the human authors,
who made the core design decisions and are responsible for the accuracy and
licensing of the submission. Tool and version: TARE CN 0.0.27, used for code
generation and refactoring, documentation drafting, figure preparation, and
copy-editing. No AI system was used to communicate with editors or reviewers.

# Acknowledgements

The authors thank the Sfumato team for releasing `tela` and the MiniMax-H3
weights, and the open-source CUTLASS, PyTorch, and ffmpeg communities.

# References
