#!/usr/bin/env python3
"""Configure official tela (MiniMax-H3 native engine) for sm_75 with CUDA 12.6."""
import os
import subprocess
import sys

VCVARS = r"C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat"
CMAKE = r"D:\telah3\tools\cmake-3.30.6-windows-x86_64\bin\cmake.exe"
NINJA = r"D:\telah3\tools\ninja\ninja.exe"
NVCC = r"C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.6\bin\nvcc.exe"
CUDA_ROOT = r"C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.6"
SRC = r"D:\telah3\tools\tela-official\native"
BUILD = r"D:\telah3\tools\tela-official\build-sm75"


def init_msvc_env():
    cmd = f'call "{VCVARS}" && set'
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                            encoding="cp936", errors="replace")
    env = {}
    for line in result.stdout.splitlines():
        if "=" in line:
            key, _, val = line.partition("=")
            env[key.strip()] = val.strip()
    return env


def main():
    env = os.environ.copy()
    env.update(init_msvc_env())

    import shutil
    if os.path.exists(BUILD):
        shutil.rmtree(BUILD, ignore_errors=True)

    cmd = [
        CMAKE,
        "-G", "Ninja",
        "-B", BUILD,
        "-S", SRC,
        "-DCMAKE_CUDA_ARCHITECTURES=75",
        "-DCMAKE_BUILD_TYPE=Release",
        "-DH3_TESTS=OFF",
        f"-DCMAKE_CUDA_COMPILER={NVCC}",
        f"-DCMAKE_MAKE_PROGRAM={NINJA}",
        f"-DCUDA_TOOLKIT_ROOT_DIR={CUDA_ROOT}",
    ]
    result = subprocess.run(cmd, env=env, capture_output=True, text=True,
                            encoding="cp936", errors="replace")
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
