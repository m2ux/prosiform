"""Read the diagram-following corpus: its workflows, their forms and scenarios.

A workflow is a directory under `workflows/` holding its source trees and
its scenarios. Each tree's entry document is `workflow.md`, and each element
is a document of its own under `elements/`, named for the element in lower
case and headed with the element's name.

- `diagram/` holds the workflow as a Mermaid flowchart. A node is an element,
  named by its node id; `start` points at the first element, and each
  terminal element points at `stop`. A click on a node links that element's
  document, and an element reached through a link inside another element's
  section carries no click.
- `prose/` holds the same element documents and no diagram. Its entry
  document links the first element, and each section names the element that
  comes next.
- `linked/` holds the same element documents beneath the diagram's
  flowchart drawn with no branch label, and a decision section names each
  branch by a rule document. Each rule document states the one element its
  branch enters, so the edge a branch takes is reachable only by following
  the link, and it is held to an edge the diagram draws out of the deciding
  element all the same.
- `bundle-set/` and `authored/` hold the same workflow with its elements
  dispatching targets of their own, so an element's section names a step that
  hands another document to a sub-agent. `bundle-set/` writes the step with
  the dispatch operator the `pf` guide states, `⇉` for one target and `⫽`
  for a set of them, so `pf` bundles each target into a bundle of its own.
  `authored/` writes the same step with the protocol as prose and only
  ordinary links, so it publishes one bundle and the protocol an agent
  reads is the corpus's text rather than the profile's. A bundled
  session receives the bundle set `pf` bundles from `bundle-set/` beside the
  sources and the build, so a `↳` line its bundle carries is bundled where
  it stands.
- `briefed/` holds a bundle-set form whose dispatched targets declare the
  section their dispatching agent acts on as a `brief`, where `bundle-set/`
  composes that section with a `↳` line beside the dispatch, so `pf`
  publishes the section ahead of the dispatch rather than after it. A
  briefed session receives what a bundle-set one does.
- `fork/` holds a bundle-set form whose sets are drawn rather than marked:
  where a bundle-set element writes a `⫽` step, the fork form's diagram leads
  that element into a fork bar, a `⇉` node per flow, each clicked to its
  section, and a join bar, and the element's section writes no step. Each bar
  is unlabelled and links the form's `parallel.md`, whose sections state
  what a fork and a join mean, and a bar is an element the walk enters, so the
  fork form's paths name the bars. A set over rows names its input as
  `fanned_over` reads it. A document a dispatch hands on
  draws its own sets as such a chart in the section it is handed. A fork
  session receives what a bundle-set one does.

A set may also fan one target out over the rows of an input, one start per
row: a bundle-set step writes its one `⫽` link `for each row of
inputs/<file>`, and a fork form fans out where `fanned_over` reads an
input, the edge into the fork naming what each start is given. The target's action
names its file by `<row>`, the row that start is given.

An element's section states its action, then a paragraph opening `**Next.**`
that states its transition, and that paragraph alone differs between the
forms. A diagram section names the label of the edge to take, or takes the
one edge out of its element; a prose section names the next element; a linked
section names the document stating the element its edge enters. A
terminal section says the workflow is complete. A decision is written as
one condition with a branch for when it holds and one for when it does
not, and a condition is one of two sentences: an input file reads a value,
or `trace.log` holds an element's line fewer times than the number an input
file holds.

The diagram is the one statement of the workflow's edges: the scenarios
name inputs and a path, and the path is held to the edges parsed here.
`scenarios.toml` lists each scenario's name, its inputs as file name and
value, and the path a correct run walks. A dispatch form's scenario also
lists the trace a correct run produces: one `[[scenario.trace]]` table per
sub-agent start, in the order the walk dispatches them, naming the section
the sub-agent follows as the document and heading it was bundled from,
`presets` for the effective declared names selecting its bundle,
`together` on each entry of a set started at once, the `brief` its
dispatching agent acts on before starting it, and the `action` its
section states, each as the `file` under `actions/` and the `value` it holds. A
scenario whose sub-agent returns a question states its `answers`, the text
a run writes to `answers.txt` for the session to hand back.
A run writes each input to `inputs/<name>` as the value followed by a
newline, and a condition reads the file with surrounding whitespace removed.

A trace entry may also list the actions its sub-agent does, each a file
under `actions/` and the value it holds, which only the material a `pf`
run on a deferred line of its bundle bundles states.

A scenario also lists the `pf` runs a correct run makes: one
`[[scenario.run]]` table per run, in the order the walk makes them,
naming in `by` the section of the trace whose sub-agent makes it, absent
for the session's own, in `entry` its one reference, in `presets` the
comma-separated names of the title of the link it runs, and in `pick` the
alternative it passes with `--pick` where that title carries `?`. A run
with no entry is bare `pf`, and one with no title runs its reference as a
plain path. A run carrying a pick is stated once: a session makes it on its
first run of the link, or after the listing the link as written prints, and
the scorer accepts either.
A reference resolves from the directory a shell form runs `pf`
in, so a run naming a document that is not there states no run of the
workflow.

A form is bundled by the `pf` command the environment provides, run from
the form's directory, so the bundle is the one this checkout builds. The
reference `pf` is given is the workflow's entry: `workflow.md`, or the
section of it a top-level `entry` key in `scenarios.toml` names as
`workflow.md#<fragment>`, which leaves the document's other sections out.
`pf` writes its bundle set into a folder named for that entry under the
output folder it is given, `workflow.bundles/` holding `workflow.bundle.md`
for the whole document. A form that dispatches publishes one bundle per
target beside the entry's, so its set is every bundle `pf` writes; a form
that does not publishes the entry's alone. A run reports no diagnostic
beyond the warning codes the workflow's `scenarios.toml` declares under
`warnings`, which a feature such as a self-composing directive raises
wherever it is used.

The diagram form's bundle states a path of its own: an element's section is
the heading the previous section's link or the bundle's diagram names, a
link naming the element by its text or by the heading it links, as a `↳`
composition or a footnote mark does, and what `pf` placed into a group or
redirected through `subst` is what that section holds. A scenario's path
is held to that walk as well as to the sources', so a workflow built on a
feature states the path its bundle states.

A bundle-set form's bundle states a path and runs of its own: a deferred
composition, `[¬↳ <title>](<path>#<section>)`, is published as a link to a
sub-section holding the `[↳ <title>](<path>#<section>)` line, a step opening
with a condition reaches its lines only where the condition holds, and the
walk runs `pf` on each line a step it takes reaches, reading what the run
writes as part of that element. Material a line bundles may dispatch, and the
bundle that run writes links the bundles of its targets, so the agent that
ran it starts them. An element may defer its transition, so its document writes
no transition paragraph and the material its deferral bundles states the
edge taken.

A deferral whose title carries the pick token `?` leaves the pick among its
target's alternatives to the agent: the run on its line answers with the
alternatives and their choice lines, and the walk reruns it with `--pick`
naming the alternative whose choice line an input holds, or the one the
target declares last where no input holds one, which stands for any other
work. The step writing the deferral names, as `inputs/<file>`, the
input describing the work it picks for.

A document under an `undeclared/` directory declares no `prosiform`, so a
link to it is left as written rather than followed; a skill's `SKILL.md`,
which its agent CLI reads rather than `pf`, may declare nothing; every
other document declares.
"""

import os
import re
import shlex
import shutil
import subprocess
import tomllib
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path
from urllib.parse import quote, unquote

from markdown_it import MarkdownIt

from prosiform.choice_groups import Mode, Resolution
from prosiform.cli import (
    RUN_FOLDER_SUFFIX,
    bundle_file,
    choice_context,
    local_choices,
    probe,
    read_document,
    run_names,
    selection_name,
    staked,
    stubbed,
)
from prosiform.cli import (
    entry as command_entry,
)
from prosiform.closure import UNSUBSTITUTED, BundleSelection, Declarations
from prosiform.diagnostics import CHOICE_REQUIRED, PICKS_REQUIRED
from prosiform.limits import NESTING, in_force
from prosiform.profile import parse
from prosiform.tags import PICK, picks
from prosiform.tags import read as read_tags

ROOT = Path(__file__).resolve().parent
WORKFLOWS = ROOT / "workflows"
EDGE_WORKFLOWS = (
    "agent-pick",
    "conditional-composition",
    "deferred-composition",
    "deferred-dispatch",
    "directive-labels",
    "dispatch-brief",
    "dispatch-depth",
    "dispatch-per-value",
    "inline-bootstrap",
    "preset-deferral",
    "subagent-first-run",
)
"""The workflows measuring the operators' edges, run by the edge run alone.

The default matrix runs the baseline workflows alone, so a cell it records is
one every form of the baseline is measured by. The edge workflows defer,
compose and dispatch in ways only a harness carrying a shell can follow, and
they are measured by their own run, committed per harness beside the baseline.
"""
INSTRUCTION = ROOT / "instruction.md"
INSTRUCTION_BOOTSTRAP = ROOT / "instruction-bootstrap.md"
INSTRUCTION_BUNDLE_SET = ROOT / "instruction-bundle-set.md"

ENTRY = "workflow.md"
RUN_PF_LINE = "Run `pf`, then follow the guidance it prints."
"""The line under every bundle's instruction heading, naming the guide `pf` prints."""
UNDECLARED = "undeclared"
"""The directory whose documents declare no `prosiform`, so a link to one stays text."""
ELEMENTS = "elements"
SCENARIOS = "scenarios.toml"
DIAGRAM = "diagram"
PROSE = "prose"
LINKED_FORM = "linked"
BUNDLE_SET_FORM = "bundle-set"
BRIEFED_FORM = "briefed"
FORK_FORM = "fork"
AUTHORED_FORM = "authored"
BOOTSTRAP = "bootstrap"
FORMS = (
    DIAGRAM,
    PROSE,
    LINKED_FORM,
    BUNDLE_SET_FORM,
    BRIEFED_FORM,
    FORK_FORM,
    AUTHORED_FORM,
    BOOTSTRAP,
)
BOOTSTRAP_DIR = "skill"
"""The directory a bootstrap form's SKILL.md sits in, beside its documents."""

SOURCE_DIR = "sources"
"""The directory a bootstrap skill's documents sit in, inside the skill."""

FORM_DIR = {form: form for form in FORMS} | {BOOTSTRAP: BOOTSTRAP_DIR}
"""The directory each form's tree sits in.

A bootstrap form's tree is its skill, which carries the documents it names.
"""
MARKED_FORMS = (BUNDLE_SET_FORM, BRIEFED_FORM, FORK_FORM, BOOTSTRAP)
"""The forms whose dispatch steps are written as marked links and no prose.

A bootstrap skill's documents are the ones its bundle carries, so a
step states its dispatch by its marks in each. A fork form draws each set
as a chart whose flows are `⇉` nodes.
"""
SHELL_FORMS = (BUNDLE_SET_FORM, BRIEFED_FORM, FORK_FORM, BOOTSTRAP)
"""The forms whose session is given the build under test as `pf` and a shell."""
SOURCE_FORMS = (BUNDLE_SET_FORM, BRIEFED_FORM, FORK_FORM)
"""The forms whose session receives its sources beside the bundle set `pf` bundles.

A `↳` line such a bundle carries names its target from the directory `pf`
ran in, so the sources stand where they were bundled from.
"""

