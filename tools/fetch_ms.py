#!/usr/bin/env python3
"""Multi-connection ranged downloader for ModelScope (魔搭) model files."""
import json
import os
import sys
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = r"D:\telah3\models"
CHUNK = 16 * 1024 * 1024
LANES = 16
UA = {"User-Agent": "Mozilla/5.0"}
MS = "https://modelscope.cn/models/{repo}/resolve/master/{path}"

# (repo, remote path, local relative path)
FILES = [
    ("Comfy-Org/MiniMax-H3", "vae/minimax_h3_video_vae_fp16.safetensors",
     r"vae\minimax_h3_video_vae_fp16.safetensors"),
    ("Comfy-Org/MiniMax-H3", "vae/minimax_h3_video_vae_int8_convrot.safetensors",
     r"vae\minimax_h3_video_vae_int8_convrot.safetensors"),
    ("Comfy-Org/MiniMax-H3", "vae/minimax_h3_audio_vae_fp32.safetensors",
     r"vae\minimax_h3_audio_vae_fp32.safetensors"),
    ("Comfy-Org/MiniMax-H3", "loras/minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors",
     r"loras\minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors"),
    ("Comfy-Org/MiniMax-H3", "text_encoders/qwen3vl_32b_minimax_h3_int8_convrot.safetensors",
     r"text_encoders\qwen3vl_32b_minimax_h3_int8_convrot.safetensors"),
    ("Comfy-Org/MiniMax-H3", "diffusion_models/minimax_h3_fl2va_int8_convrot.safetensors",
     r"diffusion_models\minimax_h3_fl2va_int8_convrot.safetensors"),
    ("Comfy-Org/MiniMax-H3", "diffusion_models/minimax_h3_ref2va_int8_convrot.safetensors",
     r"diffusion_models\minimax_h3_ref2va_int8_convrot.safetensors"),
]

_print_lock = threading.Lock()


def log(msg):
    with _print_lock:
        print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def remote_size(url):
    try:
        req = urllib.request.Request(url, headers=UA, method="HEAD")
        with urllib.request.urlopen(req, timeout=60) as resp:
            size = int(resp.headers.get("Content-Length", 0))
            if size > 0:
                return size
    except Exception:  # noqa: BLE001
        pass
    req = urllib.request.Request(url, headers={**UA, "Range": "bytes=0-0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        cr = resp.headers.get("Content-Range", "")
        if "/" in cr:
            return int(cr.rsplit("/", 1)[1])
        return int(resp.headers.get("Content-Length", 0))


def fetch_range(url, start, end, path, tries=10):
    want = end - start + 1
    last = None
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
            last = exc
            if attempt == tries:
                break
            time.sleep(min(20, attempt))
    log(f"FAIL {os.path.basename(path)} [{start}-{end}] {last}")
    return False


def download(repo, rel_remote, rel_local):
    url = MS.format(repo=repo, path=rel_remote)
    dst = os.path.join(BASE, rel_local)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    state_path = dst + ".state.json"
    size = remote_size(url)
    if size <= 0:
        log(f"SKIP {rel_local} (no size)")
        return False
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
    log(f"START {rel_local} {size/1e9:.2f} GB, {len(todo)}/{n_chunks} chunks")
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
                if counter["n"] % 32 == 0:
                    with open(state_path, "w") as fh:
                        json.dump(sorted(done), fh)
                    el = max(1e-6, time.time() - t0)
                    log(f"  {os.path.basename(dst)}: {len(done)}/{n_chunks} "
                        f"{counter['n']*CHUNK/el/1e6:.1f} MB/s")

    with ThreadPoolExecutor(max_workers=LANES) as pool:
        list(pool.map(work, todo))
    with open(state_path, "w") as fh:
        json.dump(sorted(done), fh)
    ok = len(done) == n_chunks and os.path.getsize(dst) == size
    if ok:
        os.remove(state_path)
        log(f"DONE {rel_local} ({size/1e9:.2f} GB)")
    else:
        log(f"INCOMPLETE {rel_local}: {len(done)}/{n_chunks}")
    return ok


def main():
    only = sys.argv[1].split(",") if len(sys.argv) > 1 else None
    results = {}
    for repo, rp, lp in FILES:
        if only and not any(o in lp for o in only):
            continue
        try:
            results[lp] = download(repo, rp, lp)
        except Exception as exc:  # noqa: BLE001
            log(f"ERR {lp}: {exc}")
            results[lp] = False
    log(f"SUMMARY {sum(results.values())}/{len(results)} ok")
    return 0 if all(results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
