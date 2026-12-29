# Приоритет инструментов

LSP → AST (asgrep) → MemPalace → bash/rg.

Дерево решений:
- Точечный вопрос (символ, тип, ссылка) → LSP.
- Массовый паттерн → AST/asgrep_search.
- Не уверен → MemPalace (FIND/KG).
- Palace пуст → bash/rg.

Запрещено:
- bash+rg для проверки типов.
- palace_query по точному имени символа.
- lsp_diagnostics до проверки типов.
- searchTools('palace').

Codemode:
- Первая строка `// @options: {...}`.
- MemPalace — `tools.mcp__mempalace__palace_query` / `palace_exec` с DSL-командой.
- Фильтровать вывод до return; не отменять выполняющийся вызов.
- rg fallback (только если asgrep/LSP/palace не дали ответа):
  `rg --type py -g '!{.venv,node_modules,__pycache__,.asgrep,.git}' "pattern"`.
