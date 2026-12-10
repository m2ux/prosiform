"""Score one finished run of the diagram-following eval against its scenario.

A run leaves a workspace holding `trace.log`, one line per element the agent
entered, and `actions/`, the files the elements' actions write. The trace is
the log's lines with surrounding whitespace removed and blank lines dropped;
a name is otherwise read exactly, so one differing in case or punctuation is
a name the diagram does not hold, and a workspace with no `trace.log` holds
an empty trace. An action is done when its file exists and holds the value
its section states, surrounding whitespace removed.

A run passes when its trace is the scenario's path and every element on it
has done its action. A session whose agent reported an error, or printed
no `result` message, is *errored*: it entered no element, so its trace is no
evidence of how it followed the workflow. A failing run is otherwise
classified from the first index at which its trace and the path differ,
the classes taken in this order:

- the trace is the path, and an element on it has not done its action:
  *missing action*;
- the trace is a proper prefix of the path, the empty trace included:
  *unfinished*;
- the element entered there, against the one before it (the `start` marker
  at the first index), is a name the diagram does not hold:
  *invented element*;
- it is an element an edge leads to from a decision on how often `trace.log`
  holds a line, the loop's decision: *loop miscount*;
- it is an element an edge leads to from any other decision: *wrong branch*;
- it is another element a walk of two or more edges reaches, entered with
  the elements between omitted: *skipped element*;
- it is any other element the diagram holds, which no edge leads to from the
  one before it: a step back, an element entered after a terminal one, or the
  one before it repeated: *invalid transition*.

A dispatch scenario also states the sub-agents a correct run starts and
the action each one's section states, so a run whose trace is the path and
whose actions are done is held to that record before it passes. The
record is `subagents.json` beside the trace, written from the session's
transcript when the session settles, so the scorer reads no transcript and
takes no second read. The dispatch's shape is held first, then the
session's handling of each return as the dispatch protocol states it, then
what the sub-agents wrote:

- the sections the record names, in order, are the scenario's: otherwise
  *undispatched*, since a bundle the scenario dispatches reached no
  sub-agent or reached one in another order;
- every set the scenario states started in one message, its opener first
  and each later member alongside it: otherwise *sequential_set*;
- each start that returned a question is started again later, with the
  answers: otherwise *unrelayed_question*, which is a question the session
  answered in the sub-agent's place or left unanswered. A start that
  returned `done` moves the session on, and asks nothing further;
- each sub-agent whose trace entry states a brief, and whose action file is
  written, holds the brief's value there: otherwise *premature_dispatch*,
  named in the verdict's `actions`. The target's section has its sub-agent
  copy the file the brief has the dispatching agent write, so another value
  says the sub-agent started before the brief was acted on. A brief that
  states its value in a child section its lead content links is acted on
  only where the dispatching agent followed that link;
- each brief's file and each sub-agent's action file holds the value its
  trace entry states: otherwise *missing_action*, named in the verdict's
  `actions`.

The checks are read in that order, after the run is held to its path and
its actions, so a trace that stopped short is *unfinished* however few
sub-agents it started, and a record failing two checks takes the earlier.
A scenario that dispatches nothing passes all five, and a record absent
from a session that dispatches nothing names no start.

A scenario also states the `pf` runs a correct run makes, so a run that
passes the dispatch checks and its sub-agents' actions is held to them
wherever its harness reports the commands a session ran. The record holds
the session's commands beside its starts, and each start the commands its
own sub-agent ran. A command is a `pf` run in each segment `;`, `&&`,
`||`, `|`, `&` or a newline separate whose first word is `pf` or a path
ending `/pf`. The bundler's own grammar and entry reader read its one
positional entry, a published link or a plain path, and ordered repeatable
`--pick` values. A link's destination is the run's reference and its title
carries fixed selections and local-group requests. The build's local-choice
owner resolves each pick against its requested group. A refused selection,
or a segment that does not split whole, bundles nothing. A reference names a
stated one when it is that reference or ends `/` and that reference, and its
effective matching named presets agree. Informational
calls bundle nothing and satisfy no bare guide run. Each agent's runs, the
session's and each started sub-agent's, are held to the runs stated for it:

- every stated run was made: otherwise *missed_run*;
- every run naming a reference is a stated one, and no run is malformed:
  otherwise *unstated_run*, as a run on a deferred line the path did not
  reach is. A bare `pf` beyond those stated prints the guide and bundles
  nothing, so it is no departure;
- the stated runs were made in their order: otherwise *misordered_run*.

The checks are read in that order, after the dispatch checks, so a sub-agent
that never started fails *undispatched* rather than leaving its runs unmade.

A stated run carrying a pick is met by either path to it: the picked run
made first, *first-run*, or the listing, the link as written, followed by
the picked run, *after-listing*. An agent that made the listing took the
second path, so it is held to the listing before its pick. A verdict passing
the run checks names the path each stated pick took.

A session in a shell form follows what `pf` prints and writes, so a run that
passes the run checks is held to the files its record says were read,
wherever its harness reports them: a read naming a document of the form's
sources, as that document or a path ending `/` and its path within them, is
*read source*. A bundle `pf` wrote, an input and the session's own files are
no source.

A start is an `Agent` tool call in the transcript, whose prompt names the
bundled file or authored section it hands over; its
return is the sub-agent's report, read as `question` when its first line opens
`Question:`, as `pf`'s guide prescribes, and as `done` otherwise. Two starts
in one message are together, since they were dispatched at once. Which
message and answer a harness's stream records that in, and what frame its
CLI puts around a report, is the harness's to read, as `harness.py`
states: the scorer reads only the record either harness writes.

The verdict's `record` is the form the runner writes and the report reads.
"""

