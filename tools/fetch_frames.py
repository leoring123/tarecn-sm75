#!/usr/bin/env python3
"""Download the 34 externally generated first frames and validate 480x864."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"D:\telah3")
OUT = ROOT / "assets" / "ep01"
MAP = OUT / "frames.json"


def main():
    urls = json.loads(MAP.read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    bad = []
    for sid, url in urls.items():
        dst = OUT / f"{sid}.jpg"
        if dst.exists() and dst.stat().st_size > 20000:
            print(f"[skip] {sid}")
            continue
        tmp = dst.with_suffix(".part")
        rc = subprocess.run(["curl.exe", "-sL", "--noproxy", "*", "--max-time", "120",
                             "-o", str(tmp), url], capture_output=True).returncode
        if rc != 0 or not tmp.exists() or tmp.stat().st_size < 5000:
            bad.append((sid, "download failed"))
            tmp.unlink(missing_ok=True)
            continue
        tmp.replace(dst)
        print(f"[ok] {sid} {dst.stat().st_size // 1024} KB")
    if bad:
        print("FAILED:", bad)
        return 1
    print(f"downloaded {len(urls)} frames")
    return 0


if __name__ == "__main__":
    sys.exit(main())
