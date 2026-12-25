"""Tests for hooks/external_review.py — whole-repo verdict-driven fail-closed gate.

Harness uses the same pattern as test_log_review.py (codex shim + argv recording,
DD_LOG_DIR, and a temp git repo).  The shim is a fake ``codex``
binary that:
  - records its argv (one token per line) to ``$DD_REVIEW_ARGV_LOG``,
  - writes a canned last-message to the file passed after ``-o``,
  - exits with ``$DD_REVIEW_STUB_EXIT`` (default 0).

``DD_CODEX_BIN`` points the gate at the shim; ``DD_LOG_DIR`` isolates
``reviews.jsonl`` into a per-test temp dir.

Scenarios:
  T1  clean PASS → exit 0, one PASS row, checkpoint == HEAD, edits reset
  T2  [P1] finding + BLOCK → non-zero, BLOCK row, no reset / no checkpoint
  T3  no verdict line → non-zero, ERROR row reason=no_verdict
  T4  DD_CODEX_BIN points at nonexistent → non-zero, ERROR reason=cli_missing
  T5  shim times out (inject tiny timeout via DD_REVIEW_TIMEOUT override) →
        non-zero, ERROR reason=timeout
  T6  empty last-message file → non-zero, ERROR reason=empty_output
  T7  built prompt points at the skill and asks codex to find the plan
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

GATE = Path(__file__).resolve().parent.parent / "external_review.py"
_BASE_DIR = Path(__file__).resolve().parents[2]  # dir containing the `hooks` package

# Shipped defaults with the new review.{reviewer,model,effort} keys.
DEFAULTS = {
    "branch_convention": {"trunk_branches": ["master", "main"]},
    "review": {
        "prompt_path": ".claude/skills/adversarial-review/SKILL.md",
        "reviewer": "codex",
        "model": "gpt-5.6-terra",
        "effort": "medium",
    },
    "codex": {"pr_review_timeout_s": 30},
    "logging": {"enabled": True, "dir": None},
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _init_repo(tmp_path: Path) -> Path:
    """Create a minimal git repo on branch feature/x with one commit."""
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", "-b", "feature/x", str(repo)], check=True)
    subprocess.run(["git", "-C", str(repo), "config", "user.email", "t@t"], check=True)
    subprocess.run(["git", "-C", str(repo), "config", "user.name", "T"], check=True)
    (repo / "f.txt").write_text("hello\n")
    subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-qm", "c1"], check=True)
    return repo


def _head_sha(repo: Path) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "HEAD"],
        capture_output=True, text=True, check=True,
    ).stdout.strip()


def _make_shim(binroot: Path) -> None:
    """Write a fake ``codex`` binary.

    The shim:
      1. Records its argv (one token per line) to ``$DD_REVIEW_ARGV_LOG`` when set.
      2. Finds the ``-o <path>`` argument and writes ``$DD_REVIEW_STUB_STDOUT``
         (default ``DD-VERDICT: PASS``) to that file.
      3. Exits with ``$DD_REVIEW_STUB_EXIT`` (default 0).
    """
    binroot.mkdir(parents=True, exist_ok=True)
    shim = binroot / "codex"
    shim.write_text(
        "#!/bin/sh\n"
        # Record argv
        'if [ -n "${DD_REVIEW_ARGV_LOG:-}" ]; then\n'
        '  printf \'%s\\n\' "$@" > "$DD_REVIEW_ARGV_LOG"\n'
        "fi\n"
        # Find -o <path> and write the stub last-message to it.
        # Walk argv tokens; when we see "-o", the next token is the output file.
        "found_o=0\n"
        "output_file=''\n"
        "for arg in \"$@\"; do\n"
        "  if [ \"$found_o\" = '1' ]; then\n"
        "    output_file=\"$arg\"\n"
        "    found_o=0\n"
        "  fi\n"
        "  if [ \"$arg\" = '-o' ]; then\n"
        "    found_o=1\n"
        "  fi\n"
        "done\n"
        'stub="${DD_REVIEW_STUB_STDOUT:-DD-VERDICT: PASS}"\n'
        "if [ -n \"$output_file\" ]; then\n"
        '  printf \'%s\' "$stub" > "$output_file"\n'
        "fi\n"
        'exit "${DD_REVIEW_STUB_EXIT:-0}"\n'
    )
    shim.chmod(0o755)


def _base_env(tmp_path: Path, defaults_path: Path, binroot: Path, log_dir: Path) -> dict:
    """Return base environment for running external_review.py as a subprocess."""
    env = {
        **os.environ,
        "DD_DEFAULTS": str(defaults_path),
        "DD_CONFIG": "",
        "DD_LOG_DIR": str(log_dir),
        "DD_CODEX_BIN": str(binroot / "codex"),
        "PYTHONPATH": str(_BASE_DIR),
        "GIT_CONFIG_GLOBAL": "/dev/null",
        "GIT_AUTHOR_NAME": "Test",
        "GIT_AUTHOR_EMAIL": "t@t",
        "GIT_COMMITTER_NAME": "Test",
        "GIT_COMMITTER_EMAIL": "t@t",
    }
    # Strip any inherited stub knobs.
    for k in ("DD_REVIEW_STUB_STDOUT", "DD_REVIEW_STUB_EXIT", "DD_REVIEW_ARGV_LOG",
              "DD_REVIEW_TIMEOUT"):
        env.pop(k, None)
    return env


def _run(env: dict, repo: Path,
         stub_stdout: str = "DD-VERDICT: PASS",
         stub_exit: int = 0,
         extra: dict | None = None) -> subprocess.CompletedProcess:
    full = {**env,
            "DD_REVIEW_STUB_STDOUT": stub_stdout,
            "DD_REVIEW_STUB_EXIT": str(stub_exit)}
    if extra:
        full.update(extra)
    return subprocess.run(
        [sys.executable, str(GATE), "--cwd", str(repo)],
        capture_output=True, text=True, env=full,
    )


def _argv_log(env: dict, repo: Path, tmp_path: Path,
              stub_stdout: str = "DD-VERDICT: PASS",
              stub_exit: int = 0) -> tuple[subprocess.CompletedProcess, list[str]]:
    log = tmp_path / "argv.log"
    e = {**env,
         "DD_REVIEW_ARGV_LOG": str(log),
         "DD_REVIEW_STUB_STDOUT": stub_stdout,
         "DD_REVIEW_STUB_EXIT": str(stub_exit)}
    proc = subprocess.run(
        [sys.executable, str(GATE), "--cwd", str(repo)],
        capture_output=True, text=True, env=e,
    )
    argv = log.read_text().splitlines() if log.exists() else []
    return proc, argv


def _rows(log_dir: Path) -> list[dict]:
    path = log_dir / "reviews.jsonl"
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


# Per-branch state helpers (branch is feature/x → slug feature_x).
def _state_dir(repo: Path) -> Path:
    return repo / ".claude" / ".dd-state" / "feature_x"


def _edits_count(repo: Path) -> int:
    f = _state_dir(repo) / "edits.count"
    return int(f.read_text().strip()) if f.exists() else 0


def _checkpoint(repo: Path) -> str | None:
    f = _state_dir(repo) / "review.checkpoint"
    return f.read_text().strip() if f.exists() else None


def _seed_edits(repo: Path, count: int, base_dir: Path) -> None:
    """Seed an unreviewed-edit count via the live state module."""
    env = dict(os.environ)
    env["PYTHONPATH"] = str(base_dir) + os.pathsep + env.get("PYTHONPATH", "")
    subprocess.run(
        [sys.executable, "-c",
         "from hooks.lib import state\n"
         "import sys\n"
         "repo, n = sys.argv[1], int(sys.argv[2])\n"
         "[state.bump(repo, 'feature/x', 'edits') for _ in range(n)]\n",
         str(repo), str(count)],
        env=env, check=True,
    )


# ---------------------------------------------------------------------------
# Fixture
# ---------------------------------------------------------------------------


import pytest


@pytest.fixture
def gate_env(tmp_path):
    """Return (env, repo, log_dir) with a feature repo + codex shim + isolated log dir."""
    defaults_path = tmp_path / "defaults.json"
    defaults_path.write_text(json.dumps(DEFAULTS))

    binroot = tmp_path / "bin"
    _make_shim(binroot)

    log_dir = tmp_path / "logs"

    repo = _init_repo(tmp_path)

    # Create the review skill file that the prompt pointer references.
    skill_dir = repo / ".claude" / "skills" / "adversarial-review"
    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text("# Adversarial review\nReview the repo.\n")

    # A plan file the prompt must not single out (see T7).
    plans_dir = repo / "plans"
    plans_dir.mkdir()
    plan_file = plans_dir / "2026-06-01-test-plan.md"
    plan_file.write_text("# Test plan\n- [ ] task A\n")

    env = _base_env(tmp_path, defaults_path, binroot, log_dir)
    return env, repo, log_dir


# ---------------------------------------------------------------------------
# Config follows --cwd
# ---------------------------------------------------------------------------


def test_target_repo_config_wins_over_invoking_project_config(gate_env, tmp_path):
    """`--cwd` picks the repo under review, so that repo's dd-config.json must win.

    Otherwise the target is reviewed using the invoking project's model, effort,
    timeout, and prompt_path — and that prompt_path may not resolve in the
    target at all. The fixture repo already carries `.claude/` (skill + plan);
    only the config file is added here.
    """
    env, repo, _log_dir = gate_env
    (repo / ".claude" / "dd-config.json").write_text(
        json.dumps({"review": {"model": "target-model"}}), encoding="utf-8"
    )
    # A different project does the invoking, with a conflicting override.
    invoking = tmp_path / "invoking"
    (invoking / ".claude").mkdir(parents=True)
    (invoking / ".claude" / "dd-config.json").write_text(
        json.dumps({"review": {"model": "invoking-model"}}), encoding="utf-8"
    )

    _proc, argv = _argv_log({**env, "CLAUDE_PROJECT_DIR": str(invoking)}, repo, tmp_path)

    assert "target-model" in argv, f"target repo's model override ignored; argv={argv}"
    assert "invoking-model" not in argv


# ---------------------------------------------------------------------------
# T1 — clean PASS
# ---------------------------------------------------------------------------


def test_pass_verdict_exits_zero_logs_pass_stamps_state(gate_env, tmp_path):
    """Clean run: exit 0, one PASS row, review.checkpoint == HEAD, edits reset.

    This is the primary happy-path contract for the fail-closed gate.
    """
    env, repo, log_dir = gate_env
    _seed_edits(repo, 3, _BASE_DIR)

    proc = _run(env, repo, stub_stdout="No findings.\nDD-VERDICT: PASS")

    assert proc.returncode == 0, proc.stderr
    rows = _rows(log_dir)
    assert len(rows) == 1
    row = rows[0]
    assert row["decision"] == "PASS"
    assert row["source"] == "external-gate"
    assert row["trigger"] == "gate:pre-pr"
    assert row["reviewer"] == "codex"
    # State reset: edits cleared AND checkpoint stamped.
    assert _edits_count(repo) == 0
    assert _checkpoint(repo) == _head_sha(repo)


# ---------------------------------------------------------------------------
# T2 — BLOCK verdict
# ---------------------------------------------------------------------------


def test_block_verdict_exits_nonzero_logs_block_no_state_change(gate_env, tmp_path):
    """P1 finding + BLOCK verdict: non-zero exit, BLOCK row, no state changes.

    Verifies the fail-closed contract: a BLOCK never resets counters or stamps
    the checkpoint.
    """
    env, repo, log_dir = gate_env
    _seed_edits(repo, 2, _BASE_DIR)

    proc = _run(env, repo,
                stub_stdout="- [P1] hooks/foo.py:10: bad thing\nDD-VERDICT: BLOCK")

    assert proc.returncode != 0
    rows = _rows(log_dir)
    assert len(rows) == 1
    assert rows[0]["decision"] == "BLOCK"
    assert rows[0]["p1"] == 1
    # No state change on BLOCK.
    assert _edits_count(repo) == 2
    assert _checkpoint(repo) is None


# ---------------------------------------------------------------------------
# T3 — no verdict line
# ---------------------------------------------------------------------------


def test_no_verdict_line_exits_nonzero_logs_error_no_verdict(gate_env):
    """Output with no DD-VERDICT line → ERROR row with reason=no_verdict, non-zero exit."""
    env, repo, log_dir = gate_env

    proc = _run(env, repo, stub_stdout="Some output but no verdict line here.")

    assert proc.returncode != 0
    rows = _rows(log_dir)
    assert len(rows) == 1
    assert rows[0]["decision"] == "ERROR"
    assert rows[0].get("reason") == "no_verdict"


# ---------------------------------------------------------------------------
# T4 — codex binary missing
# ---------------------------------------------------------------------------


def test_missing_codex_binary_exits_nonzero_logs_error_cli_missing(gate_env, tmp_path):
    """DD_CODEX_BIN points at a nonexistent path → ERROR reason=cli_missing."""
    env, repo, log_dir = gate_env
    env = {**env, "DD_CODEX_BIN": str(tmp_path / "no_such_codex")}

    proc = _run(env, repo)

    assert proc.returncode != 0
    rows = _rows(log_dir)
    assert len(rows) == 1
    assert rows[0]["decision"] == "ERROR"
    assert rows[0].get("reason") == "cli_missing"


# ---------------------------------------------------------------------------
# T5 — timeout
# ---------------------------------------------------------------------------


def test_timeout_exits_nonzero_logs_error_timeout(gate_env, tmp_path):
    """Codex shim that sleeps past a tiny injected timeout → ERROR reason=timeout.

    We override DD_REVIEW_TIMEOUT (the documented consumer override; seconds as
    float/int) so the gate uses a sub-second budget; the shim sleeps longer.
    """
    env, repo, log_dir = gate_env

    # Replace the shim with one that sleeps.
    sleeping_shim = tmp_path / "bin2" / "codex"
    sleeping_shim.parent.mkdir()
    sleeping_shim.write_text(
        "#!/bin/sh\n"
        # Write nothing to -o (gate must handle missing file gracefully too).
        "sleep 10\n"
        'exit 0\n'
    )
    sleeping_shim.chmod(0o755)
    env = {**env, "DD_CODEX_BIN": str(sleeping_shim), "DD_REVIEW_TIMEOUT": "0.2"}

    proc = subprocess.run(
        [sys.executable, str(GATE), "--cwd", str(repo)],
        capture_output=True, text=True, env=env,
        timeout=15,  # safety net — test itself must not hang
    )

    assert proc.returncode != 0
    rows = _rows(log_dir)
    assert len(rows) == 1
    assert rows[0]["decision"] == "ERROR"
    assert rows[0].get("reason") == "timeout"


# ---------------------------------------------------------------------------
# T6 — empty last-message file
# ---------------------------------------------------------------------------


def test_empty_last_message_exits_nonzero_logs_error_empty_output(gate_env, tmp_path):
    """Shim that writes an empty string to -o → ERROR reason=empty_output."""
    env, repo, log_dir = gate_env

    # Shim that writes nothing (empty) to the -o file.
    empty_shim = tmp_path / "bin3" / "codex"
    empty_shim.parent.mkdir()
    empty_shim.write_text(
        "#!/bin/sh\n"
        "found_o=0\n"
        "output_file=''\n"
        "for arg in \"$@\"; do\n"
        "  if [ \"$found_o\" = '1' ]; then\n"
        "    output_file=\"$arg\"\n"
        "    found_o=0\n"
        "  fi\n"
        "  if [ \"$arg\" = '-o' ]; then\n"
        "    found_o=1\n"
        "  fi\n"
        "done\n"
        # Write empty content
        "if [ -n \"$output_file\" ]; then\n"
        "  printf '' > \"$output_file\"\n"
        "fi\n"
        "exit 0\n"
    )
    empty_shim.chmod(0o755)
    env = {**env, "DD_CODEX_BIN": str(empty_shim)}

    proc = _run(env, repo)

    assert proc.returncode != 0
    rows = _rows(log_dir)
    assert len(rows) == 1
    assert rows[0]["decision"] == "ERROR"
    assert rows[0].get("reason") == "empty_output"


# ---------------------------------------------------------------------------
# T7 — prompt points at the skill and asks codex to find the plan
# ---------------------------------------------------------------------------


def test_prompt_points_at_the_skill_and_asks_the_reviewer_to_find_the_plan(
    gate_env, tmp_path
):
    """The hook never guesses a plan. gate_env seeds one under plans/, and the
    prompt must not name it."""
    env, repo, _log_dir = gate_env

    _proc, argv = _argv_log(env, repo, tmp_path)
    prompt = "\n".join(argv)

    assert ".claude/skills/adversarial-review/SKILL.md" in prompt
    assert "plan files changed on this branch" in prompt
    assert "If no plan applies" in prompt
    assert "2026-06-01-test-plan.md" not in prompt
    assert "opened with this command" not in prompt  # only with --pr-command


def test_pr_command_is_shown_to_the_reviewer(gate_env, tmp_path):
    """Codex judges whether --head / --repo match the checkout; the hook doesn't
    parse them."""
    env, repo, _log_dir = gate_env
    log = tmp_path / "argv.log"

    proc = subprocess.run(
        [sys.executable, str(GATE), "--cwd", str(repo),
         "--pr-command", "gh pr create --head other/branch"],
        capture_output=True, text=True,
        env={**env, "DD_REVIEW_ARGV_LOG": str(log),
             "DD_REVIEW_STUB_STDOUT": "DD-VERDICT: PASS", "DD_REVIEW_STUB_EXIT": "0"},
    )

    assert proc.returncode == 0, proc.stderr
    prompt = log.read_text()
    assert "opened with this command" in prompt
    assert "gh pr create --head other/branch" in prompt


def test_block_prints_the_findings(gate_env):
    """The agent has to see what to fix, not only that something is wrong."""
    env, repo, _log_dir = gate_env
    proc = _run(env, repo,
                stub_stdout="- [P1] hooks/foo.py:10: bad thing\nDD-VERDICT: BLOCK")
    assert proc.returncode != 0
    assert "hooks/foo.py:10: bad thing" in proc.stderr


# ---------------------------------------------------------------------------
# T8 — abnormal codex exit (non-zero exit code) must fail closed
# ---------------------------------------------------------------------------


def test_nonzero_codex_exit_fails_closed_even_with_pass_verdict(gate_env, tmp_path):
    """codex exits non-zero but wrote ``DD-VERDICT: PASS`` → fail closed (D3).

    ``Runner.run()`` returns ``exit_reason='ok'`` for any process that spawned and
    completed, REGARDLESS of its exit code.  A non-zero codex exit means the
    reviewer errored (auth failure, partial run, outage), so its last-message
    verdict cannot be trusted: the gate must log ERROR/outage and block — never
    stamp state — even though a PASS line sits in the ``-o`` file.
    """
    env, repo, log_dir = gate_env
    _seed_edits(repo, 2, _BASE_DIR)

    proc = _run(env, repo, stub_stdout="No findings.\nDD-VERDICT: PASS", stub_exit=1)

    assert proc.returncode != 0, proc.stdout + proc.stderr
    rows = _rows(log_dir)
    assert len(rows) == 1
    assert rows[0]["decision"] == "ERROR"
    assert rows[0].get("reason") == "outage"
    # The PASS verdict in the -o file must NOT have stamped state.
    assert _edits_count(repo) == 2
    assert _checkpoint(repo) is None


# ---------------------------------------------------------------------------
# T9 — DD_REVIEW_TIMEOUT (the documented consumer override) is honored
# ---------------------------------------------------------------------------


def test_resolve_timeout_honors_dd_review_timeout(monkeypatch):
    """The gate reads the documented `DD_REVIEW_TIMEOUT` consumer override
    (dd-config.md), not a test-only var — a positive value wins over config."""
    import external_review
    monkeypatch.setenv("DD_REVIEW_TIMEOUT", "42")
    assert external_review._resolve_timeout() == 42.0


def test_resolve_timeout_rejects_nonpositive_dd_review_timeout(monkeypatch):
    """`DD_REVIEW_TIMEOUT=0` must not make Popen.wait(timeout=0) fire instantly;
    a value <= 0 (or unparseable) is rejected and falls through to config/default
    (matches the old engine contract)."""
    import external_review
    monkeypatch.setenv("DD_REVIEW_TIMEOUT", "0")
    assert external_review._resolve_timeout() > 0
    monkeypatch.setenv("DD_REVIEW_TIMEOUT", "not-a-number")
    assert external_review._resolve_timeout() > 0


def test_pass_reset_lands_on_repo_root_from_subdir_cwd(gate_env, tmp_path):
    """A --cwd inside a subdir keys the PASS reset-fold on the git top-level.

    Same bug as log_review: external_review used ``repo = cwd_override or
    cwd()`` with no top-level resolution, so a subdir --cwd wrote a stray
    ``<subdir>/.claude/.dd-state`` and its reset-fold missed the counter the
    cadence hooks track at the repo root. Fix: resolve state.repo_root first.
    """
    env, repo, log_dir = gate_env
    sub = repo / "swift" / "Steno"
    sub.mkdir(parents=True)
    _seed_edits(repo, 3, _BASE_DIR)

    full = {**env,
            "DD_REVIEW_STUB_STDOUT": "No findings.\nDD-VERDICT: PASS",
            "DD_REVIEW_STUB_EXIT": "0"}
    proc = subprocess.run(
        [sys.executable, str(GATE), "--cwd", str(sub)],
        capture_output=True, text=True, env=full,
    )

    assert proc.returncode == 0, proc.stderr
    assert _rows(log_dir)[0]["decision"] == "PASS"
    assert _edits_count(repo) == 0                       # repo-root counter reset
    assert _checkpoint(repo) == _head_sha(repo)
    assert not (sub / ".claude" / ".dd-state").exists()  # no stray state dir


# ---------------------------------------------------------------------------
# Advisory paths (pr_review.advisory_paths) — mirror findings downgrade to P3
# ---------------------------------------------------------------------------


def _set_advisory_config(repo: Path) -> None:
    (repo / ".claude" / "dd-config.json").write_text(
        json.dumps({"pr_review": {"advisory_paths": ["design/**"]}}),
        encoding="utf-8",
    )


def test_advisory_only_block_downgrades_to_pass(gate_env, tmp_path):
    """BLOCK whose P0-P2 findings all sit in advisory paths → P3 downgrade, gate opens.

    The row logs PASS with reason=advisory_only and the downgraded tier counts;
    state resets like any clean pass; the downgraded findings surface on stdout
    so they stay visible and fixable.
    """
    env, repo, log_dir = gate_env
    _set_advisory_config(repo)
    _seed_edits(repo, 2, _BASE_DIR)

    proc = _run(env, repo,
                stub_stdout="- [P2] design/components/x.jsx:5: mirror defect\nDD-VERDICT: BLOCK")

    assert proc.returncode == 0, proc.stderr
    rows = _rows(log_dir)
    assert len(rows) == 1
    row = rows[0]
    assert row["decision"] == "PASS"
    assert row["reason"] == "advisory_only"
    assert row["p3"] == 1
    assert row["p2"] == 0
    assert "advisory path; was P2" in proc.stdout
    assert _edits_count(repo) == 0
    assert _checkpoint(repo) == _head_sha(repo)


def test_mixed_block_stays_blocked_with_downgraded_log(gate_env, tmp_path):
    """A repo-owned P1 beside an advisory P2 still blocks; the log shows the split."""
    env, repo, log_dir = gate_env
    _set_advisory_config(repo)
    _seed_edits(repo, 2, _BASE_DIR)

    proc = _run(env, repo,
                stub_stdout=("- [P2] design/a.jsx:1: mirror defect\n"
                             "- [P1] hooks/foo.py:3: repo defect\n"
                             "DD-VERDICT: BLOCK"))

    assert proc.returncode != 0
    rows = _rows(log_dir)
    assert len(rows) == 1
    row = rows[0]
    assert row["decision"] == "BLOCK"
    assert row["p1"] == 1
    assert row["p3"] == 1
    assert row["p2"] == 0
    # No state change on BLOCK.
    assert _edits_count(repo) == 2
    assert _checkpoint(repo) is None


def test_block_without_parseable_findings_stays_blocked(gate_env, tmp_path):
    """BLOCK with no parseable findings cannot be downgraded (fail closed)."""
    env, repo, log_dir = gate_env
    _set_advisory_config(repo)

    proc = _run(env, repo, stub_stdout="Something is wrong.\nDD-VERDICT: BLOCK")

    assert proc.returncode != 0
    assert _rows(log_dir)[0]["decision"] == "BLOCK"


def test_advisory_finding_without_config_still_blocks(gate_env, tmp_path):
    """No pr_review.advisory_paths configured → behavior unchanged, gate blocks."""
    env, repo, log_dir = gate_env

    proc = _run(env, repo,
                stub_stdout="- [P2] design/components/x.jsx:5: mirror defect\nDD-VERDICT: BLOCK")

    assert proc.returncode != 0
    assert _rows(log_dir)[0]["decision"] == "BLOCK"
