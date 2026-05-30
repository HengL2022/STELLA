#!/usr/bin/env bash
# PostToolUse: auto-format Python files after Claude edits them.
# No-ops silently if ruff or the file is missing, so it never blocks an edit.
input=$(cat)
path=$(printf '%s' "$input" | python3 -c "import sys,json; print(json.load(sys.stdin).get('tool_input',{}).get('file_path',''))" 2>/dev/null)
case "$path" in
  *.py)
    RUFF="${CLAUDE_PROJECT_DIR:-.}/.venv/bin/ruff"
    [ -x "$RUFF" ] || RUFF="$(command -v ruff 2>/dev/null)"
    [ -n "$RUFF" ] && [ -f "$path" ] && "$RUFF" format "$path" >/dev/null 2>&1
    ;;
esac
exit 0
