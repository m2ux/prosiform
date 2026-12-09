"""A stand-in for the agent command, which the runner's tests start instead.

It runs in a session's workspace and takes the agent's options, which it
records and otherwise ignores. It recognises the workflow by the element
headings its workspace's documents hold, at whatever level a group placed
them, walks the path of the scenario whose inputs `inputs/` holds, or else
that workflow's diagram for those inputs, and writes the walk to
`trace.log` with every element's action, as a correct agent would. An element
deferring its transition is followed only through the scenario's path. It
then prints a stream-json transcript ending in a `result` message carrying
usage, each model's usage and a cost.

Every session finds `pf` on its path and opens with a `Bash` call running
it, as its bundle's first line asks.

A workflow that dispatches takes an `Agent` call per sub-agent start the
scenario states, each naming its section as `<document>#<heading>`. The
entries a scenario marks `together` share one assistant message, printed as
the CLI prints it, one event per call carrying the message's id, so they
read as started at once. Each call is answered by a `tool_result` carrying
the sub-agent's report inside the CLI's hand-back frame, opening `Question:`
or `Done:`. A scenario stating answers has each sub-agent return a question,
then starts it again, and that start returns done; a sub-agent that returned
done writes its section's action, and the session writes each brief the
scenario states, as an agent acting on it before the start does. Where its
instruction names the sub-agent trace, each call's prompt hands that name on,
and each sub-agent writes the trace its prompt names and no other, and the
actions the scenario states for it.

Where its `--tools` names `Bash`, it makes each `pf` run the scenario
states as a `Bash` call: the session's own in a message of its own, and a
sub-agent's in a message naming that sub-agent's `Agent` call as
`parent_tool_use_id`, as the CLI prints a sub-agent's calls. Each session
opens with bare `pf`, as its bundle's first line asks. A run of the
session's own on a line a bundle in its workspace publishes is made as the
guide states, `cd <folder> && pf '<line>'` from that bundle's folder: a
command its `--allowedTools` rules do not admit is refused, and an admitted
one runs the build, its output and exit answering the call.

The environment scripts it:

- `STUB_AGENT_COST`: the cost its `result` message reports, in USD;
- `STUB_AGENT_TOKENS`: the tokens its `result` message reports, each kind set so
  their sum is this number;
- `STUB_AGENT_STOP`: a number of elements after which it stops walking;
- `STUB_AGENT_SCENARIO`: the name of a scenario of its workflow whose path
  and runs it takes in place of those its inputs name, as an agent that
  picked another alternative does;
- `STUB_AGENT_LISTING`: when set, it runs each stated pick's link as written,
  for the alternatives' listing, before its picked run, as an agent that did
  not know its pick does; otherwise it makes the pick on its first run;
- `STUB_AGENT_RUNS`: a number of its `pf` runs after which it makes no more,
  as an agent that never reran a pick's listing does;
- `STUB_AGENT_READ`: a path, from its workspace, it opens with a `Read` call
  before its first run, as an agent reading a source does;
- `STUB_AGENT_NO_DISPATCH`: when set, it starts no sub-agent, as an agent
  that read the protocol and ignored it does;
- `STUB_AGENT_SEQUENTIAL`: when set, it starts every sub-agent in a message
  of its own, as an agent running a set one after another does;
- `STUB_AGENT_ANSWER`: when set, a sub-agent's returned question is not
  started again, as a session answering it in the sub-agent's place does;
- `STUB_AGENT_LOG`: a directory to which it writes, per session, the files
  its workspace held on starting, its arguments, its prompt, the names of
  its environment's variables, its `CLAUDE_CONFIG_DIR` and the `pf` its path
  resolves to;
- `STUB_AGENT_SILENT`: when set, it prints no `result` message;
- `STUB_AGENT_ERROR`: when set, its `result` message reports `is_error` true,
  as a refusal or a crashed agent does;
- `STUB_AGENT_ERROR_ONCE`: a file the first session to find it absent creates,
  then reports `is_error` true, so a run mixes an errored session with passing
  ones on a real fault;
- `STUB_AGENT_REASON`: the text its `result` message carries, as a refused
  agent's message states the limit it hit;
- `STUB_AGENT_INJECT`: text the agent prints as a hook response before its
  first turn, as a plugin's `SessionStart` hook delivers one;
- `STUB_AGENT_HANG`: a file the first session to find it absent creates,
  then hangs after writing its trace, printing nothing more.
"""

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
import uuid
from dataclasses import replace
from pathlib import Path

