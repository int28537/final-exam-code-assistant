#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验打包出的 exe 的 Win7 兼容性：DLL 依赖 + 内嵌运行库 + 图标哈希。

用法:
    python verify_exe.py <exe路径> [参考图标exe路径]        # 检查依赖
依赖: pip install pefile

Check A: 顶层 exe 导入的 DLL 只能含 Win7 基础 DLL。
Check B: 内嵌必须包含 ucrtbase.dll / VCRUNTIME140.dll / python38.dll / api-ms-win-*。
Check C: 若给出参考 exe，对比两者图标像素哈希是否一致。
"""
import ctypes
import hashlib
import sys
from ctypes import wintypes, byref, c_void_p, Structure


def check_imports(exe):
    import pefile
    pe = pefile.PE(exe)
    dlls = [e.dll.decode() for e in pe.DIRECTORY_ENTRY_IMPORT]
    print("顶层依赖 DLL:")
    for d in dlls:
        print("  ", d)
    risky = [d for d in dlls if any(k in d.lower() for k in
              ("api-ms-win-core-winrt", "windows.storage", "api-ms-win-service"))]
    print("Win10 专属 DLL:", risky if risky else "无")
    return not risky


def check_bundled(exe, pyinstaller_python):
    import subprocess
    out = subprocess.run(
        [pyinstaller_python, "-m", "PyInstaller.utils.cliutils.archive_viewer", exe],
        capture_output=True, text=True).stdout
    need = ["ucrtbase.dll", "vcruntime140.dll", "python38.dll"]
    found = {}
    for name in need:
        found[name] = name in out.lower()
    found["api-ms-win-*"] = out.lower().count("api-ms-win-") >= 10
    for k, v in found.items():
        print("内嵌 %-16s %s" % (k, "OK" if v else "缺失"))
    return all(found.values())


class _II(Structure):
    _fields_ = [("f", wintypes.BOOL), ("x", wintypes.DWORD), ("y", wintypes.DWORD),
                ("m", c_void_p), ("c", c_void_p)]


class _BM(Structure):
    _fields_ = [("t", ctypes.c_long), ("w", ctypes.c_long), ("h", ctypes.c_long),
                ("wb", ctypes.c_long), ("p", wintypes.WORD), ("b", wintypes.WORD),
                ("bits", c_void_p)]


class _BIH(Structure):
    _fields_ = [("s", wintypes.DWORD), ("w", ctypes.c_long), ("h", ctypes.c_long),
                ("p", wintypes.WORD), ("b", wintypes.WORD), ("c", wintypes.DWORD),
                ("si", wintypes.DWORD), ("x", ctypes.c_long), ("y", ctypes.c_long),
                ("cu", wintypes.DWORD), ("ci", wintypes.DWORD)]


def icon_hash(path):
    u, g, s = ctypes.WinDLL("user32"), ctypes.WinDLL("gdi32"), ctypes.WinDLL("shell32")
    u.GetIconInfo.argtypes = [c_void_p, c_void_p]
    u.GetIconInfo.restype = wintypes.BOOL
    u.GetDC.restype = wintypes.HDC
    u.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
    g.GetObjectW.argtypes = [c_void_p, ctypes.c_int, c_void_p]
    g.GetObjectW.restype = ctypes.c_int
    g.GetDIBits.argtypes = [wintypes.HDC, c_void_p, wintypes.UINT, wintypes.UINT,
                             c_void_p, c_void_p, wintypes.UINT]
    s.ExtractIconExW.argtypes = [wintypes.LPCWSTR, ctypes.c_int,
                                  ctypes.POINTER(c_void_p), ctypes.POINTER(c_void_p), wintypes.UINT]
    lg, sm = c_void_p(), c_void_p()
    s.ExtractIconExW(path, 0, byref(lg), byref(sm), 1)
    ic = _II()
    u.GetIconInfo(lg, byref(ic))
    bm = _BM()
    g.GetObjectW(ic.c, ctypes.sizeof(bm), byref(bm))
    hdc = u.GetDC(0)
    bi = _BIH()
    bi.s, bi.w, bi.h, bi.p, bi.b = ctypes.sizeof(bi), bm.w, bm.h, 1, 32
    buf = (ctypes.c_uint32 * (bm.w * bm.h))()
    g.GetDIBits(hdc, ic.c, 0, bm.h, byref(buf), byref(bi), 0)
    u.ReleaseDC(None, hdc)
    return hashlib.sha256(bytes(buf)).hexdigest()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python verify_exe.py <exe> [参考图标exe] [pyinstaller的python]")
        sys.exit(1)
    exe = sys.argv[1]
    ok = check_imports(exe)
    if len(sys.argv) >= 4:
        ok = check_bundled(exe, sys.argv[3]) and ok
    if len(sys.argv) >= 3:
        a, b = icon_hash(sys.argv[2]), icon_hash(exe)
        print("图标哈希: 参考=%s 目标=%s 匹配=%s" % (a[:16], b[:16], a == b))
        ok = (a == b) and ok
    print("RESULT:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)
