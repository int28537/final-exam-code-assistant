#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从任意 exe/dll 提取主图标并保存为 ico 文件。

用法:
    python extract_icon.py <源exe路径> <输出ico路径>

关键坑（已实测）：
- GetDIBits 必须传屏幕 HDC，传 None 会返回 0 并报 ERROR_INVALID_PARAMETER(87)。
- ReleaseDC 必须显式设置 argtypes，否则 64 位 HDC 整数转换溢出。
- 颜色位图按 32bpp 读，掩码按 1bpp 读，再拼成标准 ICO（BITMAPINFOHEADER 高度 = 2×实际高度）。
"""
import ctypes
import struct
import sys
from ctypes import wintypes, byref, c_void_p, Structure


class ICONINFO(Structure):
    _fields_ = [
        ("fIcon", wintypes.BOOL), ("xHotspot", wintypes.DWORD),
        ("yHotspot", wintypes.DWORD), ("hbmMask", c_void_p), ("hbmColor", c_void_p),
    ]


class BITMAP(Structure):
    _fields_ = [
        ("bmType", ctypes.c_long), ("bmWidth", ctypes.c_long),
        ("bmHeight", ctypes.c_long), ("bmWidthBytes", ctypes.c_long),
        ("bmPlanes", wintypes.WORD), ("bmBitsPixel", wintypes.WORD), ("bmBits", c_void_p),
    ]


class BITMAPINFOHEADER(Structure):
    _fields_ = [
        ("biSize", wintypes.DWORD), ("biWidth", ctypes.c_long),
        ("biHeight", ctypes.c_long), ("biPlanes", wintypes.WORD),
        ("biBitCount", wintypes.WORD), ("biCompression", wintypes.DWORD),
        ("biSizeImage", wintypes.DWORD), ("biXPelsPerMeter", ctypes.c_long),
        ("biYPelsPerMeter", ctypes.c_long), ("biClrUsed", wintypes.DWORD),
        ("biClrImportant", wintypes.DWORD),
    ]


def _setup():
    u = ctypes.WinDLL("user32", use_last_error=True)
    g = ctypes.WinDLL("gdi32", use_last_error=True)
    s = ctypes.WinDLL("shell32", use_last_error=True)
    u.GetIconInfo.argtypes = [c_void_p, c_void_p]
    u.GetIconInfo.restype = wintypes.BOOL
    u.GetDC.restype = wintypes.HDC
    u.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
    g.GetObjectW.argtypes = [c_void_p, ctypes.c_int, c_void_p]
    g.GetObjectW.restype = ctypes.c_int
    g.GetDIBits.argtypes = [wintypes.HDC, c_void_p, wintypes.UINT, wintypes.UINT,
                             c_void_p, c_void_p, wintypes.UINT]
    g.GetDIBits.restype = ctypes.c_int
    g.DeleteObject.argtypes = [c_void_p]
    s.ExtractIconExW.argtypes = [wintypes.LPCWSTR, ctypes.c_int,
                                  ctypes.POINTER(c_void_p), ctypes.POINTER(c_void_p), wintypes.UINT]
    return u, g, s


def extract_icon(src, out):
    u, g, s = _setup()
    large, small = c_void_p(), c_void_p()
    s.ExtractIconExW(src, 0, byref(large), byref(small), 1)
    hicon = large if large else small
    if not hicon:
        raise RuntimeError("未找到图标资源: " + src)
    info = ICONINFO()
    if not u.GetIconInfo(hicon, byref(info)):
        raise ctypes.WinError(ctypes.get_last_error())
    bm = BITMAP()
    g.GetObjectW(info.hbmColor, ctypes.sizeof(bm), byref(bm))
    w, h = bm.bmWidth, bm.bmHeight
    hdc = u.GetDC(0)
    try:
        bi = BITMAPINFOHEADER()
        bi.biSize, bi.biWidth, bi.biHeight, bi.biPlanes = ctypes.sizeof(bi), w, h, 1
        bi.biBitCount, bi.biCompression = 32, 0
        color = (ctypes.c_uint32 * (w * h))()
        if g.GetDIBits(hdc, info.hbmColor, 0, h, byref(color), byref(bi), 0) != h:
            raise RuntimeError("读取颜色位图失败")
        mask_row = ((w + 31) // 32) * 4
        mi = BITMAPINFOHEADER()
        mi.biSize, mi.biWidth, mi.biHeight, mi.biPlanes = ctypes.sizeof(mi), w, h, 1
        mi.biBitCount, mi.biCompression = 1, 0
        mask = (ctypes.c_uint32 * (mask_row // 4 * h))()
        if g.GetDIBits(hdc, info.hbmMask, 0, h, byref(mask), byref(mi), 0) != h:
            raise RuntimeError("读取掩码位图失败")
    finally:
        u.ReleaseDC(None, hdc)
    xor, m = bytes(color), bytes(mask)
    dib = struct.pack("<IiiHHIIiiII", 40, w, h * 2, 1, 32, 0, len(xor) + len(m), 0, 0, 0, 0) + xor + m
    header = struct.pack("<HHH", 0, 1, 1)
    entry = struct.pack("<BBBBHHII", w if w < 256 else 0, h if h < 256 else 0,
                        0, 0, 1, 32, len(dib), 22)
    with open(out, "wb") as f:
        f.write(header + entry + dib)
    g.DeleteObject(info.hbmColor)
    g.DeleteObject(info.hbmMask)
    return w, h


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("用法: python extract_icon.py <源exe> <输出ico>")
        sys.exit(1)
    size = extract_icon(sys.argv[1], sys.argv[2])
    print("图标已保存: %s (%dx%d)" % (sys.argv[2], size[0], size[1]))