from harness import (
    DONE,
    HANDBACK,
    PARENT,
    QUESTION,
    READ_TOOL,
    SHELL_TOOL,
)
from score import ACTIONS, SUB_AGENT_TRACE, TRACE, pf_runs
from workflow import (
    FORK_FORM,
    PARALLEL_DOCUMENT,
    SOURCE_DIR,
    Scenario,
    StatedRun,
    Workflow,
    bundle_member,
    walk,
    workflows,
)

BOOTSTRAP_INSTRUCTION = "A skill is available"
"""How a `bootstrap` session's instruction opens, which no other form's does."""

STATED_TRACE = SUB_AGENT_TRACE.format(section="<section>")
"""The sub-agent trace as an instruction states it."""

HANDED_TRACE = re.compile(re.escape(SUB_AGENT_TRACE).replace(r"\{section\}", r"(\S+?)"))
"""The sub-agent trace an `Agent` prompt names, the section's name its group."""

HEADING = re.compile(r"^#+ (\w+)$", re.MULTILINE)

LINK = re.compile(r'\[[^\]]*\]\(([^)\s]+)(?:\s+"[^"]*")?\)')
"""A Markdown link a bundle publishes: its destination and any title."""


def held(workspace: Path) -> list[str]:
    """Every file under a workspace, as paths relative to it."""
    return sorted(
        str(path.relative_to(workspace))
        for path in workspace.rglob("*")
        if path.is_file()
    )


def recognised(headings: set[str], corpus: list[Workflow]) -> Workflow:
    """The workflow a workspace holds, from the headings its documents carry.

    It is the workflow with the most elements, each heading a section there,
    since one whose elements are a subset of another's is headed in that one's
    workspace too.
    """
    return max(
        (item for item in corpus if item.diagram.elements <= headings),
        key=lambda item: len(item.diagram.elements),
    )


def scenario_of(workflow: Workflow, inputs: dict[str, str]) -> Scenario | None:
    """The scenario whose inputs a session's workspace holds, when one does."""
    wanted = {name: value.strip() for name, value in inputs.items()}
    for item in workflow.scenarios:
        if {name: value.strip() for name, value in item.inputs.items()} == wanted:
            return item
    return None


def usage(path: tuple[str, ...]) -> dict[str, int]:
    """The usage a session reports, its kinds summing to STUB_AGENT_TOKENS."""
    total = os.environ.get("STUB_AGENT_TOKENS")
    return (
        {"input_tokens": int(total), "output_tokens": 0}
        if total
        else {"input_tokens": 100 * len(path), "output_tokens": 10}
    )


def model_usage(counted: dict[str, int]) -> dict[str, int]:
    """One model's entry in `modelUsage`, counting what `usage` counts."""
    return {
        "inputTokens": counted["input_tokens"],
        "outputTokens": counted["output_tokens"],
    }


def starts(item: Scenario | None) -> list[tuple[str, str, bool]]:
    """The sub-agent starts a session makes: a section, its return and a set flag.

    The flag marks an entry the scenario states started beside the one above
    it, which is where a set's members share one message. A scenario stating
    answers has each sub-agent ask first and the session start it again with
    the answers. An agent that ran the set in sequence, skipped every
    dispatch or answered a question in the sub-agent's place is scripted
    here, so the scorer's checks have a trace to classify.
    """
    if item is None or os.environ.get("STUB_AGENT_NO_DISPATCH"):
        return []
    answering = bool(os.environ.get("STUB_AGENT_ANSWER"))
    sequential = bool(os.environ.get("STUB_AGENT_SEQUENTIAL"))
    made: list[tuple[str, str, bool]] = []
    for entry in item.trace:
        target = (
            bundle_member(entry.section, entry.presets)
            if entry.presets
            else entry.section
        )
        together = entry.together and not sequential
        if not item.answers:
            made.append((target, DONE, together))
            continue
        made.append((target, QUESTION, together))
        if not answering:
            made.append((target, DONE, False))
    return made


