#!/usr/bin/env python3
"""Download a large file with 256MB sequential ranged blocks (ModelScope/HF friendly).

usage: fetch_blocks.py <url> <dst>
"""
import json
import os
import subprocess
import sys
import time

if len(sys.argv) < 3:
    print("usage: fetch_blocks.py <url> <dst>")
    sys.exit(2)

URL, DST = sys.argv[1], sys.argv[2]
STATE = DST + ".state.json"
CHUNK = 16 * 1024 * 1024
BLOCK = 16 * CHUNK
TMP = DST + ".block.part"


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def main():
    if not os.path.exists(DST):
        os.makedirs(os.path.dirname(DST), exist_ok=True)
        with open(DST, "wb") as fh:
            fh.truncate(0)
    size = os.path.getsize(DST)
    if size == 0:
        head = subprocess.run(["curl.exe", "-sIL", "--noproxy", "*", "--max-time", "60", URL],
                              capture_output=True, text=True, errors="replace").stdout
        sizes = [int(line.split(":", 1)[1].strip()) for line in head.splitlines()
                 if line.lower().startswith("content-length:") and line.split(":", 1)[1].strip().isdigit()]
        if not sizes:
            log("cannot determine size")
            return 1
        size = max(sizes)
        with open(DST, "wb") as fh:
            fh.truncate(size)
    n = (size + CHUNK - 1) // CHUNK
    done = set(json.load(open(STATE))) if os.path.exists(STATE) else set()
    todo = [i for i in range(n) if i not in done]
    log(f"size={size/1e9:.2f} GB done={len(done)}/{n} todo={len(todo)}")
    if not todo:
        log("DONE")
        return 0

    idx = todo[0]
    while idx < n:
        span = BLOCK // CHUNK
        if all(i in done for i in range(idx, min(n, idx + span))):
            idx += span
            continue
        start = idx * CHUNK
        end = min(size - 1, start + BLOCK - 1)
        want = end - start + 1
        ok = False
        for attempt in range(1, 6):
            if os.path.exists(TMP):
                os.remove(TMP)
            subprocess.run(["curl.exe", "-sL", "--noproxy", "*", "--max-time", "900",
                            "--connect-timeout", "30", "-r", f"{start}-{end}",
                            "-o", TMP, URL], capture_output=True)
            if os.path.exists(TMP) and os.path.getsize(TMP) == want:
                ok = True
                break
            log(f"retry block {start} (attempt {attempt})")
            time.sleep(3)
        if not ok:
            log(f"FAIL block {start}-{end}")
            return 1
        with open(TMP, "rb") as fh:
            data = fh.read()
        with open(DST, "r+b") as out:
            out.seek(start)
            out.write(data)
        os.remove(TMP)
        last = min(n, (start + BLOCK) // CHUNK)
        done.update(range(idx, last))
        json.dump(sorted(done), open(STATE, "w"))
        idx = last
        log(f"{len(done)}/{n} ({(start+want)/1e9:.2f} GB)")
    ok = len(done) == n
    if ok and os.path.exists(STATE):
        os.remove(STATE)
    log("DONE" if ok else f"INCOMPLETE {len(done)}/{n}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
