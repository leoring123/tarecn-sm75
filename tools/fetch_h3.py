#!/usr/bin/env python3
"""Multi-connection ranged downloader for HuggingFace LFS files (aria2-style, resumable)."""
import json
import os
import sys
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = r"D:\telah3\models"
CHUNK = 16 * 1024 * 1024
LANES = 12
UA = {"User-Agent": "Mozilla/5.0"}

FILES = [
    ("https://huggingface.co/sfumato-ai/MiniMax-H3-INT4/resolve/main/dit/minimax-h3-fl2va-int4.safetensors",
     r"diffusion_models\minimax-h3-fl2va-int4.safetensors"),
    ("https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/main/vae/minimax_h3_video_vae_fp16.safetensors",
     r"vae\minimax_h3_video_vae_fp16.safetensors"),
    ("https://huggingface.co/sfumato-ai/MiniMax-H3-INT4/resolve/main/text_encoders/qwen3vl_32b_minimax_h3_int4.safetensors",
     r"text_encoders\qwen3vl_32b_minimax_h3_int4.safetensors"),
    ("https://huggingface.co/sfumato-ai/MiniMax-H3-INT4/resolve/main/dit/minimax-h3-ref2va-int4.safetensors",
     r"diffusion_models\minimax-h3-ref2va-int4.safetensors"),
    ("https://huggingface.co/sfumato-ai/MiniMax-H3-INT4/resolve/main/dit/minimax-h3-image-int4.safetensors",
     r"diffusion_models\minimax-h3-image-int4.safetensors"),
    ("https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/main/vae/minimax_h3_audio_vae_fp32.safetensors",
     r"vae\minimax_h3_audio_vae_fp32.safetensors"),
    ("https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/main/vae/minimax_h3_video_vae_int8_convrot.safetensors",
     r"vae\minimax_h3_video_vae_int8_convrot.safetensors"),
    ("https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/main/loras/minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors",
     r"loras\minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors"),
]

_print_lock = threading.Lock()


def log(msg):
    with _print_lock:
        print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def remote_size(url):
    req = urllib.request.Request(url, headers=UA, method="HEAD")
    with urllib.request.urlopen(req, timeout=60) as resp:
        return int(resp.headers.get("Content-Length", 0))


def fetch_range(url, start, end, path, tries=8):
    want = end - start + 1
    for attempt in range(1, tries + 1):
        try:
            req = urllib.request.Request(url, headers={**UA, "Range": f"bytes={start}-{end}"})
            with urllib.request.urlopen(req, timeout=180) as resp:
                if resp.status not in (200, 206):
                    raise IOError(f"status {resp.status}")
                data = resp.read()
            if len(data) != want:
                raise IOError(f"short read {len(data)}/{want}")
            with open(path, "r+b") as fh:
                fh.seek(start)
                fh.write(data)
            return True
        except Exception as exc:  # noqa: BLE001
            if attempt == tries:
                log(f"FAIL {path} [{start}-{end}] {exc}")
                return False
            time.sleep(min(30, 2 * attempt))
    return False


def download(url, rel):
    dst = os.path.join(BASE, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    state_path = dst + ".state.json"
    size = remote_size(url)
    if size <= 0:
        log(f"SKIP {rel} (no size)")
        return False
    if os.path.exists(dst) and os.path.getsize(dst) == size and not os.path.exists(state_path):
        log(f"DONE(prev) {rel}")
        return True
    if not (os.path.exists(dst) and os.path.getsize(dst) == size):
        with open(dst, "wb") as fh:
            fh.truncate(size)
    n_chunks = (size + CHUNK - 1) // CHUNK
    done = set()
    if os.path.exists(state_path):
        try:
            done = set(json.load(open(state_path)))
        except Exception:  # noqa: BLE001
            done = set()
    todo = [i for i in range(n_chunks) if i not in done]
    log(f"START {rel} {size/1e9:.2f} GB, {len(todo)}/{n_chunks} chunks left")
    lock = threading.Lock()
    counter = {"n": 0}
    t0 = time.time()

    def work(idx):
        start = idx * CHUNK
        end = min(size - 1, start + CHUNK - 1)
        if fetch_range(url, start, end, dst):
            with lock:
                done.add(idx)
                counter["n"] += 1
                if counter["n"] % 16 == 0:
                    with open(state_path, "w") as fh:
                        json.dump(sorted(done), fh)
                    el = time.time() - t0
                    got = counter["n"] * CHUNK
                    log(f"  {rel}: {len(done)}/{n_chunks} chunks, {got/el/1e6:.1f} MB/s")

    with ThreadPoolExecutor(max_workers=LANES) as pool:
        list(pool.map(work, todo))
    with open(state_path, "w") as fh:
        json.dump(sorted(done), fh)
    ok = len(done) == n_chunks and os.path.getsize(dst) == size
    if ok:
        os.remove(state_path)
        log(f"DONE {rel} ({size/1e9:.2f} GB)")
    else:
        log(f"INCOMPLETE {rel}: {len(done)}/{n_chunks}")
    return ok


def main():
    only = sys.argv[1].split(",") if len(sys.argv) > 1 else None
    results = {}
    for url, rel in FILES:
        if only and not any(o in rel for o in only):
            continue
        try:
            results[rel] = download(url, rel)
        except Exception as exc:  # noqa: BLE001
            log(f"ERR {rel}: {exc}")
            results[rel] = False
    log(f"SUMMARY {sum(results.values())}/{len(results)} ok")
    return 0 if all(results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