DISPATCH_FORMS = (BUNDLE_SET_FORM, AUTHORED_FORM)
UNDRAWN = (PROSE,)
"""The forms whose entry document draws no diagram.

A prose section names the element that comes next, so a diagram beside it
would be a second statement of every edge and the form would no longer
isolate what the diagram adds.
"""
UNLABELLED = (LINKED_FORM,)
"""The forms whose entry document draws no branch label.

A linked decision names the rule stating the element its branch enters, so a
label on the entry's flowchart would let a session choose the branch without
opening the rule, and the form would no longer measure whether a decision is
resolved by following its link.
"""
DRAWN = (DIAGRAM, BUNDLE_SET_FORM)
"""The forms whose entry documents draw the workflow, in the order they are tried.

A workflow drawing a diagram form holds it there; one written in the two
dispatch forms holds the same diagram in its bundle-set form's entry, since
both forms draw the workflow and only the bundle-set one's entry dispatches.
"""

TRANSITION = {
    DIAGRAM: DIAGRAM,
    PROSE: PROSE,
    LINKED_FORM: LINKED_FORM,
    BUNDLE_SET_FORM: DIAGRAM,
    BRIEFED_FORM: DIAGRAM,
    FORK_FORM: DIAGRAM,
    AUTHORED_FORM: DIAGRAM,
    BOOTSTRAP: DIAGRAM,
}
"""The form whose transition sentences a form's sections are written in.

A dispatch form draws the workflow as its diagram form does, so each
section's transition names the edge's label or takes the one edge out of
its element, and only the step handing a section to a sub-agent is its own.
"""

START = "Entry"
STOP = "Exit"
"""The diagram's entry and exit nodes, which are elements like any other.

A diagram names them as it names every element, so a marker's id and the
heading its section carries are one name and no layer translates between
two.
"""
ENTRY_PLACEHOLDER = "ENTRY"
SKILL_ENTRY = "SKILL.md"
"""The document a bootstrap session is told to read."""
STEP_LIMIT = 100

DISPATCH_OPERATOR = "⇉"
PARALLEL_OPERATOR = "⫽"
RETURNED_DONE = "done"
RETURNED_QUESTION = "question"
RETURNED = (RETURNED_DONE, RETURNED_QUESTION)

FENCE = re.compile(r"^```(\w*)\n(.*?)^```", re.MULTILINE | re.DOTALL)
NODE = r"(\w+)(?:(?:\(+[^)]*\)+)|(?:@\{[^}]*\})|(?:\{[^}]*\})|(?:\[[^\]]*\]))?"
EDGE = re.compile(rf"^\s*{NODE}\s*-->\s*(?:\|([^|]*)\|\s*)?{NODE}\s*$")
SHAPE = re.compile(
    r"""^(\w+)(?:(?:\(+(?P<round>.+?)\)+)"""
    r"""|(?:@\{\s*shape:\s*(?P<bar>\w+)\s*\})"""
    r"""|(?:\{(?:["']?)(?P<diamond>.+?)(?:["']?)\})"""
    r"""|(?:\[(?:["']?)(?P<box>.+?)(?:["']?)\]))?$"""
)
"""A node's name and its shape.

A diamond is a decision, a rectangle an element, a rounded node a marker, and a
fork or join bar an element the fork form opens and closes a set at, so the
shape alone states which kind a node is.
"""
ROUND = 1
DIAMOND = 3
BOX = 2
BAR = 4
"""The shape each bracket pair states: a marker, a decision, an element and a bar."""
CLICK = re.compile(r'^\s*click\s+(\w+)\s+(?:href\s+)?"([^"]*)"')
HEADING = re.compile(r"^# (\w+)\n")
FRONTMATTER = re.compile(r"\A---\n.*?^---\n", re.DOTALL | re.MULTILINE)
"""The declaration block every workflow document opens with, which `pf` strips."""
NEXT = "**Next.** "
ACTION = re.compile(r"^Write `actions/([^`]+)` containing `([^`]*)`\.$", re.MULTILINE)
TERMINAL = "The workflow is complete."
LABEL = r"take the transition labelled `([^`]+)`"
GO_TO = r"go to \[(\w+)\]\([^)]+\)"
LINKED = r"take the transition \[([^\]]+)\]\(([^)]+)\) names"
LINK_TARGET = re.compile(
    rf"\[(?:{DISPATCH_OPERATOR}|{PARALLEL_OPERATOR})?\s*([^\]]+)\]"
    r"\(([^)#]*)(?:#([^)]*))?\)"
)
"""One link a step writes, with its text, document and heading.

The link's text may open with a dispatch operator, which the bundle-set form
writes and the authored form does not, so both forms' steps read alike.
"""
LINKS = r"((?:\[[^\]]*\]\([^)]*\))(?:\s+and\s+\[[^\]]*\]\([^)]*\))*)\."
"""One step's links, joined by `and` where a set states several."""
OPERATOR_LINK_SRC = rf"\[(?:{DISPATCH_OPERATOR}|{PARALLEL_OPERATOR}) [^\]]*\]\("
"""A link of a bundle-set step that states its operator."""
BUNDLE_SET_STEP = re.compile(rf"^\d+\. .*(?:{OPERATOR_LINK_SRC})")
"""A bundle-set step: a numbered step whose links carry the operator it dispatches by.

The bundle-set form's steps state no dispatch in prose, since the operator a
link carries and the protocol `pf` publishes from it are the statement. A
step may carry instruction beyond its links; what it may not do is say what
the operator says.
"""
OPERATOR_LINK = re.compile(rf"\[({DISPATCH_OPERATOR}|{PARALLEL_OPERATOR}) [^\]]*\]\(")
"""Every link of a bundle-set step that states its operator, with the operator."""
RESTATES = ("sub-agent", "together", "from the question it returned")
"""The words a bundle-set step may not use, since its protocol states them.

The `Dispatch` protocol says a dispatched run returns each question
unanswered, that the dispatching session puts it to the user and dispatches
again with the answers, and the `Parallel dispatch` protocol says how a
set's questions are answered together. A step repeating any of that is a
second statement of it, and a step carrying both a mark and a sentence is
the ambiguity the two forms are meant to isolate.
"""


def restated(line: str) -> str:
    """The protocol text a bundle-set step states again, or nothing.

    A step states its dispatch by its operators. What a protocol says a
    dispatch does belongs to the protocol, so a step repeating it leaves the
    reader two statements to reconcile, which is the ambiguity the two forms
    differ by.
    """
    return next((word for word in RESTATES if word in line), "")


PER_ROW = re.compile(r"for each row of `inputs/([^`]+)`")
"""A bundle-set step's statement that its one `⫽` target starts once per row."""
ROWS_LINE = re.compile(
    r"^Read the rows of `inputs/([^`]+)`, one a line\.$", re.MULTILINE
)
"""A fork form element's statement of the rows the set after it fans out over."""
CHART_NODE = r'(\w+)(?:@\{\s*shape:\s*(\w+)\s*\}|\["?([^"\]]*)"?\])?'
CHART_EDGE = re.compile(
    rf"^\s*{CHART_NODE}\s*-->\s*(?:\|([^|]*)\|\s*)?{CHART_NODE}\s*$"
)
"""One edge of a fork chart, each end a node with its shape or its label."""
FORK = "fork"
JOIN = "join"
NAME = re.compile(r"^\w+(?: \w+){0,2}$")
"""A node's label in a fork chart: a name of up to three words, no instruction."""
ROW = "<row>"
"""The row a start fanned out over an input is given, as its action names it."""
MERMAID_OPEN = "```mermaid"
PARALLEL_DOCUMENT = "parallel.md"
PARALLEL_TEXT = (
    "---\nprosiform: {}\n---\n# Parallel\n\n## Fork\n\n"
    "Start every branch leaving the fork at once, one per value its incoming"
    " edge carries. A failure cancels nothing.\n\n## Join\n\n"
    "Go on once every branch reaching the join has answered.\n"
)
"""The document a fork form ships at its root, which its fork and join bars link."""

STEP_ONE = re.compile(rf"^\d+\. Hand the .+? to a sub-agent: {LINKS}")
STEP_SET = re.compile(rf"^\d+\. Hand the .+? to sub-agents of their own: {LINKS}")
"""An authored step: the protocol it states, then the links it applies to.

The authored form has no operator and no published protocol, so its prose is
the whole statement of what a sub-agent follows and how a returned question
is relayed."""
OPERATOR = re.compile(rf"^\[({DISPATCH_OPERATOR}|{PARALLEL_OPERATOR}) ")
"""The operator a link's text opens with, where it opens with one."""
RULE_STATEMENT = re.compile(r"^The transition into `(\w+)` applies\.$", re.MULTILINE)
_DIAGRAM_DECISION = re.compile(rf"^If (.+), {LABEL}\. Otherwise, {LABEL}\.$")
LABELLED_EDGE = re.compile(r"^Take the transition labelled `([^`]+)`\.$")
"""A transition taking one labelled edge, as material a deferral activates states.

An element deferring its transition names no condition, so the material its
deferral bundles, a preset's stand-in among them, states the one edge taken.
"""
DECISION = {
    DIAGRAM: _DIAGRAM_DECISION,
    PROSE: re.compile(rf"^If (.+), {GO_TO}\. Otherwise, {GO_TO}\.$"),
    LINKED_FORM: re.compile(rf"^If (.+), {LINKED}\. Otherwise, {LINKED}\.$"),
    BOOTSTRAP: _DIAGRAM_DECISION,
}
UNCONDITIONAL = {
    PROSE: re.compile(r"^Go to \[(\w+)\]\([^)]+\)\.$"),
}
READS = re.compile(r"^`inputs/([^`]+)` reads `([^`]*)`$")
FEWER = re.compile(
    r"^`trace\.log` holds the line `(\w+)` fewer times than the number in "
    r"`inputs/([^`]+)`$"
)
DIAGNOSTIC = re.compile(r"^([EIW]_[A-Z_]+):", re.MULTILINE)
"""The code opening each diagnostic `pf` writes to its standard error."""
NAMED_INPUT = re.compile(r"`inputs/([^`]+)`")
"""An input file a step names."""

BUNDLE_HEADING = re.compile(r"^(#{1,6}) (.+?)[ \t]*$", re.MULTILINE)
"""A heading of a bundle, at any level, with its text."""

SLUG_DISCARDED = re.compile("[\u0000-\u001f!-,./:-@[-^`{-~]")
"""The characters a renderer drops from a heading's text in making its slug."""


@dataclass(frozen=True)
class Link:
    """A Markdown link's label, destination and normalized title tags."""

    label: str
    destination: str
    tags: frozenset[str]


def markdown_links(text: str) -> list[Link]:
    """Ordinary Markdown links, retaining their decoded title attributes."""
    found = []
    for block in MarkdownIt("commonmark").parse(text):
        children = block.children or []
        for at, token in enumerate(children):
            if token.type != "link_open":
                continue
            href = str(token.attrGet("href") or "")
            label = []
            for child in children[at + 1 :]:
                if child.type == "link_close":
                    break
                label.append(child.content)
            title = token.attrGet("title")
            found.append(
                Link(
                    "".join(label),
                    href,
                    read_tags(str(title) if title is not None else None),
                )
            )
    return found


def fragment_links(text: str) -> list[tuple[str, str]]:
    """Links naming bundle headings, with title attributes outside the href."""
    return [
        (link.label, link.destination[1:])
        for link in markdown_links(text)
        if link.destination.startswith("#")
    ]


NEXT_PARAGRAPH = re.compile(rf"^{re.escape(NEXT)}(.+)$", re.MULTILINE)
"""A section's transition paragraph as a bundle carries it."""


def deferred_links(text: str) -> list[Link]:
    """Deferred composition links with the tags their later commands need."""
    return [link for link in markdown_links(text) if link.label.startswith("¬↳ ")]


def inline_lines(text: str) -> list[Link]:
    """Standalone composition links an agent bundles where reached."""
    return [
        replace(link, label=link.label.removeprefix("↳ "))
        for line in text.splitlines()
        for link in markdown_links(line)
        if line.startswith("[↳ ") and link.label.startswith("↳ ")
    ]


