# Installation

The Python tooling runs on any OS, but the sm_75 engine build is Windows-only
(MSVC + CUDA). The reference environment is:

| Item | Version |
|---|---|
| GPU | RTX 2060 SUPER 8 GB (sm_75, 34 SM) |
| OS | Windows 10/11 |
| CUDA | 12.6 |
| MSVC | Visual Studio 2022 BuildTools 14.44 |
| CMake / Ninja | 3.30.6 / recent |
| Python | 3.10 |

## 1. Install the Python package

```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/tarecn-sm75.git
cd tarecn-sm75
python -m pip install -e ".[dev]"
pytest
```

## 2. Build the sm_75 engine

```bash
git clone https://github.com/sfumato-ai/tela tools/tela-official
git -C tools/tela-official checkout d9255cd
git -C tools/tela-official apply "$(pwd)/patches/tela-sm75.patch"

# Configure once (see tools/configure_h3.py for the CMake invocation), then:
python tools/build_h3.py 8
```

The build script reads these environment variables (defaults in parentheses):

- `TARECN_ROOT` (repository root)
- `VCVARS` (`C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat`)
- `CMAKE` (`tools/cmake-3.30.6-windows-x86_64/bin/cmake.exe`)
- `TELA_BUILD_DIR` (`tools/tela-official/build-sm75`)
- `BUILD_LOG` (`tools/h3_build.log`)

The build produces `tela.exe`, `h3.dll`, and `tela_w4a4.dll`.

## 3. Obtain the model weights

Weights are not redistributed. Place them under `$TELA_MODELS` (default
`<repo>/models`) with this layout:

```
diffusion_models/minimax-h3-fl2va-int4.safetensors              10.97 GiB
text_encoders/qwen3vl_32b_minimax_h3_int4.safetensors            13.71 GiB
vae/minimax_h3_video_vae_fp16.safetensors                         4.85 GiB
vae/minimax_h3_video_vae_int8_convrot.safetensors                 2.62 GiB
vae/minimax_h3_audio_vae_fp32.safetensors                         0.56 GiB
loras/minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors   1.82 GiB
```

Sources: Hugging Face `sfumato-ai/MiniMax-H3-INT4` and `Comfy-Org/MiniMax-H3`;
ModelScope mirrors are available for users in mainland China. Check each model
card for its license before use.

## 4. Verify without a GPU

```bash
python demo/quickstart.py     # builds the 34-shot plan and prints a render command
pytest                        # unit tests, no GPU or weights required
```

## 5. Verify the engine

```bash
python -m tarecn doctor
```

`doctor` reports whether the engine binary and required weights are present.
