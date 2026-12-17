# -*- coding: utf-8 -*-
"""极简输入框版 UI 模板（tkinter）。

用户明确要"只保留一个输入框"时使用。功能：回车查询并把代码复制到剪贴板，
Esc 清空，Ctrl+S 保存当前代码为 .py；用输入框底色短暂闪烁作为反馈。
检索逻辑复用 scripts 中同款（此处内联以便独立运行）。
"""
import math
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

from questions_data import QUESTIONS
from tkinter import Tk, Text, StringVar, messagebox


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
    n = len(index)
    return index, {t: math.log(1 + n / (1 + c)) for t, c in df.items()}


INDEX, IDF = build_index()


def search(query):
    qtok = tokenize(query)
    if not qtok:
        return []
    qnorm = normalize(query)
    results = []
    for e in INDEX:
        q, score = e["q"], 0.0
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
    results.sort(key=lambda x: -x[0])
    return results


class App:
    def __init__(self, root):
        self.root = root
        self.code = ""
        root.title("PyCode")
        root.geometry("320x52")
        root.resizable(False, False)
        self.query = Text(root, height=1, wrap="none", font=("Consolas", 10))
        self.query.pack(fill="both", expand=True, padx=3, pady=3)
        self.query.focus_set()
        self.query.bind("<Return>", lambda e: (self.do_search(), "break")[1])
        self.query.bind("<Control-Return>", lambda e: (self.do_search(), "break")[1])
        self.query.bind("<Escape>", lambda e: self.on_escape())
        root.bind("<Control-s>", lambda e: self.save_code())
        root.bind("<Control-S>", lambda e: self.save_code())

    def flash(self, color):
        self.query.configure(bg=color)
        self.root.after(400, lambda: self.query.configure(bg="white"))

    def on_escape(self):
        self.query.delete("1.0", "end")
        self.code = ""
        self.flash("lightyellow")
        return "break"

    def do_search(self):
        text = self.query.get("1.0", "end").strip()
        if not text:
            return "break"
        found = search(text)
        if not found:
            self.flash("lightcoral")
            return "break"
        self.code = "\n".join(found[0][1]["code"])
        self.root.clipboard_clear()
        self.root.clipboard_append(self.code)
        self.flash("lightgreen")
        return "break"

    def save_code(self):
        if not self.code:
            return
        p = Path.cwd() / "answer.py"
        p.write_text(self.code + "\n", encoding="utf-8")
        self.flash("lightblue")
        return "break"


if __name__ == "__main__":
    root = Tk()
    App(root)
    root.mainloop()
