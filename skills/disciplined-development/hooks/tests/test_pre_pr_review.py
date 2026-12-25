"""Tests for hooks/pre_pr_review.py — the pre-PR gate.

Subprocess-driven. ``DD_EXTERNAL_REVIEW_SCRIPT`` points the hook at a shim that
records its arguments and exits with a scripted code, so no reviewer runs.

Contract:
- no ``gh pr create`` / ``gh pr new`` in the command → allow, no review
- the command starts with it → review the payload's ``cwd``; non-zero → exit 2
- it appears anywhere else → exit 2 with instructions, no review
"""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parent.parent / "pre_pr_review.py"

_SHIM = (
    "import os, sys\n"
    "open(os.environ['DD_SHIM_ARGV_LOG'], 'w').write('\\n'.join(sys.argv[1:]))\n"
    "print('EXT_REVIEW_MARKER')\n"
    "sys.exit(int(os.environ['DD_SHIM_EXIT']))\n"
)


@pytest.fixture
def run(tmp_path):
    """Run the hook on a Bash command. Returns (proc, shim argv or None)."""
    shim = tmp_path / "shim.py"
    shim.write_text(_SHIM)
    argv_log = tmp_path / "argv.log"
    project = tmp_path / "project"
    project.mkdir()

    def _run(command, *, exit_code=0, bypass=False, stdin=None):
        argv_log.unlink(missing_ok=True)
        env = dict(
            os.environ,
            DD_EXTERNAL_REVIEW_SCRIPT=str(shim),
            DD_SHIM_ARGV_LOG=str(argv_log),
            DD_SHIM_EXIT=str(exit_code),
            DD_LOG_DIR=str(tmp_path / "logs"),
        )
        env.pop("DD_SKIP_PR_REVIEW", None)
        if bypass:
            env["DD_SKIP_PR_REVIEW"] = "1"
        payload = {"tool_name": "Bash", "cwd": str(project),
                   "tool_input": {"command": command}}
        # Process cwd differs from the payload cwd, so a test can tell which
        # one the hook used.
        proc = subprocess.run(
            [sys.executable, str(HOOK)],
            input=json.dumps(payload) if stdin is None else stdin,
            cwd=str(tmp_path), env=env, capture_output=True, text=True,
        )
        argv = argv_log.read_text().splitlines() if argv_log.exists() else None
        return proc, argv

    _run.project = project
    _run.logs = tmp_path / "logs"
    return _run


@pytest.mark.parametrize("command", [
    "git status",
    "gh pr view 12",
    "gh pr list --search create",
    "gh pr checks && echo created",
    "gh pr merge 12 --merge",
    "gh issue create --title 'pr 42: new'",
    'git commit -m "Route it through the printer so it is created once"',
])
def test_other_commands_are_allowed_without_a_review(run, command):
    proc, argv = run(command, exit_code=1)
    assert proc.returncode == 0, proc.stderr
    assert argv is None


@pytest.mark.parametrize("command", [
    "gh pr create",
    "gh pr new --fill",
    "  gh  pr create --title x \\\n  --body y",
    'gh pr create --body "$(cat <<\'EOF\'\nran cd /x && gh pr create\nEOF\n)"',
])
def test_standalone_pr_create_reviews_the_payload_cwd(run, command):
    proc, argv = run(command)
    assert proc.returncode == 0, proc.stderr
    assert argv == ["--cwd", str(run.project)]


def test_failed_review_blocks_and_shows_the_findings(run):
    proc, argv = run("gh pr create", exit_code=1)
    assert proc.returncode == 2
    assert argv is not None
    assert "EXT_REVIEW_MARKER" in proc.stderr


@pytest.mark.parametrize("command", [
    "cd /elsewhere && gh pr create",
    "git push -u origin x && gh pr create --fill",
    "GH_TOKEN=x gh pr create",
    "bash -c 'gh pr create'",
    'git commit -m "explain when gh pr create is gated"',
])
def test_pr_create_inside_another_command_is_refused_without_a_review(run, command):
    proc, argv = run(command)
    assert proc.returncode == 2
    assert argv is None
    assert "as its own command" in proc.stderr
    assert "only mentions" in proc.stderr
    assert "DD_SKIP_PR_REVIEW" in proc.stderr
    # A refusal is not a review attempt, so it leaves no review row.
    assert not (run.logs / "reviews.jsonl").exists()


def test_bypass_allows_without_a_review(run):
    proc, argv = run("gh pr create", exit_code=1, bypass=True)
    assert proc.returncode == 0
    assert argv is None


@pytest.mark.parametrize("stdin", ["", "not json", "[]", '{"tool_input": 3}'])
def test_unreadable_payload_is_allowed(run, stdin):
    """The hook sees every Bash call, so a bad payload must not block them all."""
    proc, argv = run("", stdin=stdin)
    assert proc.returncode == 0
    assert argv is None


def test_gate_failure_on_a_pr_create_blocks(monkeypatch):
    """An exception would exit 1, which Claude Code treats as non-blocking."""
    import pre_pr_review

    def _raise(*args, **kwargs):
        raise OSError("too many open files")

    monkeypatch.delenv("DD_SKIP_PR_REVIEW", raising=False)
    monkeypatch.setattr(pre_pr_review.subprocess, "run", _raise)
    monkeypatch.setattr(pre_pr_review, "_read_payload", lambda: ("gh pr create", "/"))
    monkeypatch.setattr(sys, "stderr", io.StringIO())
    assert pre_pr_review.main() == 2
