#!/usr/bin/env bash
# Validate a generated file with the repo's pre-edit hook (as a simulated Write),
# then copy it into place only if the hook passes. Usage: hook_write.sh SRC DEST
set -euo pipefail
src=$1; dest=$2
root=$(git rev-parse --show-toplevel)
absdest=$(cd "$(dirname "$dest")" 2>/dev/null && pwd || (mkdir -p "$(dirname "$dest")" && cd "$(dirname "$dest")" && pwd))/$(basename "$dest")
payload=$(python3 -c 'import json,sys; print(json.dumps({"tool_name":"Write","tool_input":{"file_path":sys.argv[1],"content":open(sys.argv[2]).read()}}))' "$absdest" "$src")
if echo "$payload" | CLAUDE_PROJECT_DIR="$root" uv run --quiet --project "$root" python "$root/.claude/hooks/validate_mapping_hook.py" 2>/tmp/hook_err_$$; then
  cp "$src" "$absdest"; echo "hook OK -> $dest"
else
  echo "HOOK BLOCKED $dest"; tail -40 /tmp/hook_err_$$; rm -f /tmp/hook_err_$$; exit 2
fi
rm -f /tmp/hook_err_$$
