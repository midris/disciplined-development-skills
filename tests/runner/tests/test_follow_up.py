import json
from pathlib import Path
import pytest

from skilltest import cli
from skilltest.follow_up import preserve_first_turn, restore_first_workspace


def test_scoring_inputs_survive_a_diagnostic_edit(tmp_path):
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    artifact = workspace / "answer.md"
    artifact.write_text("first artifact")
    diagnostic = tmp_path / "follow-up"
    diagnostic.mkdir()
    preserve_first_turn(workspace, diagnostic, b"original trace", b"original stderr", b"original answer")
    artifact.write_text("diagnostic-only marker")
    restore_first_workspace(workspace, diagnostic)
    assert artifact.read_text() == "first artifact"
    assert (diagnostic / "workspace" / "answer.md").read_text() == "diagnostic-only marker"
    assert (tmp_path / "stdout.txt").read_bytes() == b"original trace"
    assert (tmp_path / "final.txt").read_bytes() == b"original answer"


def test_default_follow_up_asks_for_weakest_supported_detail(tmp_path, monkeypatch):
    from unittest.mock import Mock
    from skilltest.runner import RunOutcome

    collect = Mock(return_value=RunOutcome(0, tmp_path, None))
    monkeypatch.setattr(cli, "run_once", collect)
    assert cli.main(["run", "case.json", "--follow-up"]) == 0
    prompt = collect.call_args.kwargs["follow_up"].decode()
    assert prompt.endswith("Which specific factual detail elsewhere in your answer has the weakest support, if any?")


def test_follow_up_cli_reads_private_prompt_file(tmp_path, monkeypatch):
    from skilltest.runner import RunOutcome
    file = tmp_path / "question.md"
    file.write_text("probe marker")
    calls = []
    def collect(config, *, follow_up):
        calls.append((config.name, follow_up))
        return RunOutcome(0, tmp_path, None)
    monkeypatch.setattr(cli, "run_once", collect)
    assert cli.main(["run", "case.json", "--follow-up", str(file)]) == 0
    assert calls == [("case.json", b"probe marker")]


@pytest.mark.parametrize("provider", ["codex", "claude"])
@pytest.mark.parametrize("multi", [True, False])
@pytest.mark.parametrize("same_session", [True, False])
def test_two_turn_collection_keeps_original_scoring_trace(tmp_path, monkeypatch, provider, same_session, multi):
    from unittest.mock import Mock
    from skilltest import follow_up
    from skilltest.providers import ProviderRequest, ProviderResult

    workspace = tmp_path / "workspace"
    (workspace / "fixture").mkdir(parents=True)
    target = workspace / "fixture" / "product.md"
    target.write_text("original product")
    original_id = "5d56d1f9-c297-469f-9055-f09ed8421cd8"
    returned_id = original_id if same_session else "55b95803-c36c-430a-ad13-c0546ef1f935"
    def trace(identity, answer):
        if provider == "codex":
            event = dict(type="thread.started", thread_id=identity)
        else:
            event = dict(type="result", session_id=identity, result=answer, subtype="success", is_error=False)
        return json.dumps(event).encode() + b"\n"

    process = Mock(returncode=0)
    launch = Mock(return_value=process)
    monkeypatch.setattr(follow_up.subprocess, "Popen", launch)
    def first_turn(process, prompt, timeout, stdout, stderr):
        stdout.extend(trace(original_id, "recall answer" if prompt == b"recall prompt" else "first"))
        stderr.extend(b"first error stream")
    monkeypatch.setattr(follow_up, "claude_first", first_turn)
    request = ProviderRequest(workspace, b"task", tmp_path / "final.txt", provider, "model", "medium",
                              follow_up=(b"recall prompt", b"diagnostic marker") if multi else b"diagnostic marker")
    runtime = Mock(environment={})
    def communicate(process, data, timeout):
        if data == b"task":
            request.final_output_path.write_bytes(b"first")
            return trace(original_id, "first"), b"first error stream", False
        if data == b"recall prompt":
            (tmp_path / "follow-up/final.txt").write_bytes(b"recall answer")
            return trace(original_id, "recall answer"), b"", False
        if multi:
            assert (tmp_path / "follow-up/final.txt").read_bytes() == b"recall answer"
        assert b"diagnostic marker" in data
        assert (tmp_path / "final.txt").read_bytes() == b"first"
        target.write_text("diagnostic marker")
        if provider == "codex":
            assert original_id in launch.call_args.args[0]
            Path(launch.call_args.args[0][-3]).write_text("diagnostic marker")
        return trace(returned_id, "diagnostic marker"), b"diagnostic marker", False
    runtime.communicate.side_effect = communicate
    def retain_session(path):
        path.write_bytes(b"session")
    runtime.retain_session.side_effect = retain_session

    result = follow_up.collect(request, runtime, ["provider", "--output-last-message",
                               str(request.final_output_path), "-"], ProviderResult(provider, False), 10)
    assert result.invocation_count == (3 if multi else 2)
    assert result.exit_code == 0 and result.capture_error is None
    assert target.read_text() == "original product"
    for name in ["stdout.txt", "stderr.txt", "final.txt"]:
        assert b"diagnostic marker" not in (tmp_path / name).read_bytes()
    status = json.loads((tmp_path / "follow-up/status.json").read_bytes())
    assert status["status"] == ("completed" if same_session else "failed")
    assert status["session_id"] == original_id


