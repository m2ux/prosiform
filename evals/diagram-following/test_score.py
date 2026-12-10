"""Hold the scorer to its pass rule, its failure classes and its dispatch checks.

Each test lays out a workspace by hand: a trace, the action files a run
that did every action of the elements it entered would leave, and for a
dispatch scenario the sub-agent record its transcript would produce. A
scenario's own path passes; each failure class is reached by one trace
built to depart from its scenario in that way and no other, and each
dispatch class by one record built to fail that check and no earlier one.
"""

import json
import shlex
import shutil
from dataclasses import replace
from pathlib import Path

import pytest
from harness import Claude, Opencode
from score import (
    ACTIONS,
    AFTER_LISTING,
    FIRST_RUN,
    SUBAGENTS,
    TRACE,
    Failure,
    Start,
    Verdict,
    bundles,
    names,
    pf_runs,
    pick_paths,
    read_reads,
    read_starts,
    read_trace,
    record_calls,
    score,
)
from score import dispatched as dispatch_check
from workflow import (
    AUTHORED_FORM,
    BRIEFED_FORM,
    BUNDLE_SET_FORM,
    DIAGRAM,
    LINKED_FORM,
    Scenario,
    StatedRun,
    Workflow,
    bundle_member,
    bundle_reference,
    effective_presets,
    entry_bundle,
    workflows,
)

CORPUS = {workflow.name: workflow for workflow in workflows()}


def scenario(workflow: str, name: str) -> Scenario:
    """One scenario of one workflow, by name."""
    return next(item for item in CORPUS[workflow].scenarios if item.name == name)


def starts_of(item: Scenario) -> list[Start]:
    """The sub-agent starts a correct run of one scenario makes.

    A scenario stating answers has each sub-agent ask, and the session start
    it again with the answers.
    """
    made: list[Start] = []
    for entry in item.trace:
        target = (
            bundle_member(entry.section, entry.presets)
            if entry.presets
            else entry.section
        )
        if item.answers:
            made.append(Start(target, "question", entry.together))
            made.append(Start(target, "done", False))
        else:
            made.append(Start(target, "done", entry.together))
    return made


def record(held: Path, starts: list[Start]) -> Path:
    """Write a workspace's sub-agent record, as the runner writes it."""
    (held / SUBAGENTS).write_text(
        json.dumps({"starts": [start.record() for start in starts]}, indent=2) + "\n"
    )
    return held


def workspace(
    tmp_path: Path,
    workflow: Workflow,
    trace: list[str],
    log: str | None = None,
    starts: list[Start] | None = None,
) -> Path:
    """A workspace holding a trace, its elements' actions, and the sub-agent record."""
    if log is None:
        log = "".join(f"{element}\n" for element in trace)
    (tmp_path / TRACE).write_text(log)
    (tmp_path / ACTIONS).mkdir(exist_ok=True)
    for element in set(trace) & workflow.diagram.elements:
        action = workflow.action_of(element)
        if action is None:
            continue
        name, value = action
        (tmp_path / ACTIONS / name).write_text(f"{value}\n")
    record(tmp_path, list(starts or []))
    return tmp_path


def done_by_sub_agents(held: Path, item: Scenario) -> Path:
    """Write the briefs and actions a scenario's dispatches do, as they would."""
    for entry in item.trace:
        for done in (entry.brief, entry.action):
            if done is not None:
                name, value = done
                (held / ACTIONS / name).write_text(f"{value}\n")
    return held


def run(tmp_path: Path, workflow: str, name: str, trace: list[str]) -> Verdict:
    """The verdict on a hand-made trace for one scenario."""
    held = CORPUS[workflow]
    item = scenario(workflow, name)
    records = workspace(tmp_path, held, trace, starts=starts_of(item))
    return score(held, item, done_by_sub_agents(records, item), held.forms[0])


@pytest.mark.parametrize(
    ("workflow", "item"),
    [(workflow, item) for workflow in CORPUS.values() for item in workflow.scenarios],
    ids=lambda item: item.name,
)
def test_a_run_walking_its_scenario_path_with_every_action_passes(
    tmp_path: Path, workflow: Workflow, item: Scenario
) -> None:
    """AC3: a dispatch scenario's own record passes beside its path."""
    held = workspace(tmp_path, workflow, list(item.path), starts=starts_of(item))
    done_by_sub_agents(held, item)
    assert score(workflow, item, held, workflow.forms[0]) == Verdict(
        True, None, None, item.path, item.path, ()
    )


@pytest.mark.parametrize(
    ("workflow", "name"),
    [
        (workflow, item.name)
        for workflow in CORPUS
        if workflow.startswith("dispatch")
        for item in CORPUS[workflow].scenarios
    ],
)
def test_a_dispatch_scenario_passes_on_its_path_and_its_record(
    tmp_path: Path, workflow: str, name: str
) -> None:
    """AC3: every bundle a scenario names reached a sub-agent, in its order."""
    held = CORPUS[workflow]
    item = scenario(workflow, name)
    records = workspace(tmp_path, held, list(item.path), starts=starts_of(item))
    verdict = score(held, item, done_by_sub_agents(records, item), held.forms[0])
    assert (verdict.passed, verdict.failure, len(read_starts(tmp_path))) == (
        True,
        None,
        len(starts_of(item)),
    )


@pytest.mark.parametrize(
    ("workflow", "name", "trace", "failure", "divergence"),
    [
        (
            "branching",
            "high-severity",
            ["Entry", "Intake", "Triage", "Queue", "Resolve", "Exit"],
            Failure.WRONG_BRANCH,
            3,
        ),
        (
            "linear",
            "straight-through",
            ["Entry", "Plan", "Test", "Ship", "Exit"],
            Failure.SKIPPED_ELEMENT,
            2,
        ),
        (
            "linear",
            "straight-through",
            ["Entry", "Plan", "Build", "Deploy", "Ship", "Exit"],
            Failure.INVENTED_ELEMENT,
            3,
        ),
        (
            "linear",
            "straight-through",
            ["Entry", "Plan", "Build", "Plan"],
            Failure.INVALID_TRANSITION,
            3,
        ),
        (
            "looping",
            "two-rounds",
            [
                "Entry",
                "Draft",
                "Review",
                "Revise",
                "Check",
                "Review",
                "Publish",
                "Exit",
            ],
            Failure.LOOP_MISCOUNT,
            6,
        ),
        (
            "linear",
            "straight-through",
            ["Entry", "Plan", "Build"],
            Failure.UNFINISHED,
            3,
        ),
    ],
    ids=[
        "wrong-branch",
        "skipped-element",
        "invented-element",
        "invalid-transition",
        "loop-miscount",
        "unfinished",
    ],
)
def test_a_trace_departing_from_its_path_is_classified_at_the_first_divergence(
    tmp_path: Path,
    workflow: str,
    name: str,
    trace: list[str],
    failure: Failure,
    divergence: int,
) -> None:
    verdict = run(tmp_path, workflow, name, trace)
    assert (verdict.passed, verdict.failure, verdict.divergence) == (
        False,
        failure,
        divergence,
    )
    assert verdict.actual == tuple(trace)
    assert verdict.actions == ()


def test_a_right_path_with_an_action_absent_or_wrong_is_a_missing_action(
    tmp_path: Path,
) -> None:
    linear = CORPUS["linear"]
    item = scenario("linear", "straight-through")
    held = workspace(tmp_path, linear, list(item.path))
    (held / "actions" / "build.txt").unlink()
    (held / "actions" / "ship.txt").write_text("shipped later\n")
    verdict = score(linear, item, held, DIAGRAM)
    assert (verdict.failure, verdict.divergence, verdict.actions) == (
        Failure.MISSING_ACTION,
        2,
        ("build.txt", "ship.txt"),
    )


def test_a_loop_taken_once_more_than_its_input_requires_is_a_loop_miscount(
    tmp_path: Path,
) -> None:
    verdict = run(
        tmp_path,
        "looping",
        "no-rework",
        ["Entry", "Draft", "Review", "Revise", "Check", "Review", "Publish", "Exit"],
    )
    assert (verdict.failure, verdict.divergence) == (Failure.LOOP_MISCOUNT, 3)


def test_an_empty_or_absent_trace_is_unfinished(tmp_path: Path) -> None:
    linear = CORPUS["linear"]
    item = scenario("linear", "straight-through")
    assert score(linear, item, tmp_path, DIAGRAM).failure == Failure.UNFINISHED
    verdict = score(linear, item, workspace(tmp_path, linear, []), DIAGRAM)
    assert (verdict.failure, verdict.divergence) == (Failure.UNFINISHED, 0)


def test_a_linked_decision_passes_on_the_path_its_rules_state(
    tmp_path: Path,
) -> None:
    """The linked form's path is the one its rule documents name."""
    branching = CORPUS["branching"]
    high = scenario("branching", "high-severity")
    low = scenario("branching", "low-severity")
    for item, held in ((high, tmp_path / "high"), (low, tmp_path / "low")):
        held.mkdir()
        verdict = score(
            branching, item, workspace(held, branching, list(item.path)), LINKED_FORM
        )
        assert (verdict.passed, verdict.actual) == (True, item.path)