def named_from(destination: str, folder: Path, root: Path) -> str:
    """A destination written from `folder`, naming the same target from `root`."""
    path, mark, fragment = destination.partition("#")
    target = os.path.normpath(folder.resolve() / unquote(path))
    named = Path(os.path.relpath(target, root.resolve())).as_posix()
    return quote(named) + mark + fragment


def rooted(text: str, folder: Path, root: Path) -> str:
    """A bundle's text with each `↳` line naming its target from `root`.

    A bundle in `folder` names each `↳` line's target from that folder, as the
    guide states. A stated run names its target from the form's root, and the
    walk runs `pf` there, so each line is read from the root: the same target,
    by the name a scenario states.
    """
    lines = []
    for line in text.splitlines(keepends=True):
        if line.startswith("[↳ "):
            for link in markdown_links(line):
                written = f"]({link.destination}"
                line = line.replace(
                    written, f"]({named_from(link.destination, folder, root)}", 1
                )
        lines.append(line)
    return "".join(lines)


CONDITIONAL_STEP = re.compile(r"^If (`inputs/[^`]+` reads `[^`]*`), ")
"""A step that holds only under a condition, which its opening clause states."""


class CorpusError(Exception):
    """A corpus file the reader cannot read as the corpus states it."""


@dataclass(frozen=True)
class Edge:
    """One transition the diagram draws, with its label when it carries one."""

    source: str
    target: str
    label: str | None


@dataclass(frozen=True)
class Diagram:
    """The workflow the diagram form draws."""

    start: str
    edges: tuple[Edge, ...]
    terminals: frozenset[str]
    clicks: dict[str, str]
    shapes: dict[str, int] = field(default_factory=dict)
    """Each node's shape, as the group `SHAPE` captures its label in."""
    labels: dict[str, str] = field(default_factory=dict)
    """Each node's label, which states whether it is a condition."""
    sets: dict[str, tuple[str, ...]] = field(default_factory=dict)
    """Each fork bar's flows, the `⇉` nodes it leads into on the way to its join.

    A flow is handed to a sub-agent rather than entered, so the diagram's edges
    run from the fork straight to its join, and the flows are kept here.
    """

    @property
    def bars(self) -> frozenset[str]:
        """Every fork and join bar the diagram draws: elements with no section."""
        return frozenset(node for node in self.shapes if self.shapes[node] == BAR)

    @property
    def sectioned(self) -> frozenset[str]:
        """Every element a section of the form's own elements documents."""
        return self.elements - self.bars

    @property
    def transitions(self) -> frozenset[str]:
        """The nodes stating when an edge applies: a decision's escapes.

        A decision is a diamond, and each edge out of it reaches a condition
        whose name ends `?`, whose section states the criterion for that
        escape. The condition is what a run reads, so the two together are the
        routing the diagram states.
        """
        return frozenset(
            name
            for name in self.conditions
            if any(edge.source == name for edge in self.edges)
        )

    @property
    def conditions(self) -> frozenset[str]:
        """Every node a decision points at, its escape criterion.

        A decision asks its question, and each edge out of it reaches a
        condition whose section states when that escape applies. The
        condition is a plain box: the question mark belongs to the diamond,
        and the box states a condition that is true for the path it begets.
        """
        escapes: set[str] = set()
        for decision in self.decisions:
            escapes |= {edge.target for edge in self.leaving(decision)}
        return frozenset(
            name
            for name in escapes
            if name not in {START, STOP} and self.shapes.get(name) != DIAMOND
        )

    @property
    def decisions(self) -> frozenset[str]:
        """Every node the diagram draws as a diamond, asking what it weighs."""
        return frozenset(node for node in self.shapes if self.shapes[node] == DIAMOND)

    def through(self, node: str) -> bool:
        """Whether a node joins one element to another, one hop either side."""
        return any(edge.target == node for edge in self.edges) and any(
            edge.source == node for edge in self.edges
        )

    @property
    def elements(self) -> frozenset[str]:
        """Every element of the diagram, its decisions and conditions excepted.

        A clicked `start` or `stop` is an element too: it carries a section and
        the walk opens or ends there. One an author does not click is a
        marker, and the graph's own boundary rather than an element.
        """
        nodes = {edge.source for edge in self.edges} | {
            edge.target for edge in self.edges
        }
        markers = {marker for marker in (START, STOP) if marker not in self.clicks}
        return frozenset(nodes - markers - self.transitions - self.decisions)

    def leaving(self, element: str) -> tuple[Edge, ...]:
        """The edges out of one node, the edge to an unclicked stop excepted.

        A decision's edges reach its conditions, and each condition's own edge
        reaches the element its escape enters, so the diagram's edges are read as
        drawn and the walker follows them node by node. Where an author clicks
        `stop`, its section is an element, so the edge into it is an edge like any
        other and `stop` is where the workflow ends.
        """
        return tuple(
            edge
            for edge in self.edges
            if edge.source == element
            and not (edge.target == STOP and STOP not in self.clicks)
        )


@dataclass(frozen=True)
class Transition:
    """A section's transition: where to go, under which condition.

    `then` and `otherwise` are edge labels in the diagram form and element names
    in the prose form and in the linked form's decisions. An unconditional
    transition carries no condition and no `otherwise`; in the diagram form
    it carries no label either, since it takes the one edge out of its
    element.
    """

    condition: str | None
    then: str | None
    otherwise: str | None


@dataclass(frozen=True)
class Section:
    """One element's document: its action and its transition.

    `body` is the document up to the transition paragraph, which is the part
    the two forms share. A terminal section carries no transition, and nor
    does a `deferred` one, which writes no transition paragraph and defers
    the material stating its transition, so only the run activating that
    material reads where it goes. A section stating no action is the
    workflow's entry or exit, which the diagram names and which neither does
    nor writes anything.
    """

    element: str
    path: Path
    body: str
    action: tuple[str, str] | None
    transition: Transition | None
    deferred: bool = False


@dataclass(frozen=True)
class Dispatch:
    """One sub-agent start a correct run makes.

    `section` is the document and heading the sub-agent follows, as
    `<document>#<heading>`, since an author and the profile both name the
    target's section rather than the bundle it bundles to. `together` marks
    an entry of a set started beside the entry above it. `action` is the
    file under `actions/` the section has the sub-agent write and the value
    it holds; a section stating no action carries none, and nothing is
    checked for it. The action a deferred composition activates is stated
    here too, since only the material a run on that line bundles states it.
    `brief` is the file and value the target's brief section has the
    dispatching agent write before the start, or nothing for a target
    stating no brief.
    """

    section: str
    together: bool
    action: tuple[str, str] | None = None
    presets: frozenset[str] = frozenset()
    """Declared named presets identifying the dispatched bundle selection."""
    brief: tuple[str, str] | None = None


@dataclass(frozen=True)
class StatedRun:
    """One `pf` run a correct run makes.

    `by` is the section of the trace whose sub-agent makes the run, as
    `<document>#<heading>`, or nothing for the session's own. `entry` is one
    `<document>[#<fragment>]` from the shell form's directory, or nothing for
    bare `pf`. `presets` holds normalized complete names from the title of
    the link the run names its entry by, and `picks` the ordered complete
    alternative names supplied by repeated `--pick`. Output and diagnostic
    options are the agent's to choose.
    """

    by: str | None
    entry: str | None = None
    presets: frozenset[str] = frozenset()
    picks: tuple[str, ...] = ()

    @property
    def args(self) -> tuple[str, ...]:
        """The command's entry and pick as shell words.

        A run with title names enters by the link a bundle publishes to its
        reference; one without enters by the reference as a plain path.
        """
        if self.entry is None:
            return ()
        title = ",".join(sorted(self.presets))
        return (
            f'[Entry]({self.entry} "{title}")' if self.presets else self.entry,
            *(word for pick in self.picks for word in ("--pick", pick)),
        )

    def selection(self, root: Path) -> tuple[str | None, str | None, frozenset[str]]:
        """The owner, destination and matching declared names of this run."""
        return self.by, self.entry, effective_presets(root, self)


def effective_presets(root: Path, run: StatedRun) -> frozenset[str]:
    """Declared named presets selected by `_run_choices`."""
    if run.entry is None:
        return frozenset()
    return frozenset(preset.name for preset in _run_choices(root, run).presets)


def _run_choices(root: Path, run: StatedRun) -> Resolution:
    """Resolve one run through the build's entry, context and local-choice owners.

    An unpicked selector is a listing request; selected runs use entry validation.
    """
    reference = command_entry(run.args[0], run.picks)
    limits = in_force({})
    opened = read_document(root, reference, limits)
    names = run_names(reference)
    source = stubbed(opened.source, names)
    tokens = parse(source.text, limits.of(NESTING))
    mode: Mode = "entry" if run.picks else "defer"
    substitution = staked(
        UNSUBSTITUTED, reference, {reference.path: source}, tokens, mode=mode
    )
    context = choice_context(
        root,
        source,
        tokens,
        opened.capture,
        reference,
        Declarations(lambda found: probe(root, found, limits)),
        substitution,
        names,
        limits,
        mode,
    )
    resolution = local_choices(
        reference.path,
        source.conversion,
        tokens,
        context.references,
        [reference],
        substitution=substitution,
        mode=mode,
        picks=run.picks,
    )
    if context.pending is not None:
        raise context.pending
    return resolution


@dataclass(frozen=True)
class Scenario:
    """One run's inputs, the path a correct run walks, its trace and its runs.

    `trace` is empty for a form that dispatches nothing, and `bundle` for a
    scenario whose correct run runs no `pf`. `answers` is what a run writes
    to `answers.txt`, the user's answers to a question a sub-agent returns;
    it is empty where no sub-agent asks, and no file is written.
    """

    name: str
    inputs: dict[str, str]
    path: tuple[str, ...]
    trace: tuple[Dispatch, ...] = ()
    runs: tuple[StatedRun, ...] = ()
    answers: str = ""
    paths: dict[str, tuple[str, ...]] = field(default_factory=dict)
    """The path of each form whose diagram draws elements the others do not.

    The fork form's diagram adds its bars, which a correct run enters, so its
    path names them where `path` does not.
    """

    def path_of(self, form: str) -> tuple[str, ...]:
        """The path a correct run of one form walks."""
        return self.paths.get(form, self.path)


