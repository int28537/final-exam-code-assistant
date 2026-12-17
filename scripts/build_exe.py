#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""用指定 Python 解释器调用 PyInstaller 打包单文件绿色 exe。

用法（在 Git Bash 里注意路径用 /c/... 或 C:/...，不要用 C:\\... 传给安装器）:
    python build_exe.py <python解释器路径> <源py> <输出名> <dist目录> <work目录> [图标ico]

例:
    python build_exe.py "/c/Users/me/AppData/Local/Programs/Python/Python38/python.exe" \
        src/bg_app.py MyTool dist build out.ico

前置: 目标 Python 已安装 pyinstaller==5.13.2（见 references/packaging_compatibility.md）。
"""
import subprocess
import sys
from pathlib import Path


def main():
    if len(sys.argv) < 6:
        print("用法: python build_exe.py <python> <源py> <输出名> <dist> <work> [ico]")
        sys.exit(1)
    python = sys.argv[1]
    src = Path(sys.argv[2]).resolve()
    name = sys.argv[3]
    dist = Path(sys.argv[4]).resolve()
    work = Path(sys.argv[5]).resolve()
    ico = Path(sys.argv[6]).resolve() if len(sys.argv) > 6 else None
    spec = work / "spec"

    cmd = [
        python, "-m", "PyInstaller",
        "--onefile", "--noconsole", "--clean",
        "--name", name,
        "--distpath", str(dist),
        "--workpath", str(work),
        "--specpath", str(spec),
    ]
    if ico:
        cmd += ["--icon", str(ico)]
    cmd.append(str(src))
    print("执行:", " ".join(cmd))
    raise SystemExit(subprocess.call(cmd))


if __name__ == "__main__":
    main()