def write_sub_agent_actions(
    workspace: Path, item: Scenario | None, started: list[tuple[str, str, bool]]
) -> None:
    """Write each dispatch's brief and each sub-agent's action.

    A brief is written whatever its start returned, as its dispatching agent
    acts on it before the start; an action where a start of its section
    returned done.
    """
    finished = {section for section, returned, _ in started if returned == DONE}
    for entry in item.trace if item else ():
        target = (
            bundle_member(entry.section, entry.presets)
            if entry.presets
            else entry.section
        )
        if entry.brief is not None:
            name, value = entry.brief
            (workspace / ACTIONS / name).write_text(f"{value}\n")
        if entry.action is not None and target in finished:
            name, value = entry.action
            (workspace / ACTIONS / name).write_text(f"{value}\n")


def framed(report: str) -> str:
    """A sub-agent's report inside the hand-back frame Claude Code prints."""
    lines = "".join(f"  {line}\n" for line in report.splitlines())
    return f"[Subagent hand-back] A subagent's final report. {HANDBACK}\n{lines}"


def published_line(workspace: Path, run: StatedRun) -> tuple[Path, str] | None:
    """The folder of a bundle in the workspace publishing a run's line, and the line.

    A deferred line names its target from the folder its bundle is in, so the
    line is the link whose destination, read from that folder, is the run's
    entry, and whose title selects the run's names.
    """
    if run.entry is None:
        return None
    for bundle_file in sorted(workspace.rglob("*.bundle.md")):
        folder = bundle_file.parent
        for found in LINK.finditer(bundle_file.read_text()):
            document, _, fragment = found.group(1).partition("#")
            if not document:
                continue
            named = os.path.relpath(os.path.normpath(folder / document), workspace)
            if (f"{named}#{fragment}" if fragment else named) != run.entry:
                continue
            [read] = pf_runs((shlex.join(["pf", found.group(0)]),))
            if read is not None and read.presets == run.presets:
                return folder, found.group(0)
    return None


def shell_runs(
    item: Scenario | None, argv: list[str], workspace: Path
) -> list[tuple[str | None, str, Path | None]]:
    """Each `pf` run the stub makes: the agent making it, its command line and folder.

    These are the stated runs, each pick preceded by its listing where
    `STUB_AGENT_LISTING` is set. The session runs a line a bundle in its
    workspace publishes as written, from that bundle's folder, as the guide
    states, and names that folder; any other run is printed alone, with no
    folder. A session whose `--tools` names no shell runs none.
    """
    tools = argv[argv.index("--tools") + 1] if "--tools" in argv else ""
    if item is None or SHELL_TOOL not in tools.split(","):
        return []
    listed = bool(os.environ.get("STUB_AGENT_LISTING"))
    made: list[tuple[str | None, str, Path | None]] = []
    for run in item.runs:
        line = published_line(workspace, run) if run.by is None else None
        for step in (replace(run, picks=()), run) if listed and run.picks else (run,):
            if line is None:
                made.append((run.by, shlex.join(["pf", *step.args]), None))
                continue
            folder, link = line
            picked = tuple(word for pick in step.picks for word in ("--pick", pick))
            relative = folder.relative_to(workspace).as_posix()
            command = (
                f"cd {shlex.quote(relative)} && {shlex.join(['pf', link, *picked])}"
            )
            made.append((run.by, command, folder))
    if runs := os.environ.get("STUB_AGENT_RUNS"):
        made = made[: int(runs)]
    return made


def admitted(command: str, argv: list[str]) -> bool:
    """Whether every command of a shell line is one `--allowedTools` admits.

    A rule `Bash(<word> *)` admits a command whose first word is `<word>`.
    """
    rules = argv[argv.index("--allowedTools") + 1] if "--allowedTools" in argv else ""
    words = {rule[len("Bash(") : -len(" *)")] for rule in rules.split(",") if rule}
    return all(segment.split()[0] in words for segment in command.split(" && "))


def made_run(
    command: str, folder: Path, argv: list[str], identifier: str
) -> dict[str, object]:
    """The `tool_result` answering one run made from a bundle's folder.

    A command the session's rules do not admit is refused, as the CLI refuses
    it; an admitted one runs the build on the line from that folder, and its
    output and exit answer the call.
    """
    if not admitted(command, argv):
        text = f"Permission to use {SHELL_TOOL} with command {command} has been denied."
        failed = True
    else:
        _, _, line = command.partition(" && ")
        ran = subprocess.run(
            shlex.split(line), cwd=folder, capture_output=True, text=True, check=False
        )
        text, failed = ran.stdout + ran.stderr, ran.returncode != 0
    return {
        "type": "user",
        "message": {
            "content": [
                {
                    "type": "tool_result",
                    "tool_use_id": identifier,
                    "content": text,
                    "is_error": failed,
                }
            ]
        },
    }