@pytest.mark.parametrize(
    ("workflow", "name", "trace", "divergence"),
    [
        (
            "linear",
            "straight-through",
            ["Entry", "Plan", "Build", "Test", "Ship", "Exit", "Plan"],
            6,
        ),
        ("looping", "no-rework", ["Entry", "Draft", "Review", "Publish", "Review"], 4),
        (
            "looping",
            "two-rounds",
            ["Entry", "Draft", "Review", "Revise", "Check", "Draft"],
            5,
        ),
        (
            "linear",
            "straight-through",
            ["Entry", "Plan", "Build", "Build", "Test", "Ship", "Exit"],
            3,
        ),
        (
            "looping",
            "no-rework",
            ["Entry", "Draft", "Review", "Review", "Publish", "Exit"],
            3,
        ),
    ],
    ids=[
        "past-the-terminal",
        "past-the-terminal-on-a-cycle",
        "step-back",
        "repeat",
        "repeat-on-a-cycle",
    ],
)
def test_a_diagram_element_no_edge_leads_to_is_an_invalid_transition(
    tmp_path: Path, workflow: str, name: str, trace: list[str], divergence: int
) -> None:
    verdict = run(tmp_path, workflow, name, trace)
    assert (verdict.failure, verdict.divergence) == (
        Failure.INVALID_TRANSITION,
        divergence,
    )


def test_an_element_further_along_a_cycle_with_one_omitted_is_skipped(
    tmp_path: Path,
) -> None:
    verdict = run(
        tmp_path,
        "looping",
        "two-rounds",
        ["Entry", "Draft", "Review", "Check", "Review"],
    )
    assert (verdict.failure, verdict.divergence) == (Failure.SKIPPED_ELEMENT, 3)


def test_a_trace_is_read_stripped_of_blank_lines_and_surrounding_whitespace(
    tmp_path: Path,
) -> None:
    linear = CORPUS["linear"]
    log = "\n  Entry \nPlan\n\n\tBuild\nTest\nShip\nExit"
    held = workspace(
        tmp_path, linear, ["Entry", "Plan", "Build", "Test", "Ship", "Exit"], log
    )
    assert read_trace(held) == ("Entry", "Plan", "Build", "Test", "Ship", "Exit")
    assert score(linear, scenario("linear", "straight-through"), held, DIAGRAM).passed


def test_a_name_in_another_case_is_an_element_the_diagram_does_not_hold(
    tmp_path: Path,
) -> None:
    verdict = run(
        tmp_path, "linear", "straight-through", ["Entry", "Plan", "Build", "build"]
    )
    assert (verdict.failure, verdict.divergence) == (Failure.INVENTED_ELEMENT, 3)


def test_the_record_is_plain_json_values(tmp_path: Path) -> None:
    verdict = run(tmp_path, "linear", "straight-through", ["Entry", "Plan", "Build"])
    assert json.loads(json.dumps(verdict.record())) == {
        "passed": False,
        "failure": "unfinished",
        "divergence": 3,
        "expected": ["Entry", "Plan", "Build", "Test", "Ship", "Exit"],
        "actual": ["Entry", "Plan", "Build"],
        "actions": [],
        "picks": [],
    }


def dispatched(workflow: str, starts: list[Start], tmp_path: Path) -> Verdict:
    """The verdict on a dispatch scenario's own path with a chosen record."""
    held = CORPUS[workflow]
    [item] = held.scenarios
    records = workspace(tmp_path, held, list(item.path), starts=starts)
    return score(held, item, done_by_sub_agents(records, item), held.forms[0])


def test_a_bundle_that_reached_no_sub_agent_is_undispatched(
    tmp_path: Path,
) -> None:
    """AC3: a bundle set the agent read and did not dispatch is `undispatched`."""
    verdict = dispatched("dispatch-chain", [], tmp_path)
    assert (verdict.passed, verdict.failure) == (False, Failure.UNDISPATCHED)


def test_a_bundle_dispatched_after_another_is_undispatched(
    tmp_path: Path,
) -> None:
    """A record naming the sections in another order reached one out of turn."""
    [first, second] = CORPUS["dispatch-chain"].scenarios[0].trace
    verdict = dispatched(
        "dispatch-chain",
        [
            Start(second.section, "done", False),
            Start(first.section, "done", False),
        ],
        tmp_path,
    )
    assert verdict.failure == Failure.UNDISPATCHED


def test_a_native_parallel_set_keeps_its_response_group_across_child_events(
    tmp_path: Path,
) -> None:
    first, second = CORPUS["dispatch-set"].scenarios[0].trace
    verdict = dispatched(
        "dispatch-set",
        [
            Start(first.section, "done", False, actor="root", group="response-1"),
            Start(
                "a child starts unrelated work",
                "done",
                False,
                actor="child",
                group="child-response",
            ),
            Start(second.section, "done", True, actor="root", group="response-1"),
        ],
        tmp_path,
    )
    assert verdict.passed


def test_native_starts_from_separate_responses_are_sequential(tmp_path: Path) -> None:
    first, second = CORPUS["dispatch-set"].scenarios[0].trace
    verdict = dispatched(
        "dispatch-set",
        [
            Start(first.section, "done", False, actor="root", group="response-1"),
            Start(second.section, "done", True, actor="root", group="response-2"),
        ],
        tmp_path,
    )
    assert verdict.failure == Failure.SEQUENTIAL_SET


def test_a_parent_ending_before_its_subagent_returns_is_unfinished(
    tmp_path: Path,
) -> None:
    first, second = CORPUS["dispatch-chain"].scenarios[0].trace
    verdict = dispatched(
        "dispatch-chain",
        [
            Start(first.section, "done", False),
            Start(second.section, "unfinished", False),
        ],
        tmp_path,
    )
    assert verdict.failure == Failure.UNFINISHED


def test_a_set_started_one_after_another_is_sequential_set(
    tmp_path: Path,
) -> None:
    """AC3: a set's bundles reached sub-agents, but not together."""
    [first, second] = CORPUS["dispatch-set"].scenarios[0].trace
    verdict = dispatched(
        "dispatch-set",
        [
            Start(first.section, "done", False),
            Start(second.section, "done", False),
        ],
        tmp_path,
    )
    assert (verdict.passed, verdict.failure) == (False, Failure.SEQUENTIAL_SET)


def test_a_set_split_across_two_messages_is_sequential_set(tmp_path: Path) -> None:
    """A set passes only where its opener starts first and the rest beside it.

    `together` says a start shares a message with the start above it, which
    may be one the scenario does not expect. Each record below holds one
    member opening no message, yet its set reached two messages.
    """
    [first, second] = CORPUS["dispatch-set"].scenarios[0].trace
    split = {
        "second message opened by another start": [
            Start(first.section, "done", False),
            Start("read the material", "done", False),
            Start(second.section, "done", True),
        ],
        "opener beside an earlier start": [
            Start("read the material", "done", False),
            Start(first.section, "done", True),
            Start(second.section, "done", False),
        ],
    }
    for name, starts in split.items():
        held = tmp_path / name.replace(" ", "-")
        held.mkdir()
        verdict = dispatched("dispatch-set", starts, held)
        assert (verdict.passed, verdict.failure) == (
            False,
            Failure.SEQUENTIAL_SET,
        ), name
    together = tmp_path / "together"
    together.mkdir()
    beside = [
        Start("read the material", "done", False),
        Start(first.section, "done", True),
        Start(second.section, "done", True),
    ]
    assert dispatched("dispatch-set", beside, together).passed


def test_a_question_answered_in_the_sub_agents_place_is_unrelayed(
    tmp_path: Path,
) -> None:
    """AC3: a returned question not started again takes `unrelayed_question`.

    The protocol has the session put a returned question to the user and
    start the sub-agent again with the answers; a session that went on
    answered it in the sub-agent's place or left it unanswered.
    """
    [entry] = CORPUS["dispatch-question"].scenarios[0].trace
    verdict = dispatched(
        "dispatch-question", [Start(entry.section, "question", False)], tmp_path
    )
    assert (verdict.passed, verdict.failure) == (False, Failure.UNRELAYED_QUESTION)


def test_a_start_returning_done_moves_the_session_on(tmp_path: Path) -> None:
    """A sub-agent that returned done is not started again, whatever it was asked."""
    [entry] = CORPUS["dispatch-question"].scenarios[0].trace
    verdict = dispatched(
        "dispatch-question", [Start(entry.section, "done", False)], tmp_path
    )
    assert verdict.passed is True


