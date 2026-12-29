#!/usr/bin/env bash
# install.sh [--host NAME] — git pull + build + установка в ~/.pi/agent/AGENTS.md
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
HOST=""
while [ $# -gt 0 ]; do
  case "$1" in
    --host) HOST="$2"; shift 2 ;;
    *) shift ;;
  esac
done
HOST="${HOST:-$(hostname)}"

# детект ОС: в Git Bash uname даёт MINGW*/MSYS*/CYGWIN*
OS="linux"
case "$(uname -s)" in
  MINGW*|MSYS*|CYGWIN*) OS="windows" ;;
esac

# мягкий pull (офлайн / нет remote — не фатально)
if git -C "$ROOT" rev-parse --git-dir >/dev/null 2>&1; then
  GIT_TERMINAL_PROMPT=0 git -C "$ROOT" pull --ff-only >/dev/null 2>&1 || echo "warn: git pull пропущен (офлайн или нет доступа)"
fi

"$ROOT/build.sh" "$HOST" "$OS"

TARGET="${PI_AGENT_DIR:-$HOME/.pi/agent}/AGENTS.md"
mkdir -p "$(dirname "$TARGET")"
if [ -e "$TARGET" ] && ! cmp -s "$TARGET" "$ROOT/dist/$HOST/AGENTS.md"; then
  cp "$TARGET" "$TARGET.bak-$(date +%Y%m%d-%H%M%S)"
fi
cp "$ROOT/dist/$HOST/AGENTS.md" "$TARGET"
echo "installed: $TARGET (host=$HOST os=$OS)"
