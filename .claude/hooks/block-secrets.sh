#!/usr/bin/env bash
# PreToolUse guard: block Write/Edit to secret-bearing files.
# STELLA generates tool code at runtime, so this is a guardrail against an agent
# (or Claude) clobbering .env / credential files. Exit 2 => Claude Code blocks the call.
input=$(cat)
path=$(printf '%s' "$input" | python3 -c "import sys,json; print(json.load(sys.stdin).get('tool_input',{}).get('file_path',''))" 2>/dev/null)
case "$path" in
  *.env|*.env.*|*/.env|*secrets*|*credentials*|*.pem|*id_rsa*)
    echo "BLOCKED by .claude guard: refusing to modify secret file '$path'. Edit it by hand if you really mean to." >&2
    exit 2
    ;;
esac
exit 0
