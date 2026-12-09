#!/usr/bin/env python3
"""Finish the text-encoder download with curl per-chunk (robust against SSL stalls)."""
import json
import os
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

DST = r"D:\telah3\models\text_encoders\qwen3vl_32b_minimax_h3_int8_convrot.safetensors"
STATE = DST + ".state.json"
URL = ("https://modelscope.cn/models/Comfy-Org/MiniMax-H3/resolve/master/"
       "text_encoders/qwen3vl_32b_minimax_h3_int8_convrot.safetensors")
CHUNK = 16 * 1024 * 1024  # must match the chunk size used by fetch_ms.py so state indices align
LANES = 1  # ModelScope throttles parallel ranges for this file; a single fast connection is ~8x faster
TMPDIR = r"D:\telah3\tools\tmp_chunks"
_lock = threading.Lock()
_done_count = [0]
_t0 = time.time()


def log(msg):
    with _lock:
        print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def fetch(idx, start, end):
    tmp = os.path.join(TMPDIR, f"c{idx}.part")
    want = end - start + 1
    for attempt in range(1, 11):
        if os.path.exists(tmp):
            os.remove(tmp)
        proc = subprocess.run([
            "curl.exe", "-sL", "--noproxy", "*", "--max-time", "600", "--connect-timeout", "30",
            "-r", f"{start}-{end}", "-o", tmp, URL],
            capture_output=True)
        if os.path.exists(tmp) and os.path.getsize(tmp) == want:
            with open(tmp, "rb") as fh:
                data = fh.read()
            with open(DST, "r+b") as out:
                out.seek(start)
                out.write(data)
            os.remove(tmp)
            with _lock:
                done = json.load(open(STATE)) if os.path.exists(STATE) else []
                done.append(idx)
                json.dump(sorted(set(done)), open(STATE, "w"))
                _done_count[0] += 1
                if _done_count[0] % 8 == 0:
                    el = max(1e-6, time.time() - _t0)
                    log(f"{_done_count[0]} chunks this run, "
                        f"{_done_count[0]*CHUNK/el/1e6:.1f} MB/s, chunk {idx}")
            return True
        time.sleep(min(20, 2 * attempt))
    log(f"FAIL chunk {idx} [{start}-{end}]")
    return False


def main():
    os.makedirs(TMPDIR, exist_ok=True)
    size = os.path.getsize(DST)
    n = (size + CHUNK - 1) // CHUNK
    done = set(json.load(open(STATE))) if os.path.exists(STATE) else set()
    todo = [i for i in range(n) if i not in done]
    log(f"size={size/1e9:.2f} GB chunks={n} done={len(done)} todo={len(todo)}")

    def work(i):
        start = i * CHUNK
        end = min(size - 1, start + CHUNK - 1)
        return fetch(i, start, end)

    with ThreadPoolExecutor(max_workers=LANES) as pool:
        results = list(pool.map(work, todo))

    done = set(json.load(open(STATE))) if os.path.exists(STATE) else set()
    ok = len(done) == n
    log(f"{'DONE' if ok else 'INCOMPLETE'} {len(done)}/{n} chunks")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
