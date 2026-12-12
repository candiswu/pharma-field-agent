"""Every test runs against a throwaway copy of the demo CRM, never the real demo_crm/.

Like a sandbox in a company CRM: the apps save notes, marks and safety forwards in
demo_crm/crm.sqlite, and tests click those same buttons. Before this file, running pytest wiped
a demo in progress, and a demo note nobody had reviewed yet made the safety queue test fail.

pytest loads this file before any test module, so even paths computed at import time
(cc_data.DATA) point at the throwaway copy. Each test starts from a clean copy.
"""

import os
import shutil
import tempfile
from pathlib import Path

import pytest

_THROWAWAY = Path(tempfile.mkdtemp(prefix="pfna-test-crm-"))
os.environ["PFNA_CRM_DIR"] = str(_THROWAWAY)  # read when pfna.crm is imported (and by subprocesses)
# Live-demo runs too: before this, every pytest left a failed mock run in the real runs/live/.
os.environ["PFNA_LIVE_RUNS_DIR"] = str(_THROWAWAY / "live_runs")
os.environ["PFNA_SKIP_TOUR"] = "1"  # the Rep Assistant's first-sign-in tour would cover the pages

from pfna import crm, live  # noqa: E402

crm.CRM_DIR = _THROWAWAY  # in case pfna.crm was imported before this file
live.LIVE_RUNS = _THROWAWAY / "live_runs"


@pytest.fixture(scope="session", autouse=True)
def throwaway_demo_crm():
    crm.reset()
    yield _THROWAWAY
    shutil.rmtree(_THROWAWAY, ignore_errors=True)


@pytest.fixture(autouse=True)
def clean_demo_crm(throwaway_demo_crm):
    """Undo whatever a test wrote, so the next test starts from the clean copy."""
    before = crm.version()
    yield
    if crm.CRM_DIR == _THROWAWAY and crm.version() != before:
        crm.reset()
