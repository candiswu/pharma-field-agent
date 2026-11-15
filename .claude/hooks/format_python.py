"""PostToolUse hook: auto-format and lint-fix any Python file Claude just edited.

Claude Code passes the tool call as JSON on stdin. Never blocks Claude (always exits 0).
"""

import json
import shutil
import subprocess
import sys

try:
    payload = json.load(sys.stdin)
except json.JSONDecodeError:
    sys.exit(0)

path = (payload.get("tool_input") or {}).get("file_path", "")
if path.endswith(".py") and shutil.which("ruff"):
    subprocess.run(["ruff", "format", "--quiet", path], check=False)
    subprocess.run(["ruff", "check", "--fix", "--quiet", path], check=False)
sys.exit(0)
