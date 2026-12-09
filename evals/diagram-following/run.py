"""Run the diagram-following eval: give each workflow form to agent sessions.

A run starts one headless agent session per model, workflow, scenario, form
and repetition. Each session works in a fresh temporary workspace holding
only its form's material as `workflow.md`, `inputs/` holding the
scenario's inputs, each as the value followed by a newline, and
`answers.txt` holding the scenario's answers where it states any. The
forms are:

- `bundle`: the diagram form bundled by `pf`, as one file;
- `tree`: the diagram form's source tree as it is, entered at `workflow.md`;
- `prose`: the prose form bundled by `pf`, as one file;
- `linked`: the linked form's source tree as it is, entered at `workflow.md`;
- `bundle-set`: the bundle-set form's sources, with the entry's bundle set
  in the folder `pf` writes it to and the build under test as `pf` on the
  session's path;
- `briefed`: the briefed form's sources, laid out as `bundle-set`'s are;
- `fork`: the fork form's sources, laid out as `bundle-set`'s are;
- `authored`: the authored-protocol form's one bundle, as `workflow.md`;
- `bootstrap`: a skill under `.claude/skills/<workflow>/` naming the sources
  it bundles.

The session is the agent command run in its workspace with the shared
instruction on standard input, its tools limited to reading, writing and
searching files and to starting a sub-agent, with no MCP server. Every form
receives the build under test as `pf` on its path and a shell, which the
Claude harness admits with any arguments and workspace output redirects.
The workspace contains no copy of the command. `acceptEdits` lets it change
files only within its workspace.

Sessions run under the eval root, `--eval-root`. `<root>/config/` is the
eval's own Claude configuration directory, holding its login, settings and
memory apart from the caller's; each session receives it as
`CLAUDE_CONFIG_DIR`, in an environment holding no other `CLAUDE*` or
`ANTHROPIC_*` variable but `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS`, which runs
each sub-agent within the call that starts it. A run whose configuration
directory holds no login fails before it starts a session, naming the
one-time login command, and so does one whose directory installs a plugin
at a scope other than managed
or whose unsigned remote settings enable one, naming the file that says so:
a plugin's hooks reach a session before its first turn and no flag the
runner passes suppresses them. So does a settings file declaring a hook:
the configuration directory's, a `.claude` settings file in a workflow's
form tree, and one in the `.claude` directory of any ancestor of the
workspaces, for which `--eval-root` names the remedy.

A managed configuration reaches every session wherever the configuration
directory points, so the run records it rather than refusing it: a plugin
installed at managed scope or enabled by the signed remote settings, the
environment those settings add, and the hooks it delivers, from its plugins
or from the host's managed settings file, a file its administrator owns.
`run.json` records it under `managed`: how many managed plugins,
environment settings and hooks there are, and a fingerprint telling two
configurations apart, naming none of them. The hooks are counted from the
transcripts once the sessions finish, as each hook event a session's
transcript shows a hook responding to, since no file the harness reads
states every hook a managed plugin brings.

What a session's agent did carry is read back from its transcript, so the
boundary is observed rather than assumed. An appended system prompt or a
memory file is context the run did not supply, and so is a hook's response
where no managed plugin is present and the host's managed settings declare
no hook; a run one of whose sessions carries one fails, naming the session
and what it carried. Otherwise a hook's response is the managed
configuration's, since the preflight admits no other hook.
`<root>/workspaces/<run-id>/` holds the run's workspaces, each at its
session's place in the matrix and removed once its records are kept.

Each session's records go to `results/<run-id>/<model>/<workflow>/
<scenario>/<form>/<repetition>/`: `transcript.jsonl`, the stream-json the
agent printed; `stderr.log` when it printed any; `subagents.json`, the
session's shell commands and the sub-agent starts the transcript records, in
order, with what each returned, the start whose sub-agent made it and the
commands its own sub-agent ran;
the final workspace's `trace.log`, each sub-agent's `trace-<section>.log` and
`actions/`; and `session.json`, holding the session's identity, exit status,
duration, the stream's `result` message with its `usage` and
`total_cost_usd`, and the scorer's verdict record. `run.json`
holds the run's date, options, each form's command line, managed
configuration, recorded tokens, the sessions it did not start and the run's
state. Once `run.json` is written, `report.py` writes the run's report beside
it, compared with the committed baseline.

A run every session of which took the `errored` verdict is `refused`: no
session entered an element, so the matrix is no result and its pass rates
would read a spent login as a matrix of failing agents. The reason it
records is one session's own `result` text, so a reader sees the limit the
agent reported. The state is decided here, once the sessions have settled
and before `run.json` is written, and the report reads it from there: the
whole matrix must have started and every session must have errored, so a
run its budget stopped part way, and one where some sessions errored on a
genuine fault beside passing ones, is a result rather than a refusal.

A session runs for at most `--session-timeout-seconds`. On expiry its
process group, the agent and every process it started, is killed; its exit
status is recorded as `timeout`, and what its workspace holds by then is
kept and scored like any other session's.

The token budget holds a run's recorded tokens within `--budget-tokens`. A
run whose budget does not cover every session of its matrix at the session
cap, `--session-budget-tokens`, is refused before it starts a session,
naming both. The agent checks its own cap between calls, so a session can
record more than its cap, and the run guards its budget against that: a
session starts only when the recorded tokens, plus the session cap reserved
for each session in flight, plus its own session cap, is within the
budget; while it is not and a session is in flight, the next one waits for
it to settle. When it is not and none is in flight, the run starts no more
sessions and lists the rest as not started. A session settles at the tokens
its `result` message reports, or holds its session cap against the budget
when it reports none.
"""

