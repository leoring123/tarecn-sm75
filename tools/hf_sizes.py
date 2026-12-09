#!/usr/bin/env python3
"""List large files in a HuggingFace repo with sizes."""
import json
import sys
import urllib.request

repo = sys.argv[1] if len(sys.argv) > 1 else "Comfy-Org/MiniMax-H3"
url = f"https://huggingface.co/api/models/{repo}?blobs=true"
with urllib.request.urlopen(url, timeout=60) as resp:
    data = json.load(resp)
for s in data.get("siblings", []):
    size = s.get("size") or 0
    if size > 1e8:
        print(f"{size / 1e9:8.2f} GB  {s['rfilename']}")
