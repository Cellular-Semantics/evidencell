#!/bin/bash
# Run the pre-edit hook on a generated file as if it were Written to TARGET.
# Usage: hookcheck.sh SOURCE TARGET   (exit 0 = would be accepted)
set -u
python3 -c 'import json,sys,os; print(json.dumps({"tool_name":"Write","tool_input":{"file_path":os.path.abspath(sys.argv[2]),"content":open(sys.argv[1]).read()}}))' "$1" "$2" \
  | CLAUDE_PROJECT_DIR=$PWD uv run -q python .claude/hooks/validate_mapping_hook.py