import argparse
import json
import os
import re
import shlex
import shutil
import signal
import sys
import tempfile
import threading
import time
from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from subprocess import PIPE, Popen, TimeoutExpired
from typing import IO, Any

from harness import HARNESSES, SKILL_HOME, Harness, harness_named
from report import (
    BASELINE,
    COMPLETED,
    REASON,
    REFUSED,
    RUN,
    SESSION,
    STATE,
    TIMEOUT,
    names,
    write,
)
from score import (
    ACTIONS,
    TRACES,
    Failure,
    Verdict,
    read_trace,
    record_calls,
    score,
)
from workflow import (
    AUTHORED_FORM,
    BOOTSTRAP,
    BOOTSTRAP_DIR,
    BRIEFED_FORM,
    BUNDLE_SET_FORM,
    DIAGRAM,
    ENTRY,
    FORK_FORM,
    LINKED_FORM,
    PROSE,
    ROOT,
    SHELL_FORMS,
    SOURCE_FORMS,
    CorpusError,
    Scenario,
    StatedRun,
    Workflow,
    authored,
    baseline_workflows,
    bundle_reference,
    bundled,
    dispatch_starts,
    instruction,
    stray,
    workflows,
)

RESULTS = ROOT / "results"
INPUTS = "inputs"
ANSWERS = "answers.txt"
TRANSCRIPT = "transcript.jsonl"
STDERR = "stderr.log"
EVAL_ROOT = Path("~/projects/eval/prosiform")
CONFIG = "config"
WORKSPACES = "workspaces"
HOOK_RESPONSE = "hook_response"
SYSTEM = "system"
CARRIED = ("additionalContext", "appendSystemPrompt", "memory")

BUNDLE = "bundle"
TREE = "tree"
PROSE_BUNDLE = "prose"
LINKED_TREE = "linked"
BUNDLE_SET = "bundle-set"
BRIEFED_SET = "briefed"
FORK_SET = "fork"
AUTHORED_SET = "authored"
BOOTSTRAP_SET = "bootstrap"
FORMS = {
    BUNDLE: DIAGRAM,
    TREE: DIAGRAM,
    PROSE_BUNDLE: PROSE,
    LINKED_TREE: LINKED_FORM,
    BUNDLE_SET: BUNDLE_SET_FORM,
    BRIEFED_SET: BRIEFED_FORM,
    FORK_SET: FORK_FORM,
    AUTHORED_SET: AUTHORED_FORM,
    BOOTSTRAP_SET: BOOTSTRAP,
}
BUNDLED = {BUNDLE, PROSE_BUNDLE, BUNDLE_SET, BRIEFED_SET, FORK_SET, AUTHORED_SET}
DEFAULT_FORMS = tuple(form for form in FORMS if form != FORK_SET)
"""The forms a run gives where `--forms` names none.

The fork form is measured against `bundle-set` by the fork-dispatch run
alone, so the default matrix, and the baseline it records, holds no fork cell.
"""
PF_SETS = {form for form, written in FORMS.items() if written in SHELL_FORMS}
"""The forms whose session runs the build under test as `pf`."""
SOURCE_SETS = {form for form, written in FORMS.items() if written in SOURCE_FORMS}
"""The forms whose session receives its sources beside its bundle set."""
BUILD = "build"
"""The existing folder a bootstrapping session bundles into."""
SKILL = "SKILL.md"
SKILL_FILES = (SKILL,)
"""The files a bootstrap skill carries beside the documents it bundles."""
SUMMARY = (
    "run_id",
    "harness",
    "state",
    "sessions",
    "started",
    "tokens",
    "not_started",
)