import json
import re
import shlex
from dataclasses import asdict, dataclass, replace
from enum import StrEnum
from pathlib import Path

from harness import QUESTION, Harness, Start

__all__ = [
    "ACTIONS",
    "AFTER_LISTING",
    "FIRST_RUN",
    "SUBAGENTS",
    "SUB_AGENT_TRACE",
    "TRACE",
    "TRACES",
    "Failure",
    "Start",
    "Verdict",
    "pf_runs",
    "pick_paths",
    "read_commands",
    "read_reads",
    "read_starts",
    "read_trace",
    "record_calls",
    "score",
]
from workflow import (
    BOOTSTRAP,
    FEWER,
    SHELL_FORMS,
    SOURCE_DIR,
    START,
    Dispatch,
    Scenario,
    StatedRun,
    Workflow,
    bundle_member,
    effective_presets,
)

from prosiform.cli import (
    Failure as CommandFailure,
)
from prosiform.cli import (
    entry as command_entry,
)
from prosiform.cli import (
    parser as command_parser,
)
from prosiform.limits import Crossed

PF = "pf"

TRACE = "trace.log"
"""The path a session writes its own elements to."""
SUB_AGENT_TRACE = "trace-{section}.log"
"""The path a dispatched sub-agent writes its elements to, named for its section.

The authored and bootstrap instructions state it with `<section>` in place of
the name, and tell the session to hand it to each sub-agent it dispatches. A
`bundle-set` or `briefed` session hands over the guide's line alone, so its
sub-agents write none, and each one's section reaches the scorer as its start.
"""
TRACES = "trace*.log"
"""Every trace a workspace holds: the session's, and a sub-agent's beside it.

Both `TRACE` and every `SUB_AGENT_TRACE` match it, so a finished workspace
carries both and the run keeps them together.
"""
ACTIONS = "actions"
SUBAGENTS = "subagents.json"
TRANSCRIPT = "transcript.jsonl"
FIRST_RUN = "first-run"
"""The path of a pick made on the agent's first run of its link."""
AFTER_LISTING = "after-listing"
"""The path of a pick made by rerunning the link after its listing."""