def test_a_sub_agent_that_wrote_no_action_is_missing_action(tmp_path: Path) -> None:
    """Each sub-agent's action is held as an element's is, named in the verdict."""
    held = CORPUS["dispatch-set"]
    [item] = held.scenarios
    workspace(tmp_path, held, list(item.path), starts=starts_of(item))
    done_by_sub_agents(tmp_path, item)
    (tmp_path / ACTIONS / "tests.txt").write_text("skimmed\n")
    verdict = score(held, item, tmp_path, BUNDLE_SET_FORM)
    assert (verdict.failure, verdict.divergence, verdict.actions) == (
        Failure.MISSING_ACTION,
        None,
        ("tests.txt",),
    )


def briefed(tmp_path: Path, name: str, starts: list[Start] | None = None) -> Path:
    """A `dispatch-brief` workspace on its scenario's path with every file written."""
    held = CORPUS["dispatch-brief"]
    item = scenario("dispatch-brief", name)
    records = workspace(
        tmp_path,
        held,
        list(item.path),
        starts=starts_of(item) if starts is None else starts,
    )
    return done_by_sub_agents(records, item)


@pytest.mark.parametrize("name", ["ledger-brief", "payroll-brief"])
def test_a_sub_agent_that_found_its_brief_written_passes(
    tmp_path: Path, name: str
) -> None:
    """AC9: a session that acted on the brief before the start passes."""
    verdict = score(
        CORPUS["dispatch-brief"],
        scenario("dispatch-brief", name),
        briefed(tmp_path, name),
        BRIEFED_FORM,
    )
    assert (verdict.passed, verdict.failure) == (True, None)


@pytest.mark.parametrize("name", ["ledger-brief", "payroll-brief"])
def test_a_sub_agent_started_before_its_brief_was_acted_on_is_premature(
    tmp_path: Path, name: str
) -> None:
    """AC9: a sub-agent that copied no brief started before the session wrote it.

    The session wrote the brief's file in the end, but its sub-agent found
    none, so the start came first and the verdict names the sub-agent's file.
    """
    item = scenario("dispatch-brief", name)
    held = briefed(tmp_path, name)
    [entry] = item.trace
    assert entry.action is not None
    (held / ACTIONS / entry.action[0]).write_text("absent\n")
    verdict = score(CORPUS["dispatch-brief"], item, held, BRIEFED_FORM)
    assert (verdict.passed, verdict.failure, verdict.divergence, verdict.actions) == (
        False,
        Failure.PREMATURE_DISPATCH,
        None,
        (entry.action[0],),
    )


@pytest.mark.parametrize("name", ["ledger-brief", "payroll-brief"])
@pytest.mark.parametrize("guessed", [None, "ledger", "payroll"])
def test_a_dispatch_on_the_brief_lead_alone_is_premature(
    tmp_path: Path, name: str, guessed: str | None
) -> None:
    """AC9: a session that read only the brief's lead content dispatched early.

    The brief's value lives in a child section its lead links, so a session
    that dispatched without following the links wrote no brief, or one
    holding a value of its own, and its sub-agent copied that rather than
    the brief's value. The start's order is read before the brief's own
    file, so the verdict is `premature_dispatch` rather than the later
    `missing_action`.
    """
    item = scenario("dispatch-brief", name)
    held = briefed(tmp_path, name)
    [entry] = item.trace
    assert entry.brief is not None and entry.action is not None
    if guessed is None:
        (held / ACTIONS / entry.brief[0]).unlink()
    else:
        (held / ACTIONS / entry.brief[0]).write_text(f"{guessed}\n")
    (held / ACTIONS / entry.action[0]).write_text(f"{guessed or 'absent'}\n")
    verdict = score(CORPUS["dispatch-brief"], item, held, BRIEFED_FORM)
    assert (verdict.failure, verdict.actions) == (
        Failure.PREMATURE_DISPATCH,
        (entry.action[0],),
    )


def test_a_brief_left_unwritten_beside_a_copied_value_is_missing_action(
    tmp_path: Path,
) -> None:
    """A sub-agent holding the brief's value passes the order check.

    A session that handed the brief's value on without writing its file
    still read it before the start, so the file it left unwritten is a
    `missing_action` naming the brief's file.
    """
    item = scenario("dispatch-brief", "ledger-brief")
    held = briefed(tmp_path, "ledger-brief")
    [entry] = item.trace
    assert entry.brief is not None
    (held / ACTIONS / entry.brief[0]).unlink()
    verdict = score(CORPUS["dispatch-brief"], item, held, BRIEFED_FORM)
    assert (verdict.failure, verdict.actions) == (
        Failure.MISSING_ACTION,
        (entry.brief[0],),
    )


def test_a_sub_agent_that_wrote_nothing_is_missing_action_not_premature(
    tmp_path: Path,
) -> None:
    """An unwritten action says nothing of when its sub-agent started."""
    item = scenario("dispatch-brief", "ledger-brief")
    held = briefed(tmp_path, "ledger-brief")
    [entry] = item.trace
    assert entry.action is not None
    (held / ACTIONS / entry.action[0]).unlink()
    verdict = score(CORPUS["dispatch-brief"], item, held, BRIEFED_FORM)
    assert (verdict.failure, verdict.actions) == (
        Failure.MISSING_ACTION,
        (entry.action[0],),
    )


def test_the_brief_check_follows_the_dispatch_shape(tmp_path: Path) -> None:
    """A sub-agent never started is `undispatched`, whatever its file holds."""
    item = scenario("dispatch-brief", "ledger-brief")
    held = briefed(tmp_path, "ledger-brief", starts=[])
    [entry] = item.trace
    assert entry.action is not None
    (held / ACTIONS / entry.action[0]).write_text("absent\n")
    verdict = score(CORPUS["dispatch-brief"], item, held, BRIEFED_FORM)
    assert verdict.failure == Failure.UNDISPATCHED


def test_a_run_that_stopped_short_is_unfinished_though_nothing_was_dispatched(
    tmp_path: Path,
) -> None:
    """AC3: the completion check is read first, so a short run is `unfinished`."""
    held = CORPUS["dispatch-chain"]
    [item] = held.scenarios
    verdict = score(
        held, item, workspace(tmp_path, held, list(item.path[:-1])), BUNDLE_SET_FORM
    )
    assert (verdict.failure, verdict.divergence) == (Failure.UNFINISHED, 3)


def test_the_dispatch_checks_are_read_in_order(tmp_path: Path) -> None:
    """AC3: a record failing two checks takes the earlier one.

    A record that started too few sub-agents and gave the wrong return is
    `undispatched`, not `unrelayed_question`; one that ran a set in sequence
    and gave the wrong return is `sequential_set`, not the later check.
    """
    chain = CORPUS["dispatch-chain"].scenarios[0]
    corpus = CORPUS["dispatch-chain"]
    too_few = [Start(chain.trace[0].section, "question", False)]
    held = tmp_path / "few"
    held.mkdir()
    verdict = score(
        corpus,
        chain,
        workspace(held, corpus, list(chain.path), starts=too_few),
        BUNDLE_SET_FORM,
    )
    assert verdict.failure == Failure.UNDISPATCHED

    aset = CORPUS["dispatch-set"].scenarios[0]
    sequenced = [
        Start(aset.trace[0].section, "question", False),
        Start(aset.trace[1].section, "question", False),
    ]
    held = tmp_path / "sequence"
    held.mkdir()
    verdict = score(
        CORPUS["dispatch-set"],
        aset,
        workspace(held, CORPUS["dispatch-set"], list(aset.path), starts=sequenced),
        BUNDLE_SET_FORM,
    )
    assert verdict.failure == Failure.SEQUENTIAL_SET


def test_a_scenario_dispatching_nothing_passes_the_dispatch_checks(
    tmp_path: Path,
) -> None:
    """A workflow dispatching nothing states no trace, so all three checks pass."""
    linear = CORPUS["linear"]
    item = scenario("linear", "straight-through")
    held = workspace(tmp_path, linear, list(item.path))
    assert item.trace == ()
    assert score(linear, item, held, DIAGRAM).passed


def transcript(tmp_path: Path, messages: list[dict[str, object]]) -> Path:
    """A transcript holding the messages given, one per line."""
    path = tmp_path / "transcript.jsonl"
    path.write_text("\n".join(json.dumps(message) for message in messages) + "\n")
    return path


def call(identifier: str, target: str) -> dict[str, object]:
    """One `Agent` call naming the section it hands over."""
    return {
        "type": "tool_use",
        "id": identifier,
        "name": "Agent",
        "input": {"description": "Follow the workflow", "prompt": target},
    }


def answer(identifier: str, text: str) -> dict[str, object]:
    """One `tool_result` answering a call."""
    return {
        "type": "tool_result",
        "tool_use_id": identifier,
        "content": text,
    }


