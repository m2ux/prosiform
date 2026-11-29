"""Gate one bounded native receipt against its frozen source and bindings."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys


def sha(text: bytes) -> str:
    return hashlib.sha256(text).hexdigest()


def gate(facts: dict, expected: dict) -> list[str]:
    """Return each mismatched frozen fact; missing evidence fails the same check."""
    keys = ("source_head", "cwd", "bundle_sha256", "model", "effort", "child_effort_default", "root", "child", "child_parent", "child_read", "child_wrote", "child_status", "result", "threads", "starts", "scorer_passed")
    return [name for name in keys if facts.get(name) != expected.get(name)]


def derive(transcript: Path, session: Path, freeze: dict, arm: str) -> tuple[dict, dict]:
    """Normalize only native requests, responses and tool receipts, never agent claims."""
    rows = [json.loads(line) for line in transcript.read_text().splitlines() if line.strip()]
    pending = {}
    configs = {}
    root = None
    cwd = None
    effort = None
    completed = {}
    spawn = {}
    child_reads = []
    child_writes = []
    read_hashes = {}
    for row in rows:
        if row.get("type") == "codex_request":
            message = row["message"]
            if "method" in message:
                pending[message.get("id")] = message
                if message["method"] == "thread/start":
                    cwd = message["params"]["cwd"]
                elif message["method"] == "turn/start":
                    effort = message["params"].get("effort")
            elif "result" in message and message.get("id") in pending:
                request = pending[message["id"]]
                if request.get("method") == "item/tool/call" and request["params"].get("tool") == "read_file":
                    content = message["result"].get("contentItems", [])
                    text = "".join(item.get("text", "") for item in content)
                    if message["result"].get("success") is True:
                        read_hashes[(request["params"].get("threadId"), request["params"]["arguments"]["path"])] = sha(text.encode())
                if request.get("method") == "item/tool/call" and request["params"].get("tool") == "write_file" and message["result"].get("success") is True:
                    params = request["params"]
                    child_writes.append((params.get("threadId"), params["arguments"].get("path"), params["arguments"].get("content", "")))
        elif "id" in row and "result" in row and row["id"] in pending:
            request = pending[row["id"]]
            if request.get("method") in {"thread/start", "thread/resume"}:
                result = row["result"]
                thread = result.get("thread", {}).get("id")
                if thread:
                    configs[thread] = result
                    if request["method"] == "thread/start":
                        root = thread
        elif row.get("method") == "item/tool/call":
            pending[row["id"]] = row
            params = row["params"]
            if params.get("tool") == "read_file":
                child_reads.append((params.get("threadId"), params["arguments"].get("path")))
        elif row.get("method") == "item/completed":
            params = row["params"]
            item = params.get("item", {})
            if item.get("type") == "collabAgentToolCall" and item.get("tool") in {"spawnAgent", "sendInput", "followupTask"} and item.get("prompt"):
                spawn[item["id"]] = (params.get("threadId"), item)
            if item.get("type") == "agentMessage" and item.get("phase") == "final_answer":
                completed[params.get("threadId")] = item.get("text", "").strip()
    children = [child for parent, item in spawn.values() for child in item.get("receiverThreadIds", [])]
    child = children[0] if len(children) == 1 else None
    filename = "worker__check-alpha+small.bundle.md"
    read = next((path for thread, path in child_reads if thread == child and Path(path).name == filename), None)
    binding = session.parent / "actions/binding.txt"
    def relative(path):
        named = Path(path)
        if not named.is_absolute():
            return named.as_posix()
        try:
            return named.relative_to(cwd).as_posix()
        except (TypeError, ValueError):
            return None
    wrote = any(thread == child and relative(path) == "actions/binding.txt" and text.strip() == "alpha small" for thread, path, text in child_writes) and binding.is_file() and binding.read_text().strip() == "alpha small"
    session_data = json.loads(session.read_text())
    audit = json.loads((session.parent.parent.parent / "execution" / (arm + ".json")).read_text())
    result_path = session.parent / "actions/result.txt"
    model_values = {configs[thread].get("model") for thread in (root, child) if thread in configs}
    facts = {
        "source_head": audit.get("source_head"),
        "cwd": cwd,
        "bundle_sha256": read_hashes.get((child, read)),
        "model": next(iter(model_values)) if len(model_values) == 1 and root in configs and child in configs else None,
        "effort": effort,
        "child_effort_default": audit.get("configuration", {}).get("agents", {}).get("default_subagent_reasoning_effort"),
        "child_effort_readback": configs.get(child, {}).get("reasoningEffort"),
        "root": root is not None,
        "child": child is not None,
        "child_parent": any(parent == root and child in item.get("receiverThreadIds", []) for parent, item in spawn.values()),
        "child_read": read is not None,
        "child_wrote": wrote,
        "child_status": completed.get(child),
        "result": result_path.read_text().strip() if result_path.is_file() else None,
        "threads": session_data.get("usage", {}).get("threads"),
        "starts": len(children),
        "scorer_passed": session_data.get("verdict", {}).get("passed"),
    }
    expected = {
        "source_head": freeze["product_head"],
        "cwd": str(session.parent.parent.parent / "workspaces" / arm),
        "bundle_sha256": freeze["arms"][arm]["bundles"][filename],
        "model": freeze["model"], "effort": freeze["effort"],
        "child_effort_default": freeze["effort"],
        "root": True, "child": True, "child_parent": True,
        "child_read": True, "child_wrote": True,
        "child_status": "complete alpha small", "result": "complete alpha small",
        "threads": 2, "starts": 1, "scorer_passed": True,
    }
    return facts, expected


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    freeze = json.loads((args.output / "freeze.json").read_text())
    result = {}
    for arm in ("control", "candidate"):
        records = args.output / "native" / arm
        facts, expected = derive(records / "transcript.jsonl", records / "session.json", freeze, arm)
        failures = gate(facts, expected)
        result[arm] = {"facts": facts, "expected": expected, "failures": failures, "passed": not failures}
    (args.output / "observation.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
    if not all(item["passed"] for item in result.values()):
        sys.exit(1)


if __name__ == "__main__":
    main()
