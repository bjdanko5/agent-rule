# agent-rule

Единый источник инструкций pi-агента для всех машин Бориса.

Слои (конкатенируются `build.sh` в один файл):

1. `common/` — личные правила, не зависят от ОС и хоста.
2. `os/<linux|windows>/` — специфика ОС.
3. `hosts/<hostname>/` — специфика машины (имя файла = вывод `hostname`).

Проектный слой (AGENTS.md в репозитории проекта) здесь НЕ хранится — он едет с кодом. Заготовки — в `templates/`.

## Флоу

### Новый компьютер (2 команды)
```bash
git clone git@github.com:bjdanko5/agent-rule.git ~/agent-rule
~/agent-rule/install.sh
```
На Windows — те же команды в Git Bash; цель установки `%USERPROFILE%\.pi\agent\AGENTS.md`.

### Обновление правил
Правка фрагментов в репо → `git push` → на каждой машине `~/agent-rule/install.sh` (pull + build + install).

### Новый проект (1 команда)
```bash
cp ~/agent-rule/templates/AGENTS.project.md AGENTS.md
```
Заполнить (стек, ветки, флоу), закоммитить. Или попросить pi оформить AGENTS.md по шаблону.

## Хост-файлы
Имена = `hostname` машины (`ai`, `p-ivc`, ...). `install.sh` определяет хост автоматически; переопределение — `install.sh --host NAME`. Хост без файла получает только common + os (с предупреждением).

## Маркеры
`dist/<host>/AGENTS.md` — генерат. Ручные правки внутри запрещены: правьте фрагменты в репо.

## Границы
- Знания о проектах (факты, карта) — MemPalace, не этот репо.
- Секреты, токены — никогда.
- `AGENTS.local.md` / `AGENTS.override.md` — живёт на машине, в gitignore.
- Bootstrap новой машины (pi-пакеты, LSP, palace MCP) — отдельная задача, не install.sh.
