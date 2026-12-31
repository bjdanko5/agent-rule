# Хост: ai (192.168.10.217) — AI-hub

- Сервисы: llama.cpp :8080 (локальные LLM), MAX messenger :29484, rustxng, blood-browser, MemPalace MCP-сервер.
- Роли веб-инструментов: **rustxng** (:29483) — метапоиск (~30 движков); **blood-browser** (:9222 HTTP MCP + stdio) — чтение/рендеринг страниц, скриншоты, формы. Лимитер rustxng выключен (залипал → 429).
- blood-browser: бинарник `~/.local/bin/blood-browser`; **systemd user-unit** `blood-browser.service` (enabled, linger=yes, Restart=on-failure) — `serve --mcp --host 0.0.0.0 --port 9222 --allow-private-networks`, токен в `~/.config/blood-browser/env` (EnvironmentFile); лог `journalctl --user -u blood-browser`.
- Автозапуск после ребута: blood-browser — systemd user-unit; rustxng — cron `@reboot` + watchdog `*/5` (`~/.local/bin/rustxng-server.sh start`, идемпотентный по pidfile/порту); max-mcp — systemd user-unit `max-mcp-http.service`.
- pi-пакеты: @spences10/pi-lsp, pi-env, pi-ast-sgrep, @adeildo/pi-compact.
- LSP: ty (ty server 1.5.0, uv tool), `MY_PI_LSP_PYTHON_SERVER=ty`; патчи pi-lsp: servers.js (ty backend + languageId js), tools.js v2 (ретрай ≤4, conc 4); бэкапы `*.orig-*`.
- pi-сессии запускаются в `/home/user`; зеркало cwd-правил: `/home/user/AGENTS.md` (миграция в agent-rule отложена — не дублировать его содержимое здесь).
- GitHub: ключ зарегистрирован (bjdanko5) — push/pull напрямую с 217 работают (проверено 31.12.2026).
