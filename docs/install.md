# 安装与环境准备

## 一、安装这个 Skill

本仓库以 Agent Skill 形式分发，安装方式取决于你使用的工具：

- **Claude Code**：把本仓库作为插件市场添加，或直接把 `final-exam-code-assistant/` 目录放进你的 skills 目录。
- **WorkBuddy**：把 `final-exam-code-assistant/` 目录放到 `~/.workbuddy/skills/` 下即可生效。
- **手动**：直接克隆本仓库，将 `SKILL.md` 及 `scripts/`、`references/`、`assets/` 一并放到对应 skills 目录。

安装后用自然语言描述需求即可触发（见 [usage-examples.md](usage-examples.md)）。

## 二、构建环境（开发机）

真正生成 exe 的构建只发生在你的开发机，目标机不需要任何环境。开发机需要：

1. **Python 3.8.10**（最后一个支持 Win7 的版本）
   - 从华为云镜像下载，python.org 在国内很慢：
     ```
     https://mirrors.huaweicloud.com/python/3.8.10/python-3.8.10-amd64.exe
     ```
   - 静默安装到**默认目录**，不要传 `TargetDir`（Git Bash 会把 `C:\...` 转成 `C:/...`，被安装器当作网络位置报错）：
     ```
     py38.exe /quiet InstallAllUsers=0 PrependPath=0 Include_test=0 Include_launcher=0
     ```
2. **PyInstaller 5.13.2**（6.x 不支持 Python 3.8）：
   ```
   python -m pip install pyinstaller==5.13.2 -i https://pypi.tuna.tsinghua.edu.cn/simple
   ```
3. 可选：`pefile`（用于 exe 依赖校验）。

更多踩坑细节见 [../references/packaging_compatibility.md](../references/packaging_compatibility.md)。

## 三、目标运行环境（空白 Windows）

交付物是单个 `.exe`，目标机：

- 不需要 Python、不需要 .NET、不需要 VC++ 运行库
- 不需要网络
- 支持 Win7 SP1 / 8 / 8.1 / 10 / 11

双击即运行。无窗口版本默认静默驻留，用全局热键操作。

## 四、验证安装

构建完成后运行自检：

```
YourApp.exe --selftest report.txt
```

应看到题库数量、编号唯一、代码语法、检索命中、剪贴板出码全部 PASS。详见 [../SKILL.md](../SKILL.md) 的 Step 5。
