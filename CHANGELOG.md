# Changelog

All notable changes to this project are documented here.

## [0.1.7] - 2026-12-10

### Added

- `media/EP01_liuhen_webui_sm75.mp4` — full 12-shot EP01 (留痕季·清白页)
  rendered end-to-end through the Tela WebUI on sm_75 (480×864, 44.3s,
  H.264+AAC, 7.0 MB). All shots are FL2VA (first-frame-to-video) with
  LoRA turbo 8-step, seed 1489, CRF 18. Tracked via Git LFS.

## [0.1.6] - 2026-12-09

### Added

- `media/` directory with two generated EP01 preview videos (9-shot v10
  preview + 3-shot v11 pilot, 480×864 @ 24 fps) rendered on the reference
  RTX 2060 SUPER through the sm_75 `tela` port. Videos are tracked via
  Git LFS (18.6 MB total).
- `media/README.md` documenting how the videos were produced and how to
  reproduce them.
- `README.md` now references `media/` instead of stating that no videos
  are shipped.

### Fixed

- `.gitignore` was ignoring `*.mp4` globally, which silently blocked the
  first `media/` commit. Added a `!media/*.mp4` exception so the two demo
  MP4s are tracked by LFS.

## [0.1.5] - 2026-12-09

### Changed

- Removed an accidental SSH known-hosts artifact from the index.
- Aligned all documentation to the public repository and tag `v0.1.5`.

## [0.1.2] - 2026-12-09

### Changed

- Published the repository at https://github.com/leoring123/tarecn-sm75 and
  replaced all placeholder URLs.

## [0.1.1] - 2026-12-09

### Changed

- Added author metadata (Qin Yuan, Youbin Zhang) and affiliations to the JOSS
  paper and `CITATION.cff`.
- Filled the AI usage disclosure with TARE CN 0.0.27.

## [0.1.0] - 2026-12-09

### Added

- sm_75 porting patch for `tela` (commit `d9255cd`): half `m16n8k16` splitting,
  int8 `m16n8k32` splitting, synchronous `cp.async` fallbacks, dp4a INT8
  GEMM/SwiGLU kernels, non-fused SwiGLU, and shared-memory-aware convolution
  tile selection.
- `tarecn` Python package: project schema, planner, mock/CLI backends, job
  queue, state store, and ffmpeg stitching.
- `experiments/sm75/fl2va_backend.py`: H3 canvas/frame snapping, overwrite-safe
  outputs, text/dialogue prompt assembly, and engine invocation.
- 34-shot example project with first-frame assets.
- Portable pytest suite (22 tests) and GitHub Actions CI.
- JOSS manuscript, bibliography, figures, and reproducibility documentation.