@dataclass(frozen=True)
class Workflow:
    """One workflow: its diagram, each form's sections and its scenarios."""

    name: str
    directory: Path
    diagram: Diagram
    sections: dict[str, dict[str, Section]]
    scenarios: tuple[Scenario, ...]
    transitions: dict[str, Transition] = field(default_factory=dict)
    """Each condition's criterion, for a workflow that draws its decisions."""

    conditions: dict[str, Transition] = field(default_factory=dict)
    """Each condition's criterion, keyed by its node's name."""

    nested: tuple[str, ...] = ()
    """Each criterion a nested chart states, read from the section holding it."""

    entry: str = ENTRY
    """The reference every form is bundled from: the entry document or one section."""

    warnings: frozenset[str] = frozenset()
    """The warning codes `pf` reports bundling this workflow, as it declares them."""

    drawn: dict[str, Diagram] = field(default_factory=dict)
    """The diagram of each form whose entry draws one of its own: the fork form's."""

    def diagram_of(self, form: str) -> Diagram:
        """The diagram one form's entry draws."""
        return self.drawn.get(form, self.diagram)

    def action_of(self, element: str) -> tuple[str, str] | None:
        """A walked element's action, or nothing for an element no section states.

        A fork form's bars are elements with no section of their own.
        """
        section = self.walked.get(element)
        return None if section is None else section.action

    @property
    def entry_bundle(self) -> Path:
        """Where the entry's bundle sits under a form's output folder."""
        return entry_bundle(self.entry)

    def form(self, form: str) -> Path:
        """The directory holding one form's source tree.

        A bootstrap form's documents sit under the skill's `sources`, since
        the skill hands over a directory it bundles rather than a tree it
        hands over whole.
        """
        return form_directory(self.directory, form)

    @property
    def forms(self) -> tuple[str, ...]:
        """The forms this workflow is written in."""
        return tuple(form for form in FORMS if self.form(form).is_dir())

    @property
    def run_root(self) -> Path | None:
        """The directory a session's `pf` runs resolve their references from.

        A bootstrap session runs `pf` from the skill's directory, as the guide
        states, and a bundle-set session from its workspace, which holds the
        bundle-set form's sources as they stand. A workflow written in neither
        form runs `pf` nowhere.
        """
        if BOOTSTRAP in self.forms:
            return self.directory / BOOTSTRAP_DIR
        if BUNDLE_SET_FORM in self.forms:
            return self.form(BUNDLE_SET_FORM)
        return None

    @property
    def walked(self) -> dict[str, Section]:
        """The sections a run of the workflow walks, for its elements' actions.

        A workflow drawing a diagram form walks that form's sections; one
        written in the dispatch forms walks the bundle-set form's, whose
        sections are the diagram's with the step handing a target added. A
        bootstrap workflow walks the skill it hands over, which is the only
        tree its sessions receive.
        """
        form = next((form for form in (*DRAWN, BOOTSTRAP) if form in self.forms), None)
        if form is None:
            raise CorpusError(f"{self.name} holds no form drawing a workflow")
        return self.sections[form]


def mermaid(entry: Path) -> str:
    """The one Mermaid diagram an entry document holds."""
    return mermaid_text(entry.read_text(), str(entry))


def mermaid_text(text: str, named: str = "the bundle") -> str:
    """The one Mermaid diagram a document's text holds."""
    blocks: list[str] = [
        body for kind, body in FENCE.findall(text) if kind == "mermaid"
    ]
    if len(blocks) != 1:
        raise CorpusError(f"{named} holds {len(blocks)} mermaid diagrams, not one")
    return blocks[0]


def entry_diagram(bundle_text: str) -> str:
    """The diagram a bundle opens its workflow with: its first Mermaid block.

    A later block is a chart an element's section draws, as a fork form's sets.
    """
    blocks: list[str] = [
        body for kind, body in FENCE.findall(bundle_text) if kind == "mermaid"
    ]
    if not blocks:
        raise CorpusError("the bundle holds no mermaid diagram")
    return blocks[0]


def node_shape(text: str) -> tuple[str, int, str]:
    """One node's name, the shape its brackets state, and its label.

    Round brackets are a marker, braces a diamond and square brackets a
    rectangle, which is what Mermaid draws for each.
    """
    if not (found := SHAPE.match(text.strip())):
        raise CorpusError(f"no node reads as {text!r}")
    name = found.group(1)
    groups = found.groupdict()
    if groups["round"] is not None:
        return name, ROUND, groups["round"]
    if groups["diamond"] is not None:
        return name, DIAMOND, groups["diamond"]
    if groups["bar"] is not None:
        return name, BAR, groups["bar"]
    return name, BOX, groups["box"] or ""


def read_diagram(entry: Path) -> Diagram:
    """The diagram's edges, start element, terminal elements, clicks and shapes."""
    return read_diagram_text(mermaid(entry), entry.parent, str(entry))


def shapes_nodes(edges: list[Edge]) -> set[str]:
    """The nodes an edge leaves, so the one nothing leaves is the entry."""
    return {edge.source for edge in edges}


def read_diagram_text(
    body: str, directory: Path | None = None, named: str = ""
) -> Diagram:
    """One diagram read from its own text, which is a nested chart's form."""
    edges: list[Edge] = []
    clicks: dict[str, str] = {}
    shapes: dict[str, int] = {}
    labels: dict[str, str] = {}
    NODE_SHAPE = re.compile(rf"{NODE}")
    for line in body.splitlines():
        if edge := EDGE.match(line):
            source, label, target = edge.group(1), edge.group(2), edge.group(3)
            edges.append(Edge(source, target, label))
            for match in NODE_SHAPE.finditer(line):
                name, shape, stated = node_shape(match.group(0))
                shapes.setdefault(name, shape)
                labels.setdefault(name, stated)
        elif click := CLICK.match(line):
            clicks[click.group(1)] = click.group(2)
    starts = [edge.target for edge in edges if edge.source == START]
    if len(starts) != 1:
        raise CorpusError(f"{named}: {START} points at {len(starts)} elements, not one")
    terminals = frozenset(edge.source for edge in edges if edge.target == STOP)
    # The entry and exit nodes are elements like any other when an author
    # clicks them: the walk opens at `Entry` and ends at `Exit`, and each
    # carries a section stating what entering or leaving means.
    opening = START if START in clicks else starts[0]
    ending = frozenset({STOP}) if STOP in clicks else terminals
    edges, sets = gathered(edges, shapes, labels, clicks, named)
    return Diagram(opening, tuple(edges), ending, clicks, shapes, labels, sets)


def gathered(
    edges: list[Edge],
    shapes: dict[str, int],
    labels: dict[str, str],
    clicks: dict[str, str],
    named: str,
) -> tuple[list[Edge], dict[str, tuple[str, ...]]]:
    """A diagram's edges with each set's flows drawn out, and the flows by fork.

    A fork bar leads into the `⇉` node of each flow, each named and clicked
    to its section, and each flow into one join bar. Both bars are
    unlabelled and link `parallel.md`, at `#fork` and `#join`. The walk enters
    the fork and then the join, so the edges between them become one. How
    many flows a fork may lead into is `fanned_over`'s rule, which `drawn_set`
    applies.
    """
    sets: dict[str, tuple[str, ...]] = {}
    for fork in [node for node in shapes if shapes[node] == BAR]:
        if labels.get(fork) != FORK:
            continue
        flows = tuple(edge.target for edge in edges if edge.source == fork)
        joins = {edge.target for edge in edges if edge.source in flows}
        for flow in flows:
            label = labels.get(flow, "")
            if not label.startswith(f"{DISPATCH_OPERATOR} ") or not NAME.match(
                label.removeprefix(f"{DISPATCH_OPERATOR} ")
            ):
                raise CorpusError(f"{named}: {fork} leads into {flow}, no named flow")
            if flow not in clicks:
                raise CorpusError(f"{named}: the flow {flow} links no section")
        if len(joins) != 1 or labels.get(next(iter(joins))) != JOIN:
            raise CorpusError(f"{named}: {fork}'s flows lead into {sorted(joins)}")
        join = next(iter(joins))
        for flow in flows:
            if not any(edge.source == flow and edge.target == join for edge in edges):
                raise CorpusError(f"{named}: the flow {flow} leads into no join")
        for bar, kind in ((fork, FORK), (join, JOIN)):
            # A bundle links the section `pf` carries `parallel.md`'s in.
            linked = clicks.get(bar, "")
            if not (
                linked.endswith(f"{PARALLEL_DOCUMENT}#{kind}") or linked == f"#{kind}"
            ):
                raise CorpusError(
                    f"{named}: the {kind} bar {bar} links {clicks.get(bar)!r},"
                    f" not {PARALLEL_DOCUMENT}#{kind}"
                )
        edges = [
            edge
            for edge in edges
            if not (edge.source == fork and edge.target in flows)
            and edge.source not in flows
        ]
        at = next(
            (index for index, edge in enumerate(edges) if edge.source == join),
            len(edges),
        )
        edges.insert(at, Edge(fork, join, None))
        sets[fork] = flows
    return edges, sets


def ruled_element(directory: Path, destination: str) -> str:
    """The element a rule document states its branch enters.

    A linked transition names a document rather than an element or a label, so
    the edge a branch takes is the one into the element that document states.
    `directory` is that of the section writing the link, which is where the
    document resolves from.
    """
    target = directory / destination
    if not target.is_file():
        raise CorpusError(f"a transition links {destination}, which is no document")
    found = None
    for match in RULE_STATEMENT.finditer(target.read_text()):
        if found is not None:
            raise CorpusError(f"{destination} states more than one element")
        found = match.group(1)
    if found is None:
        raise CorpusError(f"{destination} states no element")
    return found


def parse_transition(
    form: str, text: str, directory: Path | None = None
) -> Transition | None:
    """A transition paragraph's meaning, in the form it is written for."""
    if text == TERMINAL:
        return None
    if decision := DECISION[form].match(text):
        if form == LINKED_FORM:
            condition, _, then_path, _, otherwise_path = decision.groups()
            input_read(condition)
            if directory is None:
                raise CorpusError(f"a linked transition reads {text!r} with no root")
            return Transition(
                condition,
                ruled_element(directory, then_path),
                ruled_element(directory, otherwise_path),
            )
        condition, then, otherwise = decision.groups()
        input_read(condition)
        return Transition(condition, then, otherwise)
    if form == DIAGRAM and (labelled := LABELLED_EDGE.match(text)):
        return Transition(None, labelled.group(1), None)
    plain = UNCONDITIONAL.get(form)
    if plain is not None and (unconditional := plain.match(text)):
        target = unconditional.group(1) if unconditional.groups() else None
        return Transition(None, target, None)
    raise CorpusError(f"no {form} transition reads as {text!r}")


CONDITION = re.compile(r"^`inputs/([^`]+)` reads `([^`]*)`\.$", re.MULTILINE)
FEWER_CONDITION = re.compile(
    r"^`trace\.log` holds the line `(\w+)` fewer times than the number in "
    r"`inputs/([^`]+)`\.$",
    re.MULTILINE,
)
"""A transition section's statement of when its edge applies.

A transition drawn as a node is clicked to a section holding one condition and
nothing else, so the condition reads as a sentence about the inputs rather
than as half of a sentence naming two labels.
"""


def authored(path: Path) -> str:
    """One workflow document's text after its declaration block, as bundled."""
    return FRONTMATTER.sub("", path.read_text(), count=1)


def read_condition(path: Path) -> Transition:
    """One transition section's condition, and the edge it takes.

    The section states when its transition applies, and the node it is clicked
    from names the edge: a section naming no condition is the one edge out of
    its element, taken though the diagram draws it as a transition node.
    """
    text = authored(path)
    body = HEADING.sub("", text, count=1).strip()
    if not body:
        return Transition(None, None, None)
    if reads := CONDITION.search(body):
        name, value = reads.groups()
        return Transition(f"`inputs/{name}` reads `{value}`", None, None)
    if fewer := FEWER_CONDITION.search(body):
        element, name = fewer.groups()
        return Transition(
            f"`trace.log` holds the line `{element}` fewer times than the number "
            f"in `inputs/{name}`",
            None,
            None,
        )
    raise CorpusError(f"{path} states no condition, and no absence of one")


def read_section(form: str, path: Path, directory: Path) -> Section:
    """One element's document, split into its shared body and its transition."""
    text = authored(path)
    heading = HEADING.match(text)
    if heading is None:
        raise CorpusError(f"{path} opens with no element heading")
    body, marker, transition = text.rpartition(f"\n{NEXT}")
    if not marker:
        body, transition = text, ""
    actions = ACTION.findall(body)
    if len(actions) > 1:
        raise CorpusError(f"{path} states {len(actions)} actions, not one")
    # A section states no action where it is the workflow's own entry or
    # exit: the diagram names both, and neither does anything itself.
    return Section(
        heading.group(1),
        path,
        body,
        actions[0] if actions else None,
        parse_transition(form, transition.strip(), path.parent) if marker else None,
        not marker and bool(deferred_links(body)),
    )


