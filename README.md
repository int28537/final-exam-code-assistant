# 期末考试上机

[![License: MIT](https://img.shields.io/badge/license-MIT-green?style=flat-square)](LICENSE)
[![Skill](https://img.shields.io/badge/Claude%20Code-Skill-blue?style=flat-square)](SKILL.md)
[![Platform](https://img.shields.io/badge/platform-Windows%207%2F8%2F10%2F11-lightgrey?style=flat-square)](#兼容性)
[![Offline](https://img.shields.io/badge/network-offline-orange?style=flat-square)](#核心特性)

🌍 English version: [README.en.md](README.en.md)

[看效果](#它是怎么工作的) · [装上就能用](#快速开始) · [核心特性](#核心特性) · [使用方法](#使用方法) · [已知限制](#已知限制) · [FAQ](#faq)

_「复制题目，按一下热键，答案直接粘贴。全程无窗口、无网络、不留痕。」_

**期末考试上机**不是在线 AI 答题工具，是一套把你的 Word 题库变成一个离线 Windows 绿色软件的完整方法——输入或复制题目，程序把对应 Python 代码放进剪贴板，直接 `Ctrl+V` 就能用。

## 它是怎么工作的

```
你提供 Word 题库  →  提取题目+代码  →  打包成单文件 exe  →  双击后台驻留
                                                              │
复制题目 ──► 按热键 ──► 本地匹配 ──► 代码进剪贴板 ──► Ctrl+V 粘贴
```

一次配置，得到一个 `.exe`：没有窗口、不占任务栏、默认什么都不做，按下热键才工作。

## 快速开始

在本仓库作为 Skill 安装后，直接用自然语言触发：

```
我有一份 Word 期末复习题，帮我做一个离线软件：
复制题目按热键就出 Python 代码，要能在空白 Win7 电脑上跑，不留任何文件痕迹。
```

Skill 会自动完成：解析题库 → 写无窗口后台程序 → Python 3.8 兼容打包 → 验证交付。完整步骤见 [docs/install.md](docs/install.md)，也可直接调用配套脚本（见下方 [目录结构](#目录结构)）。

## 核心特性

- **完全离线**：题库与检索逻辑全部内置，运行不联网、不需要 Python 环境。
- **空白系统可跑**：用 Python 3.8 打包，UCRT 等运行库内嵌，覆盖 Win7 SP1 / 8 / 8.1 / 10 / 11。
- **无窗口零痕迹**：不弹窗、不建文件夹、不写日志，运行前后目录完全一致。
- **全局热键**：无需窗口焦点，主用组合被占用会自动换备用组合。
- **剪贴板直通**：读题目、写代码都在剪贴板，粘贴即用，全程可以不碰鼠标。
- **可验证**：exe 内置自检，题库、语法、检索、出码全链路自动验证。

## 适合 / 不适合

✅ **适合**
- 有一份固定题库（Word 文档），要发给多人离线使用
- 目标电脑是空白系统，不能装 Python / 运行库 / 联网
- 需要隐蔽、无窗口、不落盘的答题辅助
- 期末上机、闭卷练习、机房环境

❌ **不适合**
- 题目是开放的、题库外的（本方案只认你提供的那批题）
- 需要联网查资料或调用大模型
- 需要图形界面、题目讲解页等花哨功能（本方案刻意极简）
- macOS / Linux 平台（仅 Windows）

## 常见使用场景

| 场景 | 输入 | 结果 |
|---|---|---|
| 完整题干 | 复制整段题目描述 | 命中对应题目的代码 |
| 题目标题 | 输入“圆的周长与面积计算” | 命中并出码 |
| 关键词 | 输入“safe_dict_get Key not found” | 按权重匹配出码 |
| 连续答题 | 开启自动出码后逐题复制 | 每题自动换成代码，无需重复按键 |

## 使用方法

无窗口后台版的完整交互：

1. **双击 exe** — 屏幕无变化，静默驻留，默认不动作。
2. **复制题目文字** — 从 Word、网页或任何地方复制。
3. **按 `Ctrl+Alt+Shift+A`** — 读取剪贴板、本地匹配、把代码写回剪贴板。
4. **`Ctrl+V` 粘贴** — 到目标编辑器直接用。
5. **再按一次开启键** — 关闭自动出码，程序继续驻留。
6. **按 `Ctrl+Alt+Shift+Q`** — 退出程序。

更细的热键表、备用组合、剪贴板机制见 [docs/usage-examples.md](docs/usage-examples.md) 与 [references/design_notes.md](references/design_notes.md)。

## 示例请求

触发 Skill 时可以直接这样说：

```
把这份 Word 题库（路径见附件）做成离线代码助手：
双击后台运行，复制题目按 Ctrl+Alt+Shift+A 出 Python 代码，
图标用 msedge.exe 的，兼容 Win7，运行时不要留下任何文件。
```

```
我改了题库，重新打包上次的离线助手，保持原来的热键和无痕设置。
```

## 目录结构

```
final-exam-code-assistant/
├── SKILL.md                       # Skill 工作流定义（触发入口）
├── README.md                      # 中文主文档（本文件）
├── README.en.md                   # 英文文档
├── CHANGELOG.md                   # 版本记录
├── LICENSE                        # MIT 许可
├── CONTRIBUTING.md                # 贡献指南
├── CODE_OF_CONDUCT.md             # 行为准则
├── SECURITY.md                    # 安全策略
├── .claude-plugin/
│   ├── plugin.json                # 单插件元数据
│   └── marketplace.json           # 插件市场清单
├── .github/
│   ├── ISSUE_TEMPLATE/            # Issue 表单
│   ├── PULL_REQUEST_TEMPLATE.md   # PR 模板
│   └── workflows/validate.yml     # 结构校验 CI
├── docs/
│   ├── install.md                 # 安装与环境准备
│   ├── architecture.md            # 架构与目录说明
│   ├── usage-examples.md          # 使用示例与热键
│   └── faq.md                     # 常见问题
├── scripts/
│   ├── extract_questions.py       # 从 Word 提取题库
│   ├── extract_icon.py            # 从 exe 提取图标
│   ├── build_exe.py               # 封装 PyInstaller 打包
│   └── verify_exe.py              # 校验 exe 兼容性与图标
├── references/
│   ├── packaging_compatibility.md # Win7 兼容打包踩坑指南
│   └── design_notes.md            # 检索/热键/剪贴板/零痕迹实现要点
└── assets/
    ├── bg_app_template.py         # 无窗口后台程序模板
    ├── app_template.py            # 极简输入框版模板
    └── questions_data_template.py # 题库数据结构示例
```

## 核心设计原则

- **离线优先**：能内置就内置，绝不假设目标机有网络或运行库。
- **确定性交付**：脚本负责机械步骤，AI 只做需要判断的部分（修复缩进、核对输出）。
- **先验证再交付**：代码语法、实际运行、exe 自检、零痕迹，缺一不可。
- **尊重边界**：用户要“隐蔽”指不落盘、不弹窗；不擅自加自启动等额外行为。
- **诚实标注**：只认题库内的题，题外无响应——这是特性，不是缺陷。

## 兼容性

| 系统 | 支持 | 说明 |
|---|---|---|
| Windows 7 SP1 | ✅ | Python 3.8 最后支持 Win7 的版本，运行库内嵌 |
| Windows 8 / 8.1 | ✅ | 基础 Win32 API |
| Windows 10 | ✅ | 完全支持 |
| Windows 11 | ✅ | 完全支持 |
| Windows 7 RTM（无 SP1） | ⚠️ | 理论可行，但未实测，建议先打 SP1 |

严格说，Win7 RTM 无 SP1 的环境未做真机验证；现实中的 Win7 装机基本都已包含 SP1。

## 已知限制

- **只认题库内的题**：输入题库之外的题目不会有任何反应，这是离线检索的固有边界。
- **中文分词较简单**：采用相邻二元组而非语义理解，措辞差异过大会降低命中率。
- **题库修复需人工判断**：文档中代码丢失缩进时必须按 Python 规则手工还原，脚本会报告但不会猜测。
- **不做注册自启动**：出于边界考虑，程序不会自动开机启动，需运行时手动双击。
- **onefile 临时目录**：单文件 exe 启动时会向系统临时目录短暂解压，正常退出自动清理；强杀进程可能残留。

## FAQ

**Q: 目标电脑没装 Python 能跑吗？**
能。exe 是自包含单文件，Python 运行时和所需 DLL 都在包内。

**Q: 会自动联网吗？**
不会。题库、算法、程序全部本地，运行期无任何网络请求。

**Q: 会不会留下文件？**
不会。正常运行路径不写任何文件；启动前后目录列表完全一致（已实测）。

**Q: 热键被别的软件占了怎么办？**
程序按顺序尝试多组组合，自动使用第一个未被占用的。实际热键见主用/备用表。

**Q: 换了题库文档要重做吗？**
不用从头来。触发本 Skill 并提供新文档，会按同一流程重新产出。

更多问题见 [docs/faq.md](docs/faq.md)。

## 贡献

欢迎改进文档、补充脚本或报告兼容性问题，请先阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。提交前请遵守 [行为准则](CODE_OF_CONDUCT.md)。安全问题按 [SECURITY.md](SECURITY.md) 私下报告，不要公开 Issue。

## License

[MIT](LICENSE) © 2026 final-exam-code-assistant contributors
