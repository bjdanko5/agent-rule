# Windows: терминал

- Рекомендован Windows Terminal (свежий conhost). У встроенного conhost известны баги pi: краш при выходе из fullscreen / Ctrl+G (#9186), артефакты в промпте, BEL-срабатывания.
- Работают: VS Code, Tabby, WezTerm nightly.
- Проблемные: cmd.exe/PowerShell без Windows Terminal, mintty, ConEmu, Cmder, Hyper, Windows OpenSSH (старый conhost).
- Фолбэк при крашах: запуск с `--tui-mode regular`.
- Keybindings: дефолты для Windows/WSL — docs/keybindings.md; Windows Terminal переназначает часть модифицированных клавиш (Shift+Enter и т.п.).