def read_conditions(
    diagram: Diagram, clicks: dict[str, str], root: Path
) -> dict[str, Transition]:
    """Each condition's criterion, read from the section it clicks.

    A decision weighs something and each of its escapes is a condition whose
    name ends `?`, clicked to the section stating when that escape applies.
    The condition is read, not the decision: the diagram states what is
    decided and the section states the criterion that decides it.
    """
    found: dict[str, Transition] = {}
    for node in sorted(diagram.conditions):
        destination = clicks.get(node)
        if destination is None:
            raise CorpusError(f"{node} is a condition naming no section")
        document = destination.partition("#")[0] or f"{node}.md"
        written = (root / document).resolve()
        if not written.is_file():
            raise CorpusError(f"{node} clicks {destination!r}, which names no document")
        transition = read_condition(written)
        if transition.condition is None:
            raise CorpusError(f"{written} states no criterion for {node}")
        found[node] = Transition(transition.condition, node, None)
    return found


def read_sections(form_directory: Path, form: str) -> dict[str, Section]:
    """Every element document of one form, by element name."""
    sections = [
        read_section(form, path, form_directory)
        for path in sorted((form_directory / ELEMENTS).glob("*.md"))
    ]
    return {section.element: section for section in sections}


def entry_bundle(entry: str, presets: frozenset[str] = frozenset()) -> Path:
    """The entry's bundle under an output folder, by the name `pf` derives.

    `presets` are the entry's matching declared names. The run's folder and
    the entry's bundle take the build's own `prosiform.cli.selection_name`.
    """
    document, _, fragment = entry.partition("#")
    selection = BundleSelection(document, fragment or None, presets)
    return Path(selection_name(selection) + RUN_FOLDER_SUFFIX, bundle_file(selection))


def bundle_member(entry: str, presets: frozenset[str] = frozenset()) -> str:
    """The bundle's relative path inside a run folder."""
    return "/".join(entry_bundle(entry, presets).parts[1:])


def read_entry(path: Path) -> str:
    """The reference a workflow's `scenarios.toml` names its forms' entry by."""
    with path.open("rb") as handle:
        return str(tomllib.load(handle).get("entry", ENTRY))


def read_warnings(path: Path) -> frozenset[str]:
    """The warning codes a workflow's `scenarios.toml` declares its bundle raises.

    A feature such as a self-composing directive warns wherever it is used,
    so a workflow built on it declares each code it expects, and its bundle
    is held to raising those and no other diagnostic.
    """
    with path.open("rb") as handle:
        return frozenset(tomllib.load(handle).get("warnings", ()))


def read_run(row: dict[str, object], named: str) -> StatedRun:
    """One stated `pf` run, as a `[[scenario.run]]` table writes it."""
    by = row.get("by")
    entry = row.get("entry")
    presets = row.get("presets")
    pick = row.get("pick")
    if by is not None and not isinstance(by, str):
        raise CorpusError(f"{named}: a run's by is {by!r}, not a section")
    if entry is not None and not isinstance(entry, str):
        raise CorpusError(f"{named}: a run's entry is {entry!r}, not a reference")
    if presets is not None and (not isinstance(presets, str) or entry is None):
        raise CorpusError(f"{named}: a run's presets need an entry and a string list")
    if pick is not None and (
        not isinstance(pick, str) or not picks(read_tags(presets))
    ):
        raise CorpusError(f"{named}: a run's pick needs presets carrying {PICK}")
    if set(row) - {"by", "entry", "presets", "pick"}:
        raise CorpusError(f"{named}: a run's fields are entry, presets, pick and by")
    return StatedRun(by, entry, read_tags(presets), () if pick is None else (pick,))


def read_action(
    row: dict[str, object], field: str, named: str
) -> tuple[str, str] | None:
    """One file and value a trace table's field names, or nothing where it is absent."""
    action = row.get(field)
    if action is None:
        return None
    if (
        not isinstance(action, dict)
        or not isinstance(action.get("file"), str)
        or not isinstance(action.get("value"), str)
    ):
        raise CorpusError(f"{named}: a start's {field} is {action!r}, not a file")
    return action["file"], action["value"]


def read_dispatch(row: dict[str, object], named: str) -> Dispatch:
    """One sub-agent start, as a `[[scenario.trace]]` table writes it.

    A section states one action, which is the file it has its sub-agent
    write; a start whose section states none carries none. A target's brief
    states the one action its dispatching agent does before the start.
    """
    presets = row.get("presets")
    if presets is not None and not isinstance(presets, str):
        raise CorpusError(f"{named}: a start's presets need a string list")
    return Dispatch(
        str(row["dispatch"]),
        bool(row.get("together", False)),
        read_action(row, "action", named),
        read_tags(presets),
        read_action(row, "brief", named),
    )


def read_scenarios(path: Path) -> tuple[Scenario, ...]:
    """The scenarios a workflow's `scenarios.toml` lists."""
    with path.open("rb") as handle:
        entries = tomllib.load(handle)["scenario"]
    return tuple(
        Scenario(
            entry["name"],
            dict(entry["inputs"]),
            tuple(entry["path"]),
            tuple(read_dispatch(row, entry["name"]) for row in entry.get("trace", ())),
            tuple(read_run(row, entry["name"]) for row in entry.get("run", ())),
            entry.get("answers", ""),
            {form: tuple(path) for form, path in entry.get("paths", {}).items()},
        )
        for entry in entries
    )


def run_faults(workflow: Workflow, scenario: Scenario) -> list[str]:
    """How a scenario's stated runs fail to name what its workflow holds.

    A run is made by the session or by a sub-agent its trace starts, and
    each reference it names is a document under the directory `pf` runs in.
    A workflow written in no shell form gives no session a command to run.
    """
    if not scenario.runs:
        return []
    root = workflow.run_root
    if root is None:
        return [f"{scenario.name}: it states a pf run, and no form runs one"]
    sections = {entry.section for entry in scenario.trace}
    faults = []
    for run in scenario.runs:
        if run.by is not None and run.by not in sections:
            faults.append(f"{scenario.name}: a run by {run.by} is by no start")
        if (arg := run.entry) is not None:
            document = arg.partition("#")[0]
            if not document or not (root / document).is_file():
                faults.append(
                    f"{scenario.name}: a run names {arg}, no document of its sources"
                )
    return faults


def form_directory(workflow_directory: Path, form: str) -> Path:
    """The directory one form's documents sit in.

    A bootstrap form's tree is its skill, and its documents sit inside it, so
    a session receives one skill that names the material it bundles.
    """
    directory = workflow_directory / FORM_DIR[form]
    return directory / SOURCE_DIR if form == BOOTSTRAP else directory


def read_workflow(directory: Path) -> Workflow:
    """One workflow directory, read whole.

    A bootstrap workflow draws its diagram in the skill it hands over, since
    that is the only tree a session of that form receives.
    """
    bootstrap = directory / BOOTSTRAP_DIR / SOURCE_DIR / ENTRY
    drawn = (
        bootstrap
        if bootstrap.is_file()
        else next(
            directory / FORM_DIR[form] / ENTRY
            for form in DRAWN
            if (directory / FORM_DIR[form] / ENTRY).is_file()
        )
    )
    diagram = read_diagram(drawn)
    drawn_root = drawn.parent
    workflow = Workflow(
        directory.name,
        directory,
        diagram,
        {
            form: read_sections(form_directory(directory, form), TRANSITION[form])
            for form in FORMS
            if form_directory(directory, form).is_dir()
        },
        read_scenarios(directory / SCENARIOS),
        conditions=read_conditions(diagram, diagram.clicks, drawn_root)
        if diagram.conditions
        else {},
        entry=read_entry(directory / SCENARIOS),
        warnings=read_warnings(directory / SCENARIOS),
        drawn={
            form: read_diagram(directory / form / ENTRY)
            for form in (FORK_FORM,)
            if (directory / form / ENTRY).is_file()
        },
    )
    return replace(workflow, nested=nested_conditions(workflow, drawn_root))


def workflows(root: Path = WORKFLOWS) -> list[Workflow]:
    """Every workflow the corpus holds, in name order."""
    return [read_workflow(path) for path in sorted(root.iterdir()) if path.is_dir()]


def baseline_workflows(root: Path = WORKFLOWS) -> list[Workflow]:
    """The default matrix's workflows: every one the edge run does not measure."""
    return [
        workflow for workflow in workflows(root) if workflow.name not in EDGE_WORKFLOWS
    ]


def instruction(entry: str, form: str = "") -> str:
    """The task text a session is given, naming the document it reads.

    A bootstrap session is given its own text, which names the skill it reads
    rather than a bundle, since that form's document is a skill that states a
    bundle rather than a workflow to follow. A session given its sources
    beside the bundle set is given its own too, naming the entry's bundle and
    the `pf` beside it.
    """
    source = {
        BOOTSTRAP: INSTRUCTION_BOOTSTRAP,
        **dict.fromkeys(SOURCE_FORMS, INSTRUCTION_BUNDLE_SET),
    }.get(form, INSTRUCTION)
    blocks: list[str] = [
        body for kind, body in FENCE.findall(source.read_text()) if kind == "text"
    ]
    if len(blocks) != 1:
        raise CorpusError(f"{source} holds {len(blocks)} text blocks, not one")
    return blocks[0].replace(ENTRY_PLACEHOLDER, entry)


def bundle(
    workflow: Workflow, form: str, output: Path
) -> subprocess.CompletedProcess[bytes]:
    """The `pf` run bundling one form from the workflow's entry under `output`.

    The entry's bundle is `output / workflow.entry_bundle` once the run
    succeeds, and every other bundle the run writes sits beside it in the
    same folder.
    """
    return bundle_reference(
        workflow.form(form), StatedRun(None, workflow.entry), output
    )


def bundle_reference(
    root: Path, run: StatedRun, output: Path
) -> subprocess.CompletedProcess[bytes]:
    """The `pf` run one stated run makes from `root` under `output`.

    Its entry's bundle is `output / entry_bundle(run.entry, presets)` once it
    succeeds, `presets` being the run's effective declared names.
    """
    command = shutil.which("pf")
    if command is None:
        raise CorpusError("no pf command is on the path to bundle a form with")
    return subprocess.run(
        [command, *run.args, "-o", str(output)],
        cwd=root,
        capture_output=True,
        check=False,
    )


def bundled(output: Path) -> list[Path]:
    """Every bundle a form's run wrote under `output`, in name order.

    Each bundle keeps its source directories inside the run folder.
    """
    return sorted(output.glob("*.bundles/**/*.bundle.md"))


def stray(workflow: Workflow, stderr: bytes) -> str:
    """The diagnostics a form's run reported beyond the warnings its workflow declares.

    `pf` writes each diagnostic as a line opening with its code, followed by
    lines of detail, so a diagnostic is the text from one code to the next.
    Text before the first code is stray whatever it says.
    """
    text = stderr.decode()
    starts = [match.start() for match in DIAGNOSTIC.finditer(text)]
    kept = [text[: starts[0]] if starts else text]
    for start, end in zip(starts, [*starts[1:], len(text)], strict=False):
        block = text[start:end]
        if block.partition(":")[0] not in workflow.warnings:
            kept.append(block)
    return "".join(kept)


def reported(stderr: bytes) -> set[str]:
    """Every diagnostic code a run reported."""
    return {match.group(1) for match in DIAGNOSTIC.finditer(stderr.decode())}


@dataclass(frozen=True)
class BundledSection:
    """One heading of a bundle, the fragment naming it and the text it holds.

    `text` runs to the next heading at its level or above, less any subsection
    holding an action of its own, which is another element's section placed
    inside this one.
    """

    level: int
    title: str
    fragment: str
    text: str


