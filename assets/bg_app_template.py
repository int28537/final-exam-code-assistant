# -*- coding: utf-8 -*-
"""无窗口后台版模板（ctypes Win32 + 检索 + 热键 + 剪贴板 + 自检）。

使用：把 questions_data.py 放到同目录，按需修改下面的热键与单例名称。
运行期零文件写入；仅 --selftest 时写报告。
"""
import ast
import ctypes
import math
import re
import sys
import time
import unicodedata
from collections import Counter
from ctypes import wintypes
from pathlib import Path

from questions_data import QUESTIONS

# ---------------------------------------------------------------- Win32 API
user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

CF_UNICODETEXT = 13
GMEM_MOVEABLE = 0x0002
PM_REMOVE = 0x0001
WM_HOTKEY = 0x0312
MOD_ALT = 0x0001
MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
ERROR_ALREADY_EXISTS = 183

user32.OpenClipboard.argtypes = [wintypes.HWND]
user32.OpenClipboard.restype = wintypes.BOOL
user32.CloseClipboard.argtypes = []
user32.CloseClipboard.restype = wintypes.BOOL
user32.EmptyClipboard.argtypes = []
user32.EmptyClipboard.restype = wintypes.BOOL
user32.GetClipboardData.argtypes = [wintypes.UINT]
user32.GetClipboardData.restype = wintypes.HANDLE
user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
user32.SetClipboardData.restype = wintypes.HANDLE
user32.RegisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT]
user32.RegisterHotKey.restype = wintypes.BOOL
user32.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
user32.UnregisterHotKey.restype = wintypes.BOOL
user32.PeekMessageW.argtypes = [
    ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT, wintypes.UINT
]
user32.PeekMessageW.restype = wintypes.BOOL
kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
kernel32.GlobalLock.restype = wintypes.LPVOID
kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
kernel32.GlobalUnlock.restype = wintypes.BOOL
kernel32.GlobalFree.argtypes = [wintypes.HGLOBAL]
kernel32.GlobalFree.restype = wintypes.HGLOBAL
kernel32.CreateMutexW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR]
kernel32.CreateMutexW.restype = wintypes.HANDLE
kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
kernel32.CloseHandle.restype = wintypes.BOOL


def get_clipboard_text():
    if not user32.OpenClipboard(None):
        return ""
    try:
        handle = user32.GetClipboardData(CF_UNICODETEXT)
        if not handle:
            return ""
        ptr = kernel32.GlobalLock(handle)
        if not ptr:
            return ""
        try:
            return ctypes.cast(ptr, ctypes.c_wchar_p).value or ""
        finally:
            kernel32.GlobalUnlock(handle)
    finally:
        user32.CloseClipboard()


def set_clipboard_text(text):
    data = text.encode("utf-16-le") + b"\x00\x00"
    if not user32.OpenClipboard(None):
        return False
    try:
        user32.EmptyClipboard()
        handle = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(data))
        if not handle:
            return False
        ptr = kernel32.GlobalLock(handle)
        if not ptr:
            kernel32.GlobalFree(handle)
            return False
        ctypes.memmove(ptr, data, len(data))
        kernel32.GlobalUnlock(handle)
        if not user32.SetClipboardData(CF_UNICODETEXT, handle):
            kernel32.GlobalFree(handle)
            return False
        return True
    finally:
        user32.CloseClipboard()


# ---------------------------------------------------------------- 检索逻辑
def normalize(text):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", text).lower())


def tokenize(text):
    text = unicodedata.normalize("NFKC", text).lower()
    tokens = set()
    for m in re.finditer(r"[a-z_][a-z0-9_]*|\d+(?:\.\d+)?", text):
        tokens.add(m.group())
    for m in re.finditer(r"[\u4e00-\u9fff]+", text):
        run = m.group()
        if len(run) == 1:
            tokens.add(run)
        else:
            for i in range(len(run) - 1):
                tokens.add(run[i:i + 2])
    return tokens


def build_index():
    index, df = [], Counter()
    for q in QUESTIONS:
        e = {
            "q": q,
            "title_tokens": tokenize(q["title"]),
            "question_tokens": tokenize(" ".join(q["question"])),
            "code_tokens": tokenize("\n".join(q["code"])),
            "explain_tokens": tokenize(" ".join(q["explain"])),
        }
        e["all_tokens"] = e["title_tokens"] | e["question_tokens"] | e["code_tokens"] | e["explain_tokens"]
        df.update(e["all_tokens"])
        index.append(e)
    total = len(index)
    idf = {t: math.log(1 + total / (1 + c)) for t, c in df.items()}
    return index, idf


INDEX, IDF = build_index()


