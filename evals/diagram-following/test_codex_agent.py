"""Hold the native Codex adapter to protocol evidence and confined tools."""

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
from codex_agent import (
    DISABLED,
    Bridge,
    ProtocolError,
    configuration,
    file_tool,
    observation,
    pf_command,
    policy,
    summarize,
)
from harness import Codex
from run import BOOTSTRAP_SET, DEFAULT_FORMS, matrix, prepare
from score import names
from workflow import (
    SOURCE_DIR,
    CorpusError,
    baseline_workflows,
    entry_bundle,
    workflows,
)

from prosiform.cli import GUIDE


def event(
    method: str, thread: str = "root", turn_id: str = "turn-root", **held: Any
) -> dict[str, Any]:
    return {"method": method, "params": {"threadId": thread, "turnId": turn_id, **held}}


def group(
    *calls: str,
    thread: str = "root",
    turn: str = "turn-root",
    response: str = "response-1",
) -> list[dict[str, Any]]:
    return [
        *[
            event(
                "rawResponseItem/completed",
                thread,
                turn,
                item={
                    "type": "function_call",
                    "call_id": call,
                    "name": "collaboration.spawn_agent",
                    "arguments": json.dumps(
                        {"message": "Follow plan__work.bundle.md", "fork_turns": "none"}
                    ),
                },
            )
            for call in calls
        ],
        event("rawResponse/completed", thread, turn, responseId=response),
    ]


def call(
    identifier: str,
    child: str,
    thread: str = "root",
    tool: str = "spawn_agent",
) -> dict[str, Any]:
    return event(
        "item/completed",
        thread,
        item={
            "type": "subAgentActivity",
            "id": identifier,
            "kind": "started" if tool == "spawn_agent" else "interacted",
            "agentThreadId": child,
            "model": "gpt-6.1-sol" if tool == "spawn_agent" else None,
            "reasoningEffort": "medium" if tool == "spawn_agent" else None,
        },
    )


def usage(thread: str, total: int, turn: str = "turn-root") -> dict[str, Any]:
    return event(
        "thread/tokenUsage/updated",
        thread,
        turn,
        tokenUsage={
            "total": {
                "totalTokens": total,
                "inputTokens": total - 10,
                "cachedInputTokens": total - 20,
                "outputTokens": 10,
                "reasoningOutputTokens": 5,
            }
        },
    )


def finished(thread: str, text: str, turn: str = "turn-root") -> list[dict[str, Any]]:
    return [
        event("turn/started", thread, turn, turn={"id": turn, "status": "inProgress"}),
        event(
            "item/completed",
            thread,
            turn,
            item={
                "type": "agentMessage",
                "id": f"message-{turn}",
                "text": text,
                "phase": "final_answer",
            },
        ),
        event(
            "turn/completed",
            thread,
            turn,
            turn={"id": turn, "status": "completed", "error": None},
        ),
    ]


def test_native_response_groups_survive_interleaved_child_starts(
    tmp_path: Path,
) -> None:
    events = [
        *group("a", "b"),
        call("a", "first"),
        *group("nested", thread="first", turn="child-turn", response="child-response"),
        call("nested", "inner", thread="first"),
        call("b", "second"),
        *finished("inner", "Done.", "inner-turn"),
        *finished("first", "Done.", "child-turn"),
        *finished("second", "Done.", "second-turn"),
        usage("root", 150),
        usage("first", 30),
        usage("inner", 20),
        usage("second", 40),
        *finished("root", "Done."),
    ]
    result = summarize(events, "root")
    assert [
        (row["actor"], row["group"], row["together"]) for row in result["starts"]
    ] == [
        ("root", "response-1", False),
        ("root", "response-1", True),
        ("first", "child-response", False),
    ]
    assert all(row["returned"] == "done" for row in result["starts"])
    assert result["tokens"] == 240
    transcript = tmp_path / "transcript.jsonl"
    transcript.write_text(json.dumps(result) + "\n")
    starts = Codex().starts(transcript)
    assert [(start.actor, start.group, start.together) for start in starts] == [
        ("root", "response-1", False),
        ("root", "response-1", True),
        ("first", "child-response", False),
    ]
    assert all(start.parent is None and start.commands == () for start in starts)


