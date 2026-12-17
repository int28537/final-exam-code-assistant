# Win7/8/10/11 兼容打包指南（实测踩坑）

目标：产出一个在空白 Windows（无 Python、无运行库、无网络）上双击即用的单文件 exe，且兼容到 Win7。

## 为什么默认方案不兼容 Win7

- Python 3.9+ 官方放弃 Win7 支持，运行时会调用 Win10 才有的系统 API。
- Python 3.13 等新版本依赖 UCRT（Universal C Runtime），Win7 裸机没有。
- 结论：**必须用 Python 3.8.10**（最后一个支持 Win7 的版本）+ **PyInstaller 5.13.2**（6.x 不再支持 Python 3.8）。

## 构建环境准备（在开发机上；下载/安装都不影响目标机）

### 1. 下载 Python 3.8.10

python.org 在国内极慢（实测 5 分钟仅 64KB），务必用国内镜像：

```
https://mirrors.huaweicloud.com/python/3.8.10/python-3.8.10-amd64.exe
```

华为云实测 9 秒下完 27MB。

### 2. 静默安装

```
py38.exe /quiet InstallAllUsers=0 PrependPath=0 Include_test=0 Include_launcher=0 AssociateFiles=0 Shortcuts=0
```

- **不要传 `TargetDir=C:\...`**：Git Bash 会把反斜杠转成 `C:/...`，安装器把它当成网络位置，报 "Could not access network location" 并弹窗。
- 不指定 TargetDir 时装到默认目录：`C:\Users\<用户>\AppData\Local\Programs\Python\Python38`。
- `PrependPath=0` 不加入 PATH，不污染系统；`InstallAllUsers=0` 仅当前用户，无需管理员权限。
- libpng warning 是正常的，不影响安装。
- 若安装中途取消或失败，先 `taskkill /F /IM py38.exe`，并确认残留进程（msiexec 系统服务属正常）。

### 3. 安装 PyInstaller

```
"<python38>" -m pip install pyinstaller==5.13.2 -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 4. 打包

```
"<python38>" -m PyInstaller --onefile --noconsole --clean \
  --name NAME --icon ICO \
  --distpath DIST --workpath WORK --specpath SPEC \
  SRC.py
```

## 兼容性验证（必做，不能省）

### A. 顶层 exe 的 DLL 依赖

用 pefile 检查，只能有这些 Win7 基础 DLL：

```
USER32.dll / KERNEL32.dll / ADVAPI32.dll / GDI32.dll / COMCTL32.dll
```

不能出现 `api-ms-win-core-winrt-*`、`windows.storage.dll`、`api-ms-win-service-*` 等 Win10 专属 DLL。

### B. 内嵌运行库（决定性）

用 archive_viewer 检查包内文件：

```
"<python38>" -m PyInstaller.utils.cliutils.archive_viewer <exe>
```

必须包含：

- `ucrtbase.dll`
- `VCRUNTIME140.dll`
- `python38.dll`
- 全部 `api-ms-win-*` 转发 DLL（core-* 和 crt-* 两类）

只要 ucrtbase.dll 和这些转发 DLL 在包内，Win7 裸机就**不需要**系统预装 UCRT（KB2999226）——这是本方案能兼容裸机的关键。

### C. 图标与零痕迹

见 SKILL.md 的 Step 4/5。图标哈希对比、运行前后目录 diff。

## 兼容范围说明

- 覆盖 Win7 SP1 / Win8 / Win8.1 / Win10 / Win11。
- 真正的 Win7 RTM（无 SP1）理论上仍需 SP1 更新，现实中罕见。
- 单文件 onefile 运行时会在系统临时目录短暂解压，正常退出会自动清理；强杀进程可能残留——这属于 Windows 机制，不是程序写文件。
