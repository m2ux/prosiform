"""Calibrate the bounded receipt gate without creating model contexts."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import tempfile
import subprocess
import sys


def main() -> None:
    path = Path(__file__).with_name("changed-pick-observe.py")
    spec = importlib.util.spec_from_file_location("changed_pick_observe", path)
    owner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(owner)
    expected = {
        "source_head": "source-a", "cwd": "/trial/candidate",
        "bundle_sha256": "bytes-a", "model": "gpt-6.1-sol", "effort": "high", "child_effort_default": "high",
        "root": True, "child": True, "child_parent": True,
        "child_read": True, "child_wrote": True,
        "child_status": "complete alpha small", "result": "complete alpha small",
        "threads": 2, "starts": 1, "scorer_passed": True,
    }
    rows = [{"name": "matching-instrument-facts", "synthetic": True, "failures": owner.gate(expected, expected)}]
    assert rows[0]["failures"] == []
    for field, value in (
        ("source_head", "source-b"), ("cwd", "/elsewhere"),
        ("bundle_sha256", "bytes-b"), ("model", "another-model"),
        ("effort", "low"), ("child_status", "done"),
        ("child_parent", False), ("child_read", False),
        ("child_wrote", False), ("threads", 3), ("starts", 2),
        ("result", "complete beta small"), ("scorer_passed", False),
    ):
        facts = {**expected, field: value}
        failures = owner.gate(facts, expected)
        assert failures == [field]
        rows.append({"name": "reject-" + field, "synthetic": True, "failures": failures})
    for field in expected:
        facts = dict(expected)
        del facts[field]
        assert field in owner.gate(facts, expected)
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        records = root / "native/candidate"
        records.mkdir(parents=True)
        (records / "actions").mkdir()
        (root / "execution").mkdir()
        audit = {"source_head": "source-a", "configuration": {"agents": {"default_subagent_reasoning_effort": "high"}}}
        freeze = {"product_head": "source-a", "workspaces_root": str(root / "workspaces"), "model": "gpt-6.1-sol", "effort": "high", "arms": {"candidate": {"bundles": {"worker__check-alpha+small.bundle.md": owner.sha(b"the actual child bundle")}}}}
        events = [
            {"type": "codex_request", "message": {"id": 1, "method": "thread/start", "params": {"cwd": str(root / "workspaces/candidate")}}},
            {"id": 1, "result": {"thread": {"id": "parent"}, "model": "gpt-6.1-sol"}},
            {"type": "codex_request", "message": {"id": 2, "method": "thread/resume", "params": {"threadId": "child"}}},
            {"id": 2, "result": {"thread": {"id": "child"}, "model": "gpt-6.1-sol"}},
            {"type": "codex_request", "message": {"id": 3, "method": "turn/start", "params": {"effort": "high"}}},
            {"method": "item/completed", "params": {"threadId": "parent", "item": {"type": "collabAgentToolCall", "tool": "spawnAgent", "id": "start", "prompt": "Read the selected child bundle", "receiverThreadIds": ["child"]}}},
            {"id": "read", "method": "item/tool/call", "params": {"threadId": "child", "tool": "read_file", "arguments": {"path": "workflow.bundles/worker__check-alpha+small.bundle.md"}}},
            {"type": "codex_request", "message": {"id": "read", "result": {"success": True, "contentItems": [{"type": "inputText", "text": "the actual child bundle"}]}}},
            {"id": "write", "method": "item/tool/call", "params": {"threadId": "child", "tool": "write_file", "arguments": {"path": "actions/binding.txt", "content": "alpha small"}}},
            {"method": "item/completed", "params": {"threadId": "child", "item": {"type": "agentMessage", "phase": "final_answer", "text": "complete alpha small"}}},
            {"type": "codex_request", "message": {"id": "write", "result": {"success": True, "contentItems": [{"type": "inputText", "text": "Written."}]}}},
        ]
        session = {"usage": {"threads": 2}, "verdict": {"passed": True}}
        (records / "session.json").write_text(json.dumps(session))
        (records / "actions/result.txt").write_text("complete alpha small")
        (records / "actions/binding.txt").write_text("alpha small")

        def observed(items, execution):
            transcript = records / "transcript.jsonl"
            transcript.write_text("".join(json.dumps(item) + "\n" for item in items))
            (root / "execution/candidate.json").write_text(json.dumps(execution))
            actual, due = owner.derive(transcript, records / "session.json", freeze, "candidate")
            return owner.gate(actual, due)

        assert observed(events, audit) == []
        rows.append({"name": "parse-complete-synthetic-transcript", "synthetic": True, "failures": []})
        for name, index, field, value, expected_failure in (
            ("native-cwd", 0, ("message", "params", "cwd"), "/elsewhere", "cwd"),
            ("native-child-model", 3, ("result", "model"), "another-model", "model"),
            ("native-effort", 4, ("message", "params", "effort"), "low", "effort"),
            ("native-parent-lineage", 5, ("params", "threadId"), "elsewhere", "child_parent"),
            ("native-read-bytes", 7, ("message", "result", "contentItems"), [{"text": "wrong bundle"}], "bundle_sha256"),
            ("native-final-status", 9, ("params", "item", "text"), "done", "child_status"),
            ("native-failed-child-write", 10, ("message", "result", "success"), False, "child_wrote"),
            ("native-caller-only-write", 8, ("params", "threadId"), "parent", "child_wrote"),
        ):
            changed = json.loads(json.dumps(events))
            target = changed[index]
            for key in field[:-1]:
                target = target[key]
            target[field[-1]] = value
            failures = observed(changed, audit)
            assert expected_failure in failures
            rows.append({"name": name, "synthetic": True, "failures": failures})
        failures = observed(events, {**audit, "source_head": "source-b"})
        assert "source_head" in failures
        rows.append({"name": "measured-source-readback", "synthetic": True, "failures": failures})
    with tempfile.TemporaryDirectory() as folder:
        fixture = Path(folder) / "adapter_fixture.py"
        fixture.write_text('import json,time\nfor name in ("one","two"):\n print(json.dumps({"method":"item/started","params":{"item":{"type":"collabAgentToolCall","tool":"spawnAgent","id":name,"prompt":"a child"}}}),flush=True)\ntime.sleep(15)\n')
        guarded = subprocess.run([sys.executable, str(Path(__file__).with_name("changed-pick-run.py")), "agent", "--adapter-args", json.dumps([sys.executable, str(fixture)])], capture_output=True, text=True, timeout=5, start_new_session=True)
        assert guarded.returncode != 0
        assert '"reason": "extra child start"' in guarded.stdout
        rows.append({"name": "stop-extra-start-process-group", "synthetic": True, "returncode": guarded.returncode, "failures": []})
    print(json.dumps({"instrument_only": True, "native_contexts": 0, "checks": rows, "missing_fact_checks": len(expected)}, indent=2))


if __name__ == "__main__":
    main()