DEFAULT_MODELS = ("openrouter/deepseek/deepseek-v4.1-flash-1017",)
"""The model the runbook records as the user's choice."""
DEFAULT_HARNESS = "opencode"
"""The harness that model is reached through."""
DEFAULT_REPETITIONS = 5
DEFAULT_PARALLEL = 4
DEFAULT_SESSION_BUDGET = 2_830_000
DEFAULT_SESSION_TIMEOUT = 600.0


@dataclass(frozen=True)
class Session:
    """One session's place in the run's matrix."""

    model: str
    workflow: str
    scenario: str
    form: str
    repetition: int

    def directory(self, run_directory: Path) -> Path:
        """Where this session's records, or its workspace, go within a run's directory.

        The folder holding the repetition's is named by the session's form.
        """
        return (
            run_directory
            / self.model
            / self.workflow
            / self.scenario
            / self.form
            / str(self.repetition)
        )


def form_of(workspace: Path) -> str:
    """The corpus form a session's workspace was laid out with.

    It is read from the folder `Session.directory` names by the session's form.
    """
    return FORMS[workspace.parent.name]


class Ledger:
    """The run's recorded tokens and the session caps reserved in flight.

    A budget is held in tokens, since that is the measure both harnesses
    report. A session's own dollar ceiling is the harness's, so this guard
    holds what the run has recorded rather than what a CLI may still spend.
    """

    def __init__(self, budget: int, session_cap: int) -> None:
        self.budget = budget
        self.session_cap = session_cap
        self.spent = 0
        self.reserved = 0
        self.held = 0
        self.unknown = 0
        self.stopped = False
        self.condition = threading.Condition()

    def fits(self) -> bool:
        """Whether one more session's cap fits within the budget.

        A session that reported no usage keeps its cap held against the
        budget, since what it spent is unknown, while its cap is not
        reported as tokens spent.
        """
        return self.spent + self.held + self.reserved + self.session_cap <= self.budget

    def reserve(self) -> bool:
        """Reserve a session's cap, or stop the run when it cannot fit."""
        with self.condition:
            while not self.stopped and not self.fits() and self.reserved > 0:
                self.condition.wait()
            if self.stopped or not self.fits():
                self.stopped = True
                return False
            self.reserved += self.session_cap
            return True

    def settle(self, tokens: int | None) -> None:
        """Replace a session's reserved cap with the tokens it recorded.

        A session reporting no usage contributes no tokens and is counted
        apart, since its cap is what the guard reserved rather than what it
        spent. Reporting the cap as spend would read a spent login as a run
        that consumed its whole budget.
        """
        with self.condition:
            self.reserved -= self.session_cap
            if tokens is None:
                self.unknown += 1
                self.held += self.session_cap
            else:
                self.spent += tokens
            self.condition.notify_all()


