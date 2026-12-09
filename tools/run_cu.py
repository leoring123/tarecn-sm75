#!/usr/bin/env python3
"""Compile and run a standalone .cu with MSVC env initialized."""
import os
import subprocess
import sys

VCVARS = r"C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat"
NVCC = r"C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.6\bin\nvcc.exe"


def init_msvc_env():
    out = subprocess.run(f'call "{VCVARS}" && set', shell=True, capture_output=True,
                         text=True, encoding="cp936", errors="replace").stdout
    env = {}
    for line in out.splitlines():
        if "=" in line:
            k, _, v = line.partition("=")
            env[k.strip().upper()] = v.strip()
    return env


src = sys.argv[1]
exe = os.path.splitext(src)[0] + ".exe"
env = os.environ.copy()
env.update(init_msvc_env())
build = subprocess.run([NVCC, "-arch=sm_75", "-O2", *sys.argv[2:], src, "-o", exe],
                       env=env, capture_output=True, text=True, errors="replace")
if build.returncode != 0:
    print(build.stdout)
    print(build.stderr)
    sys.exit(build.returncode)
sys.exit(subprocess.run([exe], env=env).returncode)