def test_a_question_is_not_reused_as_a_followups_return() -> None:
    events = [
        *group("a"),
        call("a", "child"),
        *finished("child", "Question: which option?", "first-turn"),
        *group("b", response="response-2"),
        call(
            "b",
            "child",
            tool="followup_task",
        ),
        *finished("child", "Done: south.", "next-turn"),
        usage("child", 70, "next-turn"),
        usage("root", 100),
        *finished("root", "Done."),
    ]
    events[0]["params"]["item"]["arguments"] = json.dumps(
        {"message": "Follow draft__choose.bundle.md", "fork_turns": "none"}
    )
    events[6]["params"]["item"].update(
        {
            "name": "collaboration.followup_task",
            "arguments": json.dumps(
                {"message": "Follow draft__choose.bundle.md with south."}
            ),
        }
    )
    result = summarize(events, "root")
    assert [row["returned"] for row in result["starts"]] == ["question", "done"]
    assert [row["together"] for row in result["starts"]] == [False, False]


def test_a_parent_ending_with_a_running_child_records_unfinished() -> None:
    events = [
        *group("a"),
        call("a", "child"),
        usage("root", 100),
        *finished("root", "Done."),
    ]
    result = summarize(events, "root")
    assert result["is_error"] is False
    assert result["starts"][0]["returned"] == "unfinished"
    assert result["tokens"] is None


def test_auto_forwarded_child_turn_can_complete_before_started_activity() -> None:
    events = [
        *group("a"),
        *finished("child", "Done.", "early-child-turn"),
        usage("child", 30, "early-child-turn"),
        call("a", "child"),
        usage("root", 100),
        *finished("root", "Done."),
    ]
    result = summarize(events, "root")
    assert result["starts"][0]["returned"] == "done"
    assert result["tokens"] == 130


@pytest.mark.parametrize("new_turn", [True, False])
def test_followup_uses_a_distinct_turn_even_before_interacted_activity(
    new_turn: bool,
) -> None:
    followup = group("b", response="followup-response")
    followup[0]["params"]["item"].update(
        {
            "name": "collaboration.followup_task",
            "arguments": json.dumps({"message": "Follow work.md with south."}),
        }
    )
    events = [
        *group("a"),
        call("a", "child"),
        *finished("child", "Question: which option?", "first-turn"),
        *followup,
    ]
    if new_turn:
        events.extend(finished("child", "Done: south.", "followup-turn"))
    events.extend(
        [
            call("b", "child", tool="followup_task"),
            usage("child", 70),
            usage("root", 100),
            *finished("root", "Done."),
        ]
    )
    result = summarize(events, "root")
    assert [start["returned"] for start in result["starts"]] == [
        "question",
        "done" if new_turn else "unfinished",
    ]
    assert result["tokens"] == (170 if new_turn else None)


def test_followup_cannot_consume_an_unsolicited_turn_before_its_raw_call() -> None:
    followup = group("b", response="followup-response")
    followup[0]["params"]["item"].update(
        {
            "name": "collaboration.followup_task",
            "arguments": json.dumps({"message": "Follow work.md with south."}),
        }
    )
    events = [
        *group("a"),
        call("a", "child"),
        *finished("child", "Question: which option?", "first-turn"),
        *finished("child", "Done: unrelated.", "unsolicited-turn"),
        *followup,
        call("b", "child", tool="followup_task"),
        usage("child", 70, "unsolicited-turn"),
        usage("root", 100),
        *finished("root", "Done."),
    ]
    result = summarize(events, "root")
    assert [start["returned"] for start in result["starts"]] == [
        "question",
        "unfinished",
    ]
    assert result["tokens"] is None


