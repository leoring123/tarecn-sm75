#!/usr/bin/env python3
"""
TARE CN 渲染后端 — 调用 sm_75 版 tela 引擎（官方 H3 CUDA 引擎的 Turing 移植）

用法:
  python fl2va_backend.py --command "tela render --shot-type fl2va --size 480x864 ..."
  python fl2va_backend.py --first-frame assets/x.jpg --prompt "..." --output out.mp4 --frames 90
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(os.environ.get("TARECN_ROOT", Path(__file__).resolve().parents[2]))
TELA_DIR = Path(os.environ.get("TELA_BUILD_DIR", ROOT / "tools" / "tela-official" / "build-sm75"))
TELA_EXE = TELA_DIR / ("tela.exe" if os.name == "nt" else "tela")
MODELS = Path(os.environ.get("TELA_MODELS", ROOT / "models"))
FFMPEG_BIN = Path(os.environ.get("FFMPEG_BIN", ROOT / "tools" / "ffmpeg" / "bin"))

sys.path.insert(0, str(ROOT / "src"))
from tarecn.h3grid import snap_frames, snap_size  # noqa: E402

FL2VA_INT4 = "minimax-h3-fl2va-int4.safetensors"
FL2VA_INT8 = "minimax_h3_fl2va_int8_convrot.safetensors"
REF2VA_INT4 = "minimax-h3-ref2va-int4.safetensors"
REF2VA_INT8 = "minimax_h3_ref2va_int8_convrot.safetensors"
TURBO_LORA = "minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors"


def model_path(name: str) -> Path:
    for sub in ("diffusion_models", "text_encoders", "vae", "loras"):
        p = MODELS / sub / name
        if p.exists():
            return p
    return MODELS / "diffusion_models" / name


def complete(path: Path, expect_gb: float) -> bool:
    """A file is usable only if the downloader finished (no state marker) and size matches."""
    if not path.exists():
        return False
    if Path(str(path) + ".state.json").exists():
        return False
    return path.stat().st_size > expect_gb * 1e9 * 0.98


def pick_checkpoint(shot_type: str):
    """Choose the smallest complete checkpoint and its quant mode."""
    if shot_type == "ref2va":
        cands = [(REF2VA_INT4, 11.77, "w4a8"), (REF2VA_INT8, 34.04, "int8")]
    else:
        cands = [(FL2VA_INT4, 11.78, "w4a8"), (FL2VA_INT8, 34.04, "int8")]
    for name, gb, quant in cands:
        p = model_path(name)
        if complete(p, gb):
            return p, quant
    return None, None


def main():
    ap = argparse.ArgumentParser(description="sm_75 tela render backend")
    ap.add_argument("--command", help="Raw TARE tela render command to translate")
    ap.add_argument("--shot-type", default="fl2va")
    ap.add_argument("--first-frame", default="")
    ap.add_argument("--prompt", default="")
    ap.add_argument("--output", default="")
    ap.add_argument("--frames", type=int, default=90)
    ap.add_argument("--width", type=int, default=480)
    ap.add_argument("--height", type=int, default=864)
    ap.add_argument("--seed", type=int, default=1489)
    ap.add_argument("--audio", default="none")
    ap.add_argument("--narrator-text", default="")
    ap.add_argument("--negative-prompt", default="")
    ap.add_argument("--dialogue", default="")
    ap.add_argument("--ref", nargs="*", default=[])
    ap.add_argument("--vram-budget", default="8gb")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if args.command:
        parts = args.command.split()
        i = 0
        while i < len(parts):
            tok = parts[i]
            if tok.startswith("--"):
                key = tok[2:]
                val = True
                if i + 1 < len(parts) and not parts[i + 1].startswith("--"):
                    val = parts[i + 1]
                    i += 1
                if key == "shot-type":
                    args.shot_type = str(val)
                elif key == "first-frame":
                    args.first_frame = str(val)
                elif key == "prompt":
                    args.prompt = str(val)
                elif key == "output":
                    args.output = str(val)
                elif key == "frames":
                    args.frames = int(val)
                elif key == "size":
                    w, h = str(val).lower().split("x")
                    args.width, args.height = int(w), int(h)
                elif key == "seed":
                    args.seed = int(val)
                elif key == "audio":
                    args.audio = str(val)
                elif key == "narrator-text":
                    args.narrator_text = str(val)
                elif key == "negative-prompt":
                    args.negative_prompt = str(val)
                elif key == "dialogue":
                    args.dialogue = str(val)
                elif key == "ref":
                    args.ref.append(str(val))
            i += 1

    if not args.output:
        print(json.dumps({"ok": False, "error": "no output path"}, ensure_ascii=False))
        return 2

    out_path = Path(args.output)
    if not out_path.is_absolute():
        out_path = ROOT / out_path
    out_path.parent.mkdir(parents=True, exist_ok=True)

    ckpt, quant = pick_checkpoint(args.shot_type)
    if ckpt is None:
        print(json.dumps({"ok": False, "error": "no complete checkpoint yet", "models": str(MODELS)},
                         ensure_ascii=False))
        return 2

    # H3 canvas must be a multiple of 32; frame count must satisfy n % 17 == 5.
    width, height = snap_size(args.width, args.height)
    frames = snap_frames(args.frames)

    # The int8 text encoder path uses CUTLASS m16n8k32 (sm_80+), unavailable on Turing;
    # prefer the W4A8 INT4 text encoder which runs on our own kernels.
    text_int4 = model_path("qwen3vl_32b_minimax_h3_int4.safetensors")
    text_quant = "w4a8" if complete(text_int4, 14.73) else "int8"

    speech = []
    if args.dialogue:
        speech.append(f"画面人物开口说，口型对齐台词：{args.dialogue}")
    if args.narrator_text:
        speech.append(f"画外旁白，不绑口型：{args.narrator_text}")
    full_prompt = args.prompt + ((" " + " ".join(speech)) if speech else "")

    cmd = [str(TELA_EXE), "render",
           "--checkpoint", ckpt.name,
           "--quant", f"dit={quant}",
           "--quant", f"text={text_quant}",
           "--size", f"{width}x{height}",
           "--frames", str(frames),
           "--seed", str(args.seed),
           "--audio", args.audio,
           "--vram-budget", args.vram_budget,
           "--preset", str(ROOT / "experiments" / "sm75" / "preset-sm75.txt"),
           "--prompt", full_prompt,
           "-o", str(out_path)]

    if args.negative_prompt:
        cmd += ["--prompt-neg", args.negative_prompt]

    if args.first_frame:
        ff = Path(args.first_frame)
        if not ff.is_absolute():
            ff = ROOT / ff
        if ff.exists():
            cmd += ["--first-frame", str(ff)]
    for ref in args.ref:
        rp = Path(ref)
        if not rp.is_absolute():
            rp = ROOT / rp
        if rp.exists():
            cmd += ["--ref", str(rp)]

    lora = model_path(TURBO_LORA)
    if complete(lora, 1.96):
        # pre-quantized W4A4 checkpoints accept LoRAs only as a runtime branch
        cmd += ["--lora", lora.name + ":1.0:branch", "--steps", "8"]

    env = os.environ.copy()
    env["TELA_MODELS"] = str(MODELS)
    env["TELA_OUTPUT_DIR"] = str(ROOT / "output")
    # tela never overwrites by default and appends _00001 to the requested name
    env["TELA_OVERWRITE"] = "1"
    cuda_bin = r"C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.6\bin"
    env["PATH"] = str(FFMPEG_BIN) + os.pathsep + cuda_bin + os.pathsep + env.get("PATH", "")

    if args.dry_run:
        print(json.dumps({"ok": True, "dry_run": True, "cwd": str(TELA_DIR),
                          "command": cmd, "checkpoint": str(ckpt), "quant": quant},
                         ensure_ascii=False, indent=2))
        return 0

    log_path = out_path.with_suffix(".log")
    started = time.time()
    with open(log_path, "w", encoding="utf-8", errors="replace") as log:
        result = subprocess.run(cmd, cwd=str(TELA_DIR), env=env,
                                stdout=log, stderr=subprocess.STDOUT, text=True)

    # If tela still suffix-named the clip, adopt the freshest one as the requested output.
    if not out_path.exists() or out_path.stat().st_mtime < started:
        cands = sorted(out_path.parent.glob(out_path.stem + "_*.mp4"),
                       key=lambda p: p.stat().st_mtime)
        if cands and cands[-1].stat().st_mtime >= started:
            shutil.move(str(cands[-1]), str(out_path))

    ok = result.returncode == 0 and out_path.exists() and out_path.stat().st_mtime >= started
    print(json.dumps({"ok": ok, "output": str(out_path), "log": str(log_path),
                      "returncode": result.returncode}, ensure_ascii=False))
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
