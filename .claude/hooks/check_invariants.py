"""Stop hook: before Claude finishes a turn, run the invariant tests.

If they fail, exit code 2 sends the failure back to Claude so it fixes the problem instead of
stopping. `stop_hook_active` prevents an endless loop if Claude already tried once.
"""

import json
import os
import subprocess
import sys

try:
    payload = json.load(sys.stdin)
except json.JSONDecodeError:
    payload = {}

if payload.get("stop_hook_active"):
    sys.exit(0)

project = os.environ.get("CLAUDE_PROJECT_DIR", ".")
test_file = os.path.join(project, "tests", "test_invariants.py")
if not os.path.exists(test_file):
    sys.exit(0)

result = subprocess.run(
    [sys.executable, "-m", "pytest", "-q", "-x", test_file],
    cwd=project,
    capture_output=True,
    text=True,
)
if result.returncode not in (0, 5):  # 5 = no tests collected
    print(
        "Invariant tests failed — fix before finishing (see CLAUDE.md non-negotiable rules):\n"
        + result.stdout[-3000:],
        file=sys.stderr,
    )
    sys.exit(2)
sys.exit(0)