def test_multiple_followups_each_consume_their_own_native_turn() -> None:
    events = [
        *group("a"),
        call("a", "child"),
        *finished("child", "Question: first?", "first-turn"),
    ]
    for identifier, text in (("b", "Question: second?"), ("c", "Done.")):
        followup = group(identifier, response="response-" + identifier)
        followup[0]["params"]["item"].update(
            {
                "name": "collaboration.followup_task",
                "arguments": json.dumps({"message": "Follow work.md with answer."}),
            }
        )
        events.extend(
            [
                *followup,
                *finished("child", text, "turn-" + identifier),
                call(identifier, "child", tool="followup_task"),
            ]
        )
    events.extend([usage("child", 70), usage("root", 100), *finished("root", "Done.")])
    result = summarize(events, "root")
    assert [start["returned"] for start in result["starts"]] == [
        "question",
        "question",
        "done",
    ]
    assert result["tokens"] == 170


@pytest.mark.parametrize("together", [False, True])
def test_queued_followups_use_raw_call_order_with_reversed_activities(
    together: bool,
) -> None:
    followups = (
        group("b", "c", response="followup-response")
        if together
        else [*group("b", response="response-b"), *group("c", response="response-c")]
    )
    for held in followups:
        item = held["params"].get("item")
        if item:
            item.update(
                {
                    "name": "collaboration.followup_task",
                    "arguments": json.dumps({"message": "Follow " + item["call_id"]}),
                }
            )
    result = summarize(
        [
            *group("a"),
            call("a", "child"),
            *finished("child", "Question: first?", "first-turn"),
            *followups,
            *finished("child", "Question: second?", "turn-b"),
            *finished("child", "Done.", "turn-c"),
            call("c", "child", tool="followup_task"),
            call("b", "child", tool="followup_task"),
            usage("child", 70),
            usage("root", 100),
            *finished("root", "Done."),
        ],
        "root",
    )
    assert [
        (start["target"], start["returned"], start["group"], start["together"])
        for start in result["starts"][1:]
    ] == [
        (
            "Follow b",
            "question",
            "followup-response" if together else "response-b",
            False,
        ),
        (
            "Follow c",
            "done",
            "followup-response" if together else "response-c",
            together,
        ),
    ]
    assert result["tokens"] == 170


def test_missing_native_response_boundaries_are_a_plumbing_fault() -> None:
    events = [
        *group("a")[:1],
        call("a", "child"),
        *finished("child", "Done."),
        usage("child", 20),
        usage("root", 100),
        *finished("root", "Done."),
    ]
    with pytest.raises(ProtocolError, match="response boundary"):
        summarize(events, "root")


def test_missing_cumulative_tokens_are_a_plumbing_fault() -> None:
    with pytest.raises(ProtocolError, match="token usage"):
        summarize(finished("root", "Done."), "root")


def test_cumulative_usage_counts_each_thread_once_without_cache_double_counting() -> (
    None
):
    result = summarize(
        [usage("root", 100), usage("root", 250), *finished("root", "Done.")], "root"
    )
    assert result["tokens"] == 250
    assert Codex().tokens(result) == 250
    assert Codex().cost(result) is None


def test_raw_response_usage_cross_checks_each_response_once() -> None:
    events = [
        event("rawResponse/completed", responseId="one", usage={"totalTokens": 100}),
        usage("root", 100),
        event("rawResponse/completed", responseId="two", usage={"totalTokens": 150}),
        event("rawResponse/completed", responseId="two", usage={"totalTokens": 150}),
        usage("root", 250),
        *finished("root", "Done."),
    ]
    result = summarize(events, "root")
    assert result["tokens"] == result["usage"]["rawResponseTokens"] == 250
    events.insert(-1, usage("root", 300))
    with pytest.raises(ProtocolError, match="tokens disagree"):
        summarize(events, "root")


@pytest.mark.parametrize("tool", ["read_file", "write_file", "list_files"])
@pytest.mark.parametrize("escape", ["parent", "symlink"])
def test_file_tools_refuse_paths_outside_the_workspace(
    tmp_path: Path, tool: str, escape: str
) -> None:
    root = tmp_path / "workspace"
    root.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "kept.txt").write_text("kept")
    (root / "linked").symlink_to(outside, target_is_directory=True)
    path = "../outside/kept.txt" if escape == "parent" else "linked/kept.txt"
    with pytest.raises(ValueError, match="outside"):
        file_tool(root, tool, {"path": path, "content": "changed", "append": False})
    assert (outside / "kept.txt").read_text() == "kept"


