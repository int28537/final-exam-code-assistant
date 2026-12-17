# 程序设计与实现要点

## 检索算法（两种 UI 形态共用）

不依赖任何第三方库，纯标准库实现，代码量小且离线可用。

```python
import math, re, unicodedata
from collections import Counter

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
                tokens.add(run[i:i+2])   # 中文相邻二元组
    return tokens

def build_index(QUESTIONS):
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
    n = len(index)
    idf = {t: math.log(1 + n / (1 + c)) for t, c in df.items()}
    return index, idf

def search(query, INDEX, IDF):
    qtok = tokenize(query)
    if not qtok:
        return []
    qnorm = normalize(query)
    results = []
    for e in INDEX:
        score = 0.0
        for t in qtok:
            if t in e["title_tokens"]:     w = 3.0
            elif t in e["question_tokens"]: w = 1.0
            elif t in e["code_tokens"]:     w = 0.4
            elif t in e["explain_tokens"]:  w = 0.12
            else: continue
            score += w * IDF.get(t, 1.0)
        if score <= 0:
            continue
        score /= max(1, len(qtok)) ** 0.35
        title_norm = normalize(e["q"]["title"])
        combined = normalize(" ".join(e["q"]["question"]) + " " + " ".join(e["q"]["explain"]))
        if qnorm and qnorm == title_norm:              score += 12
        elif qnorm and qnorm in title_norm:            score += 6
        elif len(qnorm) >= 6 and qnorm in combined:    score += 5
        elif len(qnorm) >= 4 and title_norm in qnorm:  score += 3
        results.append((score, e["q"]))
    results.sort(key=lambda x: -x[0])
    return results
```

要点：中文必须切二元组，否则"圆的周长"这类查询无法命中；字段权重 title > question > code > explain；完全匹配标题给大加分，保证精确查询排第一。

## 剪贴板读写（ctypes）

```python
CF_UNICODETEXT = 13
# 读：OpenClipboard(None) -> GetClipboardData(CF_UNICODETEXT)
#     -> GlobalLock -> cast(c_wchar_p) -> GlobalUnlock -> CloseClipboard
# 写：OpenClipboard -> EmptyClipboard
#     -> GlobalAlloc(GMEM_MOVEABLE, len(utf16le + b'\x00\x00'))
#     -> GlobalLock -> memmove -> GlobalUnlock -> SetClipboardData(CF_UNICODETEXT, h) -> CloseClipboard
```

- 必须显式声明所有 argtypes/restype，尤其 HANDLE/HGLOBAL/HDC，避免 64 位截断。
- SetClipboardData 成功后句柄归系统，不要再 GlobalFree；失败才释放。

## 全局热键

- `RegisterHotKey(None, id, mods, vk)`，mods 用 MOD_CONTROL|MOD_ALT|MOD_SHIFT(0x2|0x1|0x4)，vk 用字母大写 ASCII（A=0x41, S=0x53, F=0x46, Q=0x51, X=0x58, G=0x47）。
- 消息循环用 `PeekMessageW` 非阻塞轮询，处理 `WM_HOTKEY(0x0312)`，按 wParam 区分开启/退出。
- 多组备选按优先级尝试注册，第一个成功者生效；退出时 `UnregisterHotKey`。
- 单实例用 `CreateMutexW(None, True, "唯一名称")`，检测 ERROR_ALREADY_EXISTS(183) 则直接退出。

## 主循环（后台版）

```
enabled 默认 False。
循环：
  处理热键消息：
    开启键 -> enabled = not enabled；开启瞬间把当前剪贴板内容转换一次
    退出键 -> running = False
  若 enabled：读剪贴板，若文本变化且不是题库已有代码 -> 转换并写回
  否则：持续把 last 同步为当前剪贴板，避免开启时把旧内容当新题目
  sleep(0.12)
```

## 零文件痕迹

- 正常运行路径禁止任何写文件操作：不写日志、不写说明、不建输出目录、不保存答案。
- 唯一例外是 `--selftest` 参数：仅在显式传入报告路径时写自检报告，用于验证。
- 验证方法：记录运行前 dist 目录文件列表，启动→热键转换→退出后再列一次，diff 必须为空。

## 自检设计

exe 内置 `--selftest <报告路径>` 入口，检查项：

1. 题库数量正确
2. 题目编号唯一
3. 所有代码 ast 语法正确
4. 若干代表题的检索命中预期编号
5. 剪贴板自动出码（写入题目标题 -> 调用转换 -> 断言剪贴板变成对应代码）

自检会让 exe 短暂操作剪贴板，属预期行为。
