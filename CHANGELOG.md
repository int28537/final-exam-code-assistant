# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-17

### Added

- Initial release of the `final-exam-code-assistant` Skill.
- `SKILL.md` with a 5-step workflow: parse Word bank → build program → package with Python 3.8 → replace icon → verify & deliver.
- Windowless background program template (ctypes Win32 + global hotkeys + clipboard + self-test).
- Minimal input-box program template (tkinter, Enter to search, auto-copy).
- Four reusable scripts: question extraction, icon extraction, PyInstaller packaging, exe verification.
- `references/packaging_compatibility.md` — Win7 compatibility guide with mirrors, path pitfalls and UCRT embedding checks.
- `references/design_notes.md` — search algorithm, hotkeys, clipboard and zero-trace implementation notes.
- Repository pages: README (zh/en), LICENSE, CHANGELOG, CONTRIBUTING, CODE_OF_CONDUCT, SECURITY, issue/PR templates, CI validation workflow, and docs (install / architecture / usage / faq).
