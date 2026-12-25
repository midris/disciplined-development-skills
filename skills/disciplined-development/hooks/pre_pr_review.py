#!/usr/bin/env python3
"""pre_pr_review.py — PreToolUse Bash gate: the only hard block.

One pattern finds ``gh pr create`` (or its alias ``gh pr new``):

- not in the command → allow (exit 0)
- at the start of the command → run ``external_review.py`` on the session's
  directory; any non-zero result blocks
- anywhere else → block, and ask for it as its own command

The last rule is what keeps this simple. After a ``cd``, or inside a wrapper,
the PR could come from a directory this hook can't know without parsing shell,
and reviewing the wrong repo would pass an unreviewed PR. It also catches
commands that only mention ``gh pr create``; the message says to reword those.

Accepted miss: flags between the words (``gh -R o/r pr create``) don't match,
so that form is not reviewed.

Claude Code blocks a PreToolUse call only on exit 2, so every block returns 2.
``DD_SKIP_PR_REVIEW=1`` in the launching shell bypasses the gate.
"""

from __future__ import annotations

import json
import os
import pathlib
import re
import subprocess
import sys

_HERE = pathlib.Path(__file__).resolve().parent
_BASE_DIR = _HERE.parent  # the dir containing the `hooks` package
if str(_BASE_DIR) not in sys.path:
    sys.path.insert(0, str(_BASE_DIR))

from hooks.lib import logging_setup  # noqa: E402

HOOK_NAME = "pre_pr_review"

_PR_CREATE = re.compile(r"\bgh\s+pr\s+(?:create|new)\b")

_NOT_STANDALONE = (
    "[pre-pr] BLOCKED: run `gh pr create` as its own command, from the repo "
    "the PR is for, so the right code gets reviewed. If this command only "
    "mentions `gh pr create`, reword the mention. A human can bypass the gate "
    "with DD_SKIP_PR_REVIEW=1 in the launching shell.\n"
)
_GATE_FAILED = (
    "[pre-pr] BLOCKED: the gate itself failed. A human can bypass it with "
    "DD_SKIP_PR_REVIEW=1 in the launching shell.\n"
)


def _external_review_script() -> str:
    """Path to the reviewer. Tests point ``DD_EXTERNAL_REVIEW_SCRIPT`` at a shim."""
    return os.environ.get("DD_EXTERNAL_REVIEW_SCRIPT") or str(
        _HERE / "external_review.py"
    )


def _read_payload() -> tuple[str, str]:
    """Return (command, cwd). An unreadable payload reads as no command: this
    hook sees every Bash call, so it must not block them all."""
    try:
        data = json.loads(sys.stdin.read())
        command = data["tool_input"]["command"]
        if isinstance(command, str):
            return command, data.get("cwd") or os.getcwd()
    except Exception:
        pass
    return "", ""


def _review(cwd: str, logger) -> int:
    logger.emit("delegate", cwd=cwd)
    result = subprocess.run(
        [sys.executable, _external_review_script(), "--cwd", cwd],
        capture_output=True,
        text=True,
    )
    out = (result.stdout or "") + (result.stderr or "")
    if result.returncode != 0:
        logger.emit("block", ext_exit=result.returncode)
        sys.stderr.write(out)  # stderr is what reaches the model on a block
        return 2
    sys.stdout.write(out)
    return 0


def main() -> int:
    logger = logging_setup.setup(HOOK_NAME)

    if os.environ.get("DD_SKIP_PR_REVIEW") == "1":
        logger.emit("skip", reason="env_bypass")
        return 0

    command, cwd = _read_payload()
    match = _PR_CREATE.search(command)
    if match is None:
        return 0

    try:
        if command[: match.start()].strip():
            logger.emit("block", reason="not_standalone")
            sys.stderr.write(_NOT_STANDALONE)
            return 2
        return _review(cwd, logger)
    except Exception:
        # An uncaught exception exits 1, which would let the PR through.
        try:
            sys.stderr.write(_GATE_FAILED)
        except Exception:
            pass
        return 2


if __name__ == "__main__":
    sys.exit(main())
