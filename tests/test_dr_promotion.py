"""Public replay verification must reject diagnostic wording or collector drift."""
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
    "diagnostics/discovery-named.txt", "runner",
])
def test_dr_verifier_rejects_diagnostic_replay_drift(tmp_path, changed):
    shutil.copytree(ROOT / STUDY, tmp_path / STUDY)
    for relative in ("skills/disciplined-research/SKILL.md", "tests/runner/src/skilltest/follow_up.py"):
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative, target)
    target = (tmp_path / "tests/runner/src/skilltest/follow_up.py" if changed == "runner"
              else tmp_path / STUDY / changed)
    target.write_bytes(target.read_bytes() + b"\nChanged replay wording.\n")
    result = subprocess.run([sys.executable, str(tmp_path / STUDY / "verify.py")], capture_output=True, text=True)
    assert result.returncode != 0
    assert ("Maintained diagnostic source changed" if changed == "runner" else "Changed diagnostic prompt") in result.stderr
