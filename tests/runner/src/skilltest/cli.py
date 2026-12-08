"""The public interface for mechanical skill-test operations."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
from typing import Sequence

from skilltest.follow_up import DEFAULT_QUESTION, StudyDiagnostics
from skilltest.runner import run_once
from skilltest.worksheet import WorksheetInputError, WorksheetOutputError, write_worksheet


def main(arguments: Sequence[str] | None = None) -> int:
    """Dispatch one mechanical operation and return its exit code."""
    parser = argparse.ArgumentParser(prog="skilltest")
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run")
    run.add_argument("config", metavar="CONFIG")
    run.add_argument("--follow-up", nargs="?", action="append", const=True, metavar="FILE", help="collect the standard or supplied diagnostic in the same session; repeat for separate turns")
    run.add_argument("--discovery", metavar="SKILL", help="ask the two standard discovery questions before the decision diagnostic")
    run.add_argument("--decision", metavar="FILE", help="collect the study-specific decision diagnostic")
    worksheet = commands.add_parser("worksheet")
    worksheet.add_argument("scenario", metavar="SCENARIO")
    worksheet.add_argument("run_bundle", metavar="RUN_BUNDLE")
    worksheet.add_argument("--output", required=True, metavar="PATH")
    from skilltest.documents import configure, run as run_documents
    configure(commands.add_parser("docs"))
    parsed = parser.parse_args(arguments)
    if parsed.command == "docs":
        return run_documents(parsed)

    if parsed.command == "worksheet":
        try:
            written_path = write_worksheet(
                parsed.scenario, Path(parsed.run_bundle), Path(parsed.output)
            )
        except WorksheetInputError as error:
            print(f"skilltest: {error}", file=sys.stderr)
            return 2
        except WorksheetOutputError as error:
            print(f"skilltest: {error}", file=sys.stderr)
            return 1
        print(written_path)
        return 0

    if parsed.discovery and not parsed.decision:
        parser.error("--discovery requires --decision")
    if parsed.decision:
        if parsed.follow_up:
            parser.error("--decision and --follow-up cannot be combined")
        try:
            decision = Path(parsed.decision).read_bytes()
            if not decision.decode().strip():
                raise ValueError("empty decision prompt")
        except (OSError, ValueError) as error:
            parser.error(str(error))
        outcome = run_once(Path(parsed.config), follow_up=StudyDiagnostics(decision, parsed.discovery))
    elif parsed.follow_up:
        try:
            prompts = tuple(DEFAULT_QUESTION if item is True else Path(item).read_bytes() for item in parsed.follow_up)
            if any(not prompt.decode().strip() for prompt in prompts):
                raise ValueError("empty follow-up prompt")
        except (OSError, ValueError) as error:
            parser.error(str(error))
        outcome = run_once(Path(parsed.config), follow_up=prompts[0] if len(prompts) == 1 else prompts)
    else:
        outcome = run_once(Path(parsed.config))
    if outcome.diagnostic is not None:
        print(f"skilltest: {outcome.diagnostic}", file=sys.stderr)
    elif outcome.exit_code == 1:
        print("skilltest: run failed", file=sys.stderr)
    if outcome.run_dir is not None:
        print(outcome.run_dir.resolve())
    return outcome.exit_code
