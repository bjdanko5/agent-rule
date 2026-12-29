# Windows: shell

- pi на Windows: нативно (Git Bash по умолчанию) или в WSL.
- Резолв bash: `shellPath` в settings.json → Git Bash (`%ProgramFiles%\Git\bin\bash.exe`) → `bash.exe` в PATH (Git 2.47+).
- Проверка: `!printf 'Bash is working\n'`.
- Опциональный powershell-тул (только нативный Windows): `defaultTools: ["read", "powershell", "edit", "write"]` в `~/.pi/agent/settings.json`; `["-bash", "+powershell"]` — заменить bash, сохранив остальные дефолты.
- WSL: конвертация путей понимает `/mnt/<drive>`, не кастомные mount roots.
