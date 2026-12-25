"""command_match — git-commit matchers for the post-commit nudges.

Public API:
  is_git_commit(command) -> bool
  commit_landed(command, tool_response) -> bool
"""

from __future__ import annotations

import re
import shlex

# ---- shared tokenizer -------------------------------------------------------

SEPARATORS = {"&&", "||", ";", "|"}
ENV_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
GIT_GLOBAL_FLAGS_WITH_VALUE = {
    "-C", "-c", "--git-dir", "--work-tree", "--namespace",
    "--exec-path", "--super-prefix",
}


def _normalize_newlines(s: str) -> str:
    """Convert unquoted newlines to `;` so multi-line Bash tool invocations
    split into separate command segments.

    Bash treats unquoted newlines as command separators. `shlex.shlex` with
    `whitespace_split=True` collapses them into whitespace and silently
    merges multi-line commands, which would let a `git commit` on a second
    line hide behind a leading `git add` segment.

    Walk the string with a quote-aware state machine. Inside `'...'`
    newlines are literal. Inside `"..."` newlines are literal except for
    `\\\n` line continuation (collapsed). Outside any quote, a
    backslash-newline is line continuation (collapsed); an unescaped
    newline becomes `;`.
    """
    out: list[str] = []
    in_single = False
    in_double = False
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if in_single:
            if c == "'":
                in_single = False
            out.append(c)
            i += 1
            continue
        if in_double:
            if c == "\\" and i + 1 < n and s[i + 1] == "\n":
                i += 2
                continue
            if c == '"':
                in_double = False
            out.append(c)
            i += 1
            continue
        if c == "'":
            in_single = True
            out.append(c)
            i += 1
            continue
        if c == '"':
            in_double = True
            out.append(c)
            i += 1
            continue
        if c == "\\" and i + 1 < n and s[i + 1] == "\n":
            i += 2
            continue
        if c == "\n":
            out.append(";")
            i += 1
            continue
        out.append(c)
        i += 1
    return "".join(out)


def tokenize(s: str) -> list[str] | None:
    """Shlex-tokenize. Returns tokens or None on failure (e.g. heredoc body)."""
    try:
        normalized = _normalize_newlines(s)
        lex = shlex.shlex(normalized, posix=True, punctuation_chars=True)
        lex.whitespace_split = True
        return list(lex)
    except Exception:
        return None


def split_segments(toks: list[str]) -> list[list[str]]:
    segments: list[list[str]] = []
    current: list[str] = []
    for tok in toks:
        if tok in SEPARATORS:
            if current:
                segments.append(current)
            current = []
        else:
            current.append(tok)
    if current:
        segments.append(current)
    return segments


def skip_env(toks: list[str]) -> int:
    k = 0
    while k < len(toks) and ENV_RE.match(toks[k]):
        k += 1
    return k


# ---- is-git-commit ----------------------------------------------------------


def _is_git_commit_seg(seg: list[str]) -> bool:
    """True iff this segment is a real `git commit`.

    Handles env-var prefixes (`FOO=1 git commit`) and git global
    flags (`-C`, `-c`, etc.). Rejects echo/grep wrappers,
    `git commit-tree`, and heredoc bodies (which fail to tokenize).

    Shell-wrapper segments (`bash -c 'git commit ...'`) return False —
    the surviving (advisory) consumers accept missing a wrapped commit;
    only the retired branch gate needed wrapper recursion.
    """
    i = skip_env(seg)
    if i >= len(seg) or seg[i] != "git":
        return False

    j = i + 1
    while j < len(seg):
        t = seg[j]
        if t in GIT_GLOBAL_FLAGS_WITH_VALUE:
            j += 2
        elif t.startswith("--") and "=" in t:
            j += 1
        elif t.startswith("-"):
            j += 1
        else:
            break
    return j < len(seg) and seg[j] == "commit"


def is_git_commit(command: str) -> bool:
    """True iff the command is a real `git commit` invocation
    (not recursing into shell wrappers)."""
    if not command:
        return False
    tokens = tokenize(command)
    if tokens is None:
        return False
    for seg in split_segments(tokens):
        if _is_git_commit_seg(seg):
            return True
    return False


# ---- commit-landed (from the deleted review_debt.py) ------------------------

# Git emits `[<branch> <short-sha>] <subject>` on every successful commit
# UNLESS `--quiet` / `-q` suppresses it. The PostToolUse cadence nudge
# needs a "did the commit actually land" gate.
_LANDED_MARKER_RE = re.compile(
    r"^\[[^\]\n]+\s[0-9a-fA-F]{4,}\]", re.MULTILINE,
)

# Word-boundary match for `--quiet` and `-q`. Symmetric form for both so
# the false-positive surface is identical.
_QUIET_RE = re.compile(r"(?<![\w-])(?:--quiet|-q)(?![\w-])")


def commit_landed(command: str, tool_response: dict | None) -> bool:
    """Return True iff the just-run Bash command landed a git commit.

    Two positive signals, in order:

    1. **Marker present.** Stdout contains the `[<branch> <short-sha>]`
       line git emits on every successful commit. Authoritative.
    2. **--quiet + exit 0.** `git commit --quiet` / `-q` is the only
       documented way to succeed without emitting the marker; for that
       case alone, exit_code=0 is the fallback positive signal.

    Everything else is False — failed commits and the whole dry-run flag
    family (`--dry-run` plus `--short`/`--porcelain`/`--long`, all of
    which imply `--dry-run`). No marker = nothing landed, so the
    marker-required gate rejects them naturally without flag enumeration.

    Advisory, not load-bearing: a missed nudge is recoverable on the next
    real commit. We trade narrow false negatives (stacked `-qm` — `_QUIET_RE`
    only matches `-q` as a standalone short flag, so the combined form reads
    as not-quiet and a marker-less quiet commit is missed; a quiet commit that
    FAILED but a trailing `; true` masked the exit code) and narrow false
    positives (a literal `--quiet` in a dry-run command's message text) for a
    small legible gate.

    Accepted even though both the post-commit verify reminder and the review
    cadence now ride this gate (2026-05-30): detecting `-q` inside a combined
    short-flag cluster correctly needs git short-flag arg-awareness (`-qm` is
    quiet+message but `-mq` is `-m "q"`), and a naive regex would trade the
    false-negative for a false-positive — the unbounded command-parsing
    precision the spec rejects (§"never police"). `-q` is rarely used by
    agents; the miss is recoverable and the pre-PR gate still catches.
    """
    if not isinstance(tool_response, dict):
        return False
    if _LANDED_MARKER_RE.search(tool_response.get("stdout") or ""):
        return True
    if not _QUIET_RE.search(command):
        return False
    return tool_response.get("exit_code") == 0