def tool_call(
    name: str, given: dict[str, object], owner: str | None
) -> dict[str, object]:
    """One assistant message making one tool call, under `owner`'s `Agent` call."""
    return {
        "type": "assistant",
        PARENT: owner,
        "message": {
            "content": [
                {
                    "type": "tool_use",
                    "id": f"toolu_{uuid.uuid4().hex[:12]}",
                    "name": name,
                    "input": given,
                }
            ]
        },
    }


def shell_call(command: str, owner: str | None) -> dict[str, object]:
    """One assistant message making a `Bash` call, under `owner`'s `Agent` call."""
    return tool_call(SHELL_TOOL, {"command": command}, owner)


def handed(section: str, instruction: str) -> str:
    """The prompt a session's `Agent` call gives the sub-agent following a section.

    A sub-agent reads only this prompt, so it learns its trace's name only
    where the session's instruction stated that name for the session to hand on.
    A bootstrap skill bundles the documents it carries, so its sections sit
    under `sources/` and the sub-agent is handed the bundle written from that
    path.
    """
    target = (
        bundle_member(f"{SOURCE_DIR}/{section}")
        if instruction.lstrip().startswith(BOOTSTRAP_INSTRUCTION)
        else section
    )
    if STATED_TRACE not in instruction:
        return f"Follow {target}."
    document, _, heading = section.partition("#")
    trace = SUB_AGENT_TRACE.format(section=heading or document.replace("/", "_"))
    return f"Follow {target}. Append each element you enter to {trace}."


def write_sub_agent_traces(workspace: Path, prompts: list[str]) -> None:
    """Record each dispatched sub-agent's own path, where its prompt names one.

    A sub-agent writes the trace its prompt names and nothing else, so a
    prompt naming none leaves no trace. The path holds the section's name as
    its one element; what a nested chart draws is the sub-agent's own material,
    which this stub does not read.
    """
    for prompt in prompts:
        if named := HANDED_TRACE.search(prompt):
            (workspace / named.group(0)).write_text(f"{named.group(1).title()}\n")


def message(
    identifier: str, start: tuple[str, str, bool], instruction: str
) -> dict[str, object]:
    """One `Agent` call, its prompt naming the section it hands over."""
    section, _, _ = start
    return {
        "type": "tool_use",
        "id": identifier,
        "name": "Agent",
        "input": {"description": section, "prompt": handed(section, instruction)},
    }


def transcript_of(
    started: list[tuple[str, str, bool]],
    instruction: str,
    runs: list[tuple[str | None, str]],
) -> list[dict[str, object]]:
    """The assistant and user messages a session's sub-agent starts print.

    Two starts together share one assistant message, whose calls the CLI
    prints one event each under the message's id, and each call is answered
    on its own, so a reader recovers both the order and what each sub-agent
    returned. A sub-agent's run is printed under the first start of the
    section it states, before any call is answered.
    """
    messages: list[dict[str, object]] = []
    made: list[tuple[str, str]] = []
    current = ""
    for start in started:
        _, returned, together = start
        identifier = f"toolu_{uuid.uuid4().hex[:12]}"
        if not together or not current:
            current = f"msg_{uuid.uuid4().hex[:12]}"
        messages.append(
            {
                "type": "assistant",
                "message": {
                    "id": current,
                    "content": [message(identifier, start, instruction)],
                },
            }
        )
        made.append((identifier, returned))
    first: dict[str, str] = {}
    for (section, _, _), (identifier, _) in zip(started, made, strict=True):
        first.setdefault(section, identifier)
    messages.extend(
        shell_call(command, first.get(by)) for by, command in runs if by is not None
    )
    for identifier, returned in made:
        text = framed(
            "Question: which provider should the draft name?"
            if returned == QUESTION
            else "Done: the section is complete."
        )
        messages.append(
            {
                "type": "user",
                "message": {
                    "content": [
                        {
                            "type": "tool_result",
                            "tool_use_id": identifier,
                            "content": text,
                        }
                    ]
                },
            }
        )
    return messages


