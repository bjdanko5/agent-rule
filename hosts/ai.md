# Хост: ai (192.168.10.217) — AI-hub

- Сервисы: llama.cpp :8080 (локальные LLM), MAX messenger :29484, rustxng, MemPalace MCP-сервер.
- pi-пакеты: @spences10/pi-lsp, pi-env, pi-ast-sgrep, @adeildo/pi-compact.
- LSP: ty (ty server 1.5.0, uv tool), `MY_PI_LSP_PYTHON_SERVER=ty`; патчи pi-lsp: servers.js (ty backend + languageId js), tools.js v2 (ретрай ≤4, conc 4); бэкапы `*.orig-*`.
- pi-сессии запускаются в `/home/user`; зеркало cwd-правил: `/home/user/AGENTS.md` (миграция в agent-rule отложена — не дублировать его содержимое здесь).
- GitHub: ключ не зарегистрирован (ssh `Permission denied`) — push/pull через 130 либо после добавления `~/.ssh/id_ed25519.pub` в GitHub.
