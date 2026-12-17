# 架构说明

## 整体数据流

```
Word 题库文档
    │  scripts/extract_questions.py
    ▼
questions.json / questions_data.py   （结构化题库：题干、代码、讲解）
    │  assets/bg_app_template.py（或 app_template.py）
    ▼
Python 源码（检索 + 热键 + 剪贴板 + 自检）
    │  scripts/build_exe.py  →  PyInstaller 5.13.2 (Python 3.8)
    ▼
单文件 exe（内嵌 python38.dll / ucrtbase.dll / api-ms-win-*）
    │  scripts/verify_exe.py
    ▼
验证通过的可交付程序
```

## 组件职责

| 组件 | 职责 |
|---|---|
| `SKILL.md` | 触发入口，定义 5 步工作流与关键约束 |
| `scripts/extract_questions.py` | 解析 docx，按章节/题目标题切块，提取题干/代码/讲解，做语法校验 |
| `scripts/extract_icon.py` | 从任意 exe 提取图标为 ico（Win32 API） |
| `scripts/build_exe.py` | 封装 PyInstaller 打包命令，内置兼容参数 |
| `scripts/verify_exe.py` | 校验 DLL 依赖、内嵌运行库、图标哈希 |
| `assets/bg_app_template.py` | 无窗口后台程序：ctypes Win32 热键、剪贴板、单实例、自检 |
| `assets/app_template.py` | 极简输入框版：tkinter 单输入框，回车出码 |
| `assets/questions_data_template.py` | 题库数据结构示例 |
| `references/` | 按需加载的详细文档（兼容性、实现要点） |

## 检索算法

1. **归一化**：NFKC + 去空白 + 小写。
2. **分词**：英文/数字按单词切；中文按相邻二元组（bigram）切。
3. **建索引**：字段加权 title=3 / question=1 / code=0.4 / explain=0.12，再乘 IDF。
4. **打分**：累加命中词的权重，标题/题干完全包含额外加分，按分数排序取最高。
5. **防重复**：若剪贴板内容已是题库中的代码，跳过，避免自身反复替换。

## 无窗口后台程序

- 用 `RegisterHotKey` 注册全局热键，`PeekMessage` 消息循环，`UnregisterHotKey` 释放。
- 用 `OpenClipboard` / `GetClipboardData(CF_UNICODETEXT)` / `SetClipboardData` 读写剪贴板。
- 用 `CreateMutex` 保证单实例。
- 默认关闭自动出码；开启键触发后立即转换当前剪贴板，并持续监控后续变化；再按一次关闭；退出键结束进程。

## 零文件痕迹

正常运行路径里没有任何 `write_text` / `mkdir` / `open(...,'w')`。只有显式传 `--selftest` 参数时才写自检报告。单文件 exe 启动时向系统临时目录短暂解压是 PyInstaller onefile 的固有行为，正常退出自动清理。

## 兼容性设计

Python 3.8 + PyInstaller 5.13.2 打包，`ucrtbase.dll`、`VCRUNTIME140.dll`、全部 `api-ms-win-*` 与 `python38.dll` 都内嵌在 exe 中，因此 Win7 裸机无需预装 UCRT 或运行库。校验方法见 [../references/packaging_compatibility.md](../references/packaging_compatibility.md)。