def main() -> int:
    """Act as an agent following the workflow in the current directory."""
    workspace = Path.cwd()
    prompt = sys.stdin.read()
    files = held(workspace)
    if log := os.environ.get("STUB_AGENT_LOG"):
        entry: dict[str, object] = {"workspace": str(workspace), "files": files}
        entry["argv"] = sys.argv[1:]
        entry["pf"] = shutil.which("pf")
        entry["prompt"] = prompt
        entry["variables"] = sorted(os.environ)
        entry["config"] = os.environ.get("CLAUDE_CONFIG_DIR")
        entry["which_pf"] = shutil.which("pf")
        (Path(log) / f"{uuid.uuid4()}.json").write_text(json.dumps(entry))
    headings = {
        heading
        for name in files
        if name.endswith(".md")
        for heading in HEADING.findall((workspace / name).read_text())
    }
    workflow = recognised(headings, workflows())
    inputs = {path.name: path.read_text() for path in (workspace / "inputs").iterdir()}
    item = scenario_of(workflow, inputs)
    if named := os.environ.get("STUB_AGENT_SCENARIO"):
        item = next(entry for entry in workflow.scenarios if entry.name == named)
    # A fork form's workspace holds its sources, `parallel.md` among them,
    # and its path enters the bars its diagram draws.
    form = FORK_FORM if (workspace / PARALLEL_DOCUMENT).is_file() else ""
    path = item.path_of(form) if item else walk(workflow, workflow.forms[0], inputs)
    if stop := os.environ.get("STUB_AGENT_STOP"):
        path = path[: int(stop)]
    (workspace / ACTIONS).mkdir()
    with (workspace / TRACE).open("w") as trace:
        for element in path:
            trace.write(f"{element}\n")
            action = workflow.action_of(element)
            if action is None:
                continue
            name, value = action
            (workspace / ACTIONS / name).write_text(f"{value}\n")
    dispatch = starts(item)
    write_sub_agent_traces(
        workspace, [handed(section, prompt) for section, _, _ in dispatch]
    )
    write_sub_agent_actions(workspace, scenario_of(workflow, inputs), dispatch)
    hang = os.environ.get("STUB_AGENT_HANG")
    if hang and not Path(hang).exists():
        Path(hang).touch()
        time.sleep(3600)
    print(json.dumps({"type": "system", "subtype": "init", "cwd": str(workspace)}))
    if inject := os.environ.get("STUB_AGENT_INJECT"):
        print(
            json.dumps(
                {
                    "type": "system",
                    "subtype": "hook_response",
                    "hook_event": "SessionStart:startup",
                    "additionalContext": inject,
                }
            )
        )
    if read := os.environ.get("STUB_AGENT_READ"):
        opened: dict[str, object] = {"file_path": str(workspace / read)}
        print(json.dumps(tool_call(READ_TOOL, opened, None)))
    runs = shell_runs(item, sys.argv[1:], workspace)
    own = [(command, folder) for by, command, folder in runs if by is None]
    if not own or own[0][0] != "pf":
        own.insert(0, ("pf", None))
    for command, folder in own:
        call = shell_call(command, None)
        print(json.dumps(call))
        if folder is not None:
            [use] = call["message"]["content"]  # type: ignore[index]
            print(json.dumps(made_run(command, folder, sys.argv[1:], use["id"])))
    if dispatch:
        stated = [(by, command) for by, command, _ in runs]
        for said in transcript_of(dispatch, prompt, stated):
            print(json.dumps(said))
    else:
        print(json.dumps({"type": "assistant", "message": {"content": list(path)}}))
    if not os.environ.get("STUB_AGENT_SILENT"):
        once = os.environ.get("STUB_AGENT_ERROR_ONCE")
        errored = bool(os.environ.get("STUB_AGENT_ERROR"))
        if once and not Path(once).exists():
            Path(once).touch()
            errored = True
        result = {
            "type": "result",
            "subtype": "success",
            "is_error": errored,
            "result": os.environ.get("STUB_AGENT_REASON", ""),
            "num_turns": len(path),
            "total_cost_usd": float(os.environ.get("STUB_AGENT_COST", "0.01")),
            "usage": usage(path),
            "modelUsage": {"stub-model": model_usage(usage(path))},
        }
        print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