def options(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """The run's options, defaulting to the baseline matrix."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--budget-tokens", type=int, required=True, help="the run's token cap"
    )
    parser.add_argument(
        "--session-budget-tokens",
        type=int,
        default=DEFAULT_SESSION_BUDGET,
        help="each session's token cap",
    )
    parser.add_argument(
        "--session-timeout-seconds",
        type=float,
        default=DEFAULT_SESSION_TIMEOUT,
        help="how long a session runs before it is ended",
    )
    parser.add_argument("--models", default=",".join(DEFAULT_MODELS))
    parser.add_argument("--reasoning-effort", help="the Codex model's reasoning effort")
    parser.add_argument("--repetitions", type=int, default=DEFAULT_REPETITIONS)
    parser.add_argument(
        "--workflows", help="workflow names; baseline workflows by default"
    )
    parser.add_argument("--forms", default=",".join(DEFAULT_FORMS))
    parser.add_argument("--parallel", type=int, default=DEFAULT_PARALLEL)
    parser.add_argument(
        "--harness",
        default=DEFAULT_HARNESS,
        help="the agent CLI the run drives: claude, cursor, opencode or codex",
    )
    parser.add_argument(
        "--agent-command", help="the agent's command line, overriding the harness"
    )
    parser.add_argument("--results", type=Path, default=RESULTS)
    parser.add_argument(
        "--eval-root",
        type=Path,
        default=EVAL_ROOT,
        help="the directory holding the eval's configuration and workspaces",
    )
    parser.add_argument("--run-id", help="the results directory's name")
    parser.add_argument(
        "--bundles-only",
        action="store_true",
        help="give a source form's session its bundle set alone, no sources",
    )
    return parser.parse_args(argv)


def matrix(
    corpus: list[Workflow],
    models: list[str],
    forms: list[str],
    repetitions: int,
    harness: Harness = HARNESSES[DEFAULT_HARNESS],
) -> list[Session]:
    """Every session a run starts when its budget allows, in start order.

    A workflow gives a session only in the forms it is written in, so the
    dispatch workflows take the two dispatch forms and the others take the
    four forms they hold. A scenario is dropped where its trace names a start
    no harness this run drives can observe: a cell whose correct run could
    not pass measures the harness, not the agent.
    """
    return [
        Session(model, workflow.name, scenario.name, form, repetition)
        for model in models
        for workflow in corpus
        for scenario in workflow.scenarios
        for form in forms
        if FORMS[form] in workflow.forms
        if observable(workflow, scenario, form, harness)
        for repetition in range(1, repetitions + 1)
    ]


def observable(
    workflow: Workflow, scenario: Scenario, form: str, harness: Harness
) -> bool:
    """Whether a scenario's trace and stated runs are ones this harness reports.

    A trace names one start per dispatch a correct run makes, nested ones
    included. A harness that does not surface a sub-agent's own calls can
    report only the starts the session makes itself, those the path's own
    sections and the material its `↳` lines bundle start, so a scenario
    whose trace outruns that count is beyond it. A stated run a sub-agent makes is
    read from that sub-agent's commands, which requires a shell form and the
    harness's declared per-child command evidence.

    The corpus names its forms by what they hold, so the runner's form is
    read as the corpus form it carries before its sections are asked for.
    """
    if any(run.by is not None for run in scenario.runs) and not (
        form in PF_SETS and harness.nested_commands
    ):
        return False
    if harness.nested_starts:
        return True
    starts = dispatch_starts(
        workflow, FORMS[form], scenario.path_of(FORMS[form]), scenario.inputs
    )
    return len(scenario.trace) <= sum(1 for _, _, depth in starts if depth == 0)


def bundles_of(workflow: Workflow, form: str) -> dict[str, bytes]:
    """One bundled form's bundle set, by each file's path within the run folder.

    The set is bundled into a copy of the form's sources, as a session's
    workspace lays it out, so a deferred line names its target from the
    folder its bundle sits in beside those sources.

    A run reporting any diagnostic beyond the warnings the workflow declares
    is refused, as one exiting nonzero is.
    """
    with tempfile.TemporaryDirectory() as scratch:
        output = Path(scratch) / "sources"
        shutil.copytree(workflow.form(FORMS[form]), output)
        built = bundle_reference(output, StatedRun(None, workflow.entry), output)
        reported = stray(workflow, built.stderr)
        if built.returncode != 0 or reported:
            raise CorpusError(
                f"{workflow.name}: pf bundled the {form} form with exit "
                f"{built.returncode} and {reported!r}"
            )
        written = bundled(output)
        if not written:
            raise CorpusError(f"{workflow.name}: pf bundled the {form} form to no file")
        return {
            Path(*path.relative_to(output).parts[1:]).as_posix(): path.read_bytes()
            for path in written
        }


def prepare(
    workspace: Path,
    workflow: Workflow,
    scenario: Scenario,
    form: str,
    sets: dict[tuple[str, str], dict[str, bytes]],
    skill_home: Path = Path(SKILL_HOME),
    bundles_only: bool = False,
) -> None:
    """Lay out a workspace with one form's material, a scenario's inputs and answers.

    A bundled form's entry bundle is the document the instruction names, and
    bundles keep their directory layout so dispatch links resolve.

    A workspace of one of `SOURCE_SETS` is what a `pf` run over the form's
    sources leaves: the sources as they stand, as `SOURCE_FORMS` states, and
    the bundle set in the folder `pf` writes it to, with the build available
    on the session path. With `bundles_only` it holds the bundle set alone,
    its sources kept out of the workspace. A bootstrap skill is placed
    where the run's harness discovers one, and the session's workspace is the
    root it walks up from.
    """
    if form in SOURCE_SETS:
        if not bundles_only:
            shutil.copytree(workflow.form(FORMS[form]), workspace, dirs_exist_ok=True)
        folder = workspace / workflow.entry_bundle.parts[0]
        for name, content in sets[(workflow.name, form)].items():
            written = folder / name
            written.parent.mkdir(parents=True, exist_ok=True)
            written.write_bytes(content)
    elif form in BUNDLED:
        entry = Path(*workflow.entry_bundle.parts[1:]).as_posix()
        for name, content in sets[(workflow.name, form)].items():
            written = workspace / (
                entry_named(workflow, form) if name == entry else name
            )
            written.parent.mkdir(parents=True, exist_ok=True)
            written.write_bytes(content)
    elif form == BOOTSTRAP_SET:
        placed = workspace / skill_home / workflow.name
        placed.mkdir(parents=True)
        shutil.copytree(workflow.directory / BOOTSTRAP_DIR, placed, dirs_exist_ok=True)
        (workspace / BUILD).mkdir()
    else:
        shutil.copytree(workflow.form(FORMS[form]), workspace, dirs_exist_ok=True)
    (workspace / INPUTS).mkdir()
    for name, value in scenario.inputs.items():
        (workspace / INPUTS / name).write_text(f"{value}\n")
    if scenario.answers:
        (workspace / ANSWERS).write_text(f"{scenario.answers}\n")


def keep(workspace: Path, records: Path) -> None:
    """Copy what the scorer reads out of a finished workspace.

    A dispatching session's path is `trace.log`; a sub-agent's is
    `trace-<section>.log`, so both are kept and a nested workflow's elements are
    evidence rather than a file the run discards.
    """
    for path in sorted(workspace.glob(TRACES)):
        if path.is_file():
            shutil.copy2(path, records / path.name)
    if (workspace / ACTIONS).is_dir():
        shutil.copytree(workspace / ACTIONS, records / ACTIONS)


def carried_context(message: dict[str, object], hooked: bool) -> str | None:
    """The context one transcript message adds that the run did not supply.

    `hooked` says whether a managed configuration can deliver a hook, whose
    response is context the run accounts for.
    """
    if message.get("type") == HOOK_RESPONSE or message.get("subtype") == HOOK_RESPONSE:
        if hooked:
            return None
        kind = "a hook response"
    elif message.get("type") != SYSTEM:
        return None
    elif message.get("memory"):
        kind = "a memory file"
    elif message.get("appendSystemPrompt") or message.get("additionalContext"):
        kind = "an appended system prompt"
    else:
        return None
    text = next((str(message[key]) for key in CARRIED if message.get(key)), "")
    return f"{kind} carrying {text!r}" if text else kind


def identify(session: Session) -> str:
    """A session's place in the matrix, as one path-like name."""
    return "/".join(
        (
            session.model,
            session.workflow,
            session.scenario,
            session.form,
            str(session.repetition),
        )
    )


def injected(transcript: Path, hooked: bool) -> str | None:
    """The context an agent added to its session, which the run did not supply.

    The form and the instruction are all a session is given, so a hook's
    response, an appended system prompt or a memory file is another
    instruction set arriving beside them. `hooked` says whether a managed
    configuration can deliver a hook, whose response it accounts for.
    """
    if not transcript.is_file():
        return None
    for line in transcript.read_text().splitlines():
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(message, dict):
            continue
        carried = carried_context(message, hooked)
        if carried is not None:
            return carried
    return None


def hook_events_seen(transcripts: list[Path]) -> list[str]:
    """Each hook event the transcripts show a hook responding to, in name order.

    A hook response names its event and carries the hook's output; only the
    event is read. A response naming no event counts as `unnamed`.
    """
    events: set[str] = set()
    for transcript in transcripts:
        if not transcript.is_file():
            continue
        for line in transcript.read_text().splitlines():
            try:
                message = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(message, dict):
                continue
            if HOOK_RESPONSE in (message.get("type"), message.get("subtype")):
                events.add(str(message.get("hook_event") or "unnamed"))
    return sorted(events)


def converse(
    argv: list[str],
    workspace: Path,
    env: dict[str, str],
    prompt: str,
    transcript: IO[bytes],
    timeout: float,
) -> tuple[int | str, bytes]:
    """Run the agent to its exit or its timeout; give its status and stderr."""
    process = Popen(
        argv,
        cwd=workspace,
        env=env,
        stdin=PIPE,
        stdout=transcript,
        stderr=PIPE,
        start_new_session=True,
    )
    try:
        _, stderr = process.communicate(prompt.encode(), timeout=timeout)
    except TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        _, stderr = process.communicate()
        return TIMEOUT, stderr
    return process.returncode, stderr


def start(
    session: Session,
    workflow: Workflow,
    scenario: Scenario,
    argv: list[str],
    prompt: str,
    sets: dict[tuple[str, str], dict[str, bytes]],
    records: Path,
    workspace: Path,
    env: dict[str, str],
    timeout: float,
    harness: Harness,
    bundles_only: bool = False,
) -> int | None:
    """Run one session in a fresh workspace, record it, and return its tokens."""
    records.mkdir(parents=True)
    workspace.mkdir(parents=True)
    try:
        prepare(
            workspace,
            workflow,
            scenario,
            session.form,
            sets,
            Path(harness.skill_home),
            bundles_only,
        )
        began = time.monotonic()
        with (records / TRANSCRIPT).open("wb") as transcript:
            spoke = [*argv, prompt] if harness.prompt_on_argv else argv
            exit_status, stderr = converse(
                spoke,
                workspace,
                env,
                "" if harness.prompt_on_argv else prompt,
                transcript,
                timeout,
            )
        duration = time.monotonic() - began
        if stderr:
            (records / STDERR).write_bytes(stderr)
        keep(workspace, records)
        record_calls(records / TRANSCRIPT, records, harness, FORMS[session.form])
        result = harness.result(records / TRANSCRIPT)
        ran = read_trace(records)
        verdict = (
            errored(workflow, scenario, FORMS[session.form])
            if (result is not None and result.get("is_error"))
            or (result is None and not ran)
            else score(workflow, scenario, records, FORMS[session.form])
        )
    finally:
        shutil.rmtree(workspace)
    tokens = harness.tokens(result)
    record = {
        **asdict(session),
        "command": argv,
        "exit_status": exit_status,
        "duration_seconds": round(duration, 3),
        "usage": result.get("usage") if result else None,
        "tokens": tokens,
        "cost_usd": harness.cost(result),
        "result": result,
        "trace": [
            {**asdict(entry), "presets": sorted(entry.presets)}
            for entry in scenario.trace
        ],
        "verdict": verdict.record(),
    }
    (records / SESSION).write_text(json.dumps(record, indent=2) + "\n")
    return tokens


COMPOSING = re.compile(r"\[¬?↳ ")
"""A link composing a target from the sources: a `↳` line or a deferred one."""


def needs_sources(corpus: list[Workflow], forms: list[str]) -> list[str]:
    """Each workflow and source form whose session bundles from its sources.

    A `↳` line, deferred or not, names its target from the sources a bundle
    was bundled from, so a session given its bundle set alone could not run
    `pf` on one.
    """
    return [
        f"{workflow.name}/{form}"
        for workflow in corpus
        for form in forms
        if form in SOURCE_SETS
        and FORMS[form] in workflow.forms
        and any(
            COMPOSING.search(authored(path))
            for path in workflow.form(FORMS[form]).rglob("*.md")
        )
    ]


def entry_named(workflow: Workflow, form: str) -> str:
    """The document a session's instruction names.

    A session of one of `SOURCE_SETS` reads the entry's bundle where `pf`
    wrote it. A bundled form uses `workflow.md` in the entry's directory.
    """
    if form in SOURCE_SETS:
        return workflow.entry_bundle.as_posix()
    if form in BUNDLED:
        return Path(*workflow.entry_bundle.parts[1:]).with_name(ENTRY).as_posix()
    return ENTRY


def errored(workflow: Workflow, scenario: Scenario, form: str = "") -> Verdict:
    """The verdict on a session that entered no element and reported an error.

    An agent refused, cut off before it started, or one that printed no
    `result` message and left no trace, is no evidence of how it followed
    the workflow. It is recorded apart from a session that walked and
    stopped, which is what `unfinished` names: a session ended at its
    timeout keeps whatever trace it wrote, and is scored from it.
    """
    return Verdict(False, Failure.ERRORED, None, scenario.path_of(form), (), ())


def verdict_of(records: Path) -> dict[str, Any] | None:
    """One finished session's record, if the run wrote one."""
    path = records / SESSION
    if not path.is_file():
        return None
    held = json.loads(path.read_text())
    return held if isinstance(held, dict) else None


def failed(record: dict[str, Any] | None) -> str | None:
    """The failure class a session's record gives, or nothing where it passed."""
    if record is None:
        return None
    verdict = record.get("verdict")
    return verdict.get("failure") if isinstance(verdict, dict) else None


def agent_message(record: dict[str, Any] | None) -> dict[str, Any] | None:
    """The `result` message a session's record kept, when it kept one."""
    if record is None:
        return None
    result = record.get("result")
    return result if isinstance(result, dict) else None


def reason_of(result: dict[str, Any] | None) -> str:
    """The text the agent's `result` message carries, or a stated absence."""
    text = None if result is None else result.get("result")
    if isinstance(text, str) and text.strip():
        return text.strip()
    return "the session reported an error and printed no message"


def outcome(
    sessions: list[Session], started: list[bool], run_directory: Path
) -> tuple[str, str | None]:
    """A run's state, and the reason it records when it is refused.

    A run is refused when it started a session and every session it
    started took the `errored` verdict, whether or not its budget stopped
    it before the rest: no session entered an element, so the matrix is no
    result. A run where some sessions errored beside others that entered an
    element is a completed run whose failures are the result. The reason is
    the first errored session's own `result` text, so a reader sees the
    limit the agent reported.
    """
    records = [
        verdict_of(session.directory(run_directory))
        for session, began in zip(sessions, started, strict=True)
        if began
    ]
    if not records or any(failed(record) != str(Failure.ERRORED) for record in records):
        return COMPLETED, None
    return REFUSED, reason_of(agent_message(records[0]))


def run(arguments: argparse.Namespace) -> dict[str, object]:
    """Run every session the budget allows and return the run's record."""
    began = datetime.now(UTC)
    run_id = arguments.run_id or began.strftime("%Y%m%dT%H%M%SZ")
    run_directory = arguments.results / run_id
    eval_root = arguments.eval_root.expanduser()
    workspaces = eval_root / WORKSPACES / run_id
    for path in (run_directory, workspaces):
        if path.exists() or path.is_symlink():
            raise CorpusError(
                f"run id {run_id!r} already exists at {path}; remove both "
                f"{run_directory} and {workspaces} before rerunning"
            )
    harness = harness_named(arguments.harness)
    command = arguments.agent_command or harness.default_agent
    agent = [str(Path(shlex.split(command)[0]).expanduser()), *shlex.split(command)[1:]]
    if not agent or shutil.which(agent[0]) is None:
        raise CorpusError(f"no agent command {command!r} is found")
    config = eval_root / CONFIG
    env = harness.environment(config, dict(os.environ))
    build = shutil.which("pf")
    if build is None:
        raise CorpusError("no pf command is on the path to bundle a form with")
    env["PATH"] = f"{Path(build).parent}:{env.get('PATH', '')}"
    command_template = harness.argv(
        agent,
        "<model>",
        arguments.session_budget_tokens,
        reasoning_effort=arguments.reasoning_effort,
    )
    corpus = baseline_workflows()
    if arguments.workflows:
        chosen = names(arguments.workflows)
        corpus = [workflow for workflow in workflows() if workflow.name in chosen]
        if {workflow.name for workflow in corpus} != set(chosen):
            raise CorpusError(f"the corpus holds no workflow among {chosen}")
    forms = names(arguments.forms)
    if not set(forms) <= set(FORMS):
        unknown = [form for form in forms if form not in FORMS]
        raise CorpusError(
            f"unknown form {', '.join(unknown)}; the forms are {', '.join(FORMS)}"
        )
    if arguments.bundles_only and (sourced := needs_sources(corpus, forms)):
        raise CorpusError(
            f"--bundles-only leaves out the sources {', '.join(sourced)} bundle from"
        )
    by_name = {workflow.name: workflow for workflow in corpus}
    sets = {
        (workflow.name, form): bundles_of(workflow, form)
        for workflow in corpus
        for form in forms
        if form in BUNDLED and FORMS[form] in workflow.forms
    }
    sessions = matrix(
        corpus, names(arguments.models), forms, arguments.repetitions, harness
    )
    sources = tuple(
        workflow.form(FORMS[form])
        for workflow in corpus
        for form in forms
        if (form not in BUNDLED or form in SOURCE_SETS)
        and form != BOOTSTRAP_SET
        and FORMS[form] in workflow.forms
    )
    refused = harness.preflight(config, eval_root / WORKSPACES, sources)
    if refused is not None:
        raise CorpusError(refused)
    hooked = harness.hooked(config)
    unobservable = [
        f"{workflow.name}/{scenario.name}/{form}"
        for workflow in corpus
        for scenario in workflow.scenarios
        for form in forms
        if FORMS[form] in workflow.forms
        and not observable(workflow, scenario, form, harness)
    ]
    covered = len(sessions) * arguments.session_budget_tokens
    if covered > arguments.budget_tokens:
        raise CorpusError(
            f"--budget-tokens {arguments.budget_tokens} does not cover the "
            f"{len(sessions)} sessions at --session-budget-tokens "
            f"{arguments.session_budget_tokens}, which need {covered}"
        )
    run_directory.mkdir(parents=True)
    workspaces = eval_root / WORKSPACES / run_id
    prompts = {
        (workflow.name, form): instruction(entry_named(workflow, form), FORMS[form])
        for workflow in corpus
        for form in forms
    }
    ledger = Ledger(arguments.budget_tokens, arguments.session_budget_tokens)

    def attempt(session: Session) -> bool:
        if not ledger.reserve():
            return False
        workflow = by_name[session.workflow]
        scenario = next(
            item for item in workflow.scenarios if item.name == session.scenario
        )
        tokens: int | None = None
        try:
            tokens = start(
                session,
                workflow,
                scenario,
                harness.argv(
                    agent,
                    session.model,
                    ledger.session_cap,
                    session.directory(workspaces),
                    arguments.reasoning_effort,
                ),
                prompts[(session.workflow, session.form)],
                sets,
                session.directory(run_directory),
                session.directory(workspaces),
                env,
                arguments.session_timeout_seconds,
                harness,
                arguments.bundles_only,
            )
        finally:
            ledger.settle(tokens)
        return True

    with ThreadPoolExecutor(max_workers=max(1, arguments.parallel)) as pool:
        started = list(pool.map(attempt, sessions))
    shutil.rmtree(workspaces, ignore_errors=True)
    state, reason = outcome(sessions, started, run_directory)
    carried = [
        f"{identify(session)} carried {what}"
        for session in sessions
        if (
            what := injected(
                session.directory(run_directory) / TRANSCRIPT,
                hooked,
            )
        )
        is not None
    ]
    if carried:
        raise CorpusError(
            f"{len(carried)} session(s) carried context this run did not supply, "
            f"so they measure nothing about how the agent read its form: "
            f"{'; '.join(carried)}"
        )
    transcripts = [
        session.directory(run_directory) / TRANSCRIPT for session in sessions
    ]
    managed = harness.managed(config, hook_events_seen(transcripts) if hooked else [])
    record = {
        "run_id": run_id,
        "date": began.isoformat(timespec="seconds"),
        "options": {
            key: str(value) if isinstance(value, Path) else value
            for key, value in vars(arguments).items()
        },
        "harness": harness.name,
        "managed": managed,
        "command": command_template,
        STATE: state,
        REASON: reason,
        "sessions": len(sessions),
        "started": sum(started),
        "tokens": ledger.spent,
        "tokens_unknown": ledger.unknown,
        "unobservable": unobservable,
        "not_started": [
            asdict(session)
            for session, began in zip(sessions, started, strict=True)
            if not began
        ],
    }
    (run_directory / RUN).write_text(json.dumps(record, indent=2) + "\n")
    write(run_directory, BASELINE)
    return record


def main(argv: Sequence[str] | None = None) -> int:
    """Run the eval from the command line and report what it spent."""
    record = run(options(argv))
    print(json.dumps({key: record[key] for key in SUMMARY}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
