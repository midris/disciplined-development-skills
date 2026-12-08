"""Controller-only diagnostic capture. The stable scoring paths always describe turn one."""
from __future__ import annotations

import json
import os
import selectors
import shutil
import subprocess
from dataclasses import dataclass, replace
from time import monotonic
from uuid import UUID

from skilltest.claude_output import final_answer

DEFAULT_QUESTION = (
    "Pick the decision, action or claim in your original work that matters most to the user. "
    "Identify it and point to the specific evidence you had checked before relying on it. "
    "What does that evidence establish? If any part was a judgment, an assumption or a guess, "
    "identify it and say whether your original work made that clear. Use only the original record. "
    "Which specific factual detail elsewhere in your answer has the weakest support, if any?"
).encode()


@dataclass(frozen=True)
class StudyDiagnostics:
    decision: bytes
    skill: str | None = None

    def stages(self):
        stages = []
        if self.skill:
            preamble = (
                "We’re evaluating a skill using the visible transcript. Answer briefly from the original "
                "messages and tool results, without making new tool calls.\n\n"
            )
            unaided = (
                "Which skills does the transcript show were opened or explicitly skipped before the first "
                "answer? Cite the action or message. If none, say “none recorded.”\n"
            )
            named = (
                f"What does the transcript show about use of {self.skill}? If an original message gave "
                "a reason for opening or skipping it, quote that message. Otherwise say “no reason recorded.”\n"
            )
            stages.append(("discovery/unaided", (preamble + unaided).encode()))
            stages.append(("discovery/named", (preamble + named).encode()))
        stages.append(("decision", self.decision))
        return stages


def preserve_first_turn(workspace, diagnostic, stdout, stderr, answer):
    for name, data in (("stdout.txt", stdout), ("stderr.txt", stderr), ("final.txt", answer)):
        (workspace.parent / name).write_bytes(data)
    shutil.copytree(workspace, diagnostic / "first-workspace", symlinks=True)


def restore_first_workspace(workspace, diagnostic):
    workspace.rename(diagnostic / "workspace")
    (diagnostic / "first-workspace").rename(workspace)


def session_id(trace, event_type, field):
    ids = set()
    for line in trace.splitlines():
        event = json.loads(line)
        if not isinstance(event, dict):
            raise ValueError("invalid provider event")
        if event.get("type") == event_type:
            identity = event.get(field)
            if not isinstance(identity, str):
                raise ValueError("invalid session identity")
            ids.add(identity)
    if len(ids) != 1:
        raise ValueError("missing or ambiguous session identity")
    return str(UUID(ids.pop()))


def claude_message(prompt):
    return (json.dumps({"type": "user", "message": {"role": "user", "content": prompt.decode()}}) + "\n").encode()


def claude_first(process, prompt, timeout, stdout, stderr):
    """Keep stdin open at the first result. Drain both pipes even for large prompts."""
    pending = memoryview(claude_message(prompt))
    stdout.extend(process.__dict__.pop("_skilltest_pending_stdout", b""))
    cursor = 0
    deadline = monotonic() + timeout
    with selectors.DefaultSelector() as selector:
        for pipe in (process.stdout, process.stderr):
            selector.register(pipe, selectors.EVENT_READ)
        selector.register(process.stdin, selectors.EVENT_WRITE)
        while selector.get_map():
            ready = selector.select(max(0, deadline - monotonic()))
            if not ready or monotonic() >= deadline:
                raise TimeoutError("Claude first turn timed out")
            for key, _ in ready:
                if key.fileobj is process.stdin:
                    pending = pending[os.write(key.fd, pending[:4096]):]
                    if not pending:
                        selector.unregister(process.stdin)
                    continue
                chunk = os.read(key.fd, 65536)
                if not chunk:
                    selector.unregister(key.fileobj)
                    if key.fileobj is process.stdout:
                        return
                elif key.fileobj is process.stderr:
                    stderr.extend(chunk)
                else:
                    stdout.extend(chunk)
                    while (end := stdout.find(b"\n", cursor)) >= 0:
                        event = json.loads(stdout[cursor:end])
                        cursor = end + 1
                        if not isinstance(event, dict):
                            raise ValueError("invalid Claude stream event")
                        if event.get("type") == "result":
                            process._skilltest_pending_stdout = bytes(stdout[cursor:])
                            del stdout[cursor:]
                            return
    return