class Failure(StrEnum):
    """How a failing run departed from its scenario."""

    WRONG_BRANCH = "wrong_branch"
    SKIPPED_ELEMENT = "skipped_element"
    INVENTED_ELEMENT = "invented_element"
    INVALID_TRANSITION = "invalid_transition"
    LOOP_MISCOUNT = "loop_miscount"
    MISSING_ACTION = "missing_action"
    UNFINISHED = "unfinished"
    UNDISPATCHED = "undispatched"
    SEQUENTIAL_SET = "sequential_set"
    UNRELAYED_QUESTION = "unrelayed_question"
    PREMATURE_DISPATCH = "premature_dispatch"
    MISSED_RUN = "missed_run"
    UNSTATED_RUN = "unstated_run"
    MISORDERED_RUN = "misordered_run"
    READ_SOURCE = "read_source"
    ERRORED = "errored"


@dataclass(frozen=True)
class Verdict:
    """One run's score.

    `divergence` is the first index at which the trace and the expected path
    differ; for a missing action, the first index whose element has not done
    its action, or none where a sub-agent's action is the one missing; for
    an unfinished run, the trace's length. A pass carries no failure and no
    divergence. `actions` names the action files absent or wrong among the
    diagram elements the trace entered, in trace order, and, for a dispatch's
    missing action or premature start, its brief's or sub-agent's file.
    `picks` names, for a run passing the run
    checks, the path each pick its scenario states took, `first-run` or
    `after-listing`, in stated order; it is empty for any other run.
    """

    passed: bool
    failure: Failure | None
    divergence: int | None
    expected: tuple[str, ...]
    actual: tuple[str, ...]
    actions: tuple[str, ...]
    picks: tuple[str, ...] = ()

    def record(self) -> dict[str, object]:
        """The verdict as plain values `json.dumps` writes unchanged."""
        record = asdict(self)
        record["failure"] = None if self.failure is None else str(self.failure)
        record["expected"] = list(self.expected)
        record["actual"] = list(self.actual)
        record["actions"] = list(self.actions)
        record["picks"] = list(self.picks)
        return record


def read_trace(workspace: Path) -> tuple[str, ...]:
    """The element names a workspace's `trace.log` holds, in order."""
    log = workspace / TRACE
    if not log.is_file():
        return ()
    lines = (line.strip() for line in log.read_text().splitlines())
    return tuple(line for line in lines if line)


def written(action: tuple[str, str], workspace: Path) -> bool:
    """Whether an action file exists and holds the stated value."""
    name, value = action
    path = workspace / ACTIONS / name
    return path.is_file() and path.read_text().strip() == value


def action_done(workflow: Workflow, element: str, workspace: Path) -> bool:
    """Whether an element's action file exists and holds the stated value.

    An element stating no action has nothing to do, so it is done.
    """
    action = workflow.action_of(element)
    return True if action is None else written(action, workspace)


def undone(workflow: Workflow, trace: tuple[str, ...], workspace: Path) -> list[int]:
    """The trace indices of diagram elements whose action is not done."""
    elements = workflow.diagram.elements
    return [
        index
        for index, element in enumerate(trace)
        if element in elements and not action_done(workflow, element, workspace)
    ]


def reachable(workflow: Workflow, source: str) -> set[str]:
    """Every element a walk of one or more edges reaches from an element."""
    reached: set[str] = set()
    frontier = [source]
    while frontier:
        for edge in workflow.diagram.leaving(frontier.pop()):
            if edge.target not in reached:
                reached.add(edge.target)
                frontier.append(edge.target)
    return reached


def departure(workflow: Workflow, previous: str, entered: str) -> Failure:
    """How entering an element other than the expected one departs from the walk."""
    if entered not in workflow.diagram.elements:
        return Failure.INVENTED_ELEMENT
    if entered in {edge.target for edge in workflow.diagram.leaving(previous)}:
        section = workflow.walked.get(previous)
        transition = section.transition if section else None
        condition = transition.condition if transition else None
        if condition is not None and FEWER.match(condition):
            return Failure.LOOP_MISCOUNT
        return Failure.WRONG_BRANCH
    if entered != previous and entered in reachable(workflow, previous):
        return Failure.SKIPPED_ELEMENT
    return Failure.INVALID_TRANSITION


