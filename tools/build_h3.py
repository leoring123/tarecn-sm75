#!/usr/bin/env python3
"""Build official tela native engine (sm_75) with MSVC env initialized."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(os.environ.get("TARECN_ROOT", Path(__file__).resolve().parents[1]))
VCVARS = os.environ.get(
    "VCVARS",
    r"C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat",
)
CMAKE = os.environ.get("CMAKE", str(ROOT / "tools" / "cmake-3.30.6-windows-x86_64" / "bin" / "cmake.exe"))
BUILD = os.environ.get("TELA_BUILD_DIR", str(ROOT / "tools" / "tela-official" / "build-sm75"))
LOG = os.environ.get("BUILD_LOG", str(ROOT / "tools" / "h3_build.log"))
JOBS = sys.argv[1] if len(sys.argv) > 1 else "8"


def init_msvc_env():
    cmd = f'call "{VCVARS}" && set'
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                            encoding="cp936", errors="replace")
    env = {}
    for line in result.stdout.splitlines():
        if "=" in line:
            key, _, val = line.partition("=")
            env[key.strip().upper()] = val.strip()
    return env


def main():
    env = os.environ.copy()
    env.update(init_msvc_env())
    cmd = [CMAKE, "--build", BUILD, "--parallel", JOBS, "--", "-k", "0"]
    with open(LOG, "w", encoding="utf-8", errors="replace") as fh:
        proc = subprocess.run(cmd, env=env, stdout=fh, stderr=subprocess.STDOUT, text=True)
    print(f"exit={proc.returncode} log={LOG}")
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main())
