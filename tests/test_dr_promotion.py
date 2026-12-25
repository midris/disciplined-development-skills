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
    "results/no-skill/scores.tsv", "results/no-skill/raw.json", "results/no-skill/corrections.json",
    "results/no-skill/receipt.json", "results/no-skill/findings.md",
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


@pytest.mark.parametrize(("name", "message"), [
    ("scores.tsv", "Rescore mismatch"),
    ("summary.md", "Control comparison differs"),
])
def test_rescore_rejects_inconsistent_views_even_after_repinning(tmp_path, name, message):
    import hashlib

    study = tmp_path / STUDY
    shutil.copytree(ROOT / STUDY, study)
    skill = Path("skills/disciplined-research/SKILL.md")
    (tmp_path / skill).parent.mkdir(parents=True)
    shutil.copyfile(ROOT / skill, tmp_path / skill)
    relative = "results/no-skill/" + name
    target = study / relative
    lines = target.read_text().splitlines()
    if name == "scores.tsv":
        column = lines[0].split("\t").index("facts_ok")
        row = lines[1].split("\t")
        row[column] = str(1 - int(row[column]))
        lines[1] = "\t".join(row)
    else:
        lines = [line for line in lines if not line.startswith("| sol | All |")]
    target.write_text("\n".join(lines) + "\n")
    suite = json.loads((study / "suite.json").read_text())
    suite["baseline_records"][relative] = hashlib.sha256(target.read_bytes()).hexdigest()
    (study / "suite.json").write_text(json.dumps(suite))
    result = subprocess.run([sys.executable, str(study / "verify.py")], capture_output=True, text=True)
    assert result.returncode != 0
    assert message in result.stderr


def test_trace_flags_are_bound_to_the_blind_receipt(tmp_path):
    import importlib.util

    spec = importlib.util.spec_from_file_location("verify_dr", ROOT / STUDY / "verify.py")
    verifier = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(verifier)
    study = tmp_path / STUDY
    shutil.copytree(ROOT / STUDY, study)
    receipt = study / "results/no-skill/receipt.json"
    contents = json.loads(receipt.read_text())
    contents["trace_digest"] = "0" * 64
    receipt.write_text(json.dumps(contents))
    with pytest.raises(ValueError, match="Trace seal mismatch"):
        verifier.verify_controls(study, verifier.read(study / "results/scores.json"), None)
