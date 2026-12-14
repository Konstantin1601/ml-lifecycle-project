import importlib
import json
import sys
from pathlib import Path

import pytest


def run_validate_with_accuracy(tmp_path, accuracy, monkeypatch):
    summary = {
        "best": "candidate",
        "results": {"candidate": {"metrics": {"accuracy": accuracy, "macro_f1": accuracy, "n": 12}}},
    }
    monkeypatch.chdir(tmp_path)
    (tmp_path / "artifacts" / "reports").mkdir(parents=True)
    (tmp_path / "artifacts" / "reports" / "summary.json").write_text(json.dumps(summary), encoding="utf-8")

    import pipeline.validate as v
    importlib.reload(v)

    try:
        v.main()
        return 0
    except SystemExit as e:
        return e.code


def test_gate_passes(tmp_path, monkeypatch):
    code = run_validate_with_accuracy(tmp_path, 0.92, monkeypatch)
    assert code == 0


def test_gate_blocks(tmp_path, monkeypatch):
    code = run_validate_with_accuracy(tmp_path, 0.50, monkeypatch)
    assert code == 1