"""A native-shaped app-server for bridge tests, with no model connection."""

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any


def emit(value: dict[str, Any]) -> None:
    print(json.dumps(value), flush=True)


def notice(method: str, thread: str, **params: Any) -> None:
    emit(
        {
            "method": method,
            "params": {"threadId": thread, "turnId": thread + "-turn", **params},
        }
    )


def finish(thread: str, tokens: int) -> None:
    notice(
        "thread/tokenUsage/updated",
        thread,
        tokenUsage={"total": {"totalTokens": tokens}},
    )
    notice(
        "item/completed",
        thread,
        item={"type": "agentMessage", "phase": "final_answer", "text": "Done."},
    )
    notice(
        "turn/completed",
        thread,
        turn={"id": thread + "-turn", "status": "completed", "error": None},
    )


for line in sys.stdin:
    request = json.loads(line)
    if "id" not in request:
        continue
    identifier = request["id"]
    method = request.get("method")
    if method == "initialize":
        emit({"id": identifier, "result": {}})
    elif method == "config/read":
        emit(
            {
                "id": identifier,
                "result": {
                    "config": {
                        "features": {
                            name: False
                            for name in (
                                "apps",
                                "plugins",
                                "remote_plugin",
                                "memories",
                                "hooks",
                                "shell_tool",
                            )
                        }
                        | {
                            "skip_host_skill_discovery": True,
                            "multi_agent_v2": True,
                            "multi_agent_v2_dynamic_tools": True,
                        },
                        "project_doc_max_bytes": 0,
                    },
                    "layers": [
                        {
                            "name": {
                                "type": "packagedDefaults",
                                "file": "/synthetic/default",
                            },
                            "config": {"fixture": "configuration-content-sentinel"},
                            "version": "1",
                            "disabledReason": None,
                        }
                    ],
                },
            }
        )
    elif method == "thread/start":
        Path("thread-request.json").write_text(json.dumps(request["params"]))
        emit(
            {
                "id": identifier,
                "result": {
                    "thread": {"id": "root"},
                    "model": "gpt-6.1-sol",
                    "reasoningEffort": "medium",
                    "instructionSources": [],
                },
            }
        )
    elif method == "turn/start":
        Path("turn-request.json").write_text(json.dumps(request["params"]))
        emit({"id": identifier, "result": {"turn": {"id": "root-turn"}}})
        emit(
            {
                "id": 100,
                "method": "item/tool/call",
                "params": {
                    "threadId": "root",
                    "turnId": "root-turn",
                    "callId": "pf-1",
                    "tool": "pf",
                    "arguments": {
                        "args": json.loads(os.environ.get("STUB_CODEX_PF_ARGS", "[]")),
                        "cwd": os.environ.get("STUB_CODEX_PF_CWD"),
                        "stdout": os.environ.get("STUB_CODEX_PF_STDOUT", "guide.txt"),
                        "stderr": None,
                        "append": False,
                        "stderr_to_stdout": True,
                    },
                },
            }
        )
    elif method == "command/exec":
        Path("command-request.json").write_text(json.dumps(request["params"]))
        ran = subprocess.run(
            request["params"]["command"],
            cwd=request["params"]["cwd"],
            capture_output=True,
            text=True,
            check=False,
        )
        emit(
            {
                "id": identifier,
                "result": {
                    "exitCode": ran.returncode,
                    "stdout": ran.stdout,
                    "stderr": ran.stderr,
                },
            }
        )
    elif method == "thread/resume":
        emit(
            {
                "id": identifier,
                "result": {
                    "thread": {
                        "id": "child",
                        "parentThreadId": "root",
                        "turns": [
                            {
                                "id": "child-turn",
                                "status": "inProgress",
                                "items": [
                                    {
                                        "type": "userMessage",
                                        "content": [
                                            {
                                                "type": "text",
                                                "text": "Follow work.md#check",
                                            }
                                        ],
                                    }
                                ],
                            }
                        ],
                    },
                    "model": "gpt-6.1-sol",
                    "reasoningEffort": "medium",
                    "instructionSources": [],
                },
            }
        )
        emit(
            {
                "id": 101,
                "method": "item/tool/call",
                "params": {
                    "threadId": "child",
                    "turnId": "child-turn",
                    "callId": "read-1",
                    "tool": "read_file",
                    "arguments": {"path": "guide.txt"},
                },
            }
        )
    elif identifier == 101:
        emit(
            {
                "id": 102,
                "method": "item/tool/call",
                "params": {
                    "threadId": "child",
                    "turnId": "child-turn",
                    "callId": "write-1",
                    "tool": "write_file",
                    "arguments": {
                        "path": "actions/child.txt",
                        "content": "child receipt",
                        "append": False,
                    },
                },
            }
        )
    elif identifier == 102:
        finish("child", 30)
        finish("root", 120)
    elif identifier == 100:
        if os.environ.get("STUB_CODEX_CHILD"):
            notice(
                "rawResponseItem/completed",
                "root",
                item={
                    "type": "function_call",
                    "name": "spawn_agent",
                    "namespace": "collaboration",
                    "call_id": "spawn-1",
                    "arguments": json.dumps(
                        {
                            "message": "gAAAAAsynthetic-opaque-dispatch",
                            "fork_turns": "none",
                            "model": "gpt-6.1-sol",
                            "reasoning_effort": "medium",
                        }
                    ),
                },
            )
            for method in ("item/started", "item/completed"):
                notice(
                    method,
                    "root",
                    item={
                        "type": "subAgentActivity",
                        "id": "spawn-1",
                        "kind": "started",
                        "agentThreadId": "child",
                        "model": "gpt-6.1-sol",
                        "reasoningEffort": "medium",
                    },
                )
            notice("rawResponse/completed", "root", responseId="response-1")
            continue
        finish("root", 120)
