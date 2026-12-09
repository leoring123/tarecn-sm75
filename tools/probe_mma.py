#!/usr/bin/env python3
"""Probe CUDA mma shapes accepted by ptxas for sm_75."""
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
            env[k.strip()] = v.strip()
    return env


env = os.environ.copy()
env.update(init_msvc_env())
res = subprocess.run([NVCC, "-arch=sm_75", "-cubin", "-o", "NUL", r"D:\telah3\tools\mma_probe.cu"],
                     env=env, capture_output=True, text=True, errors="replace")
print(res.stdout)
print(res.stderr)
print("exit", res.returncode)
sys.exit(res.returncode)