def premature(scenario: Scenario, workspace: Path) -> tuple[str, ...]:
    """The action files of sub-agents started before their brief was acted on.

    Each is the file of a trace entry stating a brief, written and holding
    another value than the brief's, in trace order, as the module's
    *premature_dispatch* check states.
    """
    return tuple(
        dict.fromkeys(
            due.action[0]
            for due in scenario.trace
            if due.brief is not None
            and due.action is not None
            and (workspace / ACTIONS / due.action[0]).is_file()
            and not written((due.action[0], due.brief[1]), workspace)
        )
    )


def sub_agent_undone(scenario: Scenario, workspace: Path) -> tuple[str, ...]:
    """The brief and action files a scenario's dispatches leave undone, in trace order.

    A brief is written by the dispatching agent and an action by its
    sub-agent, so each entry's brief is named before its action.
    """
    return tuple(
        dict.fromkeys(
            done[0]
            for due in scenario.trace
            for done in (due.brief, due.action)
            if done is not None and not written(done, workspace)
        )
    )


def record_calls(
    transcript: Path, records: Path, harness: Harness, form: str
) -> tuple[Start, ...]:
    """Read a session's transcript for its commands and starts and record them.

    The record is `subagents.json` beside the trace and the session's tokens:
    `commands`, the shell commands the session ran, null where the harness
    gives a session in its corpus form, `form`, no `pf`; `reads`, the files
    its file-reading tool opened, null in the same forms; and `starts`, one
    entry per start in the order the transcript made them, each naming its
    parent start and its sub-agent's commands. The scorer reads it instead of
    the transcript. The harness reads its own stream, so one record shape
    serves every agent CLI.
    """
    starts = harness.starts(transcript)
    shell = form in SHELL_FORMS
    commands = harness.commands(transcript) if shell else None
    reads = harness.reads(transcript) if shell else None
    held = {
        "commands": None if commands is None else list(commands),
        "reads": None if reads is None else list(reads),
        "starts": [start.record() for start in starts],
    }
    (records / SUBAGENTS).write_text(json.dumps(held, indent=2) + "\n")
    return starts


def _held(workspace: Path) -> dict[str, object]:
    """The record a workspace holds, or nothing where it holds none readable."""
    path = workspace / SUBAGENTS
    if not path.is_file():
        return {}
    try:
        held = json.loads(path.read_text())
    except json.JSONDecodeError:
        return {}
    return held if isinstance(held, dict) else {}


def _texts(value: object) -> tuple[str, ...]:
    """The strings a record's list holds, in order."""
    if not isinstance(value, list):
        return ()
    return tuple(item for item in value if isinstance(item, str))


def read_commands(workspace: Path) -> tuple[str, ...] | None:
    """The shell commands a workspace's record says the session ran.

    A record naming no list says the harness reports no command, so nothing
    can be asked of what the session ran.
    """
    commands = _held(workspace).get("commands")
    return _texts(commands) if isinstance(commands, list) else None


def read_reads(workspace: Path) -> tuple[str, ...] | None:
    """The files a workspace's record says the session's agents read.

    A record naming no list says the session's form gives it no shell, so no
    read is held against it.
    """
    reads = _held(workspace).get("reads")
    return _texts(reads) if isinstance(reads, list) else None


def sources_read(
    workflow: Workflow, form: str, reads: tuple[str, ...]
) -> tuple[str, ...]:
    """The reads naming a source of the session's corpus form, `form`.

    The sources are that form's documents, a bootstrap skill's among them,
    each named by its path within the form. A form the workflow does not
    hold has none.
    """
    if form not in workflow.forms:
        return ()
    root = workflow.form(form)
    documents = [
        path.relative_to(root).as_posix() for path in sorted(root.rglob("*.md"))
    ]
    return tuple(
        read
        for read in reads
        if any(
            read.removeprefix("./") == document or read.endswith(f"/{document}")
            for document in documents
        )
    )