def search(query):
    qtok = tokenize(query)
    if not qtok:
        return []
    qnorm = normalize(query)
    results = []
    for e in INDEX:
        q = e["q"]
        score = 0.0
        for t in qtok:
            if t in e["title_tokens"]:       w = 3.0
            elif t in e["question_tokens"]:  w = 1.0
            elif t in e["code_tokens"]:      w = 0.4
            elif t in e["explain_tokens"]:   w = 0.12
            else: continue
            score += w * IDF.get(t, 1.0)
        if score <= 0:
            continue
        score /= max(1, len(qtok)) ** 0.35
        title_norm = normalize(q["title"])
        combined = normalize(" ".join(q["question"]) + " " + " ".join(q["explain"]))
        if qnorm and qnorm == title_norm:             score += 12
        elif qnorm and qnorm in title_norm:           score += 6
        elif len(qnorm) >= 6 and qnorm in combined:   score += 5
        elif len(qnorm) >= 4 and title_norm in qnorm: score += 3
        results.append((score, q))
    results.sort(key=lambda item: -item[0])
    return results


def code_text(q):
    return "\n".join(q["code"])


CODE_SET = {code_text(q) for q in QUESTIONS}


def convert_clipboard():
    text = get_clipboard_text().strip()
    if not text or text in CODE_SET:
        return False
    found = search(text)
    if not found:
        return False
    code = code_text(found[0][1])
    return set_clipboard_text(code)


# ---------------------------------------------------------------- 热键
def register_hotkeys():
    trigger_attempts = [
        (MOD_CONTROL | MOD_ALT | MOD_SHIFT, 0x41),  # Ctrl+Alt+Shift+A
        (MOD_CONTROL | MOD_ALT | MOD_SHIFT, 0x53),  # Ctrl+Alt+Shift+S
        (MOD_CONTROL | MOD_ALT, 0x46),              # Ctrl+Alt+F
    ]
    exit_attempts = [
        (MOD_CONTROL | MOD_ALT | MOD_SHIFT, 0x51),  # Ctrl+Alt+Shift+Q
        (MOD_CONTROL | MOD_ALT | MOD_SHIFT, 0x58),  # Ctrl+Alt+Shift+X
        (MOD_CONTROL | MOD_ALT, 0x47),              # Ctrl+Alt+G
    ]
    trigger = exit_hk = None
    for mods, vk in trigger_attempts:
        if user32.RegisterHotKey(None, 1, mods, vk):
            trigger = (mods, vk)
            break
    for mods, vk in exit_attempts:
        if user32.RegisterHotKey(None, 2, mods, vk):
            exit_hk = (mods, vk)
            break
    return trigger, exit_hk


# ---------------------------------------------------------------- 自检
def run_selftest(report_path):
    lines, checks = [], []
    checks.append(("题库非空", len(QUESTIONS) > 0))
    checks.append(("题目编号唯一", len({q["id"] for q in QUESTIONS}) == len(QUESTIONS)))
    errs = []
    for q in QUESTIONS:
        try:
            ast.parse(code_text(q))
        except SyntaxError as exc:
            errs.append("%s: %s" % (q["id"], exc))
    checks.append(("所有代码语法正确", not errs))
    if QUESTIONS:
        target = QUESTIONS[0]
        try:
            set_clipboard_text(target["title"])
            ok = convert_clipboard()
            checks.append(("剪贴板自动出码", ok and get_clipboard_text().strip() == code_text(target)))
        except Exception as exc:
            checks.append(("剪贴板自动出码失败: %s" % exc, False))
    for name, ok in checks:
        lines.append("%s  %s" % ("PASS" if ok else "FAIL", name))
    lines.extend(errs)
    lines.append("RESULT: %s" % ("ALL PASS" if all(ok for _, ok in checks) else "FAILED"))
    Path(report_path).write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------- 主循环
def run():
    mutex = kernel32.CreateMutexW(None, True, "PyCodeBackgroundSingleton")
    if ctypes.get_last_error() == ERROR_ALREADY_EXISTS:
        return
    trigger, exit_hk = register_hotkeys()
    if not trigger or not exit_hk:
        return
    enabled, last, running = False, get_clipboard_text(), True
    msg = wintypes.MSG()
    try:
        while running:
            while user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, PM_REMOVE):
                if msg.message == WM_HOTKEY:
                    if msg.wParam == 1:
                        enabled = not enabled
                        if enabled:
                            last = get_clipboard_text()
                            if convert_clipboard():
                                last = get_clipboard_text()
                    elif msg.wParam == 2:
                        running = False
                        break
            if not running:
                break
            if enabled:
                text = get_clipboard_text()
                if text and text != last and text not in CODE_SET:
                    last = text
                    if convert_clipboard():
                        last = get_clipboard_text()
            else:
                last = get_clipboard_text()
            time.sleep(0.12)
    finally:
        user32.UnregisterHotKey(None, 1)
        user32.UnregisterHotKey(None, 2)
        kernel32.CloseHandle(mutex)


def main():
    if "--selftest" in sys.argv:
        i = sys.argv.index("--selftest")
        report = sys.argv[i + 1] if i + 1 < len(sys.argv) else "selftest_report.txt"
        run_selftest(report)
        return
    run()


if __name__ == "__main__":
    main()
