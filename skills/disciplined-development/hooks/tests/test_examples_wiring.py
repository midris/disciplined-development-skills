"""Tests for in-tree wiring files — always run in this repo, skip in consumers.

Parses both ``examples/settings.hooks.json`` (the consumer reference config)
and the repo's own ``.claude/settings.json`` (the self-wiring used while
developing the bundle) and asserts that neither has a ``UserPromptSubmit``
event key nor any hook command referencing ``inject_plan_state``.

Unlike ``test_settings_wiring.py`` (which walks up to a ``.claude`` ancestor
and skips in this standalone bundle repo), this test pins the two files by
path relative to the repo root. The skip guard keys on the bundle's installer,
which always exists here, so this stays a real red/green gate in this repo
while installed copies (no ``examples/`` above them) skip cleanly.

Task 2 of 2026-06-23-consolidate-plan-reminder.md.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

# Anchor to the repo root (four parents above this file:
# hooks/tests/ → hooks/ → disciplined-development/ → skills/ → repo root).
_REPO_ROOT = Path(__file__).resolve().parents[4]
_EXAMPLES_SETTINGS = _REPO_ROOT / "examples" / "settings.hooks.json"
_REPO_SETTINGS = _REPO_ROOT / ".claude" / "settings.json"
_HOOKS_DIR = Path(__file__).resolve().parents[1]

pytestmark = pytest.mark.skipif(
    not (_REPO_ROOT / "install-skills.sh").exists(),
    reason="not the bundle repo — examples wiring is a bundle-side check",
)


def _all_commands(settings_path: Path) -> list[str]:
    """Return every hook ``command`` string from a settings JSON file."""
    data = json.loads(settings_path.read_text())
    cmds: list[str] = []
    for groups in data.get("hooks", {}).values():
        for group in groups:
            for hook in group.get("hooks", []):
                cmd = hook.get("command", "")
                if cmd:
                    cmds.append(cmd)
    return cmds


def _event_keys(settings_path: Path) -> set[str]:
    """Return the top-level hook event names wired in a settings JSON file."""
    data = json.loads(settings_path.read_text())
    return set(data.get("hooks", {}).keys())


# --- examples/settings.hooks.json ---


def test_examples_no_user_prompt_submit():
    """examples/settings.hooks.json must not wire UserPromptSubmit."""
    assert "UserPromptSubmit" not in _event_keys(_EXAMPLES_SETTINGS), (
        f"UserPromptSubmit still present in {_EXAMPLES_SETTINGS}"
    )


def test_examples_no_inject_plan_state_command():
    """examples/settings.hooks.json must not reference inject_plan_state."""
    for cmd in _all_commands(_EXAMPLES_SETTINGS):
        assert "inject_plan_state" not in cmd, (
            f"inject_plan_state still referenced in {_EXAMPLES_SETTINGS}: {cmd!r}"
        )


# --- .claude/settings.json ---


def test_repo_settings_no_user_prompt_submit():
    """.claude/settings.json must not wire UserPromptSubmit."""
    assert "UserPromptSubmit" not in _event_keys(_REPO_SETTINGS), (
        f"UserPromptSubmit still present in {_REPO_SETTINGS}"
    )


def test_repo_settings_no_inject_plan_state_command():
    """.claude/settings.json must not reference inject_plan_state."""
    for cmd in _all_commands(_REPO_SETTINGS):
        assert "inject_plan_state" not in cmd, (
            f"inject_plan_state still referenced in {_REPO_SETTINGS}: {cmd!r}"
        )


# --- both files ---


@pytest.mark.parametrize("settings", [_EXAMPLES_SETTINGS, _REPO_SETTINGS])
def test_wired_hooks_are_shipped(settings):
    """Every wired command names a shipped hook. A missing script makes Python
    exit 2, which Claude Code reads as "block this tool call"."""
    cmds = _all_commands(settings)
    assert cmds, f"no hook commands wired in {settings}"
    for cmd in cmds:
        m = re.search(r"/hooks/([a-z_]+\.py)", cmd)
        assert m, f"no hooks/<file>.py path in: {cmd}"
        assert (_HOOKS_DIR / m.group(1)).is_file(), f"missing hook file: {m.group(1)}"


def test_pr_gate_is_the_only_wired_pretooluse_hook_that_can_block():
    """The edit and commit ceilings are gone: before a tool runs, only the
    pre-PR gate can deny it. discipline_nudge.py is advisory."""
    pre = json.loads(_EXAMPLES_SETTINGS.read_text())["hooks"]["PreToolUse"]
    wired = {
        re.search(r"/hooks/([a-z_]+\.py)", hook["command"]).group(1)
        for group in pre
        for hook in group["hooks"]
    }
    assert wired == {"discipline_nudge.py", "pre_pr_review.py"}


def test_pr_gate_blocks_when_it_times_out_or_fails():
    """Claude Code runs the tool call when a hook times out or fails, unless
    onFailure says otherwise. The hook must also outlast the reviewer, so a slow
    review ends with the reviewer's own message and log row."""
    pre = json.loads(_EXAMPLES_SETTINGS.read_text())["hooks"]["PreToolUse"]
    (gate,) = [h for g in pre for h in g["hooks"] if "pre_pr_review" in h["command"]]
    defaults = json.loads((_HOOKS_DIR / "lib" / "dd-defaults.json").read_text())

    assert gate["onFailure"] == "block"
    assert gate["timeout"] >= defaults["codex"]["pr_review_timeout_s"] + 60
