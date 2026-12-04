"""Held-out answers run only when byte-identical to a copy in an eval-freeze-* tag."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import eval_freeze  # noqa: E402


def _setup(tmp_path, monkeypatch, frozen: dict[str, bytes]):
    (tmp_path / "eval/answers").mkdir(parents=True)
    (tmp_path / "eval/answers/C1.json").write_bytes(b'{"a": 1}')
    monkeypatch.setattr(eval_freeze, "freeze_tags", lambda: list(frozen))
    monkeypatch.setattr(eval_freeze, "_frozen_copy", lambda tag, rel: frozen[tag])


def test_identical_copy_in_a_tag_is_frozen(tmp_path, monkeypatch):
    _setup(tmp_path, monkeypatch, {"eval-freeze-old": b"other", "eval-freeze-new": b'{"a": 1}'})
    assert eval_freeze.unfrozen(["C1"], root=tmp_path) == []


def test_an_older_freeze_does_not_unlock_new_or_changed_answers(tmp_path, monkeypatch):
    _setup(tmp_path, monkeypatch, {"eval-freeze-old": b'{"a": 0}'})
    assert eval_freeze.unfrozen(["C1"], root=tmp_path) == ["C1"]


def test_no_tag_locks(tmp_path, monkeypatch):
    _setup(tmp_path, monkeypatch, {})
    monkeypatch.setattr(eval_freeze, "ROOT", tmp_path)
    with pytest.raises(SystemExit):
        eval_freeze.require_frozen(["C1"])
