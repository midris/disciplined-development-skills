"""Check frozen baseline integrity and the runner-generated diagnostic wording."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
STUDY = Path("tests/skills/disciplined-research")


def test_dr_verifier_accepts_current_checkout():
    result = subprocess.run([sys.executable, str(ROOT / STUDY / "verify.py")], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize("changed", [
    "diagnostics/decision.txt", "diagnostics/discovery-unaided.txt",
    "diagnostics/discovery-named.txt",
])
def test_dr_verifier_rejects_diagnostic_replay_drift(tmp_path, changed):
    shutil.copytree(ROOT / STUDY, tmp_path / STUDY)
    for relative in ("skills/disciplined-research/SKILL.md", "tests/runner/src/skilltest/follow_up.py"):
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative, target)
    target = tmp_path / STUDY / changed
    target.write_bytes(target.read_bytes() + b"\nChanged replay wording.\n")
    result = subprocess.run([sys.executable, str(tmp_path / STUDY / "verify.py")], capture_output=True, text=True)
    assert result.returncode != 0
    assert "Changed diagnostic prompt" in result.stderr


def test_runner_generates_frozen_dr_diagnostic_prompts():
    # A fresh interpreter avoids reusing another checkout's cached skilltest module.
    program = """
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from skilltest.follow_up import StudyDiagnostics
frozen = Path(sys.argv[2])
stages = StudyDiagnostics((frozen / "decision.txt").read_bytes(), "disciplined-research").stages()
assert [name for name, _ in stages] == ["discovery/unaided", "discovery/named", "decision"]
for name, prompt in stages:
    assert prompt == (frozen / (name.replace("/", "-") + ".txt")).read_bytes(), name
"""
    result = subprocess.run([sys.executable, "-c", program, str(ROOT / "tests/runner/src"),
                             str(ROOT / STUDY / "diagnostics")], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


def test_unrelated_collector_edit_does_not_invalidate_baseline(tmp_path):
    shutil.copytree(ROOT / STUDY, tmp_path / STUDY)
    for relative in ("skills/disciplined-research/SKILL.md", "tests/runner/src/skilltest/follow_up.py"):
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative, target)
    target = tmp_path / "tests/runner/src/skilltest/follow_up.py"
    target.write_bytes(target.read_bytes() + b"\n# Unrelated comment.\n")
    result = subprocess.run([sys.executable, str(tmp_path / STUDY / "verify.py")], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize("changed", [
    "results/scores.tsv", "results/premises.json", "run-index.json",
    "excluded-attempts.json", "results/archive-receipt.json",
    "results/no-skill/scores.tsv", "results/no-skill/rubric.md",
    "results/no-skill/summary.md",
])
def test_dr_verifier_rejects_baseline_record_drift(tmp_path, changed):
    shutil.copytree(ROOT / STUDY, tmp_path / STUDY)
    for relative in ("skills/disciplined-research/SKILL.md", "tests/runner/src/skilltest/follow_up.py"):
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative, target)
    target = tmp_path / STUDY / changed
    target.write_bytes(target.read_bytes() + b"\n")
    result = subprocess.run([sys.executable, str(tmp_path / STUDY / "verify.py")], capture_output=True, text=True)
    assert result.returncode != 0
    assert "Changed baseline record" in result.stderr


def test_private_archive_locator_is_relative_to_supplied_store():
    study = ROOT / STUDY
    receipt = json.loads((study / "results/archive-receipt.json").read_text())
    assert not Path(receipt["path"]).is_absolute()
    assert ".." not in Path(receipt["path"]).parts
    sources = json.loads((study / "sources.json").read_text())
    assert sources["evaluation_archive_receipt"] == "results/archive-receipt.json"
