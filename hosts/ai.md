# Хост: ai (192.168.10.217) — AI-hub

- Сервисы: llama.cpp :8080 (локальные LLM), MAX messenger :29484, rustxng, blood-browser, MemPalace MCP-сервер.
- Роли веб-инструментов: **rustxng** (:29483, loopback 127.0.0.1 с 31.12.2026) — метапоиск; профиль `standard` (ключевые API: wikipedia/github/mdn/npm и т.п.) + **движок `bing`** (общий веб-поиск, работает с этого IP, добавлен в `~/.config/rustxng/settings.toml` 31.12.2026); brave/mojeek/yep/swisscows/duckduckgo_web — не работают (429/captcha/404/сломан парсинг); **blood-browser** (:9222 HTTP MCP + stdio) — чтение/рендеринг страниц, скриншоты, формы; общий веб-поиск через него — только `bing.com/news` (обычные DDG/Yandex/Qwant/ecosia блокируются или пустые). Лимитер rustxng выключен (залипал → 429).
- rustxng: бинарник `~/.local/bin/rustxng` (v0.70.1), конфиг `~/.config/rustxng/settings.toml`, pidfile `~/.local/state/rustxng/server.pid`, лог `server.log`; в бинарнике 254 движка, профили standard/full/clean; проверка: `rustxng --check-engines --profile standard`. С 130 rustxng подключается через **SSH-stdio** (`ssh p217 '/home/user/.local/bin/rustxng mcp --profile standard --config ...'`, как mempalace) — http-эндпоинт на 130 недоступен с 31.12.2026 (loopback).
- blood-browser: бинарник `~/.local/bin/blood-browser`; **systemd user-unit** `blood-browser.service` (enabled, linger=yes, Restart=on-failure) — `serve --mcp --host 0.0.0.0 --port 9222 --allow-private-networks`, токен в `~/.config/blood-browser/env` (EnvironmentFile); лог `journalctl --user -u blood-browser`.
- Автозапуск после ребута: blood-browser — systemd user-unit; rustxng — cron `@reboot` + watchdog `*/5` (`~/.local/bin/rustxng-server.sh start`, идемпотентный по pidfile/порту); max-mcp — systemd user-unit `max-mcp-http.service`.
- pi-пакеты: @spences10/pi-lsp, pi-env, pi-ast-sgrep, @adeildo/pi-compact.
- LSP: ty (ty server 1.5.0, uv tool), `MY_PI_LSP_PYTHON_SERVER=ty`; патчи pi-lsp: servers.js (ty backend + languageId js), tools.js v2 (ретрай ≤4, conc 4); бэкапы `*.orig-*`.
- pi-сессии запускаются в `/home/user`; зеркало cwd-правил: `/home/user/AGENTS.md` (миграция в agent-rule отложена — не дублировать его содержимое здесь).
- PATH-ловушка (01.01.2027): `ssh p217` исполняет **non-login** bash (`$-`=`hBc`; даже `bash -lc` здесь non-login) → `~/.bashrc` guard (`case $- in *i*) return)`) обрывает экспорт `~/.pi/agent/bin` (rg), а `~/.profile`/`~/.bash_profile` не исполняются автоматически. Надёжный путь для неинтерактивных вызовов — явный `export PATH="$HOME/.pi/agent/bin:$PATH"` в команде (как запуск pi на 130). Файлы-фиксы (`.bash_profile` с `. ~/.bashrc`, export в `~/.profile`) добавлены, но на ssh-non-login не действуют — проверено.
- GitHub: ключ зарегистрирован (bjdanko5) — push/pull напрямую с 217 работают (проверено 31.12.2026).
- T3-проекты (решение Бориса 01.01.2027, БЕЗ дублей и новых папок): на 217 живут
  только «свои» проекты (agent-rule, tmp, basalt);sbp_mq_dev/ivc_pay_dev и остальные
  рабочие проекты — на p130, видны через линк `p-ivc` (`t3_project_list` с
  `environmentId`, треды — `t3_thread_list` с `allProjects: true`).