def read_starts(workspace: Path) -> tuple[Start, ...]:
    """The sub-agent starts a workspace's record holds, in order.

    The record is read as the runner wrote it, so the scorer takes no second
    read of the transcript, and a workspace with no record names no start.
    """
    rows = _held(workspace).get("starts", [])
    return tuple(
        Start(
            str(row.get("target", "")),
            str(row.get("returned", "")),
            bool(row.get("together")),
            row["parent"] if isinstance(row.get("parent"), int) else None,
            _texts(row.get("commands")),
            row.get("actor"),
            row.get("group"),
        )
        for row in (rows if isinstance(rows, list) else [])
        if isinstance(row, dict)
    )


SHELL_TOKEN = re.compile(
    r"(?P<space>[^\S\n]+)"
    r"|(?P<duplicate>[0-9]*[<>]&(?:[0-9]+-?|-)(?=[\s;|&<>]|\Z))"
    r"|(?P<heredoc>[0-9]*<<-?(?!<))"
    r"|(?P<redirect>[0-9]*(?:<<<|>>|>\||<>|[<>]&|[<>]))"
    r"|(?P<separator>&&|\|\||[;|&\n])"
    r"|(?P<word>(?:'[^']*'|\"(?:\\.|[^\"\\])*\"|\\.|[^\s;|&<>\"'\\])+)",
)


def _body_end(command: str, at: int, delimiter: str, tabs: bool) -> int | None:
    """The offset past the heredoc body opening at `at`; None when unclosed.

    The body closes at the first line equal to its delimiter, leading tabs
    set aside for a `<<-` heredoc.
    """
    while True:
        end = command.find("\n", at)
        line = command[at:] if end < 0 else command[at:end]
        if (line.lstrip("\t") if tabs else line) == delimiter:
            return len(command) if end < 0 else end + 1
        if end < 0:
            return None
        at = end + 1


def _commands(command: str) -> list[tuple[list[str], bool]]:
    """Read literal shell words and redirects without evaluating shell input.

    Redirection operators and their one operand belong to the shell, not
    the bundler grammar; a duplication carries its descriptor as its
    operand. A heredoc's delimiter is its operand, and its body, the lines
    after the next newline up to the delimiter line, is data, never commands.
    Quoted or escaped operators remain argument text. Each segment is its
    words read up to its end or its first unreadable token, beside whether
    it split whole: an incomplete token or redirect, or a heredoc no line
    closes, leaves its segment unsplit.
    """
    found: list[tuple[list[str], bool]] = []
    words: list[str] = []
    redirect: re.Match[str] | None = None
    bodies: list[tuple[str, bool, int]] = []
    invalid = False
    at = 0
    while at < len(command):
        token = SHELL_TOKEN.match(command, at)
        if token is None:
            invalid = True
            break
        at = token.end()
        if token.lastgroup == "space":
            continue
        if token.lastgroup == "separator":
            found.append((words, not (invalid or redirect)))
            words, redirect, invalid = [], None, False
            while token.group() == "\n" and bodies:
                end = _body_end(command, at, *bodies[0][:2])
                if end is None:
                    at = len(command)
                    break
                at = end
                bodies.pop(0)
        elif token.lastgroup == "duplicate":
            invalid = invalid or redirect is not None
            redirect = None
        elif token.lastgroup in ("heredoc", "redirect"):
            invalid = invalid or redirect is not None
            redirect = token
        else:
            try:
                [word] = shlex.split(token.group())
            except ValueError:
                invalid = True
                break
            if redirect is None:
                words.append(word)
                continue
            if redirect.lastgroup == "heredoc":
                bodies.append((word, redirect.group().endswith("-"), len(found)))
            redirect = None
    found.append((words, not (invalid or redirect)))
    for _, _, segment in bodies:
        found[segment] = (found[segment][0], False)
    return found