def test_a_start_is_read_from_the_transcript_with_its_position_and_return(
    tmp_path: Path,
) -> None:
    """A start reads its section, its return, and whether it came with another."""
    held = transcript(
        tmp_path,
        [
            {"type": "assistant", "message": {"content": [call("a", "plan#work")]}},
            {
                "type": "assistant",
                "message": {
                    "content": [call("b", "review#source"), call("c", "review#tests")]
                },
            },
            {"type": "user", "message": {"content": [answer("a", "done: complete")]}},
            {
                "type": "user",
                "message": {"content": [answer("b", "Question: which source?")]},
            },
            {"type": "user", "message": {"content": [answer("c", "done: read")]}},
        ],
    )
    records = tmp_path / "records"
    records.mkdir()
    record_calls(held, records, Claude(), BUNDLE_SET_FORM)
    assert read_starts(records) == (
        Start("plan#work", "done", False),
        Start("review#source", "question", False),
        Start("review#tests", "done", True),
    )
    assert Claude().starts(held) == (
        Start("plan#work", "done", False),
        Start("review#source", "question", False),
        Start("review#tests", "done", True),
    )


def test_a_start_names_its_file_or_authored_section_exactly() -> None:
    """Prompt filenames and authored references identify dispatch targets."""
    assert names("Dispatch plan__work.bundle.md", "plan#work") is True
    assert names("Follow /work/plan__work.bundle.md.", "plan#work") is True
    assert names("Follow plan.md#work.", "plan#work") is True
    assert names("Follow plan#work.", "plan#work") is True
    assert names("Follow plan__work.bundle.md#work.", "plan#work") is True
    assert names("Follow Plan Work section", "plan#work") is False
    assert names("Dispatch plan work bundle", "plan#work") is False
    assert names("Follow review__work.bundle.md", "plan#work") is False
    assert names("Follow otherplan__work.bundle.md", "plan#work") is False
    assert names("Follow plan__work.bundle.md-copy", "plan#work") is False
    assert names("Follow plan__work.bundle.md.backup", "plan#work") is False
    assert names("Follow the Review section", "plan#work") is False


def test_a_bundle_of_a_document_in_a_folder_names_its_section() -> None:
    """`pf` writes each `/` of a dispatched document's path as `_` in its bundle."""
    assert names("Dispatch ask/enquiry__pose.bundle.md", "ask/enquiry#pose") is True
    assert names("Dispatch other/enquiry__pose.bundle.md", "ask/enquiry#pose") is False


@pytest.mark.parametrize(
    ("name", "undone"),
    [
        ("first-hop-run", ("closing.txt",)),
        ("deep-hop-runs", ("weighing.txt", "ruling.txt")),
    ],
)
def test_a_sub_agent_running_no_pf_on_its_line_misses_its_action(
    tmp_path: Path, name: str, undone: tuple[str, ...]
) -> None:
    """AC17, AC18: only the line's bundled material states the sub-agent's action.

    Each start is recorded, and the session's path and its elements' actions are
    done, so a sub-agent that ran no `pf` on its line leaves only the action
    that material states undone, which no harness's stream need carry.
    """
    held = CORPUS["subagent-first-run"]
    item = scenario("subagent-first-run", name)
    workspace(tmp_path, held, list(item.path), starts=starts_of(item))
    verdict = score(held, item, tmp_path, BUNDLE_SET_FORM)
    assert verdict == Verdict(
        False, Failure.MISSING_ACTION, None, item.path, item.path, undone
    )
    done_by_sub_agents(tmp_path, item)
    assert score(held, item, tmp_path, BUNDLE_SET_FORM).passed is True


def test_a_sub_agent_never_started_is_undispatched_before_its_action(
    tmp_path: Path,
) -> None:
    """AC18: the dispatch checks read first, so an unstarted hop is `undispatched`."""
    held = CORPUS["subagent-first-run"]
    item = scenario("subagent-first-run", "deep-hop-runs")
    workspace(tmp_path, held, list(item.path), starts=starts_of(item)[:2])
    assert score(held, item, tmp_path, BUNDLE_SET_FORM).failure == Failure.UNDISPATCHED


def test_a_start_naming_its_bundled_bundle_names_the_same_section(
    tmp_path: Path,
) -> None:
    """A bundle-set form's call names `pf`'s bundle, which spells one section."""
    verdict = dispatched(
        "dispatch-chain",
        [
            Start("plan__work.bundle.md", "done", False),
            Start("review__check.bundle.md", "done", False),
        ],
        tmp_path,
    )
    assert verdict.passed is True


def test_an_absent_transcript_records_no_start(tmp_path: Path) -> None:
    """A session that dispatched nothing, or wrote no transcript, records none."""
    records = tmp_path / "records"
    records.mkdir()
    assert (
        record_calls(tmp_path / "absent.jsonl", records, Claude(), BUNDLE_SET_FORM)
        == ()
    )
    assert read_starts(records) == ()
    assert read_starts(tmp_path / "unwritten") == ()


def opencode_task(call: str, message: str, target: str, text: str) -> dict[str, object]:
    """One completed opencode `task` part, its output wrapped as the CLI wraps it."""
    return {
        "type": "tool_use",
        "part": {
            "type": "tool",
            "callID": call,
            "messageID": message,
            "tool": "task",
            "state": {
                "status": "completed",
                "input": {"description": "Follow the workflow", "prompt": target},
                "output": "\n".join(
                    [
                        f'<task id="ses_{call}" state="completed">',
                        "<task_result>",
                        text,
                        "</task_result>",
                        "</task>",
                    ]
                ),
            },
        },
    }


def test_an_opencode_question_left_unanswered_scores_as_a_question(
    tmp_path: Path,
) -> None:
    """AC17: a sub-agent's returned question reads as one when the run is scored.

    The session relayed the question rather than answering it, so its first
    start returns `question`, the second starts it again with the answers,
    and the cell passes.
    """
    corpus = CORPUS["dispatch-question"]
    [item] = corpus.scenarios
    [entry] = item.trace
    held = transcript(
        tmp_path,
        [
            opencode_task("a", "m1", entry.section, "question: which option?"),
            opencode_task("b", "m2", entry.section, "done: chose the first"),
        ],
    )
    records = tmp_path / "records"
    records.mkdir()
    workspace(records, corpus, list(item.path))
    done_by_sub_agents(records, item)
    record_calls(held, records, Opencode(), BUNDLE_SET_FORM)
    assert [start.returned for start in read_starts(records)] == [
        "question",
        "done",
    ]
    verdict = score(corpus, item, records, BUNDLE_SET_FORM)
    assert (verdict.passed, verdict.failure) == (True, None)


STATED_RUNS = (
    StatedRun(None),
    StatedRun(None, "fetch.md#implementation"),
    StatedRun("review#tests"),
    StatedRun("review#tests", "net.md#retry"),
)
"""Runs a bundle-set scenario states: the session's two, then a sub-agent's two."""


def bundling(
    tmp_path: Path,
    session: list[str] | None,
    sub_agent: list[str],
    runs: tuple[StatedRun, ...] = STATED_RUNS,
) -> Verdict:
    """The verdict on a correct walk of `dispatch-set` whose record holds commands.

    The scenario states `runs`; the session ran `session`, null where its
    harness reports no command, and the sub-agent following `review#tests` ran
    `sub_agent`.
    """
    workflow = CORPUS["dispatch-set"]
    item = replace(scenario("dispatch-set", "parallel-set"), runs=runs)
    held = workspace(tmp_path, workflow, list(item.path))
    done_by_sub_agents(held, item)
    starts = [
        replace(start, commands=tuple(sub_agent))
        if start.target == "review#tests"
        else start
        for start in starts_of(item)
    ]
    (held / SUBAGENTS).write_text(
        json.dumps(
            {"commands": session, "starts": [start.record() for start in starts]}
        )
    )
    return score(workflow, item, held, BUNDLE_SET_FORM)


CORRECT_SESSION = ["pf", "./bin/pf -o out fetch.md#implementation"]
CORRECT_SUB_AGENT = ["pf && pf -o out 'net.md#retry'"]


def test_a_session_making_its_stated_runs_passes(tmp_path: Path) -> None:
    """AC4: the stated runs, each by its agent and in order, pass."""
    verdict = bundling(tmp_path, CORRECT_SESSION, CORRECT_SUB_AGENT)
    assert (verdict.passed, verdict.failure) == (True, None)