def test_workspace_tools_read_list_write_and_append(tmp_path: Path) -> None:
    file_tool(
        tmp_path,
        "write_file",
        {"path": "actions/work.txt", "content": "one\n", "append": False},
    )
    file_tool(
        tmp_path,
        "write_file",
        {"path": "actions/work.txt", "content": "two\n", "append": True},
    )
    assert (
        file_tool(tmp_path, "read_file", {"path": "actions/work.txt"}) == "one\ntwo\n"
    )
    assert file_tool(tmp_path, "list_files", {"path": "."}) == "actions/work.txt"


def test_pf_arguments_and_redirects_are_recorded_as_the_executed_command() -> None:
    assert (
        pf_command(
            {
                "args": ["file with spaces.md", "-o", "build"],
                "stdout": "guide.txt",
                "stderr": None,
                "append": False,
                "stderr_to_stdout": True,
            }
        )
        == "pf 'file with spaces.md' -o build > guide.txt 2>&1"
    )


def test_pf_output_paths_are_confined_before_native_execution(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    bridge = Bridge(["codex"], "gpt-6.1-sol", "medium", 1000)
    replies = []
    monkeypatch.setattr(bridge, "tool_result", lambda *args: replies.append(args))
    monkeypatch.setattr(
        bridge,
        "request",
        lambda *args: pytest.fail("an escaping path reached native execution"),
    )
    bridge.handle_tool(
        {
            "id": 4,
            "params": {
                "tool": "pf",
                "arguments": {"args": [], "stdout": "../outside.txt"},
            },
        }
    )
    assert replies and replies[0][2] is False
    assert not (tmp_path.parent / "outside.txt").exists()


def test_codex_receives_an_isolated_home_and_requires_explicit_reasoning(
    tmp_path: Path,
) -> None:
    harness = Codex()
    held = {
        "PATH": "/usr/bin",
        "CODEX_HOME": "caller",
        "OPENAI_API_KEY": "caller",
        "CODEX_OTHER": "caller",
    }
    assert harness.environment(tmp_path, held) == {
        "PATH": "/usr/bin",
        "CODEX_HOME": str(tmp_path / "codex"),
    }
    with pytest.raises(CorpusError, match="reasoning-effort"):
        harness.argv(["codex"], "gpt-6.1-sol", 1000)
    argv = harness.argv(["codex"], "gpt-6.1-sol", 1000, reasoning_effort="medium")
    assert argv[argv.index("--model") + 1] == "gpt-6.1-sol"
    assert argv[argv.index("--reasoning-effort") + 1] == "medium"


def test_codex_bootstrap_material_uses_its_native_skill_root(tmp_path: Path) -> None:
    workflow = next(
        workflow for workflow in workflows() if workflow.name == "bootstrap-audit"
    )
    prepare(
        tmp_path,
        workflow,
        workflow.scenarios[0],
        BOOTSTRAP_SET,
        {},
        Path(Codex().skill_home),
    )
    assert (tmp_path / ".agents/skills/bootstrap-audit/SKILL.md").is_file()
    assert not (tmp_path / ".claude").exists()
    assert not (tmp_path / "bin/pf").exists()
    assert (
        len(
            matrix(
                baseline_workflows(), ["gpt-6.1-sol"], list(DEFAULT_FORMS), 1, Codex()
            )
        )
        == 76
    )


def test_native_thread_readback_refuses_another_model_or_outside_instructions(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    bridge = Bridge(["codex"], "gpt-6.1-sol", "medium", 1000)
    with pytest.raises(ProtocolError, match="model"):
        bridge.thread_readback({"model": "another-model", "instructionSources": []})
    with pytest.raises(ProtocolError, match="instructions"):
        bridge.thread_readback(
            {
                "model": "gpt-6.1-sol",
                "reasoningEffort": "medium",
                "instructionSources": [str(tmp_path.parent / "AGENTS.md")],
            }
        )
    bridge.thread_readback(
        {"model": "gpt-6.1-sol", "reasoningEffort": "medium", "instructionSources": []}
    )


@pytest.mark.parametrize("effort", [None, "low"])
def test_root_thread_readback_requires_actual_effort(effort: str | None) -> None:
    bridge = Bridge(["codex"], "gpt-6.1-sol", "high", 1000)
    with pytest.raises(ProtocolError, match="effort"):
        bridge.thread_readback(
            {
                "model": "gpt-6.1-sol",
                "reasoningEffort": effort,
                "instructionSources": [],
            }
        )


def isolated_config() -> dict[str, Any]:
    return {
        "config": {
            "features": {
                **dict.fromkeys(DISABLED, False),
                "skip_host_skill_discovery": True,
                "multi_agent_v2": True,
                "multi_agent_v2_dynamic_tools": True,
            },
            "project_doc_max_bytes": 0,
        },
        "layers": [],
    }


def test_loaded_ancestor_configuration_is_refused_before_a_thread(
    tmp_path: Path,
) -> None:
    result = isolated_config()
    result["layers"] = [
        {
            "name": {
                "type": "project",
                "dotCodexFolder": str(tmp_path.parent / ".codex"),
            },
            "config": {},
            "disabledReason": None,
        }
    ]
    with pytest.raises(ProtocolError, match="ancestor"):
        configuration(result, tmp_path, tmp_path / "home")


@pytest.mark.parametrize("capability", DISABLED)
def test_an_enabled_external_capability_or_shell_is_refused(
    tmp_path: Path, capability: str
) -> None:
    result = isolated_config()
    result["config"]["features"][capability] = True
    with pytest.raises(ProtocolError, match="capability"):
        configuration(result, tmp_path, tmp_path / "home")


def test_an_inherited_mcp_server_is_refused_before_a_thread(tmp_path: Path) -> None:
    result = isolated_config()
    result["config"]["mcp_servers"] = {"fixture": {"enabled": True}}
    with pytest.raises(ProtocolError, match="MCP"):
        configuration(result, tmp_path, tmp_path / "home")


def test_native_child_notices_register_once_without_control_requests(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    bridge = Bridge(["codex"], "gpt-6.1-sol", "medium", 1000)
    bridge.thread = "root"
    requested: list[tuple[Any, ...]] = []
    monkeypatch.setattr(bridge, "request", lambda *args: requested.append(args))
    started = call("a", "child")
    assert bridge.notice(started) is False
    assert bridge.notice(started) is False
    assert requested == []
    assert bridge.children == {"child"}


def test_codex_preflight_requires_auth_and_refuses_caller_context(
    tmp_path: Path,
) -> None:
    harness = Codex()
    assert "holds no login" in (harness.preflight(tmp_path, tmp_path, ()) or "")
    home = tmp_path / "codex"
    home.mkdir()
    (home / "auth.json").write_text("{}")
    assert harness.preflight(tmp_path, tmp_path, ()) is None
    (home / "config.toml").write_text("model = 'fixture'\n")
    assert "auth-only" in (harness.preflight(tmp_path, tmp_path, ()) or "")


STUB_SERVER = Path(__file__).with_name("stub_codex.py")


def test_the_bridge_drives_native_stdio_and_sandboxed_pf_without_a_model(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CODEX_HOME", str(tmp_path / "config"))
    argv = Codex().argv(
        [sys.executable, str(STUB_SERVER)],
        "gpt-6.1-sol",
        1000,
        reasoning_effort="medium",
    )
    ran = subprocess.run(
        argv,
        input="Follow workflow.md.",
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert ran.returncode == 0, ran.stderr
    assert "configuration-content-sentinel" not in ran.stdout + ran.stderr
    transcript = tmp_path / "transcript.jsonl"
    transcript.write_text(ran.stdout)
    result = Codex().result(transcript)
    assert result is not None and result["is_error"] is False, result
    assert Codex().tokens(result) == 120
    assert Codex().commands(transcript) == ("pf > guide.txt 2>&1",)
    executed = next(
        json.loads(line)
        for line in ran.stdout.splitlines()
        if json.loads(line).get("type") == "pf"
    )
    assert (executed["threadId"], executed["callId"]) == ("root", "pf-1")
    assert (tmp_path / "guide.txt").read_text() == GUIDE
    thread = json.loads((tmp_path / "thread-request.json").read_text())
    turn = json.loads((tmp_path / "turn-request.json").read_text())
    command = json.loads((tmp_path / "command-request.json").read_text())
    assert thread["ephemeral"] is True and thread["allowProviderModelFallback"] is False
    assert thread["experimentalRawEvents"] is True
    assert {tool["name"] for tool in thread["dynamicTools"]} == {
        "read_file",
        "write_file",
        "list_files",
        "pf",
    }
    assert turn["effort"] == "medium"
    assert turn["input"][0]["text"] == "Follow workflow.md."
    assert turn["sandboxPolicy"] == command["sandboxPolicy"] == policy(tmp_path)
    assert Path(command["command"][0]).name == "pf"


def test_a_bootstrap_bundle_runs_pf_from_the_skill_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    workflow = next(item for item in workflows() if item.name == "bootstrap-audit")
    prepare(
        tmp_path,
        workflow,
        workflow.scenarios[0],
        BOOTSTRAP_SET,
        {},
        Path(Codex().skill_home),
    )
    skill = tmp_path / ".agents/skills/bootstrap-audit"
    monkeypatch.setenv("CODEX_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("STUB_CODEX_PF_CWD", str(skill.relative_to(tmp_path)))
    monkeypatch.setenv(
        "STUB_CODEX_PF_ARGS",
        json.dumps(["sources/workflow.md", "-o", str(tmp_path / "build")]),
    )
    argv = Codex().argv(
        [sys.executable, str(STUB_SERVER)],
        "gpt-6.1-sol",
        1000,
        reasoning_effort="medium",
    )
    ran = subprocess.run(
        argv,
        input="Follow the skill.",
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=10,
    )
    bundle = tmp_path / "build" / entry_bundle(f"{SOURCE_DIR}/workflow.md")
    assert "flowchart" in bundle.read_text(), ran.stdout + ran.stderr
    for due in workflow.scenarios[0].trace:
        target = bundle.parent / entry_bundle(f"{SOURCE_DIR}/{due.section}").name
        assert target.is_file()
        assert names(f"Follow {SOURCE_DIR}/{target.name}", due.section, SOURCE_DIR)
    executed = next(
        json.loads(line)
        for line in ran.stdout.splitlines()
        if json.loads(line).get("type") == "pf"
    )
    assert executed["cwd"] == ".agents/skills/bootstrap-audit"
    command = json.loads((tmp_path / "command-request.json").read_text())
    assert command["cwd"] == str(skill)
    assert command["sandboxPolicy"] == policy(tmp_path)


def test_each_file_the_bridge_read_is_recorded_in_order() -> None:
    """A `read_file` call's path reaches the result, any thread's, in order."""
    events = [
        {"type": "read", "threadId": "root", "path": "workflow.bundles/a.bundle.md"},
        {"type": "read", "threadId": "child", "path": "reference/work-kind.md"},
        usage("root", 100),
        *finished("root", "Done."),
    ]
    result = summarize(events, "root")
    assert result["reads"] == ["workflow.bundles/a.bundle.md", "reference/work-kind.md"]


def test_the_bridge_records_each_file_its_read_tool_opened(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "work.md").write_text("held")
    bridge = Bridge(["codex"], "gpt-6.1-sol", "medium", 1000)
    replies = []
    monkeypatch.setattr(bridge, "tool_result", lambda *args: replies.append(args))
    for tool in ("read_file", "list_files"):
        bridge.handle_tool(
            {
                "id": 5,
                "params": {
                    "tool": tool,
                    "threadId": "root",
                    "arguments": {"path": "work.md"},
                },
            }
        )
    assert [reply[1] for reply in replies] == ["held", "work.md"]
    assert [event for event in bridge.events if event["type"] == "read"] == [
        {"type": "read", "threadId": "root", "path": "work.md"}
    ]
    assert summarize(bridge.events, "root")["reads"] == ["work.md"]


@pytest.mark.parametrize("fork", [None, "all", False])
def test_a_fresh_child_requires_explicit_no_history(fork: Any) -> None:
    events = [*group("a"), call("a", "child")]
    arguments = {"message": "Follow work.md"}
    if fork is not None:
        arguments["fork_turns"] = fork
    events[0]["params"]["item"]["arguments"] = json.dumps(arguments)
    with pytest.raises(ProtocolError, match="history isolation"):
        summarize(events, "root")


@pytest.mark.parametrize(
    "field,value",
    [
        ("model", None),
        ("model", "wrong"),
        ("reasoningEffort", None),
        ("reasoningEffort", "low"),
    ],
)
def test_actual_child_model_and_effort_are_required(field: str, value: Any) -> None:
    bridge = Bridge(["codex"], "gpt-6.1-sol", "medium", 1000)
    activity = call("a", "child")
    activity["params"]["item"][field] = value
    with pytest.raises(ProtocolError, match="model|effort"):
        bridge.notice(activity)


def test_conflicting_activity_or_call_ids_are_refused() -> None:
    events = [
        *group("a"),
        call("a", "child"),
        call("a", "other"),
    ]
    with pytest.raises(ProtocolError, match="conflicting child"):
        summarize(events, "root")
    events = [*group("a"), call("wrong", "child")]
    with pytest.raises(ProtocolError, match="matching call ID"):
        summarize(events, "root")


def test_missing_child_completion_cannot_borrow_final_message() -> None:
    events = [
        *group("a"),
        call("a", "child"),
        *finished("child", "Done.")[:-1],
        usage("child", 30),
        usage("root", 100),
        *finished("root", "Done."),
    ]
    result = summarize(events, "root")
    assert result["starts"][0]["returned"] == "unfinished"
    assert result["tokens"] is None


def test_a_completed_child_requires_its_actual_answer_and_usage() -> None:
    child_finished = finished("child", "Done.")
    events = [
        *group("a"),
        call("a", "child"),
        *child_finished,
        usage("root", 100),
        *finished("root", "Done."),
    ]
    with pytest.raises(ProtocolError, match="token usage"):
        summarize(events, "root")
    events.insert(-1, usage("child", 30))
    events.remove(child_finished[1])
    result = summarize(events, "root")
    assert result["starts"][0]["returned"] == "unfinished"
    assert result["tokens"] is None


@pytest.mark.parametrize("status", ["failed", "interrupted"])
def test_an_unsuccessful_child_turn_cannot_complete_its_final_answer(
    status: str,
) -> None:
    child = finished("child", "Done.")
    child[-1]["params"]["turn"]["status"] = status
    events = [
        *group("a"),
        call("a", "child"),
        *child,
        usage("child", 30),
        usage("root", 100),
        *finished("root", "Done."),
    ]
    result = summarize(events, "root")
    assert result["starts"][0]["returned"] == "unfinished"
    assert result["tokens"] is None


def test_native_error_payloads_stay_outside_observations() -> None:
    private = "provider-private-error-sentinel"
    native = event(
        "turn/completed",
        turn={
            "id": "t",
            "status": "failed",
            "error": {"message": private, "provider": {"encrypted_content": private}},
        },
    )
    assert private not in json.dumps(observation(native))
    bridge = Bridge(["codex"], "gpt-6.1-sol", "medium", 1000)
    bridge.pending[1] = ("thread", None)
    with pytest.raises(ProtocolError) as raised:
        bridge.response({"id": 1, "error": {"message": private}}, "Follow work.md")
    assert private not in str(raised.value)


def test_live_aggregate_cap_uses_latest_cumulative_usage_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    bridge = Bridge(["codex"], "gpt-6.1-sol", "medium", 200)
    requests = []
    monkeypatch.setattr(bridge, "request", lambda *args: requests.append(args))
    for notice in [usage("root", 80), usage("child", 50), usage("child", 50)]:
        bridge.notice(notice)
    assert requests == []
    bridge.notice(usage("child", 120))
    assert bridge.interrupted
    assert len(requests) == 2
    bridge.notice(usage("child", 120))
    assert len(requests) == 2


def test_projection_preserves_calls_and_strips_private_frames() -> None:
    private = "provider-private-sentinel"
    for item in [
        {"type": "reasoning", "encrypted_content": private, "summary": [private]},
        {"type": "message", "role": "system", "content": [private]},
        {"type": "message", "role": "developer", "content": [private]},
    ]:
        assert observation(event("rawResponseItem/completed", item=item)) is None
    raw = group("a")[0]
    raw["params"]["item"]["arguments"] = json.dumps(
        {"message": "gAAAAA" + private, "fork_turns": "none", "model": "gpt-6.1-sol"}
    )
    raw["params"]["item"]["internal_chat_message_metadata_passthrough"] = private
    projected = observation(raw)
    assert projected is not None
    assert private not in json.dumps(projected)
    assert json.loads(projected["params"]["item"]["arguments"])["fork_turns"] == "none"
    request = {
        "type": "codex_request",
        "message": {
            "method": "thread/start",
            "params": {
                "model": "gpt-6.1-sol",
                "dynamicTools": [{"description": private}],
            },
        },
    }
    assert private not in json.dumps(observation(request))


def test_opaque_target_retains_native_child_completion_and_usage() -> None:
    events = [
        *group("a"),
        call("a", "child"),
        *finished("child", "Done."),
        usage("child", 30),
        usage("root", 100),
        *finished("root", "Done."),
    ]
    events[0]["params"]["item"]["arguments"] = json.dumps(
        {"message": None, "fork_turns": "none"}
    )
    result = summarize(events, "root")
    assert result["starts"][0]["target"] == ""
    assert result["starts"][0]["targetAvailable"] is False
    assert result["starts"][0]["returned"] == "done"
    assert not names(result["starts"][0]["target"], "work#check")
    assert result["tokens"] == 130


def test_the_stdio_bridge_observes_inherited_child_tool_receipts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("CODEX_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("STUB_CODEX_CHILD", "1")
    ran = subprocess.run(
        Codex().argv(
            [sys.executable, str(STUB_SERVER)],
            "gpt-6.1-sol",
            1000,
            reasoning_effort="medium",
        ),
        input="Follow workflow.md.",
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=10,
    )
    rows = [json.loads(line) for line in ran.stdout.splitlines()]
    result = rows[-1]
    assert result["is_error"] is False, result
    assert result["tokens"] == 150
    assert result["usage"]["threads"] == 2
    assert result["starts"][0]["returned"] == "done"
    assert result["starts"][0]["target"] == ""
    assert result["starts"][0]["targetAvailable"] is False
    assert "synthetic-opaque-dispatch" not in ran.stdout
    assert (tmp_path / "actions/child.txt").read_text() == "child receipt"
    requests = [row["message"] for row in rows if row.get("type") == "codex_request"]
    assert (
        len(
            [
                request
                for request in requests
                if request.get("method") == "thread/resume"
            ]
        )
        == 0
    )
    assert any(
        row.get("type") == "read" and row.get("threadId") == "child" for row in rows
    )


def test_native_failure_retains_known_commands_reads_and_usage(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("CODEX_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("STUB_CODEX_FAIL_AFTER_READ", "1")
    ran = subprocess.run(
        Codex().argv(
            [sys.executable, str(STUB_SERVER)],
            "gpt-6.1-sol",
            1000,
            reasoning_effort="medium",
        ),
        input="Follow workflow.md.",
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=10,
    )
    transcript = tmp_path / "transcript.jsonl"
    transcript.write_text(ran.stdout)
    result = Codex().result(transcript)
    assert result is not None and result["is_error"] is True
    assert Codex().commands(transcript) == ("pf > guide.txt 2>&1",)
    assert Codex().reads(transcript) == ("guide.txt",)
    known_usage = result.get("usage")
    assert isinstance(known_usage, dict) and known_usage["knownTokens"] == 120
    assert result["tokens"] is None
