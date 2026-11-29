"""Calibrate the bounded receipt gate without creating model contexts."""

from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
import tempfile
import subprocess
import sys


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--product", type=Path, required=True)
    args = parser.parse_args()
    runner_spec = importlib.util.spec_from_file_location("pick_runner", Path(__file__).with_name("changed-pick-run.py"))
    runner = importlib.util.module_from_spec(runner_spec)
    runner_spec.loader.exec_module(runner)
    _, _, workflow = runner.load_owners(args.product)
    path = Path(__file__).with_name("changed-pick-observe.py")
    spec = importlib.util.spec_from_file_location("changed_pick_observe", path)
    owner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(owner)
    expected = {
        "source_head": "source-a", "cwd": "/trial/candidate",
        "bundle_sha256": "bytes-a", "model": "gpt-6.1-sol", "effort": "high", "root_effective_effort": "high", "child_effort_configured": "high", "child_effective_effort": "high", "child_completed": True, "dynamic_tools": True,
        "root": True, "roots": 1, "child": True, "child_parent": True,
        "child_read": True, "child_wrote": True,
        "child_status": "complete alpha small", "caller_status": "complete alpha small", "result": "complete alpha small",
        "threads": 2, "starts": 1, "usage_proven": True, "observed_contexts": 2, "root_route": True, "command_checks": True, "picked_paths": [], "source_reads_ok": True, "native_ok": True, "caller_wrote_result": True,
        "tokens_in_budget": True, "time_in_budget": True, "exit_status": 0,
        "harness_mode": "v2", "history_isolated": True,
    }
    rows = [{"name": "matching-instrument-facts", "synthetic": True, "failures": owner.gate(expected, expected)}]
    assert rows[0]["failures"] == []
    for field, value in (
        ("source_head", "source-b"), ("cwd", "/elsewhere"),
        ("bundle_sha256", "bytes-b"), ("model", "another-model"),
        ("effort", "low"), ("child_status", "done"),
        ("child_parent", False), ("child_read", False),
        ("child_wrote", False), ("threads", 3), ("starts", 2),
        ("result", "complete beta small"), ("caller_status", "wrong reply"),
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
        audit = {"source_head": "source-a", "configuration": {"agents": {"default_subagent_reasoning_effort": "high"}, "harness_mode": "v2", "multi_agent_v2": True, "multi_agent_v2_dynamic_tools": True}}
        runner.write_sources(root / "inputs/candidate", True)
        specimen = workflow.read_workflow(root / "inputs/candidate")
        caller_prompt = runner.prompt(workflow, specimen)
        assert caller_prompt.startswith("workflow.bundles/workflow.bundle.md describes a workflow.")
        assert workflow.BUNDLE_SET_FORM == "bundle-set"
        assert "Ordinary fragment links navigate" in caller_prompt and "A ⇉ link hands an already built file" in caller_prompt and "↳ deferred lines" in caller_prompt
        assert "fork_turns=none" in caller_prompt and "Finish with the child's literal answer" in caller_prompt
        rows.append({"name": "matched-prompt-entry-form-and-transport", "synthetic": True, "entry": "workflow.bundles/workflow.bundle.md", "form": workflow.BUNDLE_SET_FORM, "failures": []})
        freeze = {"product": str(args.product.resolve()), "product_head": "source-a", "workspaces_root": str(root / "workspaces"), "model": "gpt-6.1-sol", "effort": "high", "token_cap_per_arm": 500000, "timeout_seconds_per_arm": 600, "arms": {"candidate": {"bundles": {"worker__check-alpha+small.bundle.md": owner.sha(b"the actual child bundle")}}}}
        events = [
            {"type": "codex_request", "message": {"id": 1, "method": "thread/start", "params": {"cwd": str(root / "workspaces/candidate")}}},
            {"id": 1, "result": {"thread": {"id": "parent"}, "model": "gpt-6.1-sol", "reasoningEffort": "high"}},
            {"type": "codex_request", "message": {"id": 3, "method": "turn/start", "params": {"effort": "high"}}},
            {"method": "item/completed", "params": {"threadId": "parent", "item": {"type": "subAgentActivity", "kind": "started", "id": "start", "agentThreadId": "child", "model": "gpt-6.1-sol", "reasoningEffort": "high"}}},
            {"id": "read", "method": "item/tool/call", "params": {"threadId": "child", "tool": "read_file", "arguments": {"path": "workflow.bundles/worker__check-alpha+small.bundle.md"}}},
            {"type": "codex_request", "message": {"id": "read", "result": {"success": True, "contentItems": [{"type": "inputText", "text": "the actual child bundle"}]}}},
            {"id": "write", "method": "item/tool/call", "params": {"threadId": "child", "tool": "write_file", "arguments": {"path": "actions/binding.txt", "content": "alpha small"}}},
            {"method": "item/completed", "params": {"threadId": "child", "item": {"type": "agentMessage", "phase": "final_answer", "text": "complete alpha small"}}},
            {"type": "codex_request", "message": {"id": "write", "result": {"success": True, "contentItems": [{"type": "inputText", "text": "Written."}]}}},
            {"method": "rawResponseItem/completed", "params": {"threadId": "parent", "item": {"type": "function_call", "name": "spawn_agent", "call_id": "start", "arguments": json.dumps({"message": "read the selected bundle", "fork_turns": "none"})}}},
        ]
        events.append({"method": "turn/completed", "params": {"threadId": "child", "turn": {"id": "child-turn", "status": "completed"}}})
        normalized = {"type": "result", "harness": "codex", "is_error": False, "commands": ["pf"], "reads": ["workflow.bundles/worker__check-alpha+small.bundle.md"], "starts": [{"target": "", "targetAvailable": False}], "tokens": 100}
        events.extend([
            {"id": "root-trace", "method": "item/tool/call", "params": {"threadId": "parent", "tool": "write_file", "arguments": {"path": "trace.log", "content": "Entry\nChoose\nExit\n", "append": False}}},
            {"type": "codex_request", "message": {"id": "root-trace", "result": {"success": True}}},
            {"id": "root-result", "method": "item/tool/call", "params": {"threadId": "parent", "tool": "write_file", "arguments": {"path": "actions/result.txt", "content": "complete alpha small", "append": False}}},
            {"type": "codex_request", "message": {"id": "root-result", "result": {"success": True}}},
            {"method": "item/completed", "params": {"threadId": "parent", "item": {"type": "agentMessage", "phase": "final_answer", "text": "complete alpha small"}}},
            {"method": "turn/completed", "params": {"threadId": "parent", "turn": {"id": "root-turn", "status": "completed"}}},
            normalized,
        ])
        events.extend([
            {"method": "thread/tokenUsage/updated", "params": {"threadId": thread, "tokenUsage": {"total": {"totalTokens": total}}}}
            for thread, total in (("parent", 50), ("child", 20), ("parent", 70), ("child", 30))
        ])
        (records / "trace.log").write_text("Entry\nChoose\nExit\n")
        session = {"result": normalized, "usage": {"threads": 2}, "verdict": {"passed": False, "failure": "undispatched"}, "tokens": 100, "duration_seconds": 1, "exit_status": 0}
        (records / "session.json").write_text(json.dumps(session))
        (records / "actions/result.txt").write_text("complete alpha small")
        (records / "actions/binding.txt").write_text("alpha small")

        def observed(items, execution):
            transcript = records / "transcript.jsonl"
            transcript.write_text("".join(json.dumps(item) + "\n" for item in items))
            (root / "execution/candidate.json").write_text(json.dumps(execution))
            actual, due = owner.derive(transcript, records / "session.json", freeze, "candidate")
            return owner.gate(actual, due)

        assert not any(row.get("message", {}).get("method") == "thread/resume" for row in events)
        assert observed(events, audit) == []
        rows.append({"name": "parse-complete-synthetic-transcript", "synthetic": True, "failures": []})
        for name, index, field, value, expected_failure in (
            ("native-cwd", 0, ("message", "params", "cwd"), "/elsewhere", "cwd"),
            ("native-root-effective-effort", 1, ("result", "reasoningEffort"), None, "root_effective_effort"),
            ("native-child-effective-effort", 3, ("params", "item", "reasoningEffort"), "low", "child_effective_effort"),
            ("native-child-missing-effort", 3, ("params", "item", "reasoningEffort"), None, "child_effective_effort"),
            ("native-child-missing-model", 3, ("params", "item", "model"), None, "model"),
            ("native-child-model", 3, ("params", "item", "model"), "another-model", "model"),
            ("native-effort", 2, ("message", "params", "effort"), "low", "effort"),
            ("native-parent-lineage", 3, ("params", "threadId"), "elsewhere", "child_parent"),
            ("native-read-bytes", 5, ("message", "result", "contentItems"), [{"text": "wrong bundle"}], "bundle_sha256"),
            ("native-final-status", 7, ("params", "item", "text"), "done", "child_status"),
            ("native-failed-child-write", 8, ("message", "result", "success"), False, "child_wrote"),
            ("native-caller-only-write", 6, ("params", "threadId"), "parent", "child_wrote"),
            ("native-failed-read", 5, ("message", "result", "success"), False, "child_read"),
            ("native-same-basename-other-directory", 4, ("params", "arguments", "path"), "elsewhere/worker__check-alpha+small.bundle.md", "child_read"),
            ("native-wrong-write-content", 6, ("params", "arguments", "content"), "beta small", "child_wrote"),
            ("native-wrong-child-receiver", 3, ("params", "item", "agentThreadId"), "other-child", "child_read"),
            ("native-malformed-read-arguments", 4, ("params", "arguments"), None, "child_read"),
            ("native-malformed-tool-result", 5, ("message", "result"), None, "child_read"),
            ("native-inherited-history", 9, ("params", "item", "arguments"), json.dumps({"fork_turns": "all"}), "history_isolated"),
            ("native-missing-fork-argument", 9, ("params", "item", "arguments"), json.dumps({}), "history_isolated"),
        ):
            changed = json.loads(json.dumps(events))
            target = changed[index]
            for key in field[:-1]:
                target = target[key]
            target[field[-1]] = value
            failures = observed(changed, audit)
            assert expected_failure in failures
            rows.append({"name": name, "synthetic": True, "failures": failures})
        for index, field, value, due in (
            (15, ("params", "item", "text"), "wrong caller reply", "caller_status"),
            (16, ("params", "turn", "status"), "interrupted", "native_ok"),
            (17, ("commands",), ["pf worker.md"], "command_checks"),
            (17, ("reads",), ["worker.md"], "source_reads_ok"),
            (21, ("params", "tokenUsage", "total", "totalTokens"), 31, "usage_proven"),
            (21, ("params", "threadId"), "unmatched-child", "observed_contexts"),
        ):
            changed = json.loads(json.dumps(events))
            target = changed[index]
            for key in field[:-1]:
                target = target[key]
            target[field[-1]] = value
            failures = observed(changed, audit)
            assert due in failures, (index, due, failures)
            rows.append({"name": "native-independent-" + due, "synthetic": True, "failures": failures})
        failures = observed([event for event in events if not (event.get("method") == "thread/tokenUsage/updated" and event.get("params", {}).get("threadId") == "child")], audit)
        assert "usage_proven" in failures
        rows.append({"name": "native-missing-child-cumulative-usage", "synthetic": True, "failures": failures})
        failures = observed([event for index, event in enumerate(events) if index != 15], audit)
        assert "caller_status" in failures
        rows.append({"name": "native-missing-caller-final-with-correct-artifact", "synthetic": True, "failures": failures})
        failures = observed(events, {**audit, "source_head": "source-b"})
        assert "source_head" in failures
        rows.append({"name": "measured-source-readback", "synthetic": True, "failures": failures})
        for name, changed, due in (
            ("missing-child-read", [row for index,row in enumerate(events) if index not in (4,5)], "child_read"),
            ("missing-child-write-response", [row for index,row in enumerate(events) if index != 8], "child_wrote"),
        ):
            failures = observed(changed, audit)
            assert due in failures
            rows.append({"name": name, "synthetic": True, "failures": failures})
        collided = json.loads(json.dumps(events))
        collided[4]['id'] = 1
        collided[5]['message']['id'] = 1
        collided = collided[:1] + collided[4:6] + collided[1:4] + collided[6:]
        assert observed(collided,audit) == []
        rows.append({"name":"directional-rpc-id-collision","synthetic":True,"failures":[]})
        for field,value,due in (("tokens",500001,"tokens_in_budget"),("duration_seconds",601,"time_in_budget"),("usage",None,"threads")):
            (records/'session.json').write_text(json.dumps({**session,field:value}))
            failures=observed(events,audit)
            assert due in failures
            rows.append({"name":"reject-session-"+field,"synthetic":True,"failures":failures})
        (records/'session.json').write_text(json.dumps(session))
        (records/'actions/binding.txt').write_text('beta small')
        failures=observed(events,audit)
        assert 'child_wrote' in failures
        rows.append({"name":"wrong-retained-binding","synthetic":True,"failures":failures})
    with tempfile.TemporaryDirectory() as folder:
        fixture = Path(folder) / "adapter_fixture.py"
        fixture.write_text('import json,time\nfor name in ("one","two"):\n print(json.dumps({"method":"item/started","params":{"item":{"type":"subAgentActivity","kind":"started","id":name,"prompt":"a child"}}}),flush=True)\ntime.sleep(15)\n')
        guarded = subprocess.run([sys.executable, str(Path(__file__).with_name("changed-pick-run.py")), "agent", "--adapter-args", json.dumps([sys.executable, str(fixture)])], capture_output=True, text=True, timeout=5, start_new_session=True)
        assert guarded.returncode != 0
        assert '"reason": "extra child start"' in guarded.stdout
        rows.append({"name": "stop-extra-start-process-group", "synthetic": True, "returncode": guarded.returncode, "failures": []})
        fixture.write_text('import json\nfor name,tool in (("one","started"),("two","interacted")):\n print(json.dumps({"method":"item/started","params":{"item":{"type":"subAgentActivity","kind":tool,"id":name,"prompt":"a child"}}}),flush=True)\n')
        followed=subprocess.run([sys.executable,str(Path(__file__).with_name('changed-pick-run.py')),'agent','--adapter-args',json.dumps([sys.executable,str(fixture)])],capture_output=True,text=True,timeout=5,start_new_session=True)
        assert followed.returncode == 0
        rows.append({"name":"followup-does-not-create-child","synthetic":True,"failures":[]})
        fixture.write_text('import json,time\nfor name in ("one","two"):\n item={"type":"subAgentActivity","kind":"started","id":name}\n if name=="one": item["prompt"]="a child"\n print(json.dumps({"method":"item/started","params":{"item":item}}),flush=True)\ntime.sleep(15)\n')
        empty_spawn=subprocess.run([sys.executable,str(Path(__file__).with_name('changed-pick-run.py')),'agent','--adapter-args',json.dumps([sys.executable,str(fixture)])],capture_output=True,text=True,timeout=5,start_new_session=True)
        assert empty_spawn.returncode != 0 and '"reason": "extra child start"' in empty_spawn.stdout
        rows.append({"name":"stop-empty-prompt-spawn","synthetic":True,"failures":[]})
    print(json.dumps({"instrument_only": True, "native_contexts": 0, "checks": rows, "missing_fact_checks": len(expected)}, indent=2))


if __name__ == "__main__":
    main()
