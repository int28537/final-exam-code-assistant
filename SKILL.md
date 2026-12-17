---
name: final-exam-code-assistant
description: 当用户提供一份 Word 题库文档（如期末复习题），需要制作一个离线、免安装、无网络依赖的 Windows 绿色软件，用于输入或复制题目即输出对应 Python 代码时，应使用本技能。涵盖从文档提取题库、编写无窗口后台热键程序、用 Python 3.8 打包兼容 Win7/8/10/11、图标替换、零文件痕迹与自检验证的完整流程。
agent_created: true
---

# 期末上机考试助手

## Overview

把一份 Word 题库文档转换成一个 Windows 绿色软件：双击即用，无需 Python 环境、无需网络，用户输入或复制题目文字后，程序把对应的 Python 代码放到剪贴板供直接粘贴。典型交付形态是完全无窗口、热键触发、常驻后台、运行期零文件痕迹的单文件 exe。

本技能固化了完整的、经过实测的实现流程与踩坑，便于换一份题库文档即可重复产出同类工具。

## When to use

在以下情形触发本技能：

- 用户给出一份题库 Word 文档，要求做一个"输入题目出代码"的离线软件。
- 用户强调绿色、免安装、无网络、空白系统可运行。
- 用户要求无窗口、后台驻留、全局热键触发、自动读剪贴板出答案。
- 用户要求运行时不留下任何文件痕迹。
- 用户要求兼容 Win7/8/10/11。

## 关键约束（开始前必读）

- 目标运行环境是**空白 Windows**：不要假设目标机装了 Python、.NET、VC++ 运行库或有网络。交付物必须是自包含单文件 exe。
- 打包必须用 **Python 3.8.10 + PyInstaller 5.13.2**：Python 3.9+ 放弃 Win7 支持，PyInstaller 6.x 不支持 Python 3.8。详见 `references/packaging_compatibility.md`。
- 题库来自用户提供的文档，不要在代码里编造题目。若文档结构与预期不同，先解析确认再提取。
- 用户说"隐蔽/零痕迹"时，指程序运行时不写任何文件、不弹任何窗口；不要用注册表自启动等超出请求的行为，除非用户明确要求。

## Workflow

### Step 1 — 解析 Word 文档并提取题库

1. 用 tencent-docx 读取文档：遍历 `Document(path).iter_inner_content()` 拿到全部段落文本。
2. 识别结构：章节标题（`^[一二三四]、`）、题目标题（`^\d+、`）。按章节顺序归组。
3. 在每题文本块内定位代码标记（"根据题意补充以下代码" 或 "请在下面的 ... Begin-End"），提取：
   - `question`：标记前的题干行
   - `code`：标记后到 `【讲解】` 前的代码行（保留 Begin/End 外的测试主程序）
   - `explain`：`【讲解】` 后的讲解行
4. 修复异常：文档里常有代码丢失缩进（尤其是类定义），按 Python 缩进规则手工还原后写回。
5. 校验：对每个 `code` 用 `ast.parse` 做语法检查；再用 `subprocess.run([python, "-c", code])` 实际运行，交互题喂入文档中的测试输入，核对输出。
6. 产出两个文件：
   - `questions.json`（可读存档）
   - `src/questions_data.py`（内容为 `QUESTIONS = ` + `repr(items)`，供程序 import）

复用脚本：`scripts/extract_questions.py`（接受 docx 路径参数，含上述逻辑骨架）。

### Step 2 — 编写核心程序

根据用户需求选择形态，模板都在 `assets/`：

- **无窗口后台版**（默认推荐，对应 `assets/bg_app_template.py`）：完全不用 tkinter，用 ctypes 调 Win32 API：
  - `RegisterHotKey` 注册全局热键，`PeekMessage` 消息循环，`UnregisterHotKey` 退出时释放
  - `OpenClipboard` / `GetClipboardData(CF_UNICODETEXT)` / `SetClipboardData` 读写剪贴板
  - `CreateMutex` 做单实例，避免重复注册热键
  - 默认关闭自动出码；开启键触发后立即转换当前剪贴板，并持续监控后续剪贴板变化；再按一次关闭
  - 退出键结束进程
- **极简输入框版**（用户明确要输入框时用，对应 `assets/app_template.py`）：tkinter 单输入框，回车查询并自动复制，Esc 清空，Ctrl+S 保存 .py。

两种形态共用同一套检索逻辑，核心要点：