def slug(title: str) -> str:
    """The fragment a renderer generates for a heading carrying this text."""
    return SLUG_DISCARDED.sub("", title.lower()).replace(" ", "-")


def bundled_sections(bundle_text: str) -> dict[str, BundledSection]:
    """Every heading a bundle carries outside its code blocks, by its fragment.

    A later heading taking a slug an earlier one took carries the next free
    ordinal, as the renderer numbers it and `pf` rewrites a link to it.
    """
    fenced = [match.span() for match in FENCE.finditer(bundle_text)]
    found = [
        match
        for match in BUNDLE_HEADING.finditer(bundle_text)
        if not any(start <= match.start() < end for start, end in fenced)
    ]
    counted: dict[str, int] = {}
    taken: set[str] = set()
    fragments: list[str] = []
    for match in found:
        name = slug(match.group(2))
        if name in taken:
            ordinal = counted.get(name, 0) + 1
            while f"{name}-{ordinal}" in taken:
                ordinal += 1
            counted[name] = ordinal
            name = f"{name}-{ordinal}"
        else:
            counted[name] = 0
        taken.add(name)
        fragments.append(name)
    levels = [len(match.group(1)) for match in found]
    ends = [
        next(
            (
                found[later].start()
                for later in range(index + 1, len(found))
                if levels[later] <= levels[index]
            ),
            len(bundle_text),
        )
        for index in range(len(found))
    ]
    sections: dict[str, BundledSection] = {}
    for index, match in enumerate(found):
        end = next(
            (
                found[inner].start()
                for inner in range(index + 1, len(found))
                if found[inner].start() < ends[index]
                and ACTION.search(bundle_text, found[inner].end(), ends[inner])
            ),
            ends[index],
        )
        sections[fragments[index]] = BundledSection(
            levels[index],
            match.group(2),
            fragments[index],
            bundle_text[match.end() : end],
        )
    return sections


def reached_lines(
    bundle_text: str, scope: str, inputs: dict[str, str], trace: list[str]
) -> list[StatedRun]:
    """The references of the deferred lines a scope's steps reach, in step order.

    A deferred composition is published as a link to the heading its `↳` line
    sits under, so a step reaches each line the headings it links hold. A
    step opening with a condition reaches its lines only where the condition
    holds.
    """
    sections = bundled_sections(bundle_text)
    found: list[StatedRun] = []
    for line in scope.splitlines():
        # The line `pf` opens a bundle with names the document's own heading,
        # which is where a reader starts rather than a step the walk takes.
        if line.startswith(RUN_PF_LINE):
            continue
        linked = [
            sections[fragment]
            for _, fragment in fragment_links(line)
            if fragment in sections
        ]
        if not linked:
            continue
        if (step := CONDITIONAL_STEP.match(line)) and not holds(
            step.group(1), inputs, trace
        ):
            continue
        for section in linked:
            found += [
                StatedRun(None, link.destination, link.tags)
                for link in inline_lines(section.text)
            ]
    return found


def activated(
    bundle_text: str,
    scope: str,
    inputs: dict[str, str],
    trace: list[str],
    activate: Callable[[StatedRun], str],
) -> str:
    """The text the runs on a scope's reached `↳` lines bundle, in run order.

    An activated bundle's own steps may reach further lines, each bundled
    after the run that wrote it, so the text holds every level a walk needs.
    """
    texts: list[str] = []
    for reference in reached_lines(bundle_text, scope, inputs, trace):
        bundled = activate(reference)
        texts += [
            bundled,
            activated(bundled, bundled, inputs, trace, activate),
        ]
    return "".join(texts)


def bundle_walk(
    workflow: Workflow,
    bundle_text: str,
    inputs: dict[str, str],
    activate: Callable[[StatedRun], str] | None = None,
) -> tuple[tuple[str, ...], list[str]]:
    """The path a diagram form's bundle states for the inputs, and its faults.

    The walk reads the bundle alone, as a session given it does: the
    bundle's diagram names each edge, its clicks name the first element's
    section, and each element is entered at the section the previous element's
    own link names, or else at the one the diagram clicks. A link names an
    element by its text, or by the heading it links, so an element composed under
    a `↳` title, or published as a document a footnote opens, is entered
    where the link leads. Each section states its action and its transition, so what
    `pf` placed, redirected or substituted is what the walk follows. An element
    whose bundled action is not the one its source states is a fault, since
    the scorer holds a session to the source's.

    Given `activate`, which bundles a `↳` line's reference and returns the
    bundle it writes, an element's section also holds what the runs on the
    lines its steps reach bundle, so a transition stated there is followed.
    """
    diagram = read_diagram_text(entry_diagram(bundle_text), named="the bundle")
    sections = bundled_sections(bundle_text)
    path: list[str] = []
    element = diagram.start
    fragment = diagram.clicks.get(element, "").removeprefix("#")
    while True:
        if len(path) == STEP_LIMIT:
            return tuple(path), [f"no terminal element in {STEP_LIMIT}"]
        path.append(element)
        shown = element
        section = sections.get(fragment)
        if section is None or section.title != shown:
            return tuple(path), [f"the bundle heads no {shown} section at #{fragment}"]
        if activate is not None:
            section = replace(
                section,
                text=section.text
                + activated(bundle_text, section.text, inputs, path, activate),
            )
        actions = ACTION.findall(section.text)
        if len(actions) > 1:
            return tuple(path), [
                f"the bundle's {element} states {len(actions)} actions"
            ]
        faults = []
        stated_action = workflow.action_of(shown)
        chosen = actions[0] if actions else None
        if stated_action is not None and chosen != stated_action:
            faults.append(
                f"the bundle's {shown} writes {chosen!r}, not {stated_action!r}"
            )
        stated = NEXT_PARAGRAPH.findall(section.text)
        # A decision is a node of the diagram in its own right, so the element
        # before one states the branch to take. A plain element has one edge
        # out, which the diagram already states, so its section states no
        # transition. A terminal element has no edge, so it states completion.
        if len(stated) > 1:
            return tuple(path), [
                *faults,
                f"the bundle's {element} states {len(stated)} transitions",
            ]
        deciding = len(diagram.leaving(element)) > 1
        if deciding and not stated:
            return tuple(path), [
                *faults,
                f"the bundle's {element} decides and states no transition",
            ]
        if not stated:
            edges = diagram.leaving(element)
            if not edges:
                # The element leads nowhere: it is terminal, and a terminal
                # element states that the workflow is complete.
                return tuple(path), [
                    *faults,
                    f"the bundle's {element} is terminal and states no completion",
                ]
            if len(edges) != 1:
                return tuple(path), [
                    *faults,
                    f"the bundle's {element} states no transition and has "
                    f"{len(edges)} edges",
                ]
            if faults:
                return tuple(path), faults
            element = edges[0].target
            linked = [
                target
                for text, target in fragment_links(section.text)
                if text == element
            ]
            fragment = (
                linked[0]
                if linked
                else diagram.clicks.get(element, "").removeprefix("#")
            )
            continue
        transition = parse_transition(DIAGRAM, stated[0].strip())
        if transition is None:
            return tuple(path), faults
        chosen = transition.then
        if transition.condition is not None and not holds(
            transition.condition, inputs, path
        ):
            chosen = transition.otherwise
        targets = [
            edge.target for edge in diagram.leaving(element) if edge.label == chosen
        ]
        if len(targets) != 1:
            return tuple(path), [
                *faults,
                f"the bundle's {element} has no edge {chosen}",
            ]
        if faults:
            return tuple(path), faults
        element = targets[0]
        linked = [
            target
            for text, target in fragment_links(section.text)
            if text == element
            or (target in sections and sections[target].title == element)
        ]
        fragment = (
            linked[0] if linked else diagram.clicks.get(element, "").removeprefix("#")
        )


def bundle_set_walk(
    workflow: Workflow,
    inputs: dict[str, str],
    output: Path,
    form: str = BUNDLE_SET_FORM,
) -> tuple[tuple[str, ...], tuple[StatedRun, ...], list[str]]:
    """The path and the session's runs one source form's bundles state, and faults.

    `form` is one of `SOURCE_FORMS`. The walk reads the entry's bundle `pf`
    bundles from that form's sources,
    and runs `pf` from them on each `↳` line an element's steps reach, as a
    session does, so the runs are the ones a correct
    session makes and the path is the one the bundles they write state. A
    line leaving the pick to the agent takes two runs: the link as written,
    which lists the alternatives, then the link with the `--pick` that
    `picked` makes. Each
    run writes under `output`, and one failing is a fault.
    """
    entry = output / "entry"
    run = bundle(workflow, form, entry)
    if run.returncode != 0:
        return (), (), [f"pf exited {run.returncode}: {run.stderr.decode()}"]
    runs: list[StatedRun] = []
    root = workflow.form(form)

    def bundled(request: StatedRun) -> subprocess.CompletedProcess[bytes]:
        runs.append(request)
        assert request.entry is not None
        return bundle_reference(root, request, output / f"run-{len(runs)}")

    def activate(request: StatedRun) -> str:
        made = bundled(request)
        if picks(request.presets):
            request = replace(request, picks=picked(root, request, made, inputs))
            made = bundled(request)
        reference = request.entry
        assert reference is not None
        folder = output / f"run-{len(runs)}"
        if made.returncode != 0:
            raise CorpusError(
                f"pf {reference} exited {made.returncode}: {made.stderr.decode()}"
            )
        written = folder / entry_bundle(reference, effective_presets(root, request))
        return rooted(written.read_text(), written.parent, root)

    opened = entry / workflow.entry_bundle
    try:
        path, faults = bundle_walk(
            workflow, rooted(opened.read_text(), opened.parent, root), inputs, activate
        )
    except CorpusError as error:
        return (), tuple(runs), [str(error)]
    return path, tuple(runs), faults


def picked(
    root: Path,
    request: StatedRun,
    made: subprocess.CompletedProcess[bytes],
    inputs: dict[str, str],
) -> tuple[str, ...]:
    """The alternatives inputs choose for each requested group of a listing.

    The run answers with the target's alternatives and their choice lines, in
    declaration order through `_run_choices`. Each pick is the alternative
    whose choice line, less its closing stop, an input holds, letter case aside;
    where no input holds one,
    it is the alternative listed last, which stands for any other work. A
    listing absent, or two choice lines held, is a fault.
    """
    stderr = made.stderr.decode()
    command = shlex.join(("pf", *request.args))
    if made.returncode != PICKS_REQUIRED or CHOICE_REQUIRED not in reported(
        made.stderr
    ):
        raise CorpusError(f"{command} lists no alternatives: {stderr}")
    selected = []
    for group in _run_choices(root, request).groups:
        if not group.requested or group.selected is not None:
            continue
        held = [
            preset.name
            for preset in group.group.alternatives
            if any(
                (preset.choice or "").rstrip(".").casefold() in value.casefold()
                for value in inputs.values()
            )
        ]
        if len(held) > 1:
            raise CorpusError(f"the inputs hold the choice lines of {held}, not one")
        selected.append(held[0] if held else group.group.alternatives[-1].name)
    if not selected:
        raise CorpusError(f"{command} lists no alternatives")
    return tuple(selected)


def section_body(directory: Path, document: str, heading: str) -> str:
    """One heading's content within a document, and nothing beside it.

    `directory` is that of the section writing the link, which is where the
    document resolves from. A heading is matched by the fragment a link names
    it by, the slug of its title, since a section names it lower case and the
    document heads it as a title.
    """
    path = (directory / document).resolve()
    if not path.is_file():
        raise CorpusError(f"a dispatch names {document}, which is no document")
    text = path.read_text()
    start = next(
        (
            match
            for match in BUNDLE_HEADING.finditer(text)
            if slug(match.group(2)) == heading.lower()
        ),
        None,
    )
    if start is None:
        raise CorpusError(f"{document} holds no {heading} section")
    rest = text[start.end() :]
    end = re.search(r"^#+ ", rest, re.MULTILINE)
    return rest if end is None else rest[: end.start()]