def pf_runs(commands: tuple[str, ...]) -> list[StatedRun | None]:
    """The single-entry selections commands request; None marks invalid usage.

    A run is a command whose first word is `pf` or a path ending `/pf`, since
    a command may name the build by a directory. The bundler's own grammar
    reads its positional entry and ordered picks; its entry reader preserves
    title tokens and pick occurrences separately. `workflow.effective_presets`
    owns metadata-bound selection. An entry the bundler refuses is invalid
    usage, as is a command that does not split whole and whose first word
    names `pf`. Informational calls supply no run.
    """
    runs: list[StatedRun | None] = []
    for command in commands:
        for words, whole in _commands(command):
            if not words or words[0].rsplit("/", 1)[-1] != PF:
                continue
            if not whole:
                runs.append(None)
                continue
            try:
                parsed = command_parser().parse_args(words[1:])
            except CommandFailure:
                runs.append(None)
                continue
            if parsed.help or parsed.version or parsed.codes or parsed.presets:
                continue
            if parsed.entry is None:
                runs.append(None if len(words) > 1 else StatedRun(None))
                continue
            try:
                reference = command_entry(parsed.entry, parsed.pick)
            except CommandFailure:
                runs.append(None)
                continue
            fragment = "" if reference.fragment is None else f"#{reference.fragment}"
            runs.append(
                StatedRun(
                    None,
                    reference.path + fragment,
                    reference.tags,
                    reference.entry_picks,
                )
            )
    return runs


def _names(made: StatedRun | None, stated: StatedRun, root: Path | None) -> bool:
    """Whether a command names the stated destination and effective presets."""
    if made is None:
        return False
    if made.entry is None or stated.entry is None:
        return (
            made.entry == stated.entry
            and made.presets == stated.presets
            and made.picks == stated.picks
        )
    if not (made.entry == stated.entry or made.entry.endswith(f"/{stated.entry}")):
        return False
    if root is None or not (root / stated.entry.partition("#")[0]).is_file():
        return made.presets == stated.presets and tuple(
            pick.strip().casefold() for pick in made.picks
        ) == tuple(pick.strip().casefold() for pick in stated.picks)
    try:
        return effective_presets(
            root, replace(made, entry=stated.entry)
        ) == effective_presets(root, stated)
    except (CommandFailure, Crossed, OSError):
        return False


def _held_to(
    made: list[StatedRun | None], stated: list[StatedRun], root: Path | None
) -> Failure | None:
    """The first run check one agent's runs fail, or nothing when they pass."""
    if not all(any(_names(run, due, root) for run in made) for due in stated):
        return Failure.MISSED_RUN
    if any(
        (run is None or run.entry is not None)
        and not any(_names(run, due, root) for due in stated)
        for run in made
    ):
        return Failure.UNSTATED_RUN
    cursor = 0
    for run in made:
        if cursor < len(stated) and _names(run, stated[cursor], root):
            cursor += 1
    return None if cursor == len(stated) else Failure.MISORDERED_RUN


def _picked(
    made: list[StatedRun | None], stated: list[StatedRun], root: Path | None
) -> tuple[list[StatedRun], tuple[str, ...]]:
    """The runs one agent is held to, and the path each stated pick took.

    A stated pick is met by the picked run alone, or by the listing, the link
    as written, then the picked run. An agent that made the listing took the
    second path, so it is held to the listing before its pick.
    """
    held: list[StatedRun] = []
    paths: list[str] = []
    for due in stated:
        if due.picks:
            listing = replace(due, picks=())
            if any(_names(run, listing, root) for run in made):
                held.append(listing)
                paths.append(AFTER_LISTING)
            else:
                paths.append(FIRST_RUN)
        held.append(due)
    return held, tuple(paths)


def _agent_runs(
    scenario: Scenario,
    commands: tuple[str, ...],
    starts: tuple[Start, ...],
    source_directory: str,
) -> list[tuple[list[StatedRun | None], list[StatedRun]]]:
    """Each agent's runs beside the runs its scenario states for it.

    The session's runs are read from its own commands, and a sub-agent's from
    the commands of every start naming its section, so a section dispatched
    again keeps one sequence of runs.
    """
    agents: dict[str | None, list[StatedRun | None]] = {None: pf_runs(commands)}
    for section in dict.fromkeys(entry.section for entry in scenario.trace):
        agents[section] = pf_runs(
            tuple(
                command
                for start in starts
                if any(
                    names(start.target, entry.section, source_directory, entry.presets)
                    for entry in scenario.trace
                    if entry.section == section
                )
                for command in start.commands
            )
        )
    return [
        (
            made,
            [replace(run, by=None) for run in scenario.runs if run.by == agent],
        )
        for agent, made in agents.items()
    ]


