# Хост: p-ivc (192.168.10.130) — рабочие проекты

- Проекты в `/var/www/html`: sbp_mq_dev, sbp_mq, ivc_pay_dev, ivc_pay, test_upk_sb, ivc_track, lsChanges, ivc_pay_apk, zkh_http_api, docker-apache22-1c.
- git-репо: ivc_pay (+ ivc_pay_dev, worktrees dev/main, bjdanko5/ivc_pay); sbp_mq (+ sbp_mq_dev, worktrees); ivc_pay_apk (main); test_upk_sb (main); ivc_track (main); lsChanges (main, Go+PHP+systemd). НЕ git (git init отложен, единый стандарт): zkh_http_api, docker-apache22-1c.
- Флоу-регламент: `docs/agent_flows.md` в проектах; стаб-триггер «Флоу агентов» во всех AGENTS.md; запись в «Журнал изменений».

## Запуск pi на 130 (БЫСТРЫЙ ПУТЬ)
ОДИН bash-вызов → ответ «Запущен» одной строкой → idle. БЕЗ дубль-чека, БЕЗ пост-проверок, БЕЗ дневника для рутинных запусков.
```bash
timeout 20 ssh -n p130 'export PATH=/home/user/.nvm/versions/node/v22.23.3/bin:$PATH; cd /var/www/html/<имя> || exit 1; ( setsid sh -c "tail -f /dev/null | pi --mode rpc" </dev/null >>/tmp/pi-<имя>-rpc.log 2>&1 & ); sleep 3; pgrep -f "pi --mode rpc" >/dev/null && echo OK || echo FAIL'
```
- nvm-бинарники (pi и др.) в non-interactive ssh-сессиях подхватываются из `~/.bashrc` (блок до guard-а `case $- in *i*)`, добавлен 31.12.2026) — `export PATH=...` в командах больше не обязателен, но безвреден.
- Базлайны local-команд на p-ivc (проверено 02.07.2026, проект 569M): find/du/git
  status/cat/python3 rglob — все <0.5s; bash-таймаут 5s = ×10 запаса к худшему
  замеру, достаточно. Сеть (ssh/apt/pip) — по KG-базлайнам отдельно.
- PATH-ловушка (01.01.2027): `~/.pi/agent/bin` (rg) в PATH текущей сессии берётся из окружения pi/dashboard, а не из rc-файлов. Добавлен `export PATH="$HOME/.pi/agent/bin:$PATH"` в `~/.bashrc` ДО guard-блока — неинтерактивный bash подхватывает rg (проверено: `env -i HOME=$HOME bash -c "source ~/.bashrc; command -v rg"` → rg).
- ЗАПРЕЩЕНО `cd X && setsid ... &` (подшелл &&-списка держит fd ssh-канала → виснет); только `( cmd & )`.
- FAIL/NO_DIR — одна короткая строка с сутью.
- Полная проверка (server.log, /api/sessions, ретест живости, ID сессии) — только по явной просьбе «проверь сессию».
- Остановка: на 130 `kill -- -<pgid sh -c>` + Shutdown в UI дашборда.

## Прочее
- Веб-инструменты: **rustxng** (метапоиск) — URL `http://192.168.10.217:29483/mcp`; **blood-browser** (чтение страниц/рендеринг) — URL `http://192.168.10.217:9222/mcp` + bearer-токен. Локально blood-browser на 130 невозможен (CPU без AVX2) — только через 217.
- Project trust: `defaultProjectTrust: "always"` в settings.json + все проекты в trust.json — подтверждений доверия нет.
- LSP: ty (`MY_PI_LSP_PYTHON_SERVER=ty`); патчи pi-lsp те же, что на ai (servers.js, tools.js v2).
- LSP: после правки .py — `sleep 2` через bash перед `lsp_diagnostics`.
- Guardrail pi: bash-команды с grep/rg без точного кавыченного паттерна блокируются
  (учёт кавычек в сегменте — пайпы с кавыченным паттерном не режутся ложно;
  системный контекст — journalctl/systemctl/git/redis-cli/awk/sed/… — не блокируется).
  Для сканов файлов с плавающим паттерном используй python3 через bash или asgrep.
- MemPalace MCP (130): light-режим — `mempalace-light-mcp` по ssh `p217`
  (`~/.pi/agent/mcp.json`); единый palace для всех проектов; локальный mempalace
  не используется (база очищена 24.12.2026), CLI `mempalace mine/sync` не запускать.
- Установлены: tesseract, ocr-gate (`~/.local/bin/ocr-gate`).
- GitHub: ssh-ключ зарегистрирован (bjdanko5), remotes проектов — https.
- T3-проекты (решение Бориса 01.01.2027, БЕЗ дублей): полный список проектов живёт
  здесь (9 шт., включая dev-папки `sbp_mq_dev`/`ivc_pay_dev` — отдельные проекты,
  ветка dev). С 217 они видны через линк `p-ivc`; на 217 свои проекты не дублируются.