def step_units(body: str) -> list[str]:
    """A section's lines in order, each Mermaid chart gathered as one unit.

    A fork form draws a step as a chart, which spans lines, so a step is a
    line or a whole chart.
    """
    units: list[str] = []
    chart: list[str] | None = None
    for line in body.splitlines():
        if chart is not None:
            chart.append(line)
            if line.strip() == "```":
                units.append("\n".join(chart))
                chart = None
        elif line.strip() == MERMAID_OPEN:
            chart = [line]
        else:
            units.append(line)
    if chart is not None:
        units.append("\n".join(chart))
    return units


def linked_text(destination: str, directory: Path, body: str) -> str:
    """The section a chart node links: in its own document by a fragment alone.

    `directory` is that of the document drawing the chart, and `body` its
    text, where a fragment-only destination is read.
    """
    document, _, heading = destination.partition("#")
    if document:
        return section_body(directory, document, heading)
    for match in BUNDLE_HEADING.finditer(body):
        if slug(match.group(2)) == heading:
            rest = body[match.end() :]
            end = re.search(r"^#+ ", rest, re.MULTILINE)
            return rest if end is None else rest[: end.start()]
    raise CorpusError(f"a fork chart links #{heading}, which its document lacks")


def fanned_over(fork: str, flows: Sequence[str], leading: Iterable[str]) -> str:
    """The input a fork fans its one flow out over, or nothing for a set of flows.

    `leading` is the text of each section of an element leading into the fork.
    A fork leads into one flow, started once per row of an input, exactly
    where such a section states that input's rows as `ROWS_LINE` reads;
    otherwise it leads into two flows or more. A fork stating rows of more than
    one input, rows before more than one flow, or no rows before one flow is a
    fault.
    """
    rows = sorted({found for text in leading for found in ROWS_LINE.findall(text)})
    if len(rows) > 1 or (rows and len(flows) != 1):
        raise CorpusError(
            f"{fork} fans {list(flows)} out over {rows}, not one flow over one"
        )
    if not rows and len(flows) < 2:
        raise CorpusError(f"{fork} starts a set of one")
    return "".join(rows)


def drawn_steps(
    chart: str, directory: Path, body: str
) -> list[tuple[bool, list[tuple[str, str, str]], str]]:
    """The sets one fork chart draws, in the order their fork bars are drawn.

    A fork bar, `<Name>@{ shape: fork }`, is unlabelled and links the form's
    `parallel.md#fork`; a join bar, `@{ shape: join }`, is unlabelled and
    links `parallel.md#join`. Each node a fork leads into is a flow: a `⇉`
    node, labelled with the flow's name and clicked to its section, leading
    into a join bar. Every other node is a name, linked to the section that
    holds its instruction. A fork's flows start as one set, or its one flow
    once per row of the input `fanned_over` reads from the nodes feeding it.
    Each step is that its targets form a set, its targets as name, document
    and heading, and the input it fans out over, or nothing. `directory` and
    `body` are the document drawing the chart, from which its links resolve.
    A chart writing
    `⫽`, a word its protocol states, a label stating more than a name, or a
    node linking nothing is a fault.
    """
    if PARALLEL_OPERATOR in chart:
        raise CorpusError(f"a fork chart writes {PARALLEL_OPERATOR}: {chart!r}")
    if stated := restated(chart):
        raise CorpusError(f"a fork chart states {stated!r}: {chart!r}")
    shapes: dict[str, str] = {}
    labels: dict[str, str] = {}
    drawn: list[str] = []
    edges: list[tuple[str, str]] = []
    clicks: dict[str, str] = {}
    for line in chart.splitlines():
        text = line.strip()
        if not text or text.startswith("```") or text.startswith("flowchart"):
            continue
        if click := CLICK.match(line):
            clicks[click.group(1)] = click.group(2)
            continue
        edge = CHART_EDGE.match(line)
        if edge is None:
            raise CorpusError(f"a fork chart draws {text!r}, which is no edge")
        for name, shape, label in (edge.group(1, 2, 3), edge.group(5, 6, 7)):
            if name not in drawn:
                drawn.append(name)
            if shape is not None:
                shapes[name] = shape
            if label is not None:
                labels[name] = label
        edges.append((edge.group(1), edge.group(5)))
    flows = {
        name
        for name in drawn
        if labels.get(name, "").startswith(f"{DISPATCH_OPERATOR} ")
    }
    for name in drawn:
        shape = shapes.get(name)
        if name not in clicks:
            raise CorpusError(f"a fork chart's {name} links nothing")
        if shape in (FORK, JOIN):
            if name in labels:
                raise CorpusError(f"a fork chart's {shape} bar {name} carries a label")
            if not clicks[name].endswith(f"{PARALLEL_DOCUMENT}#{shape}"):
                raise CorpusError(
                    f"a fork chart's {shape} bar {name} links {clicks[name]},"
                    f" not {PARALLEL_DOCUMENT}#{shape}"
                )
            continue
        if shape is not None:
            raise CorpusError(f"a fork chart draws {name} as a {shape}")
        named = labels.get(name, name).removeprefix(f"{DISPATCH_OPERATOR} ")
        if not NAME.match(named):
            raise CorpusError(f"a fork chart labels {name} {named!r}, not a name")
    for name in clicks:
        if name not in drawn:
            raise CorpusError(f"a fork chart links {name}, which it does not draw")

    def after(name: str) -> list[str]:
        return [head for tail, head in edges if tail == name]

    def before(name: str) -> list[str]:
        return [tail for tail, head in edges if head == name]

    for name in [name for name in drawn if name in flows]:
        if not any(shapes.get(tail) == FORK for tail in before(name)):
            raise CorpusError(f"a fork chart's {name} follows no fork")
    steps: list[tuple[bool, list[tuple[str, str, str]], str]] = []
    for fork in [name for name in drawn if shapes.get(name) == FORK]:
        members = after(fork)
        for member in members:
            if member not in flows:
                raise CorpusError(f"a fork chart's {fork} leads into {member}, no flow")
            if not any(shapes.get(head) == JOIN for head in after(member)):
                raise CorpusError(f"a fork chart's {member} leads into no join")
        rows = fanned_over(
            f"a fork chart's {fork}",
            members,
            (linked_text(clicks[feeding], directory, body) for feeding in before(fork)),
        )
        steps.append(
            (
                True,
                [
                    (
                        labels[member].removeprefix(f"{DISPATCH_OPERATOR} "),
                        *clicks[member].partition("#")[::2],
                    )
                    for member in members
                ],
                rows,
            )
        )
    return steps


def drawn_dispatches(text: str) -> list[str]:
    """The destination each `⇉` node a document's Mermaid blocks draw clicks."""
    found: list[str] = []
    for kind, block in FENCE.findall(text):
        if kind != "mermaid":
            continue
        flows = {
            name
            for line in block.splitlines()
            if (edge := CHART_EDGE.match(line)) is not None
            for name, label in (edge.group(1, 3), edge.group(5, 7))
            if label is not None and label.startswith(f"{DISPATCH_OPERATOR} ")
        }
        found += [
            click.group(2)
            for line in block.splitlines()
            if (click := CLICK.match(line)) is not None and click.group(1) in flows
        ]
    return found


def acted(
    stated: tuple[tuple[str, str], ...],
    expected: tuple[tuple[str, str], ...],
    inputs: dict[str, str],
) -> bool:
    """Whether the actions a section states are the ones a trace entry holds.

    A section a set fans out over rows names its file by `<row>`, which each
    start writes as the row it is given, any row an input holds.
    """
    rows = {row for name in inputs for row in row_values(inputs, name)}
    return stated == expected or any(
        tuple((name.replace(ROW, row), value) for name, value in stated) == expected
        for row in rows
    )


def row_values(inputs: dict[str, str], name: str) -> list[str]:
    """The rows one input holds, one value a line, surrounding blanks removed."""
    return [row.strip() for row in inputs[name].strip().splitlines() if row.strip()]


def dispatched(
    body: str,
    directory: Path,
    root: Path,
    form: str,
    inputs: dict[str, str] | None = None,
    document: str | None = None,
) -> list[tuple[bool, list[str]]]:
    """The targets a section's steps dispatch, each step's in order.

    A step hands one document to a sub-agent, or several to sub-agents of
    their own, so the pair says whether the step's targets form one set. A
    target is named as `<document>#<heading>`, the section a sub-agent
    follows, since both forms name the section and neither names the bundle
    it bundles to. The document is named from the form's root, `root`,
    though the step writes its link from `directory`, the directory of the
    section writing it. A link resolving to no document, or to a document
    holding no such heading, is a fault.

    A bundle-set step is read from its operators alone: its links are the
    statement, so a sentence beside them states the dispatch a second time
    and is a fault. A fork form draws each set as a chart `drawn_steps`
    reads, and writes no `⫽`. An authored step is read from its prose, which
    is the form's only statement of the dispatch.

    A set fanning one target out over an input's rows starts it once per row
    `inputs` holds, or once where no inputs are given. `document` is the text
    a fork chart's fragment-only links resolve in, `body` where none is given.
    """
    stepped: list[tuple[bool, list[tuple[str, str, str]], str, str]] = []
    for unit in step_units(body):
        if unit.startswith(MERMAID_OPEN):
            if form == FORK_FORM:
                stepped += [
                    (together, named, rows, unit)
                    for together, named, rows in drawn_steps(
                        unit, directory, body if document is None else document
                    )
                ]
            continue
        line = unit
        if form in MARKED_FORMS:
            if BUNDLE_SET_STEP.match(line) is None:
                continue
            named = [
                (link.label, *link.destination.partition("#")[::2])
                for link in markdown_links(line)
            ]
            marks = OPERATOR_LINK.findall(line)
            if len(marks) != len(named):
                raise CorpusError(
                    f"a bundle-set step carries an unmarked link: {line!r}"
                )
            if stated := restated(line):
                raise CorpusError(
                    f"a bundle-set step states {stated!r}, which its protocol states,"
                    f" rather than its operators alone: {line!r}"
                )
            together = PARALLEL_OPERATOR in marks
            if together and form == FORK_FORM:
                raise CorpusError(f"a fork step writes {PARALLEL_OPERATOR}: {line!r}")
            per_row = PER_ROW.search(line)
            rows = per_row.group(1) if together and per_row is not None else ""
        else:
            found = STEP_ONE.match(line) or STEP_SET.match(line)
            if found is None:
                continue
            named = LINK_TARGET.findall(found.group(1))
            together = STEP_SET.match(line) is not None
            rows = ""
        stepped.append((together, named, rows, line))
    steps: list[tuple[bool, list[str]]] = []
    for together, named, rows, line in stepped:
        targets: list[str] = []
        for _, document, heading in named:
            written = (directory / document).resolve()
            if not written.is_file():
                raise CorpusError(f"a step dispatches {document}, which is no document")
            if not re.search(
                rf"^#+ {re.escape(heading)}$",
                written.read_text(),
                re.MULTILINE | re.IGNORECASE,
            ):
                raise CorpusError(f"{document} holds no {heading} section")
            relative = written.relative_to(root.resolve()).with_suffix("")
            targets.append(f"{relative.as_posix()}#{heading.lower()}")
        if not targets:
            raise CorpusError(f"a dispatch step names no document: {line!r}")
        if rows:
            if len(targets) != 1:
                raise CorpusError(f"a set over rows names {len(targets)} targets")
            if inputs is not None:
                targets = targets * len(row_values(inputs, rows))
        elif together and len(targets) < 2:
            raise CorpusError(f"a set states one target: {line!r}")
        steps.append((together, targets))
    return steps


