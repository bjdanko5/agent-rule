# MemPalace и дневник

- Чтение и статус — только `palace_query` (FIND/KG/STATUS/дневник). Мутации — только
  `palace_exec` и только по явной команде пользователя.
- Короткие точные DSL-запросы: `FIND "<запрос>" LIMIT 5`, `KG <сущность>`.
- В начале сессии palace НЕ опрашивай: инструкции — в глобальном слое
  (~/.pi/agent/AGENTS.md). Знания — по требованию (memory-триггер, `KG <wing>`).
- **Запросы** (codemode, фильтрация вывода перед return):
  - Поиск: `palace_query({ command: 'FIND "<запрос>" IN <WING> LIMIT 5' })`
  - Граф: `palace_query({ command: 'KG <сущность>' })`
  - Статус/комнаты: `palace_query({ command: 'STATUS' })`, `palace_query({ target: 'rooms' })`
- **Дневник агента** (`agent_name: "pi"`):
  - Последние записи: `palace_query({ target: 'diary_read', agent_name: 'pi', last_n: 5 })`
  - По запросу: `palace_query({ target: 'diary_read', agent_name: 'pi', query: '<запрос>' })`
  - Запись (первые 60 символов латиницей, БЕЗ пунктуации и символов
    `:` `+` — иначе «topic contains invalid characters»):
    `palace_exec({ action: 'diary_write', agent_name: 'pi', topic: '<тема>', entry: '<текст>' })`
  - НЕ `diary_search` — этот target даёт ошибку «unknown target».
  - Итоги значимых сессий — в дневник (room `diary`).
- **Граф знаний** — запись только через `palace_exec`:
  - `kg_add` идемпотентен (дубль = no-op), `kg_supersede`, `kg_invalidate`;
    drawer'ы — `add_drawer` / `update_drawer` / `delete_drawer`.
  - Значения subject/predicate/object — не длиннее 128 символов (`MAX_NAME_LENGTH`).
  - Массовые drawer'ы (исходники/доки) обновлять точечно через `palace_exec` при
    изменении файлов.
- Memory trigger («из памяти», «что помнишь», «посмотри в память») — сначала
  `palace_query` (FIND и KG), до LSP/AST/bash. Не угадывать по контексту.
