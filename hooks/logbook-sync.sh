#!/usr/bin/env bash
# logbook-sync.sh — Stop/SessionEnd/PreCompact hook (Linux/Mac): publica la entrada del work a la bitácora local.
# Ver hooks/lib/logbook.py para la lógica. Filosofía: defensivo — exit 0 siempre; errores a stderr.
# En Windows usar logbook-sync.ps1 ("shell": "powershell" — consume stdin; ver hooks/README.md §Filosofía).
set -euo pipefail

# Subsesión interna del corrector (preprocess-prompt.py): hook inerte — no escribir
# la subsesión Haiku a la bitácora. Ver hooks/lib/subsession.py.
if [ "${NEB_INTERNAL_SUBSESSION:-}" = "1" ] || [ "${CLAUDE_PREPROCESS_RECURSION:-}" = "1" ]; then exit 0; fi

INPUT=$(cat)
SESSION_ID=$(echo "$INPUT" | jq -r '.session_id // ""')
CWD=$(echo "$INPUT"        | jq -r '.cwd // ""')
TRANSCRIPT=$(echo "$INPUT" | jq -r '.transcript_path // ""')
EVENT=$(echo "$INPUT"      | jq -r '.hook_event_name // ""')
AGENT_ID=$(echo "$INPUT"   | jq -r '.agent_id // ""')

# Sin evento, logbook.py leería el session_id como subcomando del CLI y respondería en el stdout del hook.
[ -z "$SESSION_ID" ] || [ -z "$CWD" ] || [ -z "$TRANSCRIPT" ] || [ -z "$EVENT" ] && exit 0

# Compactación de un subagente: no se captura (mismo criterio que hooks/neb-hook.py).
if [ "$EVENT" = "PreCompact" ] && [ -n "$AGENT_ID" ]; then exit 0; fi

GUIDE="${NEB_HOME:-$HOME/.claude/neb}"
PYTHON_CMD=""
for cmd in py python python3; do
  if command -v "$cmd" &>/dev/null; then
    PYTHON_CMD="$cmd"
    break
  fi
done

[ -z "$PYTHON_CMD" ] && echo "[logbook] WARNING: Python no encontrado. Hook desactivado." >&2 && exit 0

"$PYTHON_CMD" "$GUIDE/hooks/lib/logbook.py" \
  "$SESSION_ID" "$CWD" "$TRANSCRIPT" "$EVENT" "$GUIDE" "$HOME" \
  >/dev/null 2>&1 || true

exit 0