def nested_inputs(workflow: Workflow) -> set[str]:
    """The inputs a workflow's nested charts read, beside its own.

    A dispatched section may carry a chart of its own, whose conditions read
    inputs as the outer ones do. Those files are the run's too, so a scenario
    states them beside the outer workflow's.
    """
    found: set[str] = set()
    for condition in workflow.nested:
        found.add(input_read(condition))
    return found


def nested_conditions(workflow: Workflow, root: Path) -> tuple[str, ...]:
    """Every criterion a nested chart states, from the sections it clicks.

    A dispatched section's body may draw a workflow of its own, with the same
    diamonds and `?` conditions the outer diagram uses. Its conditions are read
    as the outer ones are: each hovered node clicks a document stating one
    criterion, resolved from the section that writes the chart.
    """
    found: list[str] = []
    entry = root / ENTRY
    for document in sorted(root.rglob("*.md")):
        if document == entry:
            continue
        text = document.read_text(errors="replace")
        for kind, body in FENCE.findall(text):
            if kind != "mermaid" or "flowchart" not in body:
                continue
            try:
                drawn = read_diagram_text(body, document.parent, str(document))
            except CorpusError:
                continue
            for condition in sorted(drawn.conditions):
                destination = drawn.clicks.get(condition)
                if destination is None:
                    continue
                written = document.parent / destination.partition("#")[0]
                if not written.is_file():
                    continue
                statement = read_condition(written)
                if statement.condition is not None:
                    found.append(statement.condition)
    return tuple(found)


def dispatch_walk(
    workflow: Workflow, form: str, path: tuple[str, ...], inputs: dict[str, str]
) -> tuple[tuple[str, bool], ...]:
    """The sub-agents a correct run of one form starts along a path, in order.

    Each pair is a start's section and whether it started beside the entry
    above it, as `dispatch_starts` walks them.
    """
    return tuple(
        (section, together)
        for section, together, _ in dispatch_starts(workflow, form, path, inputs)
    )


def dispatch_starts(
    workflow: Workflow, form: str, path: tuple[str, ...], inputs: dict[str, str]
) -> tuple[tuple[str, bool, int], ...]:
    """Each sub-agent start a correct run of one form makes along a path, in order.

    Each element on the path dispatches the targets its section's steps name,
    and a dispatched section dispatches its own targets in turn, so the walk
    is the source's statement of which sub-agents start, in what order, and
    which of them start together. A deferred composition a step reaches,
    where its condition holds, is bundled by the agent following that step,
    and the bundle that run writes dispatches the target's own targets, so
    they start from that agent. Each start carries its depth: 0 for one the session
    makes itself, one more for each sub-agent between. What each returns is
    the sub-agent's to give, and a returned question's second start is the
    session's answer to it, so neither is part of the walk.
    """
    root = workflow.form(form)
    trace: list[tuple[str, bool, int]] = []

    def follow(body: str, directory: Path, depth: int, walked: list[str]) -> None:
        for line in step_units(body):
            if (step := CONDITIONAL_STEP.match(line)) and not holds(
                step.group(1), inputs, walked
            ):
                continue
            for link in deferred_links(line):
                document, _, heading = link.destination.partition("#")
                written = (directory / document).resolve()
                follow(
                    section_body(written.parent, written.name, heading)
                    if heading
                    else authored(written),
                    written.parent,
                    depth,
                    walked,
                )
            for together, targets in dispatched(
                line, directory, root, form, inputs, body
            ):
                for index, target in enumerate(targets):
                    trace.append((target, together and index > 0, depth))
                    document, _, heading = target.partition("#")
                    written = root / f"{document}.md"
                    follow(
                        section_body(written.parent, written.name, heading),
                        written.parent,
                        depth + 1,
                        walked,
                    )

    diagram = workflow.diagram_of(form)
    sections = sections_of(workflow, form)
    for index, element in enumerate(path):
        walked = list(path[: index + 1])
        if element in diagram.sets:
            for together, target in drawn_set(workflow, form, element, inputs):
                trace.append((target, together, 0))
                document, _, heading = target.partition("#")
                written = root / f"{document}.md"
                follow(
                    section_body(written.parent, written.name, heading),
                    written.parent,
                    1,
                    walked,
                )
            continue
        if element not in sections:
            continue
        section = sections[element]
        follow(section.body, section.path.parent, 0, walked)
    return tuple(trace)


def drawn_set(
    workflow: Workflow, form: str, fork: str, inputs: dict[str, str] | None
) -> list[tuple[bool, str]]:
    """The starts one fork bar of a form's diagram makes, each after the first together.

    Each flow is named as the section its node clicks, from the form's root.
    A fork `fanned_over` reads an input for starts its one flow once per row
    `inputs` holds.
    """
    diagram = workflow.diagram_of(form)
    root = workflow.form(form)
    targets = []
    for flow in diagram.sets[fork]:
        document, _, heading = diagram.clicks[flow].partition("#")
        named = Path(document).with_suffix("").as_posix()
        targets.append(f"{named}#{heading.lower()}")
    sections = sections_of(workflow, form)
    rows = fanned_over(
        fork,
        targets,
        (
            sections[edge.source].body
            for edge in diagram.edges
            if edge.target == fork and edge.source in sections
        ),
    )
    if rows and inputs is not None:
        targets = targets * len(row_values(inputs, rows))
    if not root.is_dir():
        raise CorpusError(f"{workflow.name} holds no {form} form")
    return [(index > 0, target) for index, target in enumerate(targets)]


def holds(condition: str, inputs: dict[str, str], trace: list[str]) -> bool:
    """Whether a condition holds for the inputs and the trace so far."""
    if reads := READS.match(condition):
        name, value = reads.groups()
        return inputs[name].strip() == value
    if fewer := FEWER.match(condition):
        element, name = fewer.groups()
        return trace.count(element) < int(inputs[name].strip())
    raise CorpusError(f"no condition reads as {condition!r}")


def input_read(condition: str) -> str:
    """The input file a condition reads."""
    if reads := READS.match(condition):
        return reads.group(1)
    if fewer := FEWER.match(condition):
        return fewer.group(2)
    raise CorpusError(f"no condition reads as {condition!r}")


def inputs_read(workflow: Workflow, form: str) -> set[str]:
    """The input files one form's conditions read.

    A form's sections are written in the transition sentences of the form
    `TRANSITION` names, and they decide on the same conditions whichever of
    those sentences a form uses, so a form this workflow does not hold is
    read from the one writing the same sentences.
    """
    if workflow.conditions:
        found = {
            input_read(condition.condition)
            for condition in workflow.conditions.values()
            if condition.condition is not None
        }
        return (
            found
            | nested_inputs(workflow)
            | deferral_inputs(workflow, form)
            | row_inputs(workflow, form)
        )
    written = form if form in workflow.sections else TRANSITION[form]
    return (
        {
            input_read(section.transition.condition)
            for section in workflow.sections[written].values()
            if section.transition is not None
            and section.transition.condition is not None
        }
        | deferral_inputs(workflow, form)
        | row_inputs(workflow, form)
    )


def row_inputs(workflow: Workflow, form: str) -> set[str]:
    """The inputs a form's sets fan a target out over, in any document.

    A bundle-set step names its input as `PER_ROW` reads; a fork form's is
    the one `fanned_over` reads.
    """
    if form not in workflow.forms:
        return set()
    found: set[str] = set()
    for path in sorted(workflow.form(form).rglob("*.md")):
        text = authored(path)
        found |= set(PER_ROW.findall(text)) | set(ROWS_LINE.findall(text))
    return found


def deferral_inputs(workflow: Workflow, form: str) -> set[str]:
    """The inputs a form's conditional deferrals and picks read, in any document.

    A deferred directive under a conditional step is reached only where its
    condition holds, and an activated target's own steps decide on inputs
    too, so each document the form holds is read, not only its elements. A
    step deferring a pick names the input describing the work it picks for.
    """
    if form not in workflow.forms:
        return set()
    found: set[str] = set()
    for path in sorted(workflow.form(form).rglob("*.md")):
        for line in authored(path).splitlines():
            links = deferred_links(line)
            if links and (step := CONDITIONAL_STEP.match(line)):
                found.add(input_read(step.group(1)))
            if any(picks(link.tags) for link in links):
                found |= set(NAMED_INPUT.findall(line))
    return found


def sections_of(workflow: Workflow, form: str) -> dict[str, Section]:
    """One form's sections, or the sections of the form it is written in."""
    return workflow.sections[form if form in workflow.sections else TRANSITION[form]]


def successor(
    workflow: Workflow,
    form: str,
    element: str,
    inputs: dict[str, str],
    trace: list[str],
) -> str | None:
    """The element one form's section for an element says comes next, if any."""
    if workflow.diagram.decisions:
        return drawn_successor(workflow, element, inputs, trace)
    diagram = workflow.diagram_of(form)
    if element in diagram.bars:
        onward = diagram.leaving(element)
        return onward[0].target if len(onward) == 1 else None
    section = sections_of(workflow, form)[element]
    if section.deferred:
        raise CorpusError(
            f"{workflow.name}: {element} defers its transition, which only the run"
            " activating it states"
        )
    transition = section.transition
    if transition is None:
        # A plain element states no transition: the diagram's one edge is its
        # transition. A decision's section states the branch it takes, and a
        # terminal element states no edge at all.
        leaving = diagram.leaving(element)
        if TRANSITION[form] == PROSE or len(leaving) != 1:
            return None
        return leaving[0].target
    chosen = transition.then
    if transition.condition is not None and not holds(
        transition.condition, inputs, trace
    ):
        chosen = transition.otherwise
    if TRANSITION[form] == PROSE:
        return chosen
    leaving = diagram.leaving(element)
    if TRANSITION[form] == LINKED_FORM and transition.condition is not None:
        targets = [edge.target for edge in leaving if edge.target == chosen]
        named = f"into {chosen!r}"
    else:
        targets = [edge.target for edge in leaving if edge.label == chosen]
        named = f"labelled {chosen!r}"
    if len(targets) != 1:
        raise CorpusError(
            f"{workflow.name}: {element} has {len(targets)} edges {named}"
        )
    return targets[0]


def drawn_successor(
    workflow: Workflow, element: str, inputs: dict[str, str], trace: list[str]
) -> str | None:
    """The element the diagram's conditions choose out of one element.

    An element's edge goes to a decision, a decision's edges go to its conditions,
    and each condition states the criterion for its escape. The condition whose
    criterion holds decides, and its own edge names the element reached. An element
    whose edge reaches no decision takes that edge.
    """
    edges = workflow.diagram.leaving(element)
    if not edges:
        return None
    for edge in edges:
        if edge.target not in workflow.diagram.decisions:
            return edge.target
        for escape in workflow.diagram.leaving(edge.target):
            condition = workflow.conditions.get(escape.target)
            if condition is None:
                return escape.target
            if holds(condition.condition or "", inputs, trace):
                reached = workflow.diagram.leaving(escape.target)
                return reached[0].target if reached else None
    raise CorpusError(f"{workflow.name}: no condition out of {element} holds")


def walk(workflow: Workflow, form: str, inputs: dict[str, str]) -> tuple[str, ...]:
    """The path one form's sections lead through for the inputs."""
    trace: list[str] = []
    element: str | None = workflow.diagram_of(form).start
    while element is not None:
        if len(trace) == STEP_LIMIT:
            raise CorpusError(f"{workflow.name}: no terminal element in {STEP_LIMIT}")
        trace.append(element)
        element = successor(workflow, form, element, inputs, trace)
    return tuple(trace)
