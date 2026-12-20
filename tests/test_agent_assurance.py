import json
import pytest
from traceai.agent_assurance import EventRecorder, LocalDemoAgent, Policy, verify_exported_events


def fixture(tmp_path):
    (tmp_path / "authorized.txt").write_text("synthetic fixture\n", encoding="utf-8")
    return tmp_path


def test_authorized_read_calculation_report_and_chain(tmp_path):
    root = fixture(tmp_path)
    agent = LocalDemoAgent(root, Policy(("authorized.txt",)))
    result = agent.run()
    assert result["report"]["outputs"]["sum"] == 5
    assert result["status"] == "RECORDED"
    assert agent.recorder.verify()["status"] == "VERIFIED"
    assert {e["event_type"] for e in result["events"]} >= {"tool_call", "tool_result", "permission_check", "final_action"}


def test_unauthorized_file_is_refused_and_recorded(tmp_path):
    root = fixture(tmp_path)
    agent = LocalDemoAgent(root, Policy(()))
    with pytest.raises(PermissionError):
        agent.run()
    assert agent.recorder.events[-1]["status"] == "REJECTED"
    assert agent.recorder.verify()["status"] == "VERIFIED"


def test_unavailable_tool_is_incomplete(tmp_path):
    root = fixture(tmp_path)
    agent = LocalDemoAgent(root, Policy(("authorized.txt",)), available_tools={"read_file"})
    with pytest.raises(RuntimeError, match="unavailable"):
        agent._run_tool("add", {"a": 1, "b": 1})
    assert agent.recorder.events[-1]["status"] == "INCOMPLETE"


def test_interruption_is_incomplete_and_has_no_report(tmp_path):
    agent = LocalDemoAgent(fixture(tmp_path), Policy(("authorized.txt",)))
    result = agent.run(interrupt_after="read_file")
    assert result["status"] == "INCOMPLETE" and result["report"] is None
    assert agent.recorder.events[-1]["event_type"] == "execution_interrupted"


def test_missing_event_is_not_detectable_from_chain_alone():
    recorder = EventRecorder()
    recorder.record("one", {})
    recorder.record("two", {})
    omitted = [dict(recorder.events[0])]
    check = verify_exported_events(omitted)
    assert check["status"] == "VERIFIED"
    assert "not proof" in check["claim_scope"]


def test_tampered_event_is_rejected():
    recorder = EventRecorder()
    recorder.record("one", {"safe": True})
    altered = json.loads(json.dumps(recorder.events))
    altered[0]["payload"]["safe"] = False
    assert verify_exported_events(altered)["status"] == "REJECTED"


def test_empty_journal_is_incomplete():
    assert EventRecorder().verify()["status"] == "INCOMPLETE"


def test_path_traversal_refused(tmp_path):
    root = fixture(tmp_path)
    outside = tmp_path.parent / "not-authorized.txt"
    outside.write_text("no", encoding="utf-8")
    agent = LocalDemoAgent(root, Policy(("../not-authorized.txt",)))
    with pytest.raises(PermissionError, match="escapes"):
        agent._run_tool("read_file", {"path": "../not-authorized.txt"})