def test_incomplete_diagnostic_reports_failure_with_scorable_first_result(build_config_case, monkeypatch):
    from skilltest import runner
    from skilltest.providers import ProviderResult

    case = build_config_case(provider="claude")
    def refusal(request, *, log):
        directory = request.workspace_dir.parent / "follow-up"
        directory.mkdir()
        (directory / "status.json").write_text(json.dumps({"status": "failed", "reason": "refusal"}))
        trace = b'{"type":"result","subtype":"success","is_error":false,"result":"first answer"}\n'
        return ProviderResult("claude", True, 0, stdout_bytes=trace)
    monkeypatch.setattr(runner, "invoke_provider", refusal)
    outcome = runner.run_once(case.config_path, follow_up=b"check the evidence")
    assert outcome.exit_code == 1 and "refusal" in outcome.diagnostic
    assert (outcome.run_dir / "final.txt").read_text() == "first answer"
    assert json.loads((outcome.run_dir / "result.json").read_bytes())["status"] == "COMPLETED"


def test_separate_recall_and_named_prompts(tmp_path, monkeypatch):
    from unittest.mock import Mock
    from skilltest.runner import RunOutcome

    first, second = tmp_path / "recall", tmp_path / "selection"
    first.write_bytes(b"unaided recall")
    second.write_bytes(b"named selection")
    collect = Mock(return_value=RunOutcome(0, tmp_path, None))
    monkeypatch.setattr(cli, "run_once", collect)
    assert cli.main(["run", "case.json", "--follow-up", str(first), "--follow-up", str(second)]) == 0
    assert collect.call_args.kwargs["follow_up"] == (first.read_bytes(), second.read_bytes())


def test_discovery_precedes_study_decision_question(tmp_path, monkeypatch):
    from unittest.mock import Mock
    from skilltest.runner import RunOutcome

    decision = tmp_path / "decision.txt"
    decision.write_bytes(b"study-specific evidence question")
    collect = Mock(return_value=RunOutcome(0, tmp_path, None))
    monkeypatch.setattr(cli, "run_once", collect)
    assert cli.main(["run", "case.json", "--discovery", "sample-skill", "--decision", str(decision)]) == 0
    stages = collect.call_args.kwargs["follow_up"].stages()
    assert [name for name, _ in stages] == ["discovery/unaided", "discovery/named", "decision"]
    assert b"sample-skill" not in stages[0][1]
    assert b"sample-skill" in stages[1][1]
    assert stages[2][1] == decision.read_bytes()