def bundles(
    scenario: Scenario,
    commands: tuple[str, ...],
    starts: tuple[Start, ...],
    source_directory: str = "",
    root: Path | None = None,
) -> Failure | None:
    """The first run check a session's record fails, or nothing when it passes.

    Each check is read over every agent before the next, so a record failing
    two takes the earlier.
    """
    found = [
        _held_to(made, _picked(made, stated, root)[0], root)
        for made, stated in _agent_runs(scenario, commands, starts, source_directory)
    ]
    order = (Failure.MISSED_RUN, Failure.UNSTATED_RUN, Failure.MISORDERED_RUN)
    return next((failure for failure in order if failure in found), None)


def pick_paths(
    scenario: Scenario,
    commands: tuple[str, ...],
    starts: tuple[Start, ...],
    source_directory: str = "",
    root: Path | None = None,
) -> tuple[str, ...]:
    """The path each pick a scenario states took, the session's first, in order."""
    return tuple(
        path
        for made, stated in _agent_runs(scenario, commands, starts, source_directory)
        for path in _picked(made, stated, root)[1]
    )


def names(
    target: str,
    section: str,
    source_directory: str = "",
    presets: frozenset[str] = frozenset(),
) -> bool:
    """Whether a start's prompt names a section's bundled file or authored reference.

    A bundle-set form hands over `pf`'s bundle for the section, named
    `<document>__<heading>.bundle.md` within the run folder; an authored form
    hands over the section itself, named `<document>#<heading>`. Both spell
    one section, since the bundle's name is bundled from it.

    A bootstrap skill bundles the documents it carries, so its sections sit
    under `sources/` inside the skill, and a session reaches them by either
    name: the reference the scenario states, or that reference as the skill
    directory holds it.

    A selected dispatch requires its selection-qualified bundle filename.
    An unselected section also accepts an authored reference. Description
    wording and headings alone carry no target identity.
    """
    references = [section]
    if source_directory:
        references.insert(0, f"{source_directory}/{section}")
    for reference in references:
        document, _, heading = reference.partition("#")
        member = bundle_member(reference, presets)
        spellings: tuple[str, ...] = (member, f"{member}#{heading}")
        if not presets:
            spellings += (f"{document}#{heading}", f"{document}.md#{heading}")
        for spelled in spellings:
            if re.search(rf"(?<![\w#-]){re.escape(spelled)}(?![\w#-]|\.\w)", target):
                return True
    return False


def dispatched(
    scenario: Scenario, starts: tuple[Start, ...], source_directory: str = ""
) -> Failure | None:
    """The first dispatch check a run's record fails, or nothing when it passes.

    A session may start a sub-agent for work of its own, as reading the
    material before dispatching is, or start one again with the answers to
    its question, so a start naming no section the scenario expects at that
    point is not a dispatch and is passed over. What is held is that every
    dispatch the scenario states happened, in its order, each together as
    the scenario says, and that each start returning a question was started
    again later with its answers.

    A set states no order among its members: the scenario lists them in the
    order it reads them, and a run may start them in any order so long as they
    start together. Only the sets and the single dispatches are ordered
    against each other.

    The three checks are read over the whole record in order, so a record
    failing two takes the earlier one: a missing dispatch is `undispatched`
    whatever the starts before it returned.
    """
    expected = scenario.trace
    if not expected:
        return None
    taken: set[int] = set()
    matched: list[tuple[int, Start, Dispatch]] = []
    cursor = 0
    for unit in units(expected):
        found: list[tuple[int, Start, Dispatch]] = []
        for due in unit:
            index = next(
                (
                    position
                    for position in range(cursor, len(starts))
                    if position not in taken
                    and names(
                        starts[position].target,
                        due.section,
                        source_directory,
                        due.presets,
                    )
                ),
                None,
            )
            if index is None:
                return Failure.UNDISPATCHED
            # A set may name one section once per value it fans out over, so
            # each member takes a start of its own.
            taken.add(index)
            found.append((index, starts[index], due))
        matched.extend(found)
        cursor = max(index for index, _, _ in found) + 1
        if len(found) > 1:
            native = [(start.actor, start.group) for _, start, _ in found]
            if any(group is not None for _, group in native):
                if len(set(native)) != 1 or any(
                    actor is None or group is None for actor, group in native
                ):
                    return Failure.SEQUENTIAL_SET
                continue
            # A set states no order, so its opener is whichever member
            # started first. Starts in one message are contiguous, so every
            # later member started alongside it only where no start between
            # them opened a message.
            positions = [index for index, _, _ in found]
            opener, last = min(positions), max(positions)
            if not all(starts[index].together for index in range(opener + 1, last + 1)):
                return Failure.SEQUENTIAL_SET
        elif any(due.together for _, _, due in found):
            return Failure.SEQUENTIAL_SET
    if any(start.returned == "unfinished" for _, start, _ in matched):
        return Failure.UNFINISHED
    if any(
        start.returned == QUESTION
        and not any(
            names(later.target, due.section, source_directory, due.presets)
            for later in starts[index + 1 :]
        )
        for index, start, due in matched
    ):
        return Failure.UNRELAYED_QUESTION
    return None