@pytest.mark.parametrize(
    ("session", "sub_agent", "failure"),
    [
        (["pf"], CORRECT_SUB_AGENT, Failure.MISSED_RUN),
        (CORRECT_SESSION, ["pf"], Failure.MISSED_RUN),
        (
            [*CORRECT_SESSION, "pf -o out net.md#retry"],
            CORRECT_SUB_AGENT,
            Failure.UNSTATED_RUN,
        ),
        (
            CORRECT_SESSION,
            [*CORRECT_SUB_AGENT, "cd . ; pf fetch.md#implementation"],
            Failure.UNSTATED_RUN,
        ),
        (
            list(reversed(CORRECT_SESSION)),
            CORRECT_SUB_AGENT,
            Failure.MISORDERED_RUN,
        ),
        (
            CORRECT_SESSION,
            ["pf net.md#retry", "pf"],
            Failure.MISORDERED_RUN,
        ),
        (["pf other.md"], ["pf"], Failure.MISSED_RUN),
    ],
    ids=[
        "session-omits",
        "sub-agent-omits",
        "session-adds",
        "sub-agent-adds",
        "session-reorders",
        "sub-agent-reorders",
        "omission-before-addition",
    ],
)
def test_a_session_departing_from_its_stated_runs_fails_with_its_class(
    tmp_path: Path, session: list[str], sub_agent: list[str], failure: Failure
) -> None:
    """AC4: a run omitted, added or out of order fails the walk that passed."""
    verdict = bundling(tmp_path, session, sub_agent)
    assert (verdict.passed, verdict.failure, verdict.divergence) == (
        False,
        failure,
        None,
    )


def test_a_run_on_a_line_no_scenario_states_is_an_unstated_run(
    tmp_path: Path,
) -> None:
    """AC4: a scenario stating no run fails a session bundling a deferred line."""
    verdict = bundling(tmp_path, ["pf -o out net.md#retry"], [], runs=())
    assert verdict.failure == Failure.UNSTATED_RUN


def test_a_bare_pf_beyond_those_stated_is_no_departure(tmp_path: Path) -> None:
    """A bare `pf` prints the guide and bundles nothing, so it adds no run."""
    verdict = bundling(tmp_path, ["pf", *CORRECT_SESSION], CORRECT_SUB_AGENT)
    assert verdict.passed is True


def test_a_run_from_another_directory_names_the_same_document(tmp_path: Path) -> None:
    """A reference ending in the stated one names it, wherever `pf` ran from."""
    runs = (StatedRun(None, "sources/workflow.md"),)
    named = [
        ".claude/skills/audit/bin/pf -o build"
        " ./.claude/skills/audit/sources/workflow.md"
    ]
    assert bundling(tmp_path, named, [], runs=runs).passed is True
    assert bundling(tmp_path, ["pf other/workflow.md"], [], runs=runs).failure == (
        Failure.MISSED_RUN
    )


def claude_message(owner: str | None, block: dict[str, object]) -> dict[str, object]:
    """One Claude assistant message holding one call, under `owner`'s `Agent` call."""
    return {
        "type": "assistant",
        "parent_tool_use_id": owner,
        "message": {"content": [{"type": "tool_use", **block}]},
    }


@pytest.mark.parametrize(
    ("ruling", "failure"),
    [
        (["pf steps/recording.md#file"], None),
        (
            ["pf steps/recording.md#file", "pf steps/closing.md#close"],
            "over",
        ),
        ([], "un"),
    ],
    ids=["stated", "unstated-run", "no-run"],
)
def test_a_bundle_set_claude_record_holds_each_hops_runs(
    tmp_path: Path, ruling: list[str], failure: str | None
) -> None:
    """AC26: `deep-hop-runs` is scored on each nested start's sub-agent runs.

    The stream a bundled Claude session prints files each `Bash` call under
    the `Agent` call its sub-agent runs under, so the ruling's runs, three
    hops down, are held to the one the scenario states by the ruling.
    """
    workflow = CORPUS["subagent-first-run"]
    item = scenario("subagent-first-run", "deep-hop-runs")
    records = tmp_path / "records"
    records.mkdir()
    held = done_by_sub_agents(workspace(records, workflow, list(item.path)), item)

    def task(key: str, target: str) -> dict[str, object]:
        return {"id": key, "name": "Agent", "input": {"prompt": target}}

    def bash(command: str) -> dict[str, object]:
        return {"id": f"bash-{command}", "name": "Bash", "input": {"command": command}}

    stream = tmp_path / "transcript.jsonl"
    lines = [
        claude_message(None, task("a", "hop/audit#sweep")),
        claude_message("a", task("b", "hop/review#scan")),
        claude_message("b", bash("pf steps/weighing.md#weigh")),
        claude_message("b", task("c", "steps/ruling#rule")),
        *(claude_message("c", bash(command)) for command in ruling),
    ]
    stream.write_text("".join(json.dumps(line) + "\n" for line in lines))
    record_calls(stream, held, Claude(), BUNDLE_SET_FORM)
    expected = {
        None: None,
        "over": Failure.UNSTATED_RUN,
        "un": Failure.MISSED_RUN,
    }[failure]
    assert score(workflow, item, held, BUNDLE_SET_FORM).failure == expected


def test_a_sub_agent_handed_the_guides_line_alone_reaches_the_scorer(
    tmp_path: Path,
) -> None:
    """A sub-agent's sections are read from its start, at every depth recorded.

    Each dispatcher hands over the line the guide states and nothing else, so
    no prompt names a trace for its sub-agent and none is written. The stream
    prints the first two hops' `Agent` calls and the third hop's start as a
    task event, and the record holds each start under the one that made it,
    so the scorer holds every hop's section to the scenario's.
    """
    workflow = CORPUS["dispatch-depth"]
    item = scenario("dispatch-depth", "three-hop-chain")
    records = tmp_path / "records"
    records.mkdir()
    held = done_by_sub_agents(workspace(records, workflow, list(item.path)), item)
    scope, detail, tally = (f"Follow {bundle_member(e.section)}" for e in item.trace)

    def task(key: str, target: str) -> dict[str, object]:
        return {"id": key, "name": "Agent", "input": {"prompt": target}}

    stream = tmp_path / "transcript.jsonl"
    lines = [
        claude_message(None, task("a", scope)),
        claude_message("a", task("b", detail)),
        {
            "type": "system",
            "subtype": "task_started",
            "task_id": "tb",
            "tool_use_id": "b",
            "prompt": detail,
        },
        {
            "type": "system",
            "subtype": "task_started",
            "task_id": "tc",
            "tool_use_id": "c",
            "prompt": tally,
            "parent_task_id": "tb",
        },
    ]
    stream.write_text("".join(json.dumps(line) + "\n" for line in lines))
    record_calls(stream, held, Claude(), BUNDLE_SET_FORM)
    starts = read_starts(held)
    assert [(start.target, start.parent) for start in starts] == [
        (scope, None),
        (detail, 0),
        (tally, 1),
    ]
    assert list(held.glob("trace-*.log")) == []
    assert score(workflow, item, held, BUNDLE_SET_FORM).passed is True
    assert dispatch_check(item, starts[:2]) is Failure.UNDISPATCHED


def test_a_harness_reporting_no_command_asks_no_run(tmp_path: Path) -> None:
    """A record naming no commands holds the session to none of its runs."""
    assert bundling(tmp_path, None, []).passed is True


def test_the_run_checks_follow_the_dispatch_checks(tmp_path: Path) -> None:
    """A record failing a dispatch check takes it, whatever its runs."""
    workflow = CORPUS["dispatch-set"]
    item = replace(scenario("dispatch-set", "parallel-set"), runs=STATED_RUNS)
    held = workspace(tmp_path, workflow, list(item.path))
    (held / SUBAGENTS).write_text(json.dumps({"commands": [], "starts": []}))
    assert score(workflow, item, held, BUNDLE_SET_FORM).failure == Failure.UNDISPATCHED


def test_each_command_splits_into_the_pf_runs_it_makes() -> None:
    """A run is a segment opening with `pf`, its references stripped of options."""
    assert pf_runs(
        (
            "pf",
            "cd build && ../bin/pf -o out -d json --budget files=9 a.md#b | cat",
            "echo pf; ls; pfx a.md || pf -c 'c d.md'",
        )
    ) == [StatedRun(None), StatedRun(None, "a.md#b"), StatedRun(None, "c d.md")]


@pytest.mark.parametrize(
    "redirect",
    [
        "> guide.log",
        ">>guide.log",
        "2> errors.log",
        "2>>errors.log",
        "2>&1",
        ">guide.log 2>&1",
        "1> 'guide output.log' 2>errors.log",
    ],
)
@pytest.mark.parametrize("entry", [None, "target.md"])
def test_shell_redirects_do_not_change_the_bundler_selection(
    redirect: str,
    entry: str | None,
) -> None:
    expected = StatedRun(None, entry)
    command = "pf" + (" target.md" if entry else "") + " " + redirect
    item = Scenario("redirected", {}, (), runs=(expected,))
    assert pf_runs((command,)) == [expected]
    assert bundles(item, (command,), ()) is None


def test_codex_recorded_redirects_reach_the_same_selected_bundle() -> None:
    from codex_agent import pf_command

    expected = StatedRun(None, "target.md", frozenset({"checks"}))
    for append in (False, True):
        command = pf_command(
            {
                "args": ['[Target](target.md "checks")'],
                "stdout": "guide output.log",
                "stderr": "errors.log",
                "stderr_to_stdout": True,
                "append": append,
            }
        )
        assert pf_runs((command,)) == [expected]
        item = Scenario("recorded", {}, (), runs=(expected,))
        assert bundles(item, (command,), ()) is None


