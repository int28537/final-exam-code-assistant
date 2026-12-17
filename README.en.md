# Final Exam Code Assistant

[![License: MIT](https://img.shields.io/badge/license-MIT-green?style=flat-square)](LICENSE)
[![Skill](https://img.shields.io/badge/Claude%20Code-Skill-blue?style=flat-square)](SKILL.md)
[![Platform](https://img.shields.io/badge/platform-Windows%207%2F8%2F10%2F11-lightgrey?style=flat-square)](#compatibility)
[![Offline](https://img.shields.io/badge/network-offline-orange?style=flat-square)](#features)

中文文档: [README.md](README.md)

[See how it works](#how-it-works) · [Quick start](#quick-start) · [Features](#features) · [Usage](#usage) · [Limitations](#limitations) · [FAQ](#faq)

_「Copy a question, hit a hotkey, paste the answer. No window, no network, no trace.»_

**Final Exam Code Assistant** is not an online AI answer tool. It is a complete method to turn your Word question bank into an offline Windows portable app — type or paste a question, and the corresponding Python code lands in your clipboard, ready for `Ctrl+V`.

## How it works

```
Your Word bank  →  extract Q&A + code  →  build single exe  →  silent background
                                                                  │
copy question ──► hotkey ──► local match ──► code to clipboard ──► Ctrl+V
```

Configure once, get one `.exe`: no window, no taskbar icon, idle by default, works only when you press the hotkey.

## Quick start

Install this repo as a Skill, then trigger it in plain language:

```
I have a Word question bank. Build me an offline app:
copy a question, press a hotkey, get Python code. It must run on a blank Win7 PC and leave no file traces.
```

The Skill handles: parse bank → write windowless background app → package with Python 3.8 → verify and deliver. See [docs/install.md](docs/install.md), or call the bundled scripts directly (see [structure](#repository-structure)).

## Features

- **Fully offline**: bank and search logic are built in; no network, no Python install needed.
- **Works on blank systems**: packaged with Python 3.8, UCRT embedded, covers Win7 SP1 / 8 / 8.1 / 10 / 11.
- **Windowless & trace-free**: no windows, no folders, no logs — directory is identical before and after a run.
- **Global hotkeys**: no window focus needed; falls back to alternates if the main combo is taken.
- **Clipboard直通**: reads the question and writes the code via clipboard; mouse-free operation.
- **Verifiable**: built-in self-test checks bank, syntax, search and code output end to end.

## Good for / Not for

✅ **Good for**
- A fixed question bank (Word) to distribute for offline use
- Blank target PCs with no Python / runtime / network
- Discreet, windowless, disk-free answer assistance
- Lab exams, closed-book practice, computer-room environments

❌ **Not for**
- Open-ended questions outside your bank (only your supplied questions are recognized)
- Tasks requiring web lookup or an LLM
- Rich GUIs, explanation pages or fancy features (this is deliberately minimal)
- macOS / Linux (Windows only)

## Repository structure

```
final-exam-code-assistant/
├── SKILL.md                       # Skill workflow (trigger entry)
├── README.md                      # Chinese main doc
├── README.en.md                   # English doc (this file)
├── CHANGELOG.md                   # Version history
├── LICENSE                        # MIT
├── CONTRIBUTING.md                # Contribution guide
├── CODE_OF_CONDUCT.md
├── SECURITY.md
├── .claude-plugin/                # plugin.json + marketplace.json
├── .github/                       # Issue/PR templates + CI
├── docs/                          # install / architecture / usage / faq
├── scripts/                       # extraction / icon / build / verify
├── references/                    # compatibility + design notes
└── assets/                        # program templates
```

## Usage

1. **Double-click the exe** — nothing appears on screen; it stays resident, idle.
2. **Copy a question** — from Word, a web page, anywhere.
3. **Press `Ctrl+Alt+Shift+A`** — reads clipboard, matches locally, writes code back.
4. **`Ctrl+V`** — paste into your editor.
5. **Press the toggle again** — turn off auto-output; the app stays resident.
6. **Press `Ctrl+Alt+Shift+Q`** — exit.

See [docs/usage-examples.md](docs/usage-examples.md) for hotkeys and details.

## Compatibility

| OS | Supported | Note |
|---|---|---|
| Windows 7 SP1 | ✅ | Python 3.8 is the last version supporting Win7; runtime embedded |
| Windows 8 / 8.1 | ✅ | Basic Win32 APIs |
| Windows 10 | ✅ | Full support |
| Windows 11 | ✅ | Full support |
| Windows 7 RTM (no SP1) | ⚠️ | Untested; SP1 recommended |

## Limitations

- **Only questions in the bank**: anything else gets no response — an inherent boundary of offline search.
- **Simple Chinese tokenization**: adjacent bigrams, not semantic understanding; unusual phrasing may miss.
- **Bank fixes need judgment**: lost indentation must be restored manually; scripts report but never guess.
- **No auto-start**: for safety, it won't register itself to run at boot.
- **onefile temp dir**: a single-file exe briefly unpacks to the system temp dir; normal exit cleans up, force-kill may leave residue.

## FAQ

**Q: Can it run without Python installed?**
Yes. The exe is self-contained; the Python runtime and DLLs are bundled.

**Q: Does it use the network?**
No. Everything is local; no network calls at runtime.

**Q: Does it leave files?**
No. The normal path writes nothing; the directory is identical before/after (verified).

**Q: What if a hotkey is taken?**
It tries several combos in order and uses the first free one.

## License

[MIT](LICENSE) © 2026 final-exam-code-assistant contributors
