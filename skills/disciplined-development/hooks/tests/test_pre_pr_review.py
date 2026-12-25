"""Tests for hooks/pre_pr_review.py — the pre-PR gate.

Subprocess-driven, offline. ``DD_EXTERNAL_REVIEW_SCRIPT`` and ``DD_CLAUDE_BIN``
point the hook at shims that record what they were given, so no model runs.

Contract:
- no PR words in the command → allow; no model is asked
- the command starts with ``gh pr create`` / ``gh pr new`` → review the
  payload's ``cwd``; non-zero → exit 2
- PR words anywhere else → a small model says whether it opens a PR; only a
  clear "NO" allows it, everything else → exit 2 with instructions
"""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

HOOK = Path(__file__).resolve().parent.parent / "pre_pr_review.py"

_REVIEW_SHIM = (
    "import json, os, sys\n"
    "json.dump(sys.argv[1:], open(os.environ['DD_SHIM_ARGV_LOG'], 'w'))\n"
    "print('EXT_REVIEW_MARKER')\n"
    "sys.exit(int(os.environ['DD_SHIM_EXIT']))\n"
)
_CLAUDE_SHIM = (
    f"#!{sys.executable}\n"
    "import os, sys\n"
    "open(os.environ['DD_CLAUDE_LOG'], 'w').write(sys.stdin.read())\n"
    "print(os.environ['DD_CLAUDE_ANSWER'])\n"
    "sys.exit(int(os.environ['DD_CLAUDE_EXIT']))\n"
)


@pytest.fixture
def run(tmp_path):
    """Run the hook on a Bash command.

    Returns the process plus ``review`` (the reviewer's argv) and ``question``
    (what the small model was asked), each None if that step did not run.
    """
    review_shim = tmp_path / "review.py"
    review_shim.write_text(_REVIEW_SHIM)
    claude_shim = tmp_path / "claude"
    claude_shim.write_text(_CLAUDE_SHIM)
    claude_shim.chmod(0o755)
    argv_log = tmp_path / "argv.json"
    claude_log = tmp_path / "question.txt"
    project = tmp_path / "project"
    project.mkdir()

    def _run(command, *, review_exit=0, answer="YES", claude_exit=0,
             claude_bin=str(claude_shim), bypass=False, stdin=None):
        argv_log.unlink(missing_ok=True)
        claude_log.unlink(missing_ok=True)
        env = dict(
            os.environ,
            DD_EXTERNAL_REVIEW_SCRIPT=str(review_shim),
            DD_SHIM_ARGV_LOG=str(argv_log),
            DD_SHIM_EXIT=str(review_exit),
            DD_CLAUDE_BIN=claude_bin,
            DD_CLAUDE_LOG=str(claude_log),
            DD_CLAUDE_ANSWER=answer,
            DD_CLAUDE_EXIT=str(claude_exit),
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
        return SimpleNamespace(
            code=proc.returncode,
            stderr=proc.stderr,
            review=json.loads(argv_log.read_text()) if argv_log.exists() else None,
            question=claude_log.read_text() if claude_log.exists() else None,
        )

    _run.project = project
    _run.logs = tmp_path / "logs"
    return _run


@pytest.mark.parametrize("command", [
    "git status",
    "gh pr view 12",
    "gh pr merge 12 --merge",
    "gh pr checks && echo created",
    'git commit -m "Route it through the printer so it is created once"',
])
def test_commands_without_the_pr_words_are_allowed_without_asking(run, command):
    r = run(command, review_exit=1)
    assert r.code == 0, r.stderr
    assert r.review is None and r.question is None


@pytest.mark.parametrize("command", [
    "gh pr create",
    "gh pr new --fill",
    "  gh  pr create --title x --head feature/y",
    'gh pr create --body "$(cat <<\'EOF\'\nran cd /x && gh pr create\nEOF\n)"',
])
def test_plain_pr_create_is_reviewed_without_asking(run, command):
    r = run(command, answer="NO")
    assert r.code == 0, r.stderr
    assert r.question is None
    assert r.review == ["--cwd", str(run.project), "--pr-command", command]


def test_failed_review_blocks_and_shows_the_findings(run):
    r = run("gh pr create", review_exit=1)
    assert r.code == 2
    assert "EXT_REVIEW_MARKER" in r.stderr


_OPENS_A_PR = [
    "cd /elsewhere && gh pr create",
    "git push -u origin x 2>&1 | tail -2; gh pr create --fill",
    "GH_TOKEN=x gh pr create",
    "gh -R o/r pr create",
    "gh pr -R o/r create",
    'gh "pr" create',
    "gh \\\n  pr create",
    "$GH pr create",
    "gh api repos/o/r/pulls -f title=x -f head=b -f base=main",
]


@pytest.mark.parametrize("command", _OPENS_A_PR)
def test_pr_opened_any_other_way_is_blocked_with_instructions(run, command):
    r = run(command, answer="YES")
    assert r.code == 2
    assert r.review is None
    assert command in r.question
    assert "on its own" in r.stderr
    assert "DD_SKIP_PR_REVIEW" in r.stderr
    # Not a review attempt, so it leaves no review row.
    assert not (run.logs / "reviews.jsonl").exists()


@pytest.mark.parametrize("answer", ["NO", "no", "NO.\n"])
def test_command_the_model_clears_is_allowed(run, answer):
    r = run('git commit -m "explain when gh pr create is gated"', answer=answer)
    assert r.code == 0, r.stderr
    assert r.question is not None and r.review is None


@pytest.mark.parametrize("failure", [
    {"answer": ""},
    {"answer": "Not sure"},
    {"answer": "NO, but it might"},
    {"answer": "NO", "claude_exit": 1},
    {"answer": "NO", "claude_bin": "/nonexistent/claude"},
])
def test_unclear_or_failed_check_blocks(run, failure):
    r = run("cd /x && gh pr create", **failure)
    assert r.code == 2
    assert r.review is None
    assert "on its own" in r.stderr


def test_bypass_allows_without_a_review(run):
    r = run("gh pr create", review_exit=1, bypass=True)
    assert r.code == 0
    assert r.review is None


@pytest.mark.parametrize("stdin", ["", "not json", "[]", '{"tool_input": 3}'])
def test_unreadable_payload_is_allowed(run, stdin):
    """The hook sees every Bash call, so a bad payload must not block them all."""
    r = run("", stdin=stdin)
    assert r.code == 0
    assert r.review is None


@pytest.mark.parametrize("command", ["gh pr create", "cd /x && gh pr create"])
@pytest.mark.parametrize("error", [
    OSError("too many open files"),
    subprocess.TimeoutExpired("claude", 30),
])
def test_gate_failure_blocks(monkeypatch, command, error):
    import pre_pr_review

    def _raise(*args, **kwargs):
        raise error

    monkeypatch.delenv("DD_SKIP_PR_REVIEW", raising=False)
    monkeypatch.setattr(pre_pr_review.subprocess, "run", _raise)
    monkeypatch.setattr(pre_pr_review, "_read_payload", lambda: (command, "/"))
    monkeypatch.setattr(sys, "stderr", io.StringIO())
    assert pre_pr_review.main() == 2
