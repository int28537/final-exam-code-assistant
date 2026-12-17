#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 Word(.docx) 题库提取结构化题目数据。

纯标准库实现（zipfile + xml），不依赖 python-docx / tencent-docx，任何 Python 3 可运行。

用法:
    python extract_questions.py <题库.docx> <输出目录>

产出:
    <输出目录>/questions.json
    <输出目录>/questions_data.py   (QUESTIONS = repr(items)，供程序 import)

说明:
- 按章节标题（^[一二三四]、）和题目标题（^\\d+、）切块。
- 在题块内定位代码标记（"根据题意补充以下代码" / "Begin-End"），
  提取 question(题干) / code(代码,含测试主程序) / explain(讲解)。
- 所有 code 会做 ast 语法校验；失败会打印出来供人工修复缩进。
- 文档里类定义常丢失缩进，需人工核对修复后重新运行。
"""
import ast
import json
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def read_docx_texts(path):
    """按段落顺序返回文本列表（含表格内段落），保留空格差异用于缩进参考。"""
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml")
    root = ET.fromstring(xml)
    texts = []
    for para in root.iter(W + "p"):
        parts = []
        for node in para.iter():
            if node.tag == W + "t":
                parts.append(node.text or "")
            elif node.tag == W + "tab":
                parts.append("\t")
            elif node.tag == W + "br":
                parts.append("\n")
        texts.append("".join(parts).replace("\xa0", " ").rstrip())
    return texts


def clean_code(lines):
    out = []
    for line in lines:
        s = line.strip()
        if not s:
            continue
        if "Begin####" in s.replace(" ", "") or "End####" in s.replace(" ", ""):
            continue
        if s.startswith("#") and ("请在下面" in s or "根据题意" in s):
            continue
        out.append(line.rstrip())
    return out


def extract(texts):
    sec_re = re.compile(r"^[一二三四]、")
    title_re = re.compile(r"^\d+、")
    starts = []
    for i, t in enumerate(texts):
        s = t.strip()
        if sec_re.match(s):
            starts.append((i, "section", s))
        elif title_re.match(s):
            starts.append((i, "title", s))

    items = []
    section_no = 0
    for n, (idx, kind, title) in enumerate(starts):
        if kind != "section":
            continue
        section_no += 1
        section_title = title.split("、", 1)[1]
        j = n + 1
        while j < len(starts) and starts[j][1] == "title":
            t_idx, _, t_title = starts[j]
            end = starts[j + 1][0] if j + 1 < len(starts) else len(texts)
            block = texts[t_idx:end]
            marker = next(
                (k for k, x in enumerate(block)
                 if "根据题意补充以下代码" in x or ("请在下面的" in x and "Begin-End" in x)),
                None,
            )
            if marker is None:
                print("SKIP(no marker):", t_title)
                j += 1
                continue
            question = [x.strip() for x in block[1:marker] if x.strip()]
            exp_at = next((k for k, x in enumerate(block) if x.strip().startswith("【讲解】")), len(block))
            code = clean_code(block[marker + 1:exp_at])
            explain = [x.strip() for x in block[exp_at + 1:] if x.strip()]
            num = t_title.split("、", 1)[0]
            items.append({
                "id": "%d-%s" % (section_no, num),
                "section": section_title,
                "title": t_title.split("、", 1)[1],
                "question": question,
                "code": code,
                "explain": explain,
            })
            j += 1
    return items


def validate(items):
    bad = []
    for it in items:
        try:
            ast.parse("\n".join(it["code"]))
        except SyntaxError as exc:
            bad.append((it["id"], it["title"], str(exc)))
    return bad


def main():
    if len(sys.argv) != 3:
        print("用法: python extract_questions.py <题库.docx> <输出目录>")
        sys.exit(1)
    src, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)
    items = extract(read_docx_texts(str(src)))
    bad = validate(items)
    (out_dir / "questions.json").write_text(
        json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    (out_dir / "questions_data.py").write_text(
        "# -*- coding: utf-8 -*-\n\"\"\"题库数据（离线使用）。\"\"\"\n\nQUESTIONS = " + repr(items) + "\n",
        encoding="utf-8")
    print("已提取 %d 道题 -> %s" % (len(items), out_dir))
    if bad:
        print("以下题目代码存在语法问题，需人工修复缩进后重跑:")
        for _id, title, err in bad:
            print("  %s %s : %s" % (_id, title, err))
    else:
        print("全部代码语法校验通过。")


if __name__ == "__main__":
    main()
