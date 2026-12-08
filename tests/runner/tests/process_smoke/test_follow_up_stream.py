"""Real duplex stream with a local two-turn Claude surrogate."""
import json
import sys

from skilltest.follow_up import collect
from skilltest.providers import ProviderRequest, ProviderResult
from skilltest.runtime import ProcessRuntime


def test_refused_follow_up_preserves_first_answer_and_artifact(tmp_path):
    fixture = tmp_path / "workspace/fixture"
    fixture.mkdir(parents=True)
    program = tmp_path / "subject.py"
    program.write_text("""
import json, sys
from pathlib import Path
for turn, line in enumerate(sys.stdin):
    text = json.loads(line)["message"]["content"]
    answer = "original artifact" if turn == 0 else "diagnostic refused"
    Path("artifact").write_text(answer)
    print(json.dumps(dict(type="result", session_id="9eb09087-851c-466f-8e10-5875cbbfa33c",
                          subtype="success", is_error=bool(turn), result=answer)), flush=True)
""")
    runtime = ProcessRuntime(lambda message: None)
    request = ProviderRequest(fixture.parent, b"first prompt", tmp_path / "final.txt",
                              "claude", "surrogate", "low", follow_up=b"question")
    result = collect(request, runtime, [sys.executable, str(program)], ProviderResult("claude", False), 10)
    assert result.capture_error is None
    assert (fixture / "artifact").read_text() == "original artifact"
    assert (tmp_path / "final.txt").read_text() == "original artifact"
    assert b"diagnostic refused" not in result.stdout_bytes
    assert b"diagnostic refused" in (tmp_path / "follow-up/stdout.txt").read_bytes()
    assert json.loads((tmp_path / "follow-up/status.json").read_text())["status"] == "failed"


def test_claude_partial_notification_is_carried_to_next_turn(tmp_path):
    fixture = tmp_path / "workspace/fixture"
    fixture.mkdir(parents=True)
    program = tmp_path / "subject.py"
    program.write_text("""
import json, sys
sid = "9eb09087-851c-466f-8e10-5875cbbfa33c"
for turn, line in enumerate(sys.stdin):
    answer = json.dumps(dict(type="result", session_id=sid, subtype="success", is_error=False, result=str(turn))) + "\\n"
    if turn == 0:
        sys.stdout.write(answer + '{"type":"system",')
    else:
        sys.stdout.write('"subtype":"task_notification"}\\n' + answer)
    sys.stdout.flush()
""")
    runtime = ProcessRuntime(lambda message: None)
    request = ProviderRequest(fixture.parent, b"first", tmp_path / "final.txt", "claude", "fake", "low", follow_up=b"second")
    result = collect(request, runtime, [sys.executable, str(program)], ProviderResult("claude", False), 10)
    assert result.capture_error is None
    assert (tmp_path / "final.txt").read_text() == "0"
    assert json.loads((tmp_path / "follow-up/status.json").read_text())["status"] == "completed"
    assert (tmp_path / "follow-up/final.txt").read_text() == "1"
    assert b'task_notification' in (tmp_path / "follow-up/stdout.txt").read_bytes()


def test_claude_first_turn_failure_retains_real_exit_status(tmp_path):
    fixture = tmp_path / "workspace/fixture"
    fixture.mkdir(parents=True)
    program = tmp_path / "subject.py"
    program.write_text("import sys; sys.stdin.readline(); sys.exit(7)")
    runtime = ProcessRuntime(lambda message: None)
    request = ProviderRequest(fixture.parent, b"first", tmp_path / "final.txt", "claude", "fake", "low", follow_up=b"second")
    result = collect(request, runtime, [sys.executable, str(program)], ProviderResult("claude", False), 10)
    assert result.exit_code == 7
    assert result.capture_error is None
    assert result.invocation_count == 1