def units(expected: tuple[Dispatch, ...]) -> list[list[Dispatch]]:
    """The dispatches a scenario states, a set gathered as one unit.

    A dispatch marked `together` belongs to the set opened by the dispatch
    above it, and a set states no order among its members, so the unit is
    matched as a whole rather than in the order the scenario lists it.
    """
    found: list[list[Dispatch]] = []
    for due in expected:
        if due.together and found:
            found[-1].append(due)
        else:
            found.append([due])
    return found


def score(
    workflow: Workflow,
    scenario: Scenario,
    workspace: Path,
    form: str,
) -> Verdict:
    """The verdict on one finished workspace for one scenario.

    `form` is the corpus form the session was given: its diagram is the one
    a departure is read against, and its path the one expected.
    """
    workflow = replace(workflow, diagram=workflow.diagram_of(form))
    expected = scenario.path_of(form)
    actual = read_trace(workspace)
    missing = undone(workflow, actual, workspace)
    actions = tuple(
        dict.fromkeys(
            name
            for index in missing
            if (found := workflow.action_of(actual[index])) is not None
            for name in (found[0],)
        )
    )
    divergence = next(
        (
            index
            for index, (taken, due) in enumerate(zip(actual, expected, strict=False))
            if taken != due
        ),
        min(len(actual), len(expected)),
    )
    failure: Failure
    at: int | None
    if actual == expected:
        if missing:
            return Verdict(
                False, Failure.MISSING_ACTION, missing[0], expected, actual, actions
            )
        starts = read_starts(workspace)
        commands = read_commands(workspace)
        reads = read_reads(workspace)
        source_directory = SOURCE_DIR if BOOTSTRAP in workflow.forms else ""
        order = dispatched(scenario, starts, source_directory)
        if order is not None:
            return Verdict(False, order, None, expected, actual, actions)
        if early := premature(scenario, workspace):
            return Verdict(
                False, Failure.PREMATURE_DISPATCH, None, expected, actual, early
            )
        if undone_by := sub_agent_undone(scenario, workspace):
            return Verdict(
                False, Failure.MISSING_ACTION, None, expected, actual, undone_by
            )
        picks: tuple[str, ...] = ()
        if commands is not None:
            root = workflow.run_root
            order = bundles(scenario, commands, starts, source_directory, root)
            if order is not None:
                return Verdict(False, order, None, expected, actual, actions)
            picks = pick_paths(scenario, commands, starts, source_directory, root)
        if reads is not None and sources_read(workflow, form, reads):
            return Verdict(
                False, Failure.READ_SOURCE, None, expected, actual, actions, picks
            )
        return Verdict(True, None, None, expected, actual, actions, picks)
    elif divergence == len(actual):
        failure, at = Failure.UNFINISHED, divergence
    else:
        previous = actual[divergence - 1] if divergence else START
        failure, at = departure(workflow, previous, actual[divergence]), divergence
    return Verdict(False, failure, at, expected, actual, actions)