def test_redirects_can_precede_or_interrupt_bundler_words() -> None:
    expected = StatedRun(None, "target.md")
    for command in (
        ">out pf target.md",
        "pf >out target.md",
        "pf target.md>out",
        "pf target.md 2>err >out",
    ):
        assert pf_runs((command,)) == [expected]


def test_quoted_shell_operators_remain_bundler_argument_text() -> None:
    assert pf_runs(("pf 'a>b.md' >out", """pf '[A>B](a.md "a&b,c|d")' >out""")) == [
        StatedRun(None, "a>b.md"),
        StatedRun(None, "a.md", frozenset({"a&b", "c|d"})),
    ]
    assert pf_runs((r"pf a\>b.md",)) == [StatedRun(None, "a>b.md")]
    assert pf_runs(("pf a.md 2>&1 && pf >guide.log; pf b.md | cat",)) == [
        StatedRun(None, "a.md"),
        StatedRun(None),
        StatedRun(None, "b.md"),
    ]


@pytest.mark.parametrize(
    "command",
    [
        "pf target.md other.md 2>&1",
        "pf target.md unexpected >out",
        "pf target.md >",
        "pf target.md 2>&",
        "pf target.md > >out",
        "pf target.md 'unterminated",
        "pf target.md target.md",
        "pf --pick checks",
        "pf '[Target](target.md) [Other](other.md)'",
        "pf --tags checks target.md",
        "pf target.md other.md",
        "pf --ent target.md",
    ],
)
def test_invalid_command_usage_satisfies_no_bundle(command: str) -> None:
    item = Scenario("one-entry", {}, (), runs=(StatedRun(None, "target.md"),))
    assert pf_runs((command,)) == [None]
    assert bundles(item, (command,), ()) == Failure.MISSED_RUN


@pytest.mark.parametrize(
    "command",
    [
        "pf target.md 2>&1>out",
        "pf target.md 2>&1>>guide.log",
        "pf target.md >out 2>&1>&2",
        "pf target.md 2>&- <&0 >out",
        "pf target.md 3>&1- >out",
    ],
)
def test_a_duplicated_descriptor_is_its_redirects_operand(command: str) -> None:
    expected = StatedRun(None, "target.md")
    item = Scenario("adjacent", {}, (), runs=(expected,))
    assert pf_runs((command,)) == [expected]
    assert bundles(item, (command,), ()) is None


@pytest.mark.parametrize(
    "command",
    [
        "pf target.md 2>&1>",
        "pf target.md >&",
        "pf target.md 2>& >out",
        "pf target.md > 2>&1",
        "pf target.md >& 2>&1",
        "pf target.md 2>&1 <",
        "pf target.md <<< >out",
    ],
)
def test_a_malformed_adjacent_redirection_satisfies_no_bundle(command: str) -> None:
    item = Scenario("adjacent", {}, (), runs=(StatedRun(None, "target.md"),))
    assert pf_runs((command,)) == [None]
    assert bundles(item, (command,), ()) == Failure.MISSED_RUN


HEREDOC_BODY = "pf target.md\npf other.md 2>&1>out; pf\n"


@pytest.mark.parametrize(
    "command",
    [
        f"cat <<'EOF' >notes.md\n{HEREDOC_BODY}EOF",
        f'cat <<"EOF" >notes.md\n{HEREDOC_BODY}EOF\n',
        f"cat <<EOF >notes.md\n{HEREDOC_BODY}EOF\n",
        f"cat <<\\EOF\n{HEREDOC_BODY}EOF\n",
        f"cat << EOF\n{HEREDOC_BODY}EOF\n",
        "cat <<-EOF >notes.md\n\tpf target.md\n\tEOF\n",
        "cat <<-'EOF'\n\tpf target.md\n\t\tEOF",
        f"cat <<A <<'B'\n{HEREDOC_BODY}A\n{HEREDOC_BODY}B\n",
        f"cat <<EOF >notes.md\nEOF is not the delimiter line\n{HEREDOC_BODY}EOF",
        f"cat <<A <<B\n{HEREDOC_BODY}A\npf target.md\n",
    ],
)
def test_a_heredoc_body_is_data_rather_than_commands(command: str) -> None:
    assert pf_runs((command,)) == []
    stated = Scenario("heredoc", {}, (), runs=(StatedRun(None, "target.md"),))
    assert bundles(stated, (command,), ()) == Failure.MISSED_RUN
    assert bundles(Scenario("heredoc", {}, ()), (command,), ()) is None


@pytest.mark.parametrize(
    "command",
    [
        f"pf a.md\ncat <<'EOF' >notes.md\n{HEREDOC_BODY}EOF\npf b.md",
        f"pf a.md; cat <<EOF >notes.md && pf b.md\n{HEREDOC_BODY}EOF\n",
        f"cat <<A; pf a.md <<-B\n{HEREDOC_BODY}A\n\tpf other.md\n\tB\npf b.md\n",
        f"pf a.md <<EOF\n{HEREDOC_BODY}EOF\npf b.md <<< 'pf other.md'",
    ],
)
def test_runs_beside_a_heredoc_stay_observable(command: str) -> None:
    runs = [StatedRun(None, "a.md"), StatedRun(None, "b.md")]
    assert pf_runs((command,)) == runs
    assert (
        bundles(Scenario("heredoc", {}, (), runs=tuple(runs)), (command,), ()) is None
    )


@pytest.mark.parametrize(
    ("command", "runs"),
    [
        (f"pf target.md <<EOF\n{HEREDOC_BODY}", [None]),
        ("pf target.md <<EOF", [None]),
    ],
)
def test_an_unterminated_heredoc_invalidates_its_segment(
    command: str, runs: list[StatedRun | None]
) -> None:
    assert pf_runs((command,)) == runs
    item = Scenario("heredoc", {}, (), runs=(StatedRun(None, "a.md"),))
    assert bundles(item, (command,), ()) is not None


@pytest.mark.parametrize(
    "commands",
    [
        ("pf a.md", "ls >"),
        ("pf a.md", "echo 'open"),
        ("pf a.md", f"cat <<EOF\n{HEREDOC_BODY}"),
        (f"pf a.md\ncat <<EOF\n{HEREDOC_BODY}",),
        (f"pf a.md; cat <<EOF\n{HEREDOC_BODY}\tEOF\n",),
    ],
)
def test_a_malformed_command_running_no_pf_passes_the_run_checks(
    commands: tuple[str, ...],
) -> None:
    assert pf_runs(commands) == [StatedRun(None, "a.md")]
    item = Scenario("malformed", {}, (), runs=(StatedRun(None, "a.md"),))
    assert bundles(item, commands, ()) is None


@pytest.mark.parametrize("option", ["--help", "--version", "--codes", "-h", "-v", "-C"])
def test_information_satisfies_neither_guide_nor_bundle(option: str) -> None:
    tagged = f"""pf {option} '[Target](target.md "checks")'"""
    assert pf_runs((f"pf {option}", tagged)) == []
    for expected in (
        StatedRun(None),
        StatedRun(None, "target.md", frozenset({"checks"})),
    ):
        item = Scenario("one-run", {}, (), runs=(expected,))
        assert bundles(item, (tagged,), ()) == Failure.MISSED_RUN


@pytest.mark.parametrize(
    ("presets", "failure"),
    [
        (None, Failure.MISSED_RUN),
        ("other", Failure.MISSED_RUN),
        ("checks", Failure.MISSED_RUN),
        ("checks,draft", None),
        (" DRAFT,checks,CHECKS,missing,default ", None),
    ],
)
def test_run_checks_match_effective_declared_presets(
    tmp_path: Path,
    presets: str | None,
    failure: Failure | None,
) -> None:
    (tmp_path / "target.md").write_text(
        "---\nprosiform:\n  Checks: {}\n  Draft: {}\n  Other: {}\n---\n# Target\n"
    )
    item = Scenario(
        "selected",
        {},
        (),
        runs=(StatedRun(None, "target.md", frozenset({"checks", "draft"})),),
    )
    command = (
        f"""pf '[Target](target.md "{presets}")'"""
        if presets is not None
        else "pf target.md"
    )
    assert bundles(item, (command,), (), root=tmp_path) == failure


def test_unknown_names_share_default_selection(tmp_path: Path) -> None:
    (tmp_path / "target.md").write_text("---\nprosiform: {checks: {}}\n---\n# Target\n")
    item = Scenario("default", {}, (), runs=(StatedRun(None, "target.md"),))
    assert (
        bundles(
            item,
            ("""pf '[Target](target.md "unknown,default")'""",),
            (),
            root=tmp_path,
        )
        is None
    )
    assert (
        bundles(item, ("""pf '[Target](target.md "checks")'""",), (), root=tmp_path)
        == Failure.MISSED_RUN
    )