- `normalize`：NFKC 归一化 + 去空白 + 小写
- `tokenize`：英文/数字词元 + 中文相邻二元组
- `build_index`：字段分权重（title 3 / question 1 / code 0.4 / explain 0.12），乘 IDF 权重
- `search`：累加命中词权重，完全包含题干/标题额外加分，按分数排序
- 防重复：剪贴板内容若已是题库代码则跳过，避免反复替换自身

零文件痕迹实现要点：正常运行路径里**不得**出现 `write_text` / `mkdir` / `open(...,'w')`。自检入口 `--selftest` 例外（仅在用户显式传参时写报告）。

### Step 3 — 打包为兼容 Win7/8/10/11 的绿色 exe

这是最容易出错的一步，严格按 `references/packaging_compatibility.md` 执行：

1. 下载 Python 3.8.10，用华为云镜像（python.org 国内极慢）。
2. 静默安装到**默认目录**，不要传 `TargetDir`（Git Bash 会把 `C:\...` 转成 `C:/...` 被安装器当成网络位置而报错）。不加入 PATH、不关联文件。
3. 在该 Python 下安装 `pyinstaller==5.13.2`（用清华 PyPI 镜像）。
4. 打包：`python -m PyInstaller --onefile --noconsole --clean --name NAME --icon ICO --distpath DIST --workpath WORK --specpath SPEC SRC`。
5. 兼容性验证（必做）：
   - `pefile` 检查顶层 exe 的导入 DLL，只能有 USER32/KERNEL32/ADVAPI32/GDI32/COMCTL32 等 Win7 基础 DLL。
   - `PyInstaller.utils.cliutils.archive_viewer` 确认 `ucrtbase.dll`、`VCRUNTIME140.dll`、全部 `api-ms-win-*` 转发 DLL、`python38.dll` 都在包内 —— 这样 Win7 裸机无需系统 UCRT。

### Step 4 — 替换图标（可选）

用户指定用某 exe（如 msedge.exe）的图标时，用 `scripts/extract_icon.py` 提取为 ico，再通过 `--icon` 打包。关键坑：GetDIBits 必须传屏幕 HDC，且 `ReleaseDC.argtypes` 必须显式设置，否则句柄转换溢出。打包后用哈希对比确认图标一致。

### Step 5 — 验证与交付

1. 打包后 exe 跑 `--selftest`，确认题库数量、编号唯一、代码语法、检索命中、剪贴板自动出码全部 PASS。
2. 实际启动 exe，用 `keybd_event` 模拟全局热键，验证"复制题目 → 出代码 → 退出"完整链路。
3. 零痕迹验证：对比运行前后的目录文件列表，必须无差异。
4. 按需写一份纯文字使用说明（名称、用法、快捷键、题库范围、兼容性、注意事项），放在 exe 同目录。
5. 用 present_files 交付 exe 与说明文件，并明确告诉用户用哪个文件。

## 快捷键设计约定

无窗口版采用多组备选热键，启动顺序注册，自动使用第一个未被占用的组合：

- 开启/关闭：`Ctrl+Alt+Shift+A` → `Ctrl+Alt+Shift+S` → `Ctrl+Alt+F`
- 退出：`Ctrl+Alt+Shift+Q` → `Ctrl+Alt+Shift+X` → `Ctrl+Alt+G`

向用户口述时，给出每组的主用与备用即可。

## Resources

### scripts/

- `extract_questions.py` — 从 Word 题库提取结构化数据（含代码校验骨架），接受 docx 路径参数。
- `extract_icon.py` — 从任意 exe 提取图标为 ico 文件。
- `build_exe.py` — 封装 PyInstaller 打包命令，内置兼容参数。
- `verify_exe.py` — 校验 exe 的 DLL 依赖、内嵌运行库、图标哈希。

### references/

- `packaging_compatibility.md` — Win7 兼容打包的完整踩坑与命令（Python 3.8、PyInstaller 5.x、镜像源、路径问题、UCRT）。
- `design_notes.md` — 检索算法、热键、剪贴板、零痕迹的实现细节与代码要点。

### assets/

- `bg_app_template.py` — 无窗口后台程序完整模板（ctypes Win32 + 检索 + 热键 + 剪贴板 + 自检）。
- `app_template.py` — 极简输入框版 UI 模板（tkinter）。
- `questions_data_template.py` — 题库数据结构示例。