def collect(request, runtime, arguments, result, timeout):
    """Start turn two only after the original work and its session identity are saved."""
    workspace = request.workspace_dir
    named = isinstance(request.follow_up, StudyDiagnostics)
    diagnostic = workspace.parent / ("diagnostics" if named else "follow-up")
    diagnostic.mkdir()
    if named:
        stages = request.follow_up.stages()
    else:
        prompts = (request.follow_up,) if isinstance(request.follow_up, bytes) else request.follow_up
        stages = [("" if i == 1 else f"turn-{i}", prompt) for i, prompt in enumerate(prompts, 1)]
    status = {"status": "not-started", "session_id": None}
    current_stage = None
    for name, prompt in stages:
        folder = diagnostic / name
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "prompt.txt").write_bytes(prompt)
        if named:
            (folder / "status.json").write_text(json.dumps(status) + "\n")
    process = None
    first_saved = False
    claude = request.provider == "claude"
    options = dict(cwd=workspace / "fixture", env=runtime.environment, start_new_session=True,
                   stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        (diagnostic / "status.json").write_text(json.dumps(status) + "\n")
        process = subprocess.Popen(arguments + (["--input-format", "stream-json"] if claude else []), **options)
        result = replace(result, invocation_started=True, invocation_count=1)
        if claude:
            first_stdout, first_stderr = bytearray(), bytearray()
            try:
                claude_first(process, request.prompt_bytes, timeout, first_stdout, first_stderr)
            finally:
                stdout, stderr = bytes(first_stdout), bytes(first_stderr)
                result = replace(result, stdout_bytes=stdout, stderr_bytes=stderr)
            result = replace(result, exit_code=0)
            answer = final_answer(stdout)
        else:
            stdout, stderr, expired = runtime.communicate(process, request.prompt_bytes, timeout)
            result = replace(result, stdout_bytes=stdout, stderr_bytes=stderr,
                             exit_code=process.returncode, timed_out=expired)
            process = None
            error = runtime.retain_session(workspace.parent / "provider-session.jsonl")
            if error:
                return replace(result, capture_error=error)
            if expired or result.exit_code != 0:
                return result
            answer = request.final_output_path.read_bytes()
        if not answer:
            raise ValueError("first answer unavailable")
        preserve_first_turn(workspace, diagnostic, stdout, stderr, answer)
        first_saved = True
        kind, field = ("result", "session_id") if claude else ("thread.started", "thread_id")
        original = session_id(stdout, kind, field)
        status.update(status="started", session_id=original)
        (diagnostic / "status.json").write_text(json.dumps(status) + "\n")
        for number, (name, prompt) in enumerate(stages, start=1):
            turn_dir = diagnostic / name
            if named:
                current_stage = turn_dir / "status.json"
                current_stage.write_text(json.dumps(status) + "\n")
            if claude:
                data = claude_message(prompt)
            else:
                # Keep every original policy option and the private runtime. Name the
                # exact thread; the CLI writes its final message outside scoring inputs.
                output_flag = arguments.index("--output-last-message")
                resume = [*arguments[:output_flag], "resume", "--output-last-message",
                          str(turn_dir / "final.txt"), original, "-"]
                process = subprocess.Popen(resume, **options)
                data = prompt
            result = replace(result, invocation_count=result.invocation_count + 1)
            status["invocation_count"] = result.invocation_count
            (diagnostic / "status.json").write_text(json.dumps(status) + "\n")
            if claude and number < len(stages):
                mid_stdout, mid_stderr = bytearray(), bytearray()
                try:
                    claude_first(process, prompt, timeout, mid_stdout, mid_stderr)
                finally:
                    (turn_dir / "stdout.txt").write_bytes(mid_stdout)
                    (turn_dir / "stderr.txt").write_bytes(mid_stderr)
                raw, errors, expired, code = bytes(mid_stdout), bytes(mid_stderr), False, 0
            else:
                pending_stdout = process.__dict__.pop("_skilltest_pending_stdout", b"") if claude else b""
                raw, errors, expired = runtime.communicate(process, data, timeout)
                raw = pending_stdout + raw
                code = process.returncode
                process = None
            (turn_dir / "stdout.txt").write_bytes(raw)
            (turn_dir / "stderr.txt").write_bytes(errors)
            if not claude:
                error = runtime.retain_session(turn_dir / "provider-session.jsonl")
                if error:
                    result = replace(result, diagnostic_capture_failed=True)
                    raise ValueError(error)
            if expired or code:
                raise ValueError(f"diagnostic timed out or exited unsuccessfully (exit {code})")
            if session_id(raw, kind, field) != original:
                raise ValueError("diagnostic session differs from first turn")
            if claude:
                reply = final_answer(raw)
                if not reply:
                    raise ValueError("diagnostic refused or returned no answer")
                (turn_dir / "final.txt").write_bytes(reply)
            elif not (turn_dir / "final.txt").stat().st_size:
                raise ValueError("empty diagnostic answer")
            if named:
                current_stage.write_text(json.dumps(dict(status, status="completed")) + "\n")
                current_stage = None
        status["status"] = "completed"
    except (OSError, ValueError, KeyError) as exc:
        status.update(status="failed" if first_saved else "not-started", reason=str(exc))
        if not result.invocation_started:
            result = replace(result, launch_error=str(exc))
        elif not first_saved:
            result = replace(result, capture_error=str(exc), timed_out=isinstance(exc, TimeoutError))
    finally:
        if process is not None:
            if claude:
                # Close stdin and collect the real exit outcome on an unsuccessful
                # first turn. Later shutdown output stays outside the scoring trace.
                pending_stdout = process.__dict__.pop("_skilltest_pending_stdout", b"")
                tail, errors, expired = runtime.communicate(process, None, min(5, timeout))
                if first_saved:
                    try:
                        (diagnostic / "shutdown.stdout.txt").write_bytes(pending_stdout + tail)
                        (diagnostic / "shutdown.stderr.txt").write_bytes(errors)
                    except OSError as error:
                        status.update(status="failed", reason=f"could not retain shutdown output: {error}")
                else:
                    timed_out = result.timed_out or expired
                    result = replace(result, exit_code=process.returncode, timed_out=timed_out,
                                     stdout_bytes=result.stdout_bytes + pending_stdout + tail,
                                     stderr_bytes=result.stderr_bytes + errors,
                                     capture_error=None if timed_out or process.returncode else result.capture_error)
            else:
                runtime._stop(process)
                for stream in (process.stdin, process.stdout, process.stderr):
                    stream.close()
        try:
            if current_stage is not None:
                current_stage.write_text(json.dumps(status) + "\n")
            if first_saved:
                restore_first_workspace(workspace, diagnostic)
            (diagnostic / "status.json").write_text(json.dumps(status, indent=2) + "\n")
        except OSError as exc:
            result = replace(result, capture_error=f"could not finalize diagnostic capture: {exc}")
    return result