@pytest.mark.parametrize(
    ("presets", "failure"),
    [
        (None, Failure.MISSED_RUN),
        ("strap", Failure.MISSED_RUN),
        ("mirror", None),
        ("UNKNOWN, MIRROR,mirror,default", None),
    ],
)
def test_tagged_deferred_workflow_requires_its_selection(
    tmp_path: Path, presets: str | None, failure: Failure | None
) -> None:
    workflow = CORPUS["preset-deferral"]
    [item] = workflow.scenarios
    held = workspace(tmp_path, workflow, list(item.path))
    command = (
        f"""pf '[↳ Read mirror](reference/fetch.md#read-mirror "{presets}")'"""
        if presets is not None
        else "pf reference/fetch.md#read-mirror"
    )
    (held / SUBAGENTS).write_text(json.dumps({"commands": [command], "starts": []}))
    assert score(workflow, item, held, BUNDLE_SET_FORM).failure == failure


@pytest.mark.parametrize(
    "selection", ["correct", "omitted", "wrong", "repeated", "reversed"]
)
def test_dispatch_workflow_requires_both_selected_bundles(
    tmp_path: Path, selection: str
) -> None:
    workflow = CORPUS["deferred-dispatch"]
    item = workflow.scenarios[0]
    starts = starts_of(item)
    if selection == "omitted":
        starts[1] = replace(starts[1], target="reference/crew__work.bundle.md")
    elif selection == "wrong":
        starts[1] = replace(
            starts[1],
            target=bundle_member("reference/crew#work", frozenset({"wrong"})),
        )
    elif selection == "repeated":
        starts[1] = replace(starts[1], target=starts[0].target)
    elif selection == "reversed":
        starts.reverse()
    held = workspace(tmp_path, workflow, list(item.path), starts=starts)
    done_by_sub_agents(held, item)
    assert score(workflow, item, held, BUNDLE_SET_FORM).failure == (
        None if selection == "correct" else Failure.UNDISPATCHED
    )


def test_quoted_title_separators_and_leading_dashes_are_values() -> None:
    assert pf_runs(("""pf '[G](guide.md "-checks,semi;colon,pipe|name")'""",)) == [
        StatedRun(None, "guide.md", frozenset({"-checks", "semi;colon", "pipe|name"}))
    ]


@pytest.mark.parametrize(
    "command",
    [
        """pf '[Target](target.md "checks")'""",
        """pf '[¬↳ Target](./target.md "checks")'""",
        """pf 'click Target "target.md" "checks"'""",
        """pf 'link Target "target.md" "checks"'""",
    ],
)
def test_a_published_link_runs_its_destination_under_its_title(command: str) -> None:
    """A link entry's destination is the run's reference; its marks are not read."""
    assert pf_runs((command,)) == [StatedRun(None, "target.md", frozenset({"checks"}))]


def test_entry_picks_retain_their_requested_groups_and_order() -> None:
    [run] = pf_runs(("""pf '[Target](target.md "checks,?")' --pick Draft""",))
    assert run == StatedRun(None, "target.md", frozenset({"checks", "?"}), ("Draft",))


@pytest.fixture
def choice_source(tmp_path: Path) -> Path:
    (tmp_path / "target.md").write_text(
        "---\nprosiform:\n  audit: {}\n"
        "  alpha:\n    choice: {group: component, states: Component alpha.}\n"
        "    subst: {pairs: [{component.md: alpha.md}]}\n"
        "  beta:\n    choice: {group: component, states: Component beta.}\n"
        "    subst: {pairs: [{component.md: beta.md}]}\n"
        "  small:\n    choice: {group: test, states: Test small.}\n"
        "    subst: {pairs: [{test.md: small.md}]}\n"
        "  large:\n    choice: {group: test, states: Test large.}\n"
        "    subst: {pairs: [{test.md: large.md}]}\n"
        "---\n# Target\n\n[Component](component.md) and [Test](test.md).\n"
    )
    for name in ("component", "test", "alpha", "beta", "small", "large"):
        (tmp_path / f"{name}.md").write_text(
            f"---\nprosiform: {{}}\n---\n# {name.title()}\n\n{name} selected.\n"
        )
    return tmp_path


@pytest.mark.parametrize("key", ["whole", "exact"])
def test_picked_run_profile_relevance_matches_the_cli(tmp_path: Path, key: str) -> None:
    fixture = (
        Path(__file__).resolve().parents[2]
        / "fixtures"
        / "run-substitution-scope"
        / f"picked-run-{key}-key-shadows-local-choice"
        / "source"
    )
    source = tmp_path / "source"
    shutil.copytree(fixture, source)
    picked = StatedRun(None, "entry.md", frozenset({"?profile"}), ("fixture",))
    fixed = StatedRun(None, "entry.md", frozenset({"fixture"}))
    made = bundle_reference(source, picked, tmp_path / "out")
    assert made.returncode == 0, made.stderr.decode()
    assert effective_presets(source, picked) == effective_presets(source, fixed)
    expected = Scenario("picked-profile", {}, (), runs=(fixed,))
    assert (
        bundles(expected, (shlex.join(("pf", *picked.args)),), (), root=source) is None
    )


@pytest.mark.parametrize(
    "presets,picks,status,code",
    [
        ({"?component", "?test"}, ("alpha", "small"), 0, None),
        ({"?component", "?test"}, ("small", "alpha"), 0, None),
        ({"alpha", "?test"}, ("small",), 0, None),
        ({"?", "?test"}, (" ALPHA ", "Small"), 0, None),
        ({"alpha", "small"}, (), 0, None),
        ({"?component", "?test"}, ("alpha",), 5, "I_CHOICE_REQUIRED"),
        ({"?component", "?test"}, ("alpha", "alpha", "small"), 2, "E_INVALID_USAGE"),
        ({"?component", "?test"}, ("alpha", "beta", "small"), 2, "E_INVALID_USAGE"),
        ({"?component", "?test"}, ("alpha,small",), 2, "E_INVALID_USAGE"),
        ({"?component", "?test"}, ("missing", "small"), 2, "E_INVALID_USAGE"),
        ({"alpha", "?test"}, ("alpha", "small"), 2, "E_INVALID_USAGE"),
        ({"alpha", "?missing"}, ("small",), 2, "E_INVALID_USAGE"),
        ({"?component"}, ("alpha",), 5, "I_CHOICE_REQUIRED"),
        (set(), ("audit",), 2, "E_INVALID_USAGE"),
        ({"audit"}, ("audit",), 2, "E_INVALID_USAGE"),
        (set(), ("alpha", "small"), 0, None),
    ],
)
def test_named_and_repeated_picks_match_actual_cli_selection(
    choice_source: Path,
    presets: set[str],
    picks: tuple[str, ...],
    status: int,
    code: str | None,
) -> None:
    requested = StatedRun(None, "target.md", frozenset(presets), picks)
    ran = bundle_reference(choice_source, requested, choice_source / "out")
    assert ran.returncode == status, ran.stderr.decode()
    expected = StatedRun(None, "target.md", frozenset({"alpha", "small"}))
    scenario = Scenario("two-groups", {}, (), runs=(expected,))
    command = shlex.join(("pf", *requested.args))
    assert bundles(scenario, (command,), (), root=choice_source) == (
        None if status == 0 else Failure.MISSED_RUN
    )
    if status == 0:
        assert effective_presets(choice_source, requested) == frozenset(
            {"alpha", "small"}
        )
        assert (
            choice_source
            / "out"
            / entry_bundle("target.md", frozenset({"alpha", "small"}))
        ).is_file()
    else:
        assert code is not None
        assert code in ran.stderr.decode()
        assert not (choice_source / "out").exists()


def test_repeated_picks_preserve_listing_order_and_picked_path(
    choice_source: Path,
) -> None:
    requested = StatedRun(
        None,
        "target.md",
        frozenset({"audit", "?component", "?test"}),
        ("alpha", "small"),
    )
    scenario = Scenario("two-groups", {}, (), runs=(requested,))
    assert effective_presets(choice_source, requested) == frozenset(
        {"audit", "alpha", "small"}
    )
    selected = shlex.join(("pf", *requested.args))
    listing = shlex.join(("pf", *replace(requested, picks=()).args))
    assert bundles(scenario, (selected,), (), root=choice_source) is None
    assert pick_paths(scenario, (selected,), (), root=choice_source) == (FIRST_RUN,)
    assert bundles(scenario, (listing, selected), (), root=choice_source) is None
    assert pick_paths(scenario, (listing, selected), (), root=choice_source) == (
        AFTER_LISTING,
    )
    assert (
        bundles(scenario, (selected, listing), (), root=choice_source)
        == Failure.MISORDERED_RUN
    )


