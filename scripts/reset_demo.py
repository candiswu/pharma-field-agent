"""Rebuild the demo CRM from the golden data set (read only). Erases every live note, rating,
review and mark, so the demo can be replayed from the same start (Proposed SPEC v1.15).

  .venv/bin/python scripts/reset_demo.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pfna import crm  # noqa: E402

crm.reset()
print(f"Demo CRM reset from {crm.meta()['source_dir']} -> {crm.db_path()}")
