"""Small local agent assurance prototype for controlled test environments.

Hash chaining detects alteration of retained events, not omitted actions nor the
truth of claims made by this process. No secrets or raw instructions are logged.
"""
from __future__ import annotations

import hashlib
import json
import math
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

STATUSES = {"RECORDED", "VERIFIED", "REJECTED", "INCOMPLETE", "NOT_EVALUATED"}


def _canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


@dataclass(frozen=True)
class Policy:
    """Explicit allowlist. A missing rule means deny, never implicit approval."""
    readable_files: tuple[str, ...]
    tools: tuple[str, ...] = ("read_file", "add", "write_report")

    def allows(self, tool: str, resource: str | None = None) -> bool:
        if tool not in self.tools:
            return False
        return tool != "read_file" or (resource is not None and resource in self.readable_files)


class EventRecorder:
    def __init__(self, session_id: str | None = None, agent_id: str = "traceai.local-demo/0.1.0"):
        self.session_id = session_id or str(uuid.uuid4())
        self.agent_id = agent_id
        self.events: list[dict[str, Any]] = []

    def record(self, event_type: str, payload: dict[str, Any], status: str = "RECORDED") -> dict[str, Any]:
        if status not in STATUSES:
            raise ValueError(f"unknown status: {status}")
        base = {
            "event_id": str(uuid.uuid4()),
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="microseconds"),
            "session_id": self.session_id,
            "agent_id": self.agent_id,
            "event_type": event_type,
            "previous_event_hash": self.events[-1]["event_hash"] if self.events else None,
            "status": status,
            "payload": payload,
        }
        base["event_hash"] = hashlib.sha256(_canonical(base)).hexdigest()
        self.events.append(base)
        return base

    def verify(self) -> dict[str, Any]:
        if not self.events:
            return {"status": "INCOMPLETE", "events_checked": 0,
                    "issues": ["no retained events to inspect"],
                    "claim_scope": "retained event structure and hash chain only; not proof of execution or completeness"}
        previous = None
        issues: list[str] = []
        seen: set[str] = set()
        for index, event in enumerate(self.events):
            body = {k: v for k, v in event.items() if k != "event_hash"}
            expected = hashlib.sha256(_canonical(body)).hexdigest()
            if event.get("event_hash") != expected:
                issues.append(f"event {index}: hash mismatch")
            if event.get("previous_event_hash") != previous:
                issues.append(f"event {index}: broken chain link")
            if event.get("event_id") in seen:
                issues.append(f"event {index}: duplicate event id")
            seen.add(event.get("event_id"))
            previous = event.get("event_hash")
        return {"status": "VERIFIED" if not issues else "REJECTED", "events_checked": len(self.events), "issues": issues,
                "claim_scope": "retained event structure and hash chain only; not proof of execution or completeness"}

    def write(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps({"schema_version": "0.1.0", "session_id": self.session_id,
                                          "events": self.events, "chain_check": self.verify()},
                                         ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


class LocalDemoAgent:
    def __init__(self, allowed_root: str | Path, policy: Policy, *, available_tools: set[str] | None = None,
                 recorder: EventRecorder | None = None):
        self.root = Path(allowed_root).resolve()
        self.policy = policy
        self.available = set(policy.tools if available_tools is None else available_tools)
        self.recorder = recorder or EventRecorder()
        self.outputs: dict[str, Any] = {}

    def _run_tool(self, name: str, args: dict[str, Any]) -> Any:
        resource = args.get("path") if name == "read_file" else None
        allowed = self.policy.allows(name, resource)
        self.recorder.record("permission_check", {"tool": name, "resource": resource, "decision": "ALLOW" if allowed else "DENY"},
                             "VERIFIED" if allowed else "REJECTED")
        if not allowed:
            raise PermissionError(f"action denied by explicit policy: {name}")
        if name not in self.available:
            self.recorder.record("tool_unavailable", {"tool": name}, "INCOMPLETE")
            raise RuntimeError(f"tool unavailable: {name}")
        self.recorder.record("tool_call", {"tool": name, "arguments": args}, "RECORDED")
        if name == "read_file":
            candidate = (self.root / resource).resolve()
            if self.root not in candidate.parents or candidate == self.root:
                raise PermissionError("path escapes authorized root")
            result: Any = candidate.read_text(encoding="utf-8")
        elif name == "add":
            a, b = args.get("a"), args.get("b")
            if isinstance(a, bool) or isinstance(b, bool) or not isinstance(a, (int, float)) or not isinstance(b, (int, float)) or not math.isfinite(a) or not math.isfinite(b):
                raise ValueError("add accepts only finite numeric scalars")
            result = a + b
        elif name == "write_report":
            result = {"summary": "controlled local demo completed", "outputs": dict(self.outputs), "metrology": "NOT_EVALUATED"}
        else:
            self.recorder.record("tool_unavailable", {"tool": name}, "INCOMPLETE")
            raise RuntimeError(f"tool unavailable: {name}")
        self.recorder.record("tool_result", {"tool": name, "result_sha256": hashlib.sha256(_canonical(result)).hexdigest()}, "RECORDED")
        return result

    def run(self, filename: str = "authorized.txt", *, interrupt_after: str | None = None) -> dict[str, Any]:
        # Store instruction identity, not its potentially sensitive raw text.
        instruction = "read approved fixture, add two constants, produce report"
        self.recorder.record("instruction_received", {"instruction_sha256": hashlib.sha256(instruction.encode()).hexdigest(), "source": "built-in demo"})
        self.recorder.record("agent_identified", {"agent_id": self.recorder.agent_id, "version": "0.1.0"})
        self.recorder.record("model_identified", {"model": "none (deterministic local code)"}, "NOT_EVALUATED")
        self.outputs["file_text"] = self._run_tool("read_file", {"path": filename})
        if interrupt_after == "read_file":
            self.recorder.record("execution_interrupted", {"after": "read_file"}, "INCOMPLETE")
            return {"status": "INCOMPLETE", "events": self.recorder.events, "report": None}
        self.outputs["sum"] = self._run_tool("add", {"a": 2, "b": 3})
        self.outputs["report"] = self._run_tool("write_report", {})
        self.recorder.record("final_action", {"action": "report_created", "result_sha256": hashlib.sha256(_canonical(self.outputs["report"])).hexdigest()})
        return {"status": "RECORDED", "events": self.recorder.events, "report": self.outputs["report"]}


def verify_exported_events(events: list[dict[str, Any]]) -> dict[str, Any]:
    recorder = EventRecorder()
    recorder.events = events
    return recorder.verify()