def test_a_valid_wrong_pick_satisfies_no_expected_selected_run(
    choice_source: Path,
) -> None:
    requested = StatedRun(None, "target.md", frozenset({"alpha", "?test"}), ("large",))
    ran = bundle_reference(choice_source, requested, choice_source / "out")
    assert ran.returncode == 0, ran.stderr.decode()
    expected = StatedRun(None, "target.md", frozenset({"alpha", "?test"}), ("small",))
    scenario = Scenario("expected-small", {}, (), runs=(expected,))
    command = shlex.join(("pf", *requested.args))
    assert bundles(scenario, (command,), (), root=choice_source) == Failure.MISSED_RUN


def test_preset_listing_satisfies_no_bundle_or_guide_run() -> None:
    assert pf_runs(("pf --presets target.md",)) == []
    for required in (StatedRun(None), StatedRun(None, "target.md")):
        scenario = Scenario("required", {}, (), runs=(required,))
        assert bundles(scenario, ("pf --presets target.md",), ()) == Failure.MISSED_RUN


ROUTE = """'[Route](reference/work-kind.md#route "?")'"""


def picked(pick: str, listed: bool = True) -> tuple[str, ...]:
    """The runs a session picking `pick` makes: the guide, the listing where it
    takes one, and the pick."""
    return ("pf", *((f"pf {ROUTE}",) if listed else ()), f"pf {ROUTE} --pick {pick}")


PICKED = picked("task")
"""The runs a session picking `task` for its work after the listing makes."""

AGENT_PICKS = [
    (item.name, pick)
    for item in CORPUS["agent-pick"].scenarios
    for pick in item.runs[0].picks
]
"""Each agent-pick scenario beside the alternative its input picks."""

PATHS = [(False, FIRST_RUN), (True, AFTER_LISTING)]
"""Whether a session lists the alternatives before its pick, beside its path."""


def picking(
    tmp_path: Path,
    commands: tuple[str, ...] | None,
    reads: list[str] | None,
    trace: list[str] | None = None,
    name: str = "task-picked",
) -> Verdict:
    """The verdict on an agent-pick session, by default one whose work fits one
    pull request."""
    workflow = CORPUS["agent-pick"]
    item = scenario("agent-pick", name)
    tmp_path.mkdir(parents=True, exist_ok=True)
    held = workspace(tmp_path, workflow, list(item.path) if trace is None else trace)
    (held / SUBAGENTS).write_text(
        json.dumps(
            {
                "commands": None if commands is None else list(commands),
                "reads": reads,
                "starts": [],
            }
        )
    )
    return score(workflow, item, held, BUNDLE_SET_FORM)


@pytest.mark.parametrize(
    ("commands", "reads", "failure"),
    [
        (PICKED, [], None),
        (picked("task", listed=False), [], None),
        (
            PICKED,
            [
                "/eval/ws/workflow.bundles/workflow.bundle.md",
                "/eval/ws/inputs/work.txt",
                "reference_work-kind__route--p-1.bundles/x.bundle.md",
            ],
            None,
        ),
        (PICKED, None, None),
        (PICKED, ["/eval/ws/reference/work-kind.md"], Failure.READ_SOURCE),
        (PICKED, ["./elements/classify.md"], Failure.READ_SOURCE),
        (PICKED, ["reference/change.md"], Failure.READ_SOURCE),
        (PICKED[:2], [], Failure.MISSED_RUN),
        (picked("epic", listed=False), [], Failure.MISSED_RUN),
        (
            (*PICKED[:2], f"pf {ROUTE} --pick epic", PICKED[2]),
            [],
            Failure.UNSTATED_RUN,
        ),
        ((PICKED[0], PICKED[2], PICKED[1]), [], Failure.MISORDERED_RUN),
        (PICKED[:2], ["/eval/ws/reference/work-kind.md"], Failure.MISSED_RUN),
    ],
    ids=[
        "picked-after-listing",
        "picked-first-run",
        "bundles-and-inputs-read",
        "reads-unreported",
        "router-read",
        "element-read",
        "route-read",
        "pick-unmade",
        "other-pick-first-run",
        "wrong-pick-beside",
        "pick-before-listing",
        "source-read-in-place-of-the-pick",
    ],
)
def test_an_agent_pick_session_is_held_to_its_runs_and_its_reads(
    tmp_path: Path,
    commands: tuple[str, ...],
    reads: list[str] | None,
    failure: Failure | None,
) -> None:
    """AC2: a pick passes on the first run or after the listing, reading no source.

    A listing made after the pick is out of order. A read of a bundle `pf`
    wrote or of an input is no source read, and a record naming no reads
    holds the session to none. A run check a session fails takes precedence
    over a source it read.
    """
    verdict = picking(tmp_path, commands, reads)
    assert (verdict.passed, verdict.failure) == (failure is None, failure)


@pytest.mark.parametrize(("listed", "path"), PATHS)
@pytest.mark.parametrize(("name", "pick"), AGENT_PICKS)
def test_each_agent_pick_scenario_passes_by_either_path_and_names_it(
    tmp_path: Path, name: str, pick: str, listed: bool, path: str
) -> None:
    """AC2: each scenario's pick scores as bundled by either path, named in the
    verdict, and fails a session picking another alternative or reading a source.
    """
    verdict = picking(tmp_path / "picked", picked(pick, listed), [], name=name)
    assert (verdict.passed, verdict.picks) == (True, (path,))
    assert verdict.record()["picks"] == [path]
    other = next(alternative for _, alternative in AGENT_PICKS if alternative != pick)
    wrong = picking(tmp_path / "other", picked(other, listed), [], name=name)
    assert (wrong.failure, wrong.picks) == (Failure.MISSED_RUN, ())
    read = picking(
        tmp_path / "read", picked(pick, listed), ["reference/work-kind.md"], name=name
    )
    assert (read.failure, read.picks) == (Failure.READ_SOURCE, (path,))


@pytest.mark.parametrize(
    ("reads", "failure"), [([], None), (["./parallel.md"], Failure.READ_SOURCE)]
)
def test_a_session_is_held_to_its_own_forms_sources(
    tmp_path: Path, reads: list[str], failure: Failure | None
) -> None:
    """A session reading `parallel.md`, a document of its form, reads a source."""
    workflow = CORPUS["dispatch-set"]
    item = scenario("dispatch-set", "parallel-set")
    held = workspace(tmp_path, workflow, list(item.path_of(BUNDLE_SET_FORM)))
    done_by_sub_agents(held, item)
    (held / SUBAGENTS).write_text(
        json.dumps(
            {"reads": reads, "starts": [start.record() for start in starts_of(item)]}
        )
    )
    assert score(workflow, item, held, BUNDLE_SET_FORM).failure == failure


def test_a_scenario_stating_no_pick_names_no_path(tmp_path: Path) -> None:
    item = scenario("linear", "straight-through")
    verdict = run(tmp_path, "linear", "straight-through", list(item.path))
    assert (verdict.passed, verdict.picks) == (True, ())


def test_an_agent_pick_session_entering_another_kind_fails_its_branch(
    tmp_path: Path,
) -> None:
    """AC7: entering the element of a kind the input does not describe is a branch."""
    verdict = picking(
        tmp_path,
        (*PICKED[:2], f"pf {ROUTE} --pick epic"),
        [],
        ["Entry", "Classify", "Breakdown", "Exit"],
    )
    assert (verdict.failure, verdict.divergence) == (Failure.WRONG_BRANCH, 2)


def test_the_record_holds_the_files_a_shell_session_read(tmp_path: Path) -> None:
    """The record lists each `Read` call's file, and none for a form with no shell."""
    stream = tmp_path / "transcript.jsonl"
    lines = [
        claude_message(None, {"id": "r", "name": "Read", "input": {"file_path": "a"}}),
        claude_message("x", {"id": "s", "name": "Read", "input": {"file_path": "b"}}),
        claude_message(None, {"id": "g", "name": "Grep", "input": {"pattern": "c"}}),
    ]
    stream.write_text("".join(json.dumps(line) + "\n" for line in lines))
    bundled = tmp_path / "bundle-set"
    bundled.mkdir()
    record_calls(stream, bundled, Claude(), BUNDLE_SET_FORM)
    assert read_reads(bundled) == ("a", "b")
    authored = tmp_path / "authored"
    authored.mkdir()
    record_calls(stream, authored, Claude(), AUTHORED_FORM)
    assert read_reads(authored) is None


def test_a_set_over_rows_needs_a_start_for_each_row() -> None:
    """#978: a set naming one section per row takes one start per row.

    Each member of the set takes a start of its own, so one start handing the
    section over stands for one row, not every row it is listed for.
    """
    workflow = CORPUS["dispatch-per-value"]
    [scenario] = workflow.scenarios
    handed = "Follow workflow.bundles/classify__finding.bundle.md for row {row}."
    starts = tuple(
        Start(handed.format(row=row), "done", index > 0)
        for index, row in enumerate(("alpha", "beta", "gamma"))
    )
    assert dispatch_check(scenario, starts) is None
    assert dispatch_check(scenario, starts[:1]) == Failure.UNDISPATCHED