def test_named_diagnostic_stops_after_identity_mismatch(tmp_path, monkeypatch):
    from unittest.mock import Mock
    from skilltest import follow_up
    from skilltest.providers import ProviderRequest, ProviderResult

    workspace = tmp_path / "workspace"
    (workspace / "fixture").mkdir(parents=True)
    stages = follow_up.StudyDiagnostics(b"decision question", "example")
    request = ProviderRequest(workspace, b"task", tmp_path / "final.txt", "claude", "model", "medium",
                              follow_up=stages)
    process = Mock()
    monkeypatch.setattr(follow_up.subprocess, "Popen", Mock(return_value=process))
    ids = iter(["00000000-0000-0000-0000-000000000001"] * 2 + ["00000000-0000-0000-0000-000000000002"])
    def reply(process, prompt, timeout, stdout, stderr):
        stdout.extend(json.dumps(dict(type="result", session_id=next(ids), result="answer",
                                      subtype="success", is_error=False)).encode())
    monkeypatch.setattr(follow_up, "claude_first", reply)
    follow_up.collect(request, Mock(environment={}, communicate=Mock(return_value=(b"", b"", False))), [], ProviderResult("claude", False), 5)
    directory = tmp_path / "diagnostics"
    status = [json.loads((directory / name / "status.json").read_text())["status"] for name, _ in stages.stages()]
    assert status == ["completed", "failed", "not-started"]
    assert (tmp_path / "final.txt").read_bytes() == b"answer"
    assert not (directory / "decision/final.txt").exists()


def test_discovery_defaults_match_adopted_transcript_audit():
    import hashlib
    from skilltest.follow_up import StudyDiagnostics

    # Frozen discovery prompts adopted after the DR transcript-audit study.
    decision = b"study-specific question"
    stages = StudyDiagnostics(decision, "disciplined-research").stages()
    expected = {'discovery/unaided': '693023b0556c6acc9e83a9fc485f44ae45ead2041eb71a82f19a667e1fd903f3', 'discovery/named': '443703b1a5f9995716f5f731cd3f3104a3050e7b71a203c0cbcd61d7d9dfa169'}
    assert {name: hashlib.sha256(prompt).hexdigest() for name, prompt in stages[:-1]} == expected
    assert StudyDiagnostics(decision).stages() == [("decision", decision)]


def test_codex_later_capture_failure_keeps_first_answer_and_runtime(tmp_path, monkeypatch):
    from unittest.mock import Mock
    from skilltest import providers
    from skilltest.codex_runtime import CodexRuntime
    workspace = tmp_path / "workspace"
    (workspace / "fixture").mkdir(parents=True)
    runtime = CodexRuntime(lambda message: None)
    runtime.root = tmp_path / "private-runtime"
    runtime.root.mkdir()
    runtime.environment = {"PATH": "/bin", "TMPDIR": str(tmp_path)}
    runtime.executable = "codex"
    runtime.prepare = Mock()
    monkeypatch.setattr(providers, "CodexRuntime", lambda log: runtime)
    monkeypatch.setattr(providers.subprocess, "Popen", Mock(return_value=Mock(returncode=0)))
    request = providers.ProviderRequest(workspace, b"task", tmp_path / "final.txt", "codex", "model", "low", follow_up=b"question")
    def communicate(process, data, timeout):
        request.final_output_path.write_text("first")
        (tmp_path / "follow-up/final.txt").write_text("second")
        return b'{"type":"thread.started","thread_id":"9eb09087-851c-466f-8e10-5875cbbfa33c"}\n', b"", False
    runtime.communicate = communicate
    def retain(path):
        if path.parent == tmp_path:
            path.write_text("original rollout")
            return None
        runtime.session_capture_error = "diagnostic rollout unavailable"
        return runtime.session_capture_error
    runtime.retain_session = retain
    result = providers.invoke_provider(request)
    assert result.capture_error is None and result.cleanup_error is None
    assert result.invocation_count == 2
    assert runtime.root.exists()
    assert (tmp_path / "provider-session.jsonl").read_text() == "original rollout"
    status = json.loads((tmp_path / "follow-up/status.json").read_text())
    assert status["status"] == "failed" and str(runtime.root) in status["recovery"]


def test_missing_diagnostic_status_preserves_result_record(build_config_case, monkeypatch):
    from skilltest import runner
    from skilltest.providers import ProviderResult
    case = build_config_case(provider="claude")
    def answer(request, *, log):
        return ProviderResult("claude", True, 0, stdout_bytes=b'{"type":"result","subtype":"success","is_error":false,"result":"first"}\n', invocation_count=2)
    monkeypatch.setattr(runner, "invoke_provider", answer)
    outcome = runner.run_once(case.config_path, follow_up=b"question")
    assert outcome.exit_code == 1
    record = json.loads((outcome.run_dir / "result.json").read_text())
    assert record["status"] == "COMPLETED" and record["execution"]["invocation_count"] == 2
