"""Assert the command's grammar, its stream split and its exit statuses.

The corpus is where a contract clause is declared, and these are the cases
a fixture cannot reach: a response whose text belongs to this build rather
than to the contract, a write the stream refuses, and the status a request
this build cannot carry out returns. Each case names a run, its status,
and what each of the two streams carried.

A source changing while the run reads it is reached from both sides. The
corpus states the outcome, over a run asked for the `source-changed`
fault, and the recheck is held here on the terms a fixture cannot name:
the comparison itself, over a tree written between the two reads, and a
whole run whose source is written as the run reads it, which publishes
nothing to either stream or to a named file. The faults the contract
declares are held here too, each on the status and the diagnostic it
returns.

Publication is held over sets of bundles each test constructs: a set is
validated whole before any member is written, a validation-only run
writes none of it, a rename refused part-way names its path, and a file
in the folder the run does not produce is left as it was.
"""

import json
import os
import re
import shutil
from collections.abc import Callable, Mapping, Sequence
from contextlib import chdir
from dataclasses import dataclass, field
from importlib.metadata import version
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import IO, Any
from urllib.parse import quote

import pytest

from prosiform import PROFILE
from prosiform.access import read_source
from prosiform.bundle import (
    CODES as BUNDLE_CODES,
)
from prosiform.bundle import (
    HEADING_DEPTH_OVERFLOW,
    Group,
    assemble,
)
from prosiform.candidate import (
    CODES as CANDIDATE_CODES,
)
from prosiform.candidate import (
    UNSAFE_BUNDLE_BOUNDARY,
)
from prosiform.cli import (
    ALTERNATIVE_UNRESOLVED,
    CODES,
    COINCIDENT_HEADING,
    COMPOSE_SELF,
    EARLIER_SET_RETAINED,
    FAULT_VARIABLE,
    FAULTS,
    GROUP_CONFLICT,
    GUIDE,
    INPUT_FAILURE,
    INTERNAL_ERROR,
    LEDGER_MISMATCH,
    LEDGER_NOT_FOUND,
    LEVEL_ON_ENTRY,
    LEVEL_UNMAPPED,
    PRESET_UNUSED,
    PUBLICATION_FAILED,
    PUBLICATION_FAILURE,
    RESOURCE_PORTABILITY,
    SOURCE_CHANGED,
    STUB_OFF_ENTRY,
    SUBST_UNUSED,
    SUBST_USED,
    SUCCESS,
    UNEXPECTED_INTERNAL_ERROR,
    UNSUPPORTED_ENTRY_SUFFIX,
    USAGE_FAILURE,
    Bundle,
    Failure,
    budgets,
    bundle_file,
    entry,
    main,
    names,
    pair,
    parser,
    probe,
    publication,
    read_document,
    recheck,
)
from prosiform.closure import BundleSelection, Probed, resolve
from prosiform.diagnostics import (
    CHOICE_REQUIRED,
    INFO,
    INVALID_USAGE,
    PICKS_REQUIRED,
    WARNING,
    Diagnostic,
    Location,
    Reporter,
)
from prosiform.dispatch import CODES as DISPATCH_CODES
from prosiform.dispatch import (
    DISPATCH_CYCLE,
    DISPATCH_DEPTH,
    DISPATCH_SELF,
    LIMIT,
    TOGETHER,  # noqa: F401 - re-exported for tests that assert the set heading
)
from prosiform.imports import CODES as IMPORT_CODES
from prosiform.limits import (
    BUDGETS,
    FILE_BYTES,
    FILES,
    LINKS,
    NESTING,
    OUTPUT_BYTES,
    RESOURCE_LIMIT,
    Budget,
    Limits,
    in_force,
)
from prosiform.limits import (
    CODES as LIMITS_CODES,
)
from prosiform.metadata import (
    INVALID_CONVERSION_METADATA,
    Conversion,
    Membership,
    Preset,
)
from prosiform.profile import (
    CODES as PROFILE_CODES,
)
from prosiform.profile import (
    RAW_HTML,
    UNSUPPORTED_CONSTRUCT,
)
from prosiform.source import (
    CODES as SOURCE_CODES,
)
from prosiform.source import (
    INVALID_ENCODING,
    SOURCE_ACCESS,
    SOURCE_OUTSIDE_ROOT,
    SOURCE_SYMLINK,
    TARGET_NOT_FOUND,
    UNTERMINATED_FRONTMATTER,
    Capture,
)

DECLARED = "---\nprosiform: {}\n---\n"
"""The frontmatter block that makes a document a link's bundled target."""


RUN_PF = "Run `pf` with no arguments, then follow the guidance it prints."
"""The line every bundle opens with, beneath the instruction heading."""

INSTRUCTIONS = "\u00a7 Instructions"
"""The heading every bundle opens on."""

FROM_BUNDLE = "../../"
"""The walk from a bundle `invoke` writes back to the working directory it ran in."""


def opening(heading: str) -> str:
    """The instruction heading and line, naming the first heading to follow."""
    line = f"{RUN_PF} Follow the {heading} section next."
    return f"# {INSTRUCTIONS}\n\n{line}\n\n"


@dataclass(frozen=True)
class Run:
    """One invocation: its status, each stream, and the bundles its folder holds.

    The bundle is the entry's: the one named for the run's own folder.
    """

    status: int
    stdout: str
    stderr: str
    bundle: str = ""
    bundles: Mapping[str, str] = field(default_factory=dict)

    def diagnostics(self) -> list[dict[str, Any]]:
        """The diagnostics standard error carries, each line parsed as JSON."""
        return [json.loads(line) for line in self.stderr.splitlines() if line.strip()]


def published(folder: Path) -> tuple[str, dict[str, str]]:
    """The entry bundle and every bundle of the one folder a run wrote, if any."""
    written = sorted(folder.iterdir())
    assert len(written) <= 1, f"the run wrote {len(written)} entries into {folder}"
    if not written:
        return "", {}
    [run] = written
    bundles = {
        one.relative_to(run).as_posix(): one.read_bytes().decode()
        for one in sorted(run.rglob("*.bundle.md"))
    }
    [entry] = [
        name
        for name in bundles
        if "_".join(".." if part == "%2E%2E" else part for part in name.split("/"))
        == f"{run.name.removesuffix('.bundles')}.bundle.md"
    ]
    return bundles[entry], bundles


def linked(root: Path, *references: str) -> str:
    """One entry source with authored links selecting the remaining test inputs."""
    first, *later = references
    name, _, fragment = first.partition("#")
    path = root / name
    text = path.read_text()
    links = []
    for reference in later:
        target, mark, section = reference.partition("#")
        prefix = os.path.relpath(root, path.parent)
        destination = target if prefix == "." else prefix + "/" + target
        if mark:
            destination += "#" + section
        links.append(f"[Input]({destination})")
    if fragment:
        from prosiform.source import slug

        lines = text.splitlines(keepends=True)
        at = next(
            n + 1
            for n, line in enumerate(lines)
            if line.startswith("#") and slug(line.lstrip("#").strip()) == fragment
        )
        lines[at:at] = ["\n" + " ".join(links) + "\n\n"]
        text = "".join(lines)
    else:
        text += "\n" + " ".join(links) + "\n"
    path.write_text(text)
    return first


def invoke(
    *arguments: str, stdout: IO[str] | None = None, cwd: Path | None = None
) -> Run:
    """One run writing into a fresh folder, unless its own -o names another.

    The fresh folder stands inside the working directory a `cwd` names,
    so a deferral the entry bundle publishes walks `FROM_BUNDLE` back to
    that directory.
    """
    out = StringIO() if stdout is None else stdout
    err = StringIO()
    with (
        TemporaryDirectory(dir=cwd) as folder,
        chdir(Path.cwd() if cwd is None else cwd),
    ):
        status = main(["-o", folder, *arguments], out, err)
        bundle, bundles = published(Path(folder))
    written = out.getvalue() if isinstance(out, StringIO) else ""
    return Run(status, written, err.getvalue(), bundle, bundles)


class Refusing(StringIO):
    """A stream that refuses everything written to it."""

    def write(self, text: str) -> int:
        raise OSError(32, "Broken pipe")


@pytest.fixture
def root(tmp_path: Path) -> Path:
    """A source root carrying one document and one directory of documents."""
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "note.md").write_text("# Note\n")
    (tmp_path / "guide.md").write_text(DECLARED + "# Guide\n")
    return tmp_path


def test_the_version_response_names_the_version_and_the_profile() -> None:
    run = invoke("-v")
    assert run.status == SUCCESS
    assert run.stdout == f"pf {version('prosiform')} ({PROFILE})\n"
    assert run.stderr == ""


def test_the_help_response_shows_usage_defaults_and_exit_statuses() -> None:
    run = invoke("-h")
    assert run.status == SUCCESS
    assert run.stdout.startswith("usage: pf [OPTIONS] REF [--pick ALTERNATIVE]")
    assert "default text" in run.stdout
    assert "--ledger" in run.stdout
    assert "exit statuses:" in run.stdout
    for status in ("0", "1", "2", "3", "4", "5"):
        assert f"\n  {status}  " in run.stdout
    assert run.stderr == ""


def test_a_bare_command_prints_the_guide(tmp_path: Path) -> None:
    out, err = StringIO(), StringIO()
    with chdir(tmp_path):
        status = main([], out, err)
    assert status == SUCCESS
    assert out.getvalue() == GUIDE
    assert err.getvalue() == ""
    assert list(tmp_path.iterdir()) == []


def test_the_guide_states_each_rule_an_agent_follows_a_bundle_by() -> None:
    for rule in (
        "pf -o <folder> '<link>' [--pick <alternative>]...",
        "pf -o <folder> <document>[#<section>] [--pick <alternative>]...",
        "-o <folder> folder the run's bundles are written into",
        "<link> a link as a bundle publishes it: a Markdown link, "
        "or a Mermaid click or class diagram link line",
        "<document> one document, or document#section, "
        "named from the working directory",
        "--pick <alternative> one member of an open choice group; repeat for each "
        "required group at the entry",
        "1 a failure stopped the run: report its diagnostics and go no further",
        "2 invalid usage or option combination",
        "Run pf on a link in a bundle as written, quoted as one argument, "
        "from the folder that bundle is in, never on a ⇉ or ⫽ link.",
        "Give one --pick for each required group if you know the alternatives, "
        "or when pf lists the groups",
        "\u21b3 names a section to inline",
        "keep it in context",
        "Do not open its source yourself: read the bundle pf writes.",
        "\u21c9 names a bundle to hand on",
        "\u2afd marks a dispatch set",
        "its section holds one set of bundles, listed as \u21c9 lines.",
        "to its own sub-agent at once",
        "one per value where that step applies to several.",
        "A failure cancels nothing; all",
        "failures return together.",
        "? among a link's title tags leaves each unresolved relevant group to you; "
        "?group names one local group. Give one --pick per requested group.",
        "On a ⇉ link it points at a sub-section listing one ⇉ line for each "
        "alternative beside its choice line: hand on the one bundle whose "
        "choice line fits your work",
    ):
        assert rule in " ".join(GUIDE.split())


def test_the_guide_opens_with_usage_before_bundle_instructions() -> None:
    """Every reader follows a bundle as written, a sub-agent's dispatches too."""
    assert GUIDE.startswith("Usage:\n")
    guide = " ".join(GUIDE.split())
    assert "follow every instruction in it as written" in guide
    assert (
        "A sub-agent handed a bundle follows it the same way, "
        "handing on each ⇉ and ⫽ link it meets." in guide
    )
    assert guide.index("Following a bundle:") < guide.index("Symbol grammar:")


def test_the_guide_states_a_sub_agents_inputs_are_the_dispatching_steps() -> None:
    """The inputs travelling with a bundle are those its dispatching step gives."""
    guide = " ".join(GUIDE.split())
    stated = "with the inputs the dispatching step states as given"
    assert guide.count(stated) == 2
    assert "the step that led there" not in guide


def test_the_guide_states_the_one_line_handed_over_with_a_bundle() -> None:
    """Every hop hands its sub-agent the same line naming the bundle as its work."""
    guide = " ".join(GUIDE.split())
    assert (
        "Hand over this one line, <path> being the bundle file's path, and "
        "those inputs alone, adding no other instruction, framing or reply "
        "form:" in guide
    )
    assert "\n       Follow the bundle at <path>\n" in GUIDE
    assert "Hand each bundle to its own sub-agent at once, as ⇉ states" in guide


def test_the_guide_is_plain_text() -> None:
    """A link a command quotes is its argument, not a link the guide carries."""
    prose = "\n".join(
        line for line in GUIDE.splitlines() if not line.lstrip().startswith("pf ")
    )
    assert not re.search(r"^#", GUIDE, re.MULTILINE)
    assert "`" not in GUIDE
    assert "*" not in GUIDE
    assert "_" not in GUIDE
    assert not re.search(r"\[[^\]]*\]\([^)]*\)", prose)


def test_the_help_response_names_the_bare_command() -> None:
    assert "Run with no arguments, pf prints the guide" in " ".join(
        invoke("-h").stdout.split()
    )


@pytest.mark.parametrize("arguments", [("-d", "json"), ("-o", ".")])
def test_an_argument_naming_no_entry_reference_is_no_bare_command(
    arguments: tuple[str, ...],
) -> None:
    out, err = StringIO(), StringIO()
    assert main(arguments, out, err) == USAGE_FAILURE
    assert out.getvalue() == ""
    assert "entry reference" in err.getvalue()


def test_the_codes_response_names_every_code_the_build_can_emit() -> None:
    run = invoke("-C")
    assert run.status == SUCCESS
    assert run.stdout == "".join(f"{code}\n" for code in sorted(CODES))
    assert run.stderr == ""


def test_the_codes_reported_are_the_codes_the_build_declares() -> None:
    declared = {
        ALTERNATIVE_UNRESOLVED,
        GROUP_CONFLICT,
        INVALID_ENCODING,
        INVALID_USAGE,
        LEDGER_MISMATCH,
        LEDGER_NOT_FOUND,
        LEVEL_ON_ENTRY,
        LEVEL_UNMAPPED,
        PUBLICATION_FAILED,
        SOURCE_CHANGED,
        SOURCE_ACCESS,
        SOURCE_ACCESS,
        SOURCE_OUTSIDE_ROOT,
        SOURCE_SYMLINK,
        STUB_OFF_ENTRY,
        TARGET_NOT_FOUND,
        UNEXPECTED_INTERNAL_ERROR,
        UNSUPPORTED_ENTRY_SUFFIX,
        RESOURCE_PORTABILITY,
        COINCIDENT_HEADING,
        CHOICE_REQUIRED,
        EARLIER_SET_RETAINED,
        SUBST_USED,
        SUBST_UNUSED,
        PRESET_UNUSED,
        COMPOSE_SELF,
    }
    for published in (
        BUNDLE_CODES,
        CANDIDATE_CODES,
        DISPATCH_CODES,
        IMPORT_CODES,
        LIMITS_CODES,
        PROFILE_CODES,
        SOURCE_CODES,
    ):
        declared.update(published)
    assert CODES == tuple(sorted(declared))


@pytest.mark.parametrize(
    ("short", "long"),
    [("-C", "--codes"), ("-v", "--version"), ("-h", "--help")],
)
def test_an_informational_long_option_responds_as_its_short_form(
    short: str, long: str
) -> None:
    assert invoke(long) == invoke(short)


@pytest.mark.parametrize(
    "option",
    [
        "--output",
        "--check",
        "--diagnostics",
        "--max-files",
        "--max-file-bytes",
        "--max-input-bytes",
        "--max-output-bytes",
        "--max-targets",
        "--max-links",
        "--max-nesting",
        "--max-expansion-depth",
        "--cod",
        "--vers",
        "--he",
    ],
)
def test_long_options_are_invalid_usage(option: str) -> None:
    run = invoke(option)
    assert run.status == USAGE_FAILURE
    assert INVALID_USAGE in run.stderr
    assert run.bundle == ""


@pytest.mark.parametrize(
    ("arguments", "named"),
    [
        (("--ledger", "--ledger", "guide.md"), "at most once"),
        (("--ledger",), "names no entry reference"),
        (("--ledger", "-v"), "names no entry reference"),
        (("--ledger", "-C"), "names no entry reference"),
        (("--ledger", "-h"), "names no entry reference"),
        (("--ledger", "--presets", "guide.md"), "names no entry reference"),
        (("--ledger", "-v", "guide.md"), "-v, which bundles nothing"),
        (("--ledger", "-C", "guide.md"), "-C, which bundles nothing"),
        (("--ledger", "-h", "guide.md"), "-h, which bundles nothing"),
        (("-c", "--ledger", "-v", "guide.md"), "-v, which bundles nothing"),
        (("--ledger", "-C", "-v", "-h", "guide.md"), "-C, -v, -h, which"),
    ],
)
def test_a_ledger_beside_no_build_or_named_twice_is_invalid_usage(
    root: Path, arguments: tuple[str, ...], named: str
) -> None:
    run = invoke("-d", "json", *arguments, cwd=root)
    assert run.status == USAGE_FAILURE
    [diagnostic] = run.diagnostics()
    assert diagnostic["code"] == INVALID_USAGE
    assert named in diagnostic["message"]
    assert run.stdout == ""
    assert run.bundles == {}


@pytest.mark.parametrize("budget", BUDGETS, ids=lambda budget: budget.name)
def test_a_budget_entry_sets_the_budget_it_names(budget: Budget) -> None:
    options = parser().parse_args(["--budget", f"{budget.name}=123"])
    assert budgets(options).of(budget) == 123
    assert all(
        budgets(options).of(other) == other.default
        for other in BUDGETS
        if other is not budget
    )


def test_budget_entries_naming_several_budgets_set_each() -> None:
    options = parser().parse_args(
        ["--budget", "files=7", "--budget=links=9", "--budget", "nesting=2"]
    )
    limits = budgets(options)
    assert (limits.of(FILES), limits.of(LINKS), limits.of(NESTING)) == (7, 9, 2)


@pytest.mark.parametrize(
    ("entries", "named"),
    [
        (("--budget", "files="), "no positive decimal integer"),
        (("--budget", "files=0"), "no positive decimal integer"),
    ],
)
def test_a_budget_entry_the_grammar_does_not_admit_is_invalid_usage(
    root: Path, entries: tuple[str, ...], named: str
) -> None:
    run = invoke("-d", "json", *entries, "guide.md", cwd=root)
    assert run.status == USAGE_FAILURE
    [diagnostic] = run.diagnostics()
    assert diagnostic["code"] == INVALID_USAGE
    assert named in diagnostic["message"]
    assert run.bundle == ""


@pytest.mark.parametrize("arguments", [("-djson",), ("-d=json",), ("-cdjson",)])
def test_short_diagnostic_forms_report_usage_as_json(
    arguments: tuple[str, ...],
) -> None:
    run = invoke(*arguments, "--unknown")
    assert run.status == USAGE_FAILURE
    assert json.loads(run.stderr)["code"] == INVALID_USAGE


@pytest.mark.parametrize(
    "arguments", [("--", "-djson"), ("-o-djson",), ("-d=json", "-dtext")]
)
def test_diagnostic_selection_respects_values_terminators_and_last_option(
    arguments: tuple[str, ...],
) -> None:
    run = invoke(*arguments)
    if arguments[0] == "--":
        assert run.status == INPUT_FAILURE
        assert run.stderr.startswith(UNSUPPORTED_ENTRY_SUFFIX)
    else:
        assert run.status == USAGE_FAILURE
        assert run.stderr.startswith(INVALID_USAGE)


def test_a_bare_fragment_is_invalid_usage_naming_the_section_spelling(
    root: Path,
) -> None:
    written(root, "guide.md", DECLARED + "# Guide\n\n## A section\n")
    run = invoke("-d", "json", "#a-section", cwd=root)
    assert run.status == USAGE_FAILURE
    assert run.bundle == ""
    [reported] = run.diagnostics()
    assert reported["reference"] == "#a-section"
    assert "document#fragment" in reported["message"]


def test_an_entry_naming_a_member_of_one_heading_opens_on_its_title(
    root: Path,
) -> None:
    written(root, "notes/bare.md", conversion("notes", 2) + "# Bare\n")
    run = invoke("notes/bare.md", cwd=root)
    assert run.status == SUCCESS
    assert run.bundle == f"{opening('Bare')}# Bare\n"


def test_an_entry_naming_the_absorbed_title_of_a_member_opens_on_that_title(
    root: Path,
) -> None:
    written(
        root,
        "notes/second.md",
        conversion("notes", 2) + "# Second\n\n## Outcomes\n\nText.\n",
    )
    run = invoke("notes/second.md#second", cwd=root)
    assert run.status == SUCCESS
    assert run.bundle.startswith(f"{opening('Second')}# Second\n\n## Outcomes\n")


def test_a_declared_root_is_an_input_failure(tmp_path: Path) -> None:
    (tmp_path / "guide.md").write_text("---\nprosiform: {root: .}\n---\n# Guide\n")
    run = invoke("-d", "json", "guide.md", cwd=tmp_path)
    assert run.status == INPUT_FAILURE
    assert run.bundle == ""
    assert [one["code"] for one in run.diagnostics()] == [
        "E_INVALID_CONVERSION_METADATA"
    ]
    assert run.diagnostics()[0]["location"] == {
        "file": "guide.md",
        "line": 2,
        "column": 13,
    }


def test_no_code_reports_a_missing_root() -> None:
    assert "E_ROOT_NOT_FOUND" not in CODES


def test_a_usage_failure_is_reported_before_an_input_failure(tmp_path: Path) -> None:
    run = invoke("--unknown", "docs:9", "guide.md", cwd=tmp_path)
    assert run.status == USAGE_FAILURE


@pytest.mark.parametrize("value", ["", "TEXT", "jsonl"])
def test_a_diagnostic_format_the_contract_does_not_declare_is_invalid_usage(
    root: Path, value: str
) -> None:
    run = invoke("-d", value, "guide.md", cwd=root)
    assert run.status == USAGE_FAILURE
    assert run.bundle == ""


def test_a_run_folder_holding_a_dependency_source_is_invalid_usage(
    root: Path,
) -> None:
    (root / "guide.md").write_text(
        DECLARED + "# Guide\n\nIt needs [the note](guide.bundles/note.md).\n"
    )
    (root / "guide.bundles").mkdir()
    note = root / "guide.bundles" / "note.md"
    note.write_text(f"{DECLARED}# Note\n")
    run = invoke("-o", str(root), "guide.md", cwd=root)
    assert run.status == USAGE_FAILURE
    assert "input source" in run.stderr
    assert sorted(path.name for path in note.parent.iterdir()) == ["note.md"]


def test_one_entry_source_selects_several_inputs(root: Path, tmp_path: Path) -> None:
    written(root, "guide.md", DECLARED + "# Guide\n\n## Run\n\nDo it.\n")
    written(root, "docs/note.md", DECLARED + "# Note\n")
    folder = tmp_path / "build"
    run = invoke(
        "-o",
        str(folder),
        linked(root, "guide.md#run", "docs/note.md", "guide.md"),
        cwd=root,
    )
    assert run.status == SUCCESS, run.stderr
    assert [path.name for path in folder.iterdir()] == ["guide__run.bundles"]
    assert [path.name for path in (folder / "guide__run.bundles").iterdir()] == [
        "guide__run.bundle.md"
    ]
    assert (folder / "guide__run.bundles/guide__run.bundle.md").read_text().count(
        "Do it."
    ) == 1


def test_a_refused_write_is_a_publication_failure() -> None:
    run = invoke("-v", stdout=Refusing())
    assert run.status == PUBLICATION_FAILURE
    assert "standard output" in run.stderr
    assert run.stderr.startswith(f"{PUBLICATION_FAILED}: ")


def test_a_failing_run_writes_its_diagnostics_as_data(root: Path) -> None:
    run = invoke("-d", "json", "--unknown", "x", "g.md", cwd=root)
    assert run.bundle == ""
    assert len(run.diagnostics()) == 1
    assert set(run.diagnostics()[0]) <= {
        "severity",
        "message",
        "code",
        "reference",
        "source",
        "remedy",
    }


def test_a_failing_run_writes_its_diagnostics_as_text(root: Path) -> None:
    run = invoke("--unknown", "docs:9", "guide.md", cwd=root)
    assert run.bundle == ""
    assert run.stderr.startswith(f"{INVALID_USAGE}: ")


def conversion(group: str, depth: int) -> str:
    """One source's complete conversion metadata."""
    return (
        "---\nprosiform:\n  default:\n    group: {"
        + json.dumps(group)
        + ": "
        + str(depth)
        + "}\n---\n"
    )


def written(root: Path, name: str, text: str) -> None:
    """One source document under the allowed source root."""
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def test_an_entry_reference_stands_at_the_head_of_its_own_chain(root: Path) -> None:
    written(root, "guide.md", DECLARED + "# Guide\n\nSee [\u00ac gone](missing.md).\n")
    run = invoke("-d", "json", "guide.md#nowhere", cwd=root)
    assert run.status == INPUT_FAILURE
    assert run.diagnostics()[0]["chain"] == ["guide.md#nowhere"]


def test_an_entry_reference_resolves_to_the_path_the_caller_wrote() -> None:
    assert entry("./docs/../entry.md#steps", None) == resolve(
        "./docs/../entry.md#steps"
    )


def test_a_document_a_dependency_reached_reports_the_route_to_it(root: Path) -> None:
    written(root, "entry.md", f"{DECLARED}# Entry\n\nSee [notes](docs/notes.md).\n")
    written(root, "docs/notes.md", f"{DECLARED}# Notes\n\n<div>raw</div>\n")
    run = invoke("-d", "json", "entry.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert [one["code"] for one in run.diagnostics()] == [RAW_HTML]
    assert run.diagnostics()[0]["chain"] == ["entry.md", "docs/notes.md"]


def test_a_usage_failure_reaching_no_document_carries_no_chain(root: Path) -> None:
    run = invoke("-d", "json", "--unknown", "x", "g.md", cwd=root)
    assert run.status == USAGE_FAILURE
    assert "chain" not in run.diagnostics()[0]


@pytest.mark.parametrize(
    ("source", "code"),
    [
        ("# Guide\n\n![[page]]\n", UNSUPPORTED_CONSTRUCT),
        ("# Guide\n\nA claim[^1] needing support.\n", UNSUPPORTED_CONSTRUCT),
        ("# Guide\n\n## Run {#custom-id}\n", UNSUPPORTED_CONSTRUCT),
    ],
)
def test_a_construct_the_profile_refuses_fails_the_run(
    root: Path, source: str, code: str
) -> None:
    written(root, "guide.md", DECLARED + source)
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert run.bundle == ""
    assert [one["severity"] for one in run.diagnostics()] == ["error"]
    assert [one["code"] for one in run.diagnostics()] == [code]
    assert run.diagnostics()[0]["source"].startswith("guide.md:")


def test_a_section_entry_is_read_under_the_profile(root: Path) -> None:
    written(root, "guide.md", DECLARED + "# Guide\n\n## A section\n\n<div>raw</div>\n")
    run = invoke("guide.md#a-section", cwd=root)
    assert run.status == INPUT_FAILURE
    assert run.stderr.startswith(RAW_HTML)
    assert "guide.md" in run.stderr


def test_a_refusal_names_the_construct_and_where_it_sits(root: Path) -> None:
    written(root, "guide.md", DECLARED + "# Guide\n\nSee [[page]] for the procedure.\n")
    run = invoke("-d", "json", "guide.md", cwd=root)
    reported = run.diagnostics()[0]
    assert reported["reference"] == "[[page]]"
    assert reported["source"] == "guide.md:6"
    assert "wiki link" in reported["message"]


def test_an_entry_naming_no_document_is_an_input_failure(root: Path) -> None:
    run = invoke("-d", "json", "absent.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert [one["code"] for one in run.diagnostics()] == [TARGET_NOT_FOUND]


def test_a_fragment_reference_reads_the_whole_document_it_names(root: Path) -> None:
    written(root, "guide.md", DECLARED + "# Guide\n\n## Run\n\n<div>raw</div>\n")
    run = invoke("guide.md#run", cwd=root)
    assert run.status == INPUT_FAILURE
    assert run.stderr.startswith(RAW_HTML)


def test_a_source_that_is_not_valid_utf8_is_an_input_failure(root: Path) -> None:
    (root / "guide.md").write_bytes(
        DECLARED.encode() + b"# Guide\n\nA byte that is not UTF-8: \xe9\n"
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert run.bundle == ""
    reported = run.diagnostics()[0]
    assert reported["code"] == INVALID_ENCODING
    assert reported["source"] == "guide.md"
    assert "UTF-8" in reported["message"]


def test_a_source_that_is_not_valid_utf8_reaches_no_generic_handler(
    root: Path,
) -> None:
    (root / "guide.md").write_bytes(b"\xff\xfe# Guide\n")
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert "unexpected internal error" not in run.diagnostics()[0]["message"]


def test_transport_metadata_reaches_no_parse(root: Path) -> None:
    written(
        root,
        "guide.md",
        "﻿---\nprosiform: {}\ntitle: Guide\n---\n# Guide\n\n<div>raw</div>\n",
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert "raw HTML" in run.diagnostics()[0]["message"]


def test_a_diagnostic_below_a_stripped_block_names_the_line_of_the_file(
    root: Path,
) -> None:
    written(
        root,
        "guide.md",
        "---\nprosiform: {}\ntitle: Guide\n---\n# Guide\n\nSee [[page]] now.\n",
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.diagnostics()[0]["source"] == "guide.md:7"


def test_a_diagnostic_below_a_mark_and_its_block_names_the_line_of_the_file(
    root: Path,
) -> None:
    written(root, "guide.md", "﻿" + DECLARED + "# Guide\n\nSee [[page]] now.\n")
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.diagnostics()[0]["source"] == "guide.md:6"


@pytest.mark.parametrize(
    "source",
    [
        '{\n  "prosiform": {}\n}\n\nSee [[page]] now.\n',
        "***\nprosiform: {}\n---\n\nSee [[page]] now.\n",
    ],
)
def test_a_first_line_that_is_no_opener_declares_nothing(
    root: Path, source: str
) -> None:
    written(root, "guide.md", source)
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    [reported] = run.diagnostics()
    assert reported["code"] == TARGET_NOT_FOUND
    assert "declares no prosiform" in reported["message"]


def test_a_crlf_delimited_block_is_stripped_by_the_command(root: Path) -> None:
    (root / "guide.md").write_bytes(
        b"---\r\nprosiform: {}\r\ntitle: Guide\r\n---\r\nSee [[page]].\r\n"
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert run.diagnostics()[0]["source"] == "guide.md:5"


def test_a_crlf_source_is_read_without_newline_translation(root: Path) -> None:
    (root / "guide.md").write_bytes(b"---\r\ntitle: Guide\r\n---\r\n# Guide\r\n")
    read = read_document(root, resolve("guide.md"), in_force({})).source
    assert read.text == "# Guide\r\n"
    assert read.first_line == 4


def bounded(file_bytes: int) -> Limits:
    """The default budgets with `file-bytes` at the figure given."""
    return in_force({FILE_BYTES: file_bytes})


def test_a_probe_answers_a_silent_target_whatever_its_size(root: Path) -> None:
    written(root, "huge.md", "# Huge\n\n" + "Body.\n" * 100)
    written(root, "headed.md", "---\ntitle: Headed\n---\n" + "Body.\n" * 100)
    assert probe(root, resolve("huge.md"), bounded(64)) is Probed.SILENT
    assert probe(root, resolve("headed.md"), bounded(64)) is Probed.SILENT


def test_a_probe_answers_a_declaring_target(root: Path) -> None:
    written(root, "rules.md", "\ufeff---\r\nprosiform: {}\r\n...\r\n# Rules\n")
    assert probe(root, resolve("rules.md"), bounded(64)) is Probed.DECLARING


def test_a_probe_crossing_the_byte_budget_before_its_closer_fails(
    root: Path,
) -> None:
    written(root, "long.md", "---\nprosiform:\n" + "  # note\n" * 20 + "---\n")
    with pytest.raises(Failure) as caught:
        probe(root, resolve("long.md"), bounded(64))
    assert caught.value.diagnostic.code == RESOURCE_LIMIT


def test_a_probe_refuses_an_invalid_declaration(root: Path) -> None:
    written(root, "rules.md", "---\nprosiform: {unknown: 1}\n---\n# Rules\n")
    with pytest.raises(Failure) as caught:
        probe(root, resolve("rules.md"), bounded(64))
    assert caught.value.diagnostic.code == INVALID_CONVERSION_METADATA
    written(root, "open.md", "---\nprosiform: {}\n")
    with pytest.raises(Failure) as caught:
        probe(root, resolve("open.md"), bounded(64))
    assert caught.value.diagnostic.code == UNTERMINATED_FRONTMATTER


def test_a_probe_refuses_a_link(root: Path) -> None:
    os.symlink("guide.md", root / "linked.md")
    with pytest.raises(Failure) as caught:
        probe(root, resolve("linked.md"), bounded(64))
    assert caught.value.diagnostic.code == SOURCE_SYMLINK


def test_two_untitled_sources_sharing_a_basename_stay_distinguishable(
    root: Path,
) -> None:
    written(root, "docs/note.md", DECLARED + "Under docs.\n")
    written(root, "notes/note.md", DECLARED + "Under notes.\n")
    run = invoke(linked(root, "docs/note.md", "notes/note.md"), cwd=root)
    assert run.status == SUCCESS
    assert "# Docs/Note\n\nUnder docs." in run.bundle
    assert "# Notes/Note\n\nUnder notes." in run.bundle


def test_groups_are_ordered_by_first_link(root: Path) -> None:
    written(
        root,
        "guide.md",
        DECLARED + "# Guide\n\n[Zulu](zulu.md) then [Alpha](alpha.md).\n",
    )
    written(root, "alpha.md", f"{DECLARED}# Alpha\n\n[Mike](mike.md)\n")
    written(root, "zulu.md", f"{DECLARED}# Zulu\n\n[Bravo](bravo.md)\n")
    written(root, "bravo.md", f"{DECLARED}# Bravo\n")
    written(root, "mike.md", f"{DECLARED}# Mike\n")
    ordered = invoke("guide.md", cwd=root).bundle
    found = [ordered.index(f"# {name}\n") for name in ("Guide", "Zulu", "Alpha")]
    found += [ordered.index(f"# {name}\n") for name in ("Bravo", "Mike")]
    assert found == sorted(found)


def test_members_are_ordered_by_first_link(root: Path) -> None:
    member = "---\nprosiform: {default: {group: {notes: 2}}}\n---\n"
    written(
        root,
        "guide.md",
        DECLARED + "# Guide\n\n[Zulu](zulu.md) then [Alpha](alpha.md).\n",
    )
    written(root, "alpha.md", member + "# Alpha\n\n## Use\n\nAlpha use.\n")
    written(root, "zulu.md", member + "# Zulu\n\n## Use\n\nZulu use.\n")
    ordered = invoke("guide.md", cwd=root).bundle
    assert ordered.index("### Zulu\n") < ordered.index("### Alpha\n")
    assert ordered.index("Zulu use.") < ordered.index("Alpha use.")


def test_coinciding_file_headings_warn_once_naming_every_source(root: Path) -> None:
    written(
        root,
        "guide.md",
        DECLARED
        + "# Guide\n\nRead [a](a/note.md), [b](b/note.md) and [c](c/note.md).\n",
    )
    written(root, "a/note.md", f"{DECLARED}Intro.\n\n# Note\n\nA.\n")
    written(root, "b/note.md", "---\nname: b\nprosiform: {}\n---\n# NOTE\n\nB.\n")
    written(root, "c/note.md", f"{DECLARED}# Note\n\nC.\n")
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS
    assert "[a](#note), [b](#note-1) and [c](#note-2)" in run.bundle
    assert run.diagnostics() == [
        {
            "severity": "warning",
            "message": "3 file headings read 'Note', which a reader tells apart "
            "only by where each stands",
            "code": COINCIDENT_HEADING,
            "remedy": "retitle or rename a document so its file heading reads apart",
            "location": {"file": "a/note.md", "line": 6, "column": 1},
            "related": [
                {
                    "file": "b/note.md",
                    "line": 5,
                    "column": 1,
                    "message": "file heading 'NOTE'",
                },
                {
                    "file": "c/note.md",
                    "line": 4,
                    "column": 1,
                    "message": "file heading 'Note'",
                },
            ],
        }
    ]


def test_a_path_heading_is_located_at_its_document(root: Path) -> None:
    written(root, "guide.md", DECLARED + "# Guide\n\nRead [one](one/notes.md).\n")
    written(root, "one/notes.md", f"{DECLARED}Read [two](../One/notes.md).\n")
    written(root, "One/notes.md", f"{DECLARED}Two.\n")
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS
    assert "# One/Notes\n\nRead [two](#onenotes-1).\n\n# One/Notes\n" in run.bundle
    [warning] = run.diagnostics()
    assert warning["location"] == {"file": "one/notes.md", "line": 1, "column": 1}
    assert warning["related"] == [
        {
            "file": "One/notes.md",
            "line": 1,
            "column": 1,
            "message": "file heading 'One/Notes'",
        }
    ]


def test_the_parent_title_coincides_with_a_file_heading(root: Path) -> None:
    written(
        root, "guide.md", DECLARED + "# Guide\n\nRead [the other](other/guide.md).\n"
    )
    written(root, "other/guide.md", f"{DECLARED}# Guide\n\nOther.\n")
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS
    [warning] = run.diagnostics()
    assert warning["location"] == {"file": "guide.md", "line": 4, "column": 1}
    assert [one["file"] for one in warning["related"]] == ["other/guide.md"]


def test_each_coinciding_set_warns_in_bundle_order(root: Path) -> None:
    written(
        root,
        "guide.md",
        DECLARED + "# Guide\n\n[1](a/b.md) [2](a/c.md) [3](z/c.md) [4](z/b.md)\n",
    )
    for name in ("a/b.md", "a/c.md", "z/c.md", "z/b.md"):
        written(root, name, "Body.\n")
    written(root, "a/b.md", f"{DECLARED}# Bee\n")
    written(root, "z/b.md", f"{DECLARED}# Bee\n")
    written(root, "a/c.md", f"{DECLARED}# Sea\n")
    written(root, "z/c.md", f"{DECLARED}# Sea\n")
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS
    assert [one["location"]["file"] for one in run.diagnostics()] == [
        "a/b.md",
        "a/c.md",
    ]


def test_headings_an_author_repeats_warn_of_nothing(root: Path) -> None:
    written(
        root, "guide.md", DECLARED + "# Guide\n\nRead [the note](note.md).\n\n## Use\n"
    )
    written(root, "note.md", DECLARED + "# Note\n\n## Use\n\n## Use\n\n### Note\n")
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS
    assert run.diagnostics() == []


def substituting(*entries: str) -> str:
    """One source's conversion metadata whose `default` holds each `subst` entry."""
    return (
        "---\nprosiform:\n  default:\n    subst: {pairs: ["
        + ", ".join(entries)
        + "]}\n---\n"
    )


@pytest.mark.parametrize(
    ("entries", "message"),
    [
        (
            ('{"rules.md#Checks": a.md}', '{"rules.md#Checks": b.md}'),
            "prosiform.default.subst.pairs[1] key 'rules.md#Checks' names the identity",
        ),
        (
            ("{rules.md: a.md}", "{notes/../rules.md: b.md}"),
            "prosiform.default.subst.pairs[1] key 'notes/../rules.md' "
            "names the identity",
        ),
        (
            ('{"guide.md#Checks": "#Checks"}',),
            "prosiform.default.subst.pairs[0] maps 'guide.md#Checks' to '#Checks', "
            "which "
            "name one identity",
        ),
    ],
)
def test_a_subst_rule_stated_twice_or_against_itself_is_refused(
    root: Path, entries: tuple[str, ...], message: str
) -> None:
    written(
        root,
        "guide.md",
        substituting(*entries) + "# Guide\n\n## Checks\n\nEvery check.\n",
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == USAGE_FAILURE
    assert run.bundles == {}
    [diagnostic] = run.diagnostics()
    assert diagnostic["code"] == INVALID_USAGE
    assert message in diagnostic["message"]
    assert diagnostic["location"]["file"] == "guide.md"


@pytest.mark.parametrize(
    "entries",
    [
        ("{rules.md: a.md}", "{notes/rules.md: b.md}"),
        ('{"rules.md#Checks": "#Other"}',),
    ],
)
def test_subst_keys_naming_distinct_identities_are_admitted(
    root: Path, entries: tuple[str, ...]
) -> None:
    written(root, "guide.md", substituting(*entries) + "# Guide\n\nAll.\n")
    run = invoke("guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr


@pytest.mark.parametrize(
    ("drafted", "stated"),
    [(("reviews", 2), "{reviews: 2}"), (("drafts", 1), "{drafts: 1}")],
)
def test_two_selected_presets_stating_different_group_pairs_are_refused(
    root: Path, drafted: tuple[str, int], stated: str
) -> None:
    """One reference places its document under one pair, so two pairs disagree."""
    written(
        root,
        "guide.md",
        DECLARED
        + (
            "# Guide\n\n## Checks and Draft\n\n"
            'Follow [the rules](rules.md "checks,draft").\n'
        ),
    )
    written(
        root,
        "rules.md",
        presets(("Checks", ("reviews", 1)), ("Draft", drafted)) + "# Rules\n",
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == USAGE_FAILURE
    assert run.bundles == {}
    [diagnostic] = run.diagnostics()
    assert diagnostic["code"] == INVALID_USAGE
    assert diagnostic["message"] == (
        "prosiform.Checks.group and prosiform.Draft.group, both selected by "
        f"tags ['checks', 'draft'], state {{reviews: 1}} and {stated}"
    )
    assert diagnostic["reference"] == "rules.md"
    assert diagnostic["location"] == {"file": "rules.md", "line": 4, "column": 13}
    assert diagnostic["related"][0] == {
        "file": "rules.md",
        "line": 6,
        "column": 13,
        "message": f"prosiform.Draft.group is {stated}",
    }


def test_two_selected_presets_mapping_one_key_two_ways_are_refused(
    root: Path,
) -> None:
    written(
        root,
        "guide.md",
        DECLARED
        + (
            "# Guide\n\n## Checks and Draft\n\n"
            'Follow [the rules](rules.md "checks,draft").\n'
        ),
    )
    written(
        root,
        "rules.md",
        "---\nprosiform:\n  Checks:\n    subst: {pairs: [{steps.md: a.md}]}\n"
        "  Draft:\n    subst: {pairs: [{./steps.md: b.md}]}\n---\n# Rules\n",
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == USAGE_FAILURE
    [diagnostic] = run.diagnostics()
    assert diagnostic["code"] == INVALID_USAGE
    assert diagnostic["message"] == (
        "prosiform.Checks.subst and prosiform.Draft.subst, both selected by "
        "tags ['checks', 'draft'], map './steps.md' to 'a.md' and 'b.md'"
    )
    assert diagnostic["related"][0]["message"] == (
        "prosiform.Draft.subst maps './steps.md' to 'b.md'"
    )


def test_selected_presets_agreeing_about_a_setting_union(root: Path) -> None:
    """One group pair, and one key to one substitute, state one setting."""
    written(
        root,
        "guide.md",
        DECLARED
        + (
            "# Guide\n\n## Checks and Draft\n\n"
            'Follow [the rules](rules.md "checks,draft").\n'
        ),
    )
    written(
        root,
        "rules.md",
        "---\nprosiform:\n"
        "  Checks:\n    group: {reviews: 1}\n    subst: {pairs: [{steps.md: a.md}]}\n"
        "  Draft:\n    group: {reviews: 1}\n"
        "    subst: {pairs: [{./steps.md: ./a.md}]}\n"
        "---\n# Rules\n\nAll.\n",
    )
    run = invoke("guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert run.bundle.count("All.") == 1
    assert "## Reviews\n\n### Rules" in run.bundle


def test_a_selected_preset_disagreeing_with_default_holds_over_it(
    root: Path,
) -> None:
    """`default` lies beneath a selection, so it disagrees with no selected preset."""
    written(
        root,
        "guide.md",
        DECLARED + '# Guide\n\n## Checks\n\nFollow [the rules](rules.md "checks").\n',
    )
    written(
        root,
        "rules.md",
        "---\nprosiform:\n"
        "  default:\n    group: {reviews: 2}\n    subst: {pairs: [{steps.md: a.md}]}\n"
        "  Checks:\n    group: {reviews: 1}\n    subst: {pairs: [{steps.md: b.md}]}\n"
        "---\n# Rules\n\nAll.\n",
    )
    run = invoke("guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert "## Reviews\n\n### Rules" in run.bundle


def test_a_linking_documents_presets_never_reach_the_document_it_links(
    root: Path,
) -> None:
    written(
        root,
        "guide.md",
        presets(("default", ("guides", 1)), ("Checks", ("reviews", 1)))
        + '# Release Checks\n\n## Checks\n\nFollow [the rules](rules.md "checks").\n',
    )
    written(root, "rules.md", presets(("default", ("rules", 1))) + "# Rules\n\nAll.\n")
    run = invoke('[Guide](guide.md "checks")', cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert "# Reviews\n\n## Release Checks" in run.bundle
    assert "# Guides" not in run.bundle
    assert "## Rules\n\n### Rules\n\nAll." in run.bundle
    assert run.bundle.count("All.") == 1


def unused_presets_of(run: Run) -> list[tuple[str, str]]:
    """Each unused-preset warning a JSON run carries, as its document and message."""
    return [
        (one["source"], one["message"])
        for one in run.diagnostics()
        if one["code"] == PRESET_UNUSED
    ]


def test_a_preset_no_tag_selects_warns_and_the_run_publishes(root: Path) -> None:
    """The warning names the document and the preset, and accompanies exit `0`."""
    written(
        root,
        "guide.md",
        DECLARED + "# Guide\n\n## Steps\n\nFollow [the rules](rules.md).\n",
    )
    written(
        root,
        "rules.md",
        "---\nprosiform:\n  default:\n    group: {modes: 1}\n"
        "  Draft:\n    group: {drafts: 1}\n"
        "  Checks:\n    group: {reviews: 1}\n"
        "---\n# Rules\n\nAll.\n",
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert "# Modes" in run.bundle
    assert unused_presets_of(run) == [
        (
            "rules.md",
            "the preset 'Draft' of 'rules.md' is selected by no reference the run "
            "bundled, so it governs nothing",
        ),
        (
            "rules.md",
            "the preset 'Checks' of 'rules.md' is selected by no reference the run "
            "bundled, so it governs nothing",
        ),
    ]
    [warning] = run.diagnostics()[:1]
    assert warning["severity"] == WARNING
    assert "location" not in warning
    assert warning["remedy"].startswith("name the preset in the reaching link's title")


def test_a_preset_one_reference_selects_is_used_though_another_leaves_it(
    root: Path,
) -> None:
    """Selection is per reference, so one selecting reference is enough."""
    written(
        root,
        "guide.md",
        DECLARED
        + (
            "# Guide\n\n## Steps\n\nFollow [the steps](rules.md#alpha).\n"
            '\n## Draft\n\nDraft [the rest](rules.md#beta "draft").\n'
        ),
    )
    written(
        root,
        "rules.md",
        "---\nprosiform:\n  Draft:\n    group: {drafts: 1}\n"
        "---\n# Rules\n\n## Alpha\n\nOne.\n\n## Beta\n\nTwo.\n",
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert unused_presets_of(run) == []


def test_a_preset_a_dispatched_bundle_selects_is_used(root: Path) -> None:
    """The run weighs every bundle it writes, a dispatched target's among them."""
    written(
        root,
        "guide.md",
        DECLARED + "# Guide\n\n## Steps\n\nHand [⇉ the review](review.md) off.\n",
    )
    written(
        root,
        "review.md",
        DECLARED + '# Review\n\n## Checks\n\nFollow [the rules](rules.md "checks").\n',
    )
    written(
        root,
        "rules.md",
        "---\nprosiform:\n  Checks:\n    group: {reviews: 1}\n---\n# Rules\n\nAll.\n",
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert len(run.bundles) == 2
    assert unused_presets_of(run) == []


def test_a_document_both_deferred_and_bundled_is_weighed(root: Path) -> None:
    """A document a bundle carries is weighed whatever else reaches it."""
    written(
        root,
        "guide.md",
        DECLARED + "# Guide\n\n## Steps\n\nDefer [¬ the notes](noted.md#draft).\n\n"
        "Read [the notes](noted.md).\n",
    )
    written(
        root,
        "noted.md",
        "---\nprosiform:\n  Draft:\n    group: {drafts: 1}\n"
        "---\n# Noted\n\n## Draft\n\nAll.\n",
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert [source for source, _ in unused_presets_of(run)] == ["noted.md"]


WORK_KIND = (
    "---\nprosiform:\n"
    "  Epic:\n    choice: Lists its tasks.\n"
    "    subst: {pairs: [{body.md: epic-body.md}]}\n"
    "  Task:\n    choice: One pull request.\n"
    "    subst: {pairs: [{body.md: task-body.md}]}\n"
    "  Checks:\n    group: {reviews: 1}\n"
    "---\n# Work Kind\n\nPopulate [the body](body.md).\n"
)
"""Two alternatives routing one link apart, beside one ordinary preset."""


@pytest.fixture
def kinds(root: Path) -> Path:
    """A source root holding the work-kind document and each body it routes to."""
    written(root, "work-kind.md", WORK_KIND)
    for name in ("body", "epic-body", "task-body"):
        written(root, f"{name}.md", DECLARED + f"# {name.title()}\n\nText.\n")
    return root


def unresolved_of(run: Run) -> dict[str, Any]:
    """The one diagnostic a run refused for its alternatives carries."""
    assert run.status == USAGE_FAILURE, run.stderr
    assert run.bundles == {}
    [diagnostic] = run.diagnostics()
    assert diagnostic["code"] == ALTERNATIVE_UNRESOLVED
    assert diagnostic["source"] == "work-kind.md"
    assert diagnostic["message"] == (
        "missing alternative for choice group "
        "(Epic: Lists its tasks.; Task: One pull request.)"
    )
    return diagnostic


@pytest.mark.parametrize("title", [' "checks"'])
def test_a_document_with_no_alternative_in_force_is_refused(
    kinds: Path, title: str
) -> None:
    """An absent pick and an unknown name meet one diagnostic."""
    written(
        kinds,
        "guide.md",
        DECLARED + f"# Guide\n\n## Plan\n\nPopulate [the body](work-kind.md{title}).\n",
    )
    unresolved_of(invoke("-d", "json", "guide.md", cwd=kinds))


def test_a_reached_document_needs_its_alternative_in_the_link_title(
    kinds: Path,
) -> None:
    written(
        kinds,
        "guide.md",
        DECLARED + "# Guide\n\n## Plan\n\nPopulate [the body](work-kind.md).\n",
    )
    diagnostic = unresolved_of(invoke("-d", "json", "guide.md", cwd=kinds))
    assert diagnostic["remedy"] == (
        "Select one alternative for choice group "
        "(Epic: Lists its tasks.; Task: One pull request.) in the title."
    )
    assert invoke("guide.md", "--pick", "epic", cwd=kinds).status == USAGE_FAILURE
    written(
        kinds,
        "guide.md",
        DECLARED + '# Guide\n\n## Plan\n\nPopulate [the body](work-kind.md "epic").\n',
    )
    run = invoke("guide.md", cwd=kinds)
    assert run.status == SUCCESS, run.stderr
    assert "# Epic-Body" in run.bundle


ROUTED_BRIEF = (
    '---\nprosiform:\n  default:\n    brief: "#given"\n'
    "  Task:\n    choice: One task.\n    subst: {pairs: [{body.md: task-body.md}]}\n"
    "  Epic:\n    choice: Many tasks.\n"
    "    subst: {pairs: [{body.md: epic-body.md}]}\n---\n"
    "# Stage\n\n## Given\n\nRead [the body](body.md#body).\n\n"
    "## Steps\n\n1. Do the work.\n\n"
    "## Notes\n\nSee [the body](body.md#body).\n"
)
BRIEF_REMEDY = (
    "Make the brief independent of the open choice group; "
    "declare it in default or an ordinary preset."
)
COPY_REMEDY = (
    "Select one alternative for choice group "
    "(Task: One task.; Epic: Many tasks.) in the title."
)


@pytest.mark.parametrize(
    ("links", "reference", "remedy"),
    [
        (['[⇉ Stage](stage.md "?")'], "stage.md#given", BRIEF_REMEDY),
        (["[⇉ Stage](stage.md#given)"], "stage.md#given", COPY_REMEDY),
        (
            ["[↳ Steps](stage.md#steps)", '[⇉ Stage](stage.md "?")'],
            "stage.md#given",
            BRIEF_REMEDY,
        ),
        (
            ["[↳ Steps](stage.md#steps)", "[↳ Notes](stage.md#notes)"],
            "stage.md#notes",
            COPY_REMEDY,
        ),
    ],
)
def test_a_copy_an_alternative_routes_is_remedied_at_the_link_placing_it(
    tmp_path: Path, links: list[str], reference: str, remedy: str
) -> None:
    """The failure names a link whose own copy is routed, a picking brief first.

    A picking dispatch's brief bundles under no pick, so its remedy names
    the brief; any other copy's names the alternative in its link's title.
    """
    written(tmp_path, "stage.md", ROUTED_BRIEF)
    for name in ("body.md", "task-body.md", "epic-body.md"):
        written(tmp_path, name, DECLARED + "# Bodies\n\n## Body\n\nA body.\n")
    steps = "".join(f"{number}. {link}\n" for number, link in enumerate(links, 1))
    written(tmp_path, "guide.md", DECLARED + f"# Guide\n\n## Plan\n\n{steps}")
    run = invoke("-d", "json", "guide.md", cwd=tmp_path)
    assert run.status == USAGE_FAILURE, run.stderr
    [diagnostic] = run.diagnostics()
    assert diagnostic["code"] == ALTERNATIVE_UNRESOLVED
    assert diagnostic["reference"] == reference
    assert diagnostic["remedy"] == remedy


def test_a_picking_dispatch_s_brief_fails_at_the_picking_dispatch(
    tmp_path: Path,
) -> None:
    """A plain dispatch of the same tags written first shares the copy alone."""
    written(tmp_path, "stage.md", ROUTED_BRIEF)
    for name in ("body.md", "task-body.md", "epic-body.md"):
        written(tmp_path, name, DECLARED + "# Bodies\n\n## Body\n\nA body.\n")
    written(
        tmp_path,
        "guide.md",
        DECLARED + "# Guide\n\n## Plan\n\n"
        '1. [⇉ Stage](stage.md#steps)\n2. [⇉ Stage](stage.md "?")\n',
    )
    run = invoke("-d", "json", "guide.md", cwd=tmp_path)
    assert run.status == USAGE_FAILURE, run.stderr
    [diagnostic] = run.diagnostics()
    assert diagnostic["reference"] == "stage.md#given"
    assert diagnostic["remedy"] == BRIEF_REMEDY
    assert diagnostic["location"] == {"file": "guide.md", "line": 9, "column": 1}


def test_a_default_pair_an_alternative_agrees_with_routes_in_a_copy(
    tmp_path: Path,
) -> None:
    """An agreeing `default` pair routes, so the composed link raises nothing."""
    written(
        tmp_path,
        "stage.md",
        "---\nprosiform:\n  default:\n    subst: {pairs: [{body.md: alpha-body.md}]}\n"
        "  alpha:\n    choice: Alpha.\n    subst: {pairs: [{body.md: alpha-body.md}]}\n"
        "  beta:\n    choice: Beta.\n"
        "    subst: {pairs: [{body.md: beta-body.md}]}\n---\n"
        "# Stage\n\n## Given\n\nRead [the body](body.md#body).\n",
    )
    for name in ("body.md", "alpha-body.md", "beta-body.md"):
        written(tmp_path, name, DECLARED + "# Bodies\n\n## Body\n\nA body.\n")
    written(
        tmp_path,
        "guide.md",
        DECLARED + '# Guide\n\n## Plan\n\n[↳ Given](stage.md#given "alpha")\n',
    )
    run = invoke("-d", "json", "guide.md", cwd=tmp_path)
    assert run.status == SUCCESS, run.stderr
    assert "A body." in run.bundle
    assert run.diagnostics() == []


def test_an_entry_picking_one_alternative_bundles_its_route(kinds: Path) -> None:
    run = invoke("-d", "json", '[Body](work-kind.md "task")', cwd=kinds)
    assert run.status == SUCCESS, run.stderr
    assert "# Task-Body" in run.bundle
    assert unused_presets_of(run) == [
        (
            "work-kind.md",
            "the preset 'Checks' of 'work-kind.md' is selected by no reference "
            "the run bundled, so it governs nothing",
        )
    ]


LINK_GUIDE = (
    "---\nprosiform:\n  Checks:\n    group: {reviews: 1}\n---\n"
    "# Guide\n\n## Plan\n\nEvery step.\n\n## Other\n\nOther text.\n"
)
"""A document whose `Checks` preset places it under a group of its own."""


@pytest.mark.parametrize(
    "link",
    [
        '[⇉¬ Plan](guide.md#plan "Checks, unknown")',
        'click Plan "guide.md#plan" "checks"',
        'click Plan href "guide.md#plan" "checks" _blank',
    ],
)
def test_a_link_entry_bundles_its_destination_whatever_marks_open_it(
    root: Path, link: str
) -> None:
    """Operator marks direct the agent, so the entry reads none of them."""
    written(root, "guide.md", LINK_GUIDE)
    plain = invoke('[Plan](guide.md#plan "checks")', cwd=root)
    run = invoke(link, cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert run.bundles == plain.bundles
    assert "# Reviews" in run.bundle
    assert "Every step." in run.bundle
    assert "Other text." not in run.bundle


@pytest.mark.parametrize("indent", ["    ", "\t"])
def test_an_indented_link_entry_bundles_as_its_link(root: Path, indent: str) -> None:
    """Whitespace around an entry is no Markdown code block."""
    written(root, "guide.md", LINK_GUIDE)
    plain = invoke('[Plan](guide.md#plan "checks")', cwd=root)
    run = invoke(f'{indent}[Plan](guide.md#plan "checks")', cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert run.bundles == plain.bundles


@pytest.mark.parametrize(
    "entry_text",
    ["[Plan](guide.md#plan)", 'click Plan "guide.md#plan"'],
)
def test_an_entry_carrying_no_title_selects_no_named_preset(
    root: Path, entry_text: str
) -> None:
    written(root, "guide.md", LINK_GUIDE)
    run = invoke(entry_text, cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert "# Reviews" not in run.bundle
    assert "Every step." in run.bundle


@pytest.mark.parametrize(
    ("title", "refused"),
    [
        ("⇉ fast", True),
        ("checks, ¬", True),
        ("checks,\n⇉ fast", True),
        ("\u00a0⇉ fast", True),
        ("with ↳ Given", False),
        ("⇉Fast", False),
    ],
)
def test_a_local_link_title_tag_stating_operator_marks_is_refused(
    root: Path, title: str, refused: bool
) -> None:
    """A run publishes a deferral's title, which its entry then reads."""
    written(root, "kind.md", DECLARED + "# Kind\n\nKinds.\n")
    written(
        root,
        "guide.md",
        DECLARED + f'# Guide\n\nSee [¬ Kind](kind.md "{title}") and '
        '[the site](https://example.com "⇉").\n',
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    if not refused:
        assert run.status == SUCCESS, run.stderr
        return
    assert run.status == INPUT_FAILURE
    assert run.bundles == {}
    [reported] = run.diagnostics()
    assert reported["code"] == UNSUPPORTED_CONSTRUCT
    assert reported["source"] == "guide.md:6"
    assert reported["reference"] == "kind.md"


@pytest.mark.parametrize(
    "link",
    [
        'click Plan "guide.md#plan" "⇉"',
        'click Plan "guide.md#plan" "¬ ?"',
        'link Plan "guide.md#plan" "checks, ↳"',
        '[Plan](guide.md#plan "⇉ checks")',
    ],
)
def test_a_link_entry_whose_title_states_operator_marks_is_invalid_usage(
    root: Path, link: str
) -> None:
    """A run would publish the tag in its deferring diagram links' tooltips."""
    written(root, "guide.md", LINK_GUIDE)
    run = invoke(link, cwd=root)
    assert run.status == USAGE_FAILURE
    assert "states operator marks" in run.stderr
    assert run.bundles == {}


@pytest.mark.parametrize(
    ("link", "body"),
    [
        ('click Body "work-kind.md" "?"', "Task-Body"),
        ('link Body "work-kind.md" "? , checks"', "Task-Body"),
    ],
)
def test_a_first_run_pick_bundles_the_named_alternative(
    kinds: Path, link: str, body: str
) -> None:
    run = invoke(link, "--pick", "Task", cwd=kinds)
    assert run.status == SUCCESS, run.stderr
    assert f"# {body}" in run.bundle


def test_entry_choices_exclude_an_alternative_conflicting_with_a_fixed_preset(
    root: Path,
) -> None:
    written(
        root,
        "entry.md",
        """---
prosiform:
  fixed:
    subst: {pairs: [{body.md: shared.md}]}
  alpha:
    choice: {group: profile, states: Use alpha.}
    subst: {pairs: [{body.md: alpha.md}]}
  beta:
    choice: {group: profile, states: Use beta.}
    subst: {pairs: [{body.md: shared.md}]}
---
# Entry

Follow [Body](body.md).
""",
    )
    written(root, "shared.md", DECLARED + "# Shared\n")
    entry = '[Entry](entry.md "fixed")'
    prompt = invoke("-d", "json", entry, cwd=root)
    assert prompt.status == PICKS_REQUIRED, prompt.stderr
    [diagnostic] = prompt.diagnostics()
    assert diagnostic["presets"]["groups"] == [
        {"name": "profile", "alternatives": [{"name": "beta", "choice": "Use beta."}]}
    ]
    run = invoke(entry, "--pick", "beta", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert "# Shared" in run.bundle


@pytest.mark.parametrize("bounded", [False, True])
def test_entry_choices_distinguish_rejected_and_unchecked_routes(
    root: Path, monkeypatch: pytest.MonkeyPatch, bounded: bool
) -> None:
    if bounded:
        monkeypatch.setattr("prosiform.cli.CHOICE_TRIAL_LIMIT", 1)
    written(
        root,
        "entry.md",
        """---
prosiform:
  alpha:
    choice: {group: profile, states: Use alpha.}
    subst: {pairs: [{body.md: alpha.md}]}
  beta:
    choice: {group: profile, states: Use beta.}
    subst: {pairs: [{body.md: absent.md}]}
---
# Entry

Follow [¬ Body](body.md).
""",
    )
    written(root, "alpha.md", DECLARED + "# Alpha\n")
    prompt = invoke("-d", "json", "entry.md", cwd=root)
    assert prompt.status == PICKS_REQUIRED, prompt.stderr
    [diagnostic] = prompt.diagnostics()
    [group] = diagnostic["presets"]["groups"]
    assert group["name"] == (None if bounded else "profile")
    alternatives = [{"name": "alpha", "choice": "Use alpha."}]
    if bounded:
        alternatives.append(
            {"name": "beta", "choice": "Use beta. Completion unchecked."}
        )
    assert group["alternatives"] == alternatives


def test_a_next_pick_can_start_either_of_two_routes(root: Path) -> None:
    source = (
        Path(__file__).resolve().parents[2]
        / "fixtures/choice-groups/a-next-pick-can-start-either-of-two-routes/source"
    )
    shutil.copytree(source, root, dirs_exist_ok=True)
    prompt = invoke("-d", "json", "entry.md", cwd=root)
    assert prompt.status == PICKS_REQUIRED, prompt.stderr
    [diagnostic] = prompt.diagnostics()
    assert diagnostic["required_groups"] == [None]
    [group] = diagnostic["presets"]["groups"]
    assert [option["name"] for option in group["alternatives"]] == ["a", "b"]
    for pick in ("a", "b"):
        run = invoke("entry.md", "--pick", pick, cwd=root)
        assert run.status == SUCCESS, run.stderr


def test_a_menu_excludes_a_profile_with_an_unmapped_generated_dispatch(
    root: Path,
) -> None:
    source = (
        Path(__file__).resolve().parents[2]
        / "fixtures/choice-groups/a-generated-phase-can-block-every-entry-choice/source"
    )
    shutil.copytree(source, root, dirs_exist_ok=True)
    entry = root / "entry.md"
    entry.write_text(
        entry.read_text().replace(
            "  alpha:\n", "  alpha:\n    levels: {deep: alpha-model}\n"
        )
    )
    prompt = invoke("-d", "json", "entry.md", cwd=root)
    assert prompt.status == PICKS_REQUIRED, prompt.stderr
    [diagnostic] = prompt.diagnostics()
    [group] = diagnostic["presets"]["groups"]
    assert [option["name"] for option in group["alternatives"]] == ["alpha"]


def test_independent_entry_choices_need_only_one_trial(
    root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("prosiform.cli.CHOICE_TRIAL_LIMIT", 1)
    axes = [f"axis{number}" for number in range(9)]
    choices = "".join(
        f"  {axis}-{name}:\n"
        f"    choice: {{group: {axis}, states: Use {name}.}}\n"
        "    subst: {scope: run, pairs: []}\n"
        for axis in axes
        for name in ("a", "b")
    )
    written(root, "entry.md", f"---\nprosiform:\n{choices}---\n# Entry\n")
    prompt = invoke("-d", "json", "--budget", "targets=1", "entry.md", cwd=root)
    assert prompt.status == PICKS_REQUIRED, prompt.stderr
    [diagnostic] = prompt.diagnostics()
    assert diagnostic["required_groups"] == axes
    for axis, group in zip(axes, diagnostic["presets"]["groups"], strict=True):
        assert [option["name"] for option in group["alternatives"]] == [
            f"{axis}-a",
            f"{axis}-b",
        ]


@pytest.mark.parametrize("pick", ["bogus", "checks"])
def test_a_pick_naming_no_alternative_is_invalid_usage(kinds: Path, pick: str) -> None:
    """The entry still carries `?`, so the rerun names another pick."""
    link = '[¬ Body](work-kind.md "?")'
    refused = invoke("-d", "json", link, "--pick", pick, cwd=kinds)
    assert refused.status == USAGE_FAILURE
    assert refused.bundles == {}
    [diagnostic] = refused.diagnostics()
    assert diagnostic["code"] == INVALID_USAGE
    assert diagnostic["message"].startswith(f"invalid pick {pick!r}:")
    assert "one --pick" in diagnostic["remedy"]
    assert "Epic: Lists its tasks.; Task: One pull request." in diagnostic["remedy"]
    run = invoke(link, "--pick", "epic", cwd=kinds)
    assert run.status == SUCCESS, run.stderr


def test_a_pick_from_the_first_response_bundles_the_named_alternative(
    kinds: Path,
) -> None:
    link = '[¬ Body](work-kind.md "?")'
    prompt = invoke("-d", "json", "--ledger", link, cwd=kinds)
    assert prompt.status == PICKS_REQUIRED
    assert prompt.bundles == {} and prompt.stdout == ""
    [diagnostic] = prompt.diagnostics()
    assert diagnostic == {
        "severity": INFO,
        "code": CHOICE_REQUIRED,
        "message": "Give one --pick per required group.",
        "source": "work-kind.md",
        "required_groups": [None],
        "presets": {
            "groups": [
                {
                    "name": None,
                    "alternatives": [
                        {"name": "Epic", "choice": "Lists its tasks."},
                        {"name": "Task", "choice": "One pull request."},
                    ],
                }
            ],
            "presets": ["Checks"],
        },
    }
    listing = invoke("--presets=work-kind.md", cwd=kinds)
    assert json.loads(listing.stdout) == diagnostic["presets"]
    pick = diagnostic["presets"]["groups"][0]["alternatives"][0]["name"]
    run = invoke(link, "--pick", pick, cwd=kinds)
    assert run.status == SUCCESS, run.stderr
    assert "# Epic-Body" in run.bundle


@pytest.mark.parametrize(
    "arguments",
    [
        ('click Body "work-kind.md" "epic"', "--pick", "task"),
    ],
)
def test_a_stray_or_repeated_pick_is_invalid_usage(
    kinds: Path, arguments: tuple[str, ...]
) -> None:
    run = invoke("-d", "json", *arguments, cwd=kinds)
    assert run.status == USAGE_FAILURE
    assert run.bundles == {}
    assert [one["code"] for one in run.diagnostics()] == [INVALID_USAGE]


@pytest.mark.parametrize(
    "entry_text",
    [
        "[Plan](guide.md#plan).",
        "[Plan](guide.md#plan) trailing",
        'Defer [the plan](guide.md#plan "checks").',
        'click Plan "guide.md#plan"; click Other "guide.md#other"',
        "# [Plan](guide.md#plan)",
        '###### [Plan](guide.md#plan "checks")',
        "[Plan](guide.md#plan)\n---",
        "[" * 200 + "Plan" + "]" * 200 + "(guide.md#plan)",
    ],
)
def test_a_text_written_as_a_link_but_not_one_link_is_invalid_usage(
    root: Path, entry_text: str
) -> None:
    written(root, "guide.md", LINK_GUIDE)
    run = invoke("-d", "json", entry_text, cwd=root)
    assert run.status == USAGE_FAILURE
    assert [one["code"] for one in run.diagnostics()] == [INVALID_USAGE]


def test_a_pick_without_a_title_beside_it_is_one_in_force(kinds: Path) -> None:
    """A reference picking nothing adds nothing to another reference's pick."""
    written(
        kinds,
        "guide.md",
        DECLARED
        + (
            '# Guide\n\n## Plan\n\nPopulate [the body](work-kind.md "epic").\n\n'
            "## Deliver\n\nPopulate [the body](work-kind.md).\n"
        ),
    )
    run = invoke("-d", "json", "guide.md", cwd=kinds)
    assert run.status == SUCCESS, run.stderr
    assert "# Epic-Body" in run.bundle


def test_a_dispatched_bundle_counts_the_references_within_it(kinds: Path) -> None:
    """Each bundle picks its own alternative, and neither pick is unused."""
    written(
        kinds,
        "guide.md",
        DECLARED
        + (
            '# Guide\n\n## Plan\n\nPopulate [the body](work-kind.md "epic").\n\n'
            '## Deliver\n\nHand [⇉ the task](work-kind.md "task") off.\n'
        ),
    )
    run = invoke("-d", "json", "guide.md", cwd=kinds)
    assert run.status == SUCCESS, run.stderr
    assert len(run.bundles) == 2
    assert [name for _, name in unused_presets_of(run)] == [
        "the preset 'Checks' of 'work-kind.md' is selected by no reference "
        "the run bundled, so it governs nothing"
    ]


POPULATE = "\n## Populate\n\nFill each field.\n"
"""A section of the work-kind document a directive composes."""


def refused_link(run: Run) -> dict[str, Any]:
    """The one source refusal a run published nothing for."""
    assert run.status == INPUT_FAILURE, run.stderr
    assert run.bundles == {}
    [diagnostic] = run.diagnostics()
    assert diagnostic["code"] == UNSUPPORTED_CONSTRUCT
    assert diagnostic["source"] == "guide.md:8"
    return diagnostic


@pytest.mark.parametrize(
    ("link", "destination", "title"),
    [
        ("¬ the body", "work-kind.md", "checks, ?"),
        ("¬↳ the body", "work-kind.md#populate", "?"),
    ],
)
def test_a_deferral_publishes_its_pick_token_as_authored(
    kinds: Path, link: str, destination: str, title: str
) -> None:
    written(
        kinds,
        "work-kind.md",
        WORK_KIND + POPULATE + "\nRead [the body](body.md).\n",
    )
    written(
        kinds,
        "guide.md",
        DECLARED
        + f'# Guide\n\n## Plan\n\nPopulate [{link}]({destination} "{title}").\n',
    )
    run = invoke("-d", "json", "guide.md", cwd=kinds)
    assert run.status == SUCCESS, run.stderr
    assert f'({FROM_BUNDLE}{destination} "{title}")' in run.bundle


def test_a_link_to_a_silent_document_keeps_the_pick_token_as_text(
    root: Path,
) -> None:
    """A citation bundles nothing, so its title is the author's text."""
    written(root, "notes.md", "# Notes\n\nText.\n")
    written(root, "guide.md", DECLARED + '# Guide\n\nSee [the notes](notes.md "?").\n')
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert '(notes.md "?")' in run.bundle


@pytest.mark.parametrize(
    ("title", "code", "status", "message"),
    [
        ("", ALTERNATIVE_UNRESOLVED, USAGE_FAILURE, "missing alternative"),
        (' "checks"', ALTERNATIVE_UNRESOLVED, USAGE_FAILURE, "missing alternative"),
        (
            ' "epic, task"',
            ALTERNATIVE_UNRESOLVED,
            USAGE_FAILURE,
            "several alternatives",
        ),
        (
            ' "epic, ?"',
            UNSUPPORTED_CONSTRUCT,
            INPUT_FAILURE,
            "bare ? has no unresolved",
        ),
    ],
)
def test_a_deferral_stating_no_usable_group_choice_is_refused(
    kinds: Path, title: str, code: str, status: int, message: str
) -> None:
    written(
        kinds,
        "guide.md",
        DECLARED
        + f"# Guide\n\n## Plan\n\nPopulate [¬ the body](work-kind.md{title}).\n",
    )
    run = invoke("-d", "json", "guide.md", cwd=kinds)
    assert run.status == status, run.stderr
    assert run.bundles == {}
    [diagnostic] = run.diagnostics()
    assert diagnostic["code"] == code
    assert diagnostic["reference"] == "work-kind.md"
    assert diagnostic["resolved"] == "work-kind.md"
    assert diagnostic["message"].startswith(message)
    assert diagnostic["location"] == {"file": "guide.md", "line": 8, "column": 1}


@pytest.mark.parametrize("title", [' "checks"'])
@pytest.mark.parametrize("link", ["¬ the fields", "¬↳ the fields"])
def test_a_deferral_naming_no_alternative_to_unrouted_content_publishes(
    kinds: Path, link: str, title: str
) -> None:
    """Populate writes no link the alternatives route, so the later run needs none."""
    written(kinds, "work-kind.md", WORK_KIND + POPULATE)
    written(
        kinds,
        "guide.md",
        DECLARED + f"# Guide\n\n## Plan\n\n[{link}](work-kind.md#populate{title})\n",
    )
    run = invoke("-d", "json", "guide.md", cwd=kinds)
    assert run.status == SUCCESS, run.stderr
    assert f"({FROM_BUNDLE}work-kind.md#populate{title})" in run.bundle


def test_an_entry_title_naming_the_targets_alternative_is_no_deferrals_pick(
    kinds: Path,
) -> None:
    """The published deferral leaves out a run name naming its target's alternative."""
    written(
        kinds,
        "guide.md",
        DECLARED + "# Guide\n\n## Plan\n\nPopulate [¬ the body](work-kind.md).\n",
    )
    diagnostic = unresolved_of(
        invoke("-d", "json", '[Guide](guide.md "epic")', cwd=kinds)
    )
    assert "missing alternative" in diagnostic["message"]


def test_a_deferral_whose_later_run_fails_otherwise_needs_no_pick(
    kinds: Path,
) -> None:
    """The later run fails whatever the deferral picks, so it reports the defect."""
    written(
        kinds,
        "work-kind.md",
        WORK_KIND + "\n## Populate\n\nFill [each field](#nowhere).\n",
    )
    written(
        kinds,
        "guide.md",
        DECLARED + "# Guide\n\n## Plan\n\n[¬ the fields](work-kind.md#populate)\n",
    )
    run = invoke("-d", "json", "guide.md", cwd=kinds)
    assert run.status == SUCCESS, run.stderr
    assert f"({FROM_BUNDLE}work-kind.md#populate)" in run.bundle


def test_a_deferral_whose_later_run_fails_for_want_of_a_pick_is_refused(
    kinds: Path,
) -> None:
    """Unpicked, the later run reads the unrouted body, and a pick routes past it."""
    written(kinds, "body.md", DECLARED + "# Body\n\nSee [nothing](#nowhere).\n")
    written(
        kinds,
        "guide.md",
        DECLARED + "# Guide\n\n## Plan\n\nPopulate [¬ the body](work-kind.md).\n",
    )
    diagnostic = unresolved_of(invoke("-d", "json", "guide.md", cwd=kinds))
    assert "missing alternative" in diagnostic["message"]


@pytest.mark.parametrize("title", ["Checks,?"])
def test_a_dispatch_carrying_the_pick_token_lists_a_bundle_for_each_alternative(
    kinds: Path, title: str
) -> None:
    written(
        kinds,
        "guide.md",
        DECLARED
        + f'# Guide\n\n## Plan\n\nPopulate [⇉ the body](work-kind.md "{title}").\n',
    )
    run = invoke("-d", "json", "guide.md", cwd=kinds)
    assert run.status == SUCCESS, run.stderr
    fixed = frozenset({"Checks"}) if "checks" in title.casefold() else frozenset()
    epic, task = (
        bundle_file(BundleSelection("work-kind.md", None, fixed | {kind}))
        for kind in ("Epic", "Task")
    )
    assert epic in run.bundles and task in run.bundles
    assert "# Epic-Body" in run.bundles[epic]
    assert "# Task-Body" in run.bundles[task]
    assert (
        f'Populate [the body](#the-body "{title}").\n\n'
        f"### the body\n\n"
        f"[⇉ the body]({quote(epic, safe='')}) — Lists its tasks.\n"
        f"[⇉ the body]({quote(task, safe='')}) — One pull request.\n"
    ) in run.bundle


def test_a_dispatch_naming_an_alternative_beside_the_pick_token_is_refused(
    kinds: Path,
) -> None:
    written(
        kinds,
        "guide.md",
        DECLARED
        + '# Guide\n\n## Plan\n\nPopulate [⇉ the body](work-kind.md "epic, ?").\n',
    )
    diagnostic = refused_link(invoke("-d", "json", "guide.md", cwd=kinds))
    assert diagnostic["message"] == "bare ? has no unresolved relevant choice group"


def test_a_dispatch_carrying_the_pick_token_to_no_alternatives_is_refused(
    kinds: Path,
) -> None:
    written(
        kinds,
        "guide.md",
        DECLARED + '# Guide\n\n## Plan\n\nPopulate [⇉ the body](body.md "?").\n',
    )
    diagnostic = refused_link(invoke("-d", "json", "guide.md", cwd=kinds))
    assert diagnostic["message"] == "bare ? has no unresolved relevant choice group"


def test_a_pick_token_on_a_deferral_to_no_alternatives_is_refused(
    kinds: Path,
) -> None:
    written(
        kinds,
        "guide.md",
        DECLARED + '# Guide\n\n## Plan\n\nPopulate [¬ the body](body.md "?").\n',
    )
    diagnostic = refused_link(invoke("-d", "json", "guide.md", cwd=kinds))
    assert diagnostic["message"] == "bare ? has no unresolved relevant choice group"


TWO_SECTIONS = DECLARED + (
    "# Guide\n\n## Checks\n\n"
    'Review [the rules](rules.md "checks").\n\n## Draft\n\n'
    'Draft [the rules](rules.md "draft").\n'
)


def test_a_document_a_later_round_reaches_again_takes_that_selection(
    root: Path,
) -> None:
    """A link in a document the traversal discovers later still selects."""
    written(
        root,
        "guide.md",
        DECLARED
        + (
            "# Guide\n\n## Checks\n\n"
            'Review [the rules](rules.md "checks").\n\n## Other\n\n'
            "Read [the notes](notes.md).\n"
        ),
    )
    written(
        root,
        "notes.md",
        DECLARED + '# Notes\n\n## Draft\n\nDraft [the rules](rules.md "draft").\n',
    )
    written(
        root,
        "rules.md",
        presets(("Checks", ("reviews", 1)), ("Draft", ("drafts", 1)))
        + "# Rules\n\nAll.\n",
    )
    run = invoke("guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert "## Reviews\n\n### Rules\n\nAll." in run.bundle
    assert "## Drafts\n\n### Rules\n\nAll." in run.bundle


def test_two_sections_selecting_two_depths_for_one_group_conflict(
    root: Path,
) -> None:
    """Each reference's selection is in force, so two depths for one group meet."""
    written(root, "guide.md", TWO_SECTIONS)
    written(
        root,
        "rules.md",
        presets(("Checks", ("reviews", 1)), ("Draft", ("reviews", 2)))
        + "# Rules\n\nAll.\n",
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    [diagnostic] = run.diagnostics()
    assert diagnostic["code"] == GROUP_CONFLICT


def test_a_reference_selecting_again_counts_no_target(root: Path) -> None:
    """The second section reaches a target the run carries, so `targets=2` holds."""
    written(root, "guide.md", TWO_SECTIONS)
    written(
        root,
        "rules.md",
        presets(("Checks", ("reviews", 1)), ("Draft", ("drafts", 1)))
        + "# Rules\n\nAll.\n",
    )
    run = invoke("--budget", "targets=2", "guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert "## Drafts\n\n### Rules\n\nAll." in run.bundle


def presets(*declared: tuple[str, tuple[str, int]]) -> str:
    """One source's conversion metadata declaring each preset with its pair."""
    lines = ["---", "prosiform:"]
    for name, (group, depth) in declared:
        lines += [
            f"  {json.dumps(name)}:",
            f"    group: {{{json.dumps(group)}: {depth}}}",
        ]
    return "\n".join([*lines, "---", ""])


def membership(preset: str, group: str, depth: int) -> Membership:
    """One `group` pair a named preset states."""
    at = Location("rules.md", 1, 1)
    return Membership(preset, group, depth, at, at)


def test_a_selected_preset_pair_holds_over_default() -> None:
    declared = Conversion(
        True,
        (
            Preset("default", membership("default", "modes", 1)),
            Preset("Checks", membership("Checks", "reviews", 2)),
            Preset("Draft"),
        ),
    )
    assert pair(declared, frozenset({"checks"})) == membership("Checks", "reviews", 2)
    assert pair(declared, frozenset({"draft"})) == membership("default", "modes", 1)
    assert pair(declared, frozenset({"other"})) == membership("default", "modes", 1)
    assert pair(Conversion(True, (Preset("Draft"),)), frozenset({"draft"})) is None


def test_a_reference_in_a_preamble_selects_no_preset(root: Path) -> None:
    written(root, "guide.md", DECLARED + "Follow [the rules](rules.md).\n")
    written(root, "rules.md", presets(("Checks", ("reviews", 1))) + "# Rules\n\nAll.\n")
    run = invoke("guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert "# Reviews" not in run.bundle
    assert "# Rules\n\nAll.\n" in run.bundle


@pytest.mark.parametrize(
    ("between", "selected"),
    [
        ("### Detail\n\n", True),
        ("> ### Quoted\n\n", True),
    ],
)
def test_a_tagged_reference_selects_independently_of_heading_nesting(
    root: Path, between: str, selected: bool
) -> None:
    """Occurrence tags select independently of the heading arrangement."""
    written(
        root,
        "guide.md",
        DECLARED
        + "# Guide\n\n## Checks\n\n"
        + between
        + 'Follow [the rules](rules.md "checks").\n',
    )
    written(root, "rules.md", presets(("Checks", ("reviews", 1))) + "# Rules\n\nAll.\n")
    run = invoke("guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert ("## Reviews\n\n### Rules" in run.bundle) is selected


def test_a_depth_disagreement_names_the_selected_preset(root: Path) -> None:
    written(
        root,
        "guide.md",
        DECLARED
        + (
            "# Guide\n\n## Checks\n\n"
            'Read [a](a.md "checks") and [rules](rules.md "checks").'
            "\n"
        ),
    )
    written(root, "a.md", conversion("reviews", 2) + "# A\n")
    written(
        root,
        "rules.md",
        presets(("default", ("modes", 1)), ("Checks", ("reviews", 1))) + "# Rules\n",
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    [diagnostic] = run.diagnostics()
    assert diagnostic["code"] == GROUP_CONFLICT
    assert "prosiform.default.group for group 'reviews' is 2" in (diagnostic["message"])
    assert diagnostic["related"][0]["message"] == (
        "prosiform.Checks.group for group 'reviews' is 1"
    )
    assert diagnostic["related"][0]["file"] == "rules.md"


def test_members_whose_names_coincide_publish_and_warn(root: Path) -> None:
    written(
        root,
        "guide.md",
        DECLARED
        + "# Guide\n\nRead [one](notes/note.md) and [two](notes/note.markdown).\n",
    )
    written(root, "notes/note.md", conversion("notes", 2) + "One.\n")
    written(root, "notes/note.markdown", conversion("notes", 2) + "Two.\n")
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS
    assert run.bundle == (
        f"{opening('Guide')}# Guide\n\nRead [one](#note) and [two](#note-1).\n\n"
        "## Notes\n\n### Note\n\nOne.\n\n### Note\n\nTwo.\n"
    )
    assert run.diagnostics() == [
        {
            "severity": "warning",
            "message": "2 member headings of group 'notes' read 'Note', which a "
            "reader tells apart only by where each stands",
            "code": COINCIDENT_HEADING,
            "remedy": "rename a member so its path distinguishes it in the group",
            "location": {"file": "notes/note.md", "line": 4, "column": 13},
            "related": [
                {
                    "file": "notes/note.markdown",
                    "line": 4,
                    "column": 13,
                    "message": "member heading 'Note'",
                }
            ],
        }
    ]


def test_a_coincidence_reads_as_text(root: Path) -> None:
    written(
        root,
        "guide.md",
        DECLARED + "# Guide\n\nRead [a](a/note.md) and [b](b/note.md).\n",
    )
    written(root, "a/note.md", f"{DECLARED}# Note\n")
    written(root, "b/note.md", f"{DECLARED}# Note\n")
    run = invoke("guide.md", cwd=root)
    assert run.status == SUCCESS
    assert run.stderr == (
        "W_COINCIDENT_HEADING: 2 file headings read 'Note', which a reader "
        "tells apart only by where each stands\n"
        "  remedy: retitle or rename a document so its file heading reads apart\n"
        "  location: a/note.md:4:1\n"
        "  related: b/note.md:4:1: file heading 'Note'\n"
    )


def test_a_structural_ancestor_beyond_the_sixth_level_fails_by_its_own_name(
    root: Path,
) -> None:
    written(
        root,
        "references/alpha.md",
        conversion("references", 1)
        + "# Conventions\n\n## Standards\n\n### Formatting\n\n#### Headings\n\n"
        "##### Levels\n\n###### The Sixth\n\nThe note the sixth level carries.\n",
    )
    written(
        root,
        "references/beta.md",
        conversion("references", 1)
        + "# Conventions\n\n## Standards\n\nWhat this document holds to.\n",
    )
    run = invoke(
        "-d",
        "json",
        linked(root, "references/alpha.md#the-sixth", "references/beta.md#standards"),
        cwd=root,
    )
    assert run.status == INPUT_FAILURE
    assert run.bundle == ""
    reported = run.diagnostics()[0]
    assert reported["code"] == HEADING_DEPTH_OVERFLOW
    assert "'Levels' at level 7" in reported["message"]


def test_a_heading_overflowing_in_a_later_member_names_that_member_s_chain(
    root: Path,
) -> None:
    written(root, "guide.md", DECLARED + "# Guide\n\nRead [a](a.md) and [b](b.md).\n")
    written(root, "a.md", conversion("Notes", 1) + "# A\n\nFirst.\n")
    written(
        root,
        "b.md",
        conversion("Notes", 1)
        + "# B\n\n## C\n\n### D\n\n#### E\n\n##### F\n\n###### G\n\nDeep.\n",
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert run.bundles == {}
    [reported] = run.diagnostics()
    assert reported["code"] == HEADING_DEPTH_OVERFLOW
    assert reported["source"] == "b.md"
    assert reported["chain"] == ["guide.md", "b.md"]


def test_an_empty_fragment_is_a_whole_document_reference(root: Path) -> None:
    written(root, "guide.md", DECLARED + "# Guide\n\nBody.\n")
    assert (
        invoke("guide.md#", cwd=root).bundle == f"{opening('Guide')}# Guide\n\nBody.\n"
    )
    assert invoke("guide.md#", cwd=root).bundle == (invoke("guide.md", cwd=root).bundle)


def test_a_run_folder_is_published_through_one_rename(
    root: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    written(root, "guide.md", DECLARED + "# Guide\n")
    published = tmp_path / "published"
    published.mkdir()
    renamed: list[tuple[str, str]] = []
    rename = os.rename

    def record(source: Any, target: Any) -> None:
        renamed.append((str(source), str(target)))
        rename(source, target)

    monkeypatch.setattr(os, "rename", record)
    assert invoke("-o", str(published), "guide.md", cwd=root).status == (SUCCESS)
    assert [target for _, target in renamed] == [str(published / "guide.bundles")]
    assert [path.name for path in published.iterdir()] == ["guide.bundles"]


def test_a_run_folder_replaces_the_earlier_one_whole(
    root: Path, tmp_path: Path
) -> None:
    written(root, "guide.md", DECLARED + "# Guide\n")
    folder = tmp_path / "published"
    earlier = folder / "guide.bundles"
    earlier.mkdir(parents=True)
    (earlier / "guide.bundle.md").write_text("earlier bytes\n")
    (earlier / "plan.bundle.md").write_text("an earlier run's dispatched bundle\n")
    assert invoke("-o", str(folder), "guide.md", cwd=root).status == SUCCESS
    assert contents(earlier) == {
        "guide.bundle.md": f"{opening('Guide')}# Guide\n".encode()
    }
    assert [path.name for path in folder.iterdir()] == ["guide.bundles"]


def test_a_failed_run_leaves_the_earlier_folder_alone(
    root: Path, tmp_path: Path
) -> None:
    written(root, "guide.md", DECLARED + "# Guide\n\n<div>raw</div>\n")
    earlier = tmp_path / "guide.bundles"
    earlier.mkdir()
    (earlier / "guide.bundle.md").write_text("earlier bytes\n")
    assert invoke("-o", str(tmp_path), "guide.md", cwd=root).status == (INPUT_FAILURE)
    assert contents(earlier) == {"guide.bundle.md": b"earlier bytes\n"}


def outputs(budget: int) -> Limits:
    """Every budget at its default, the output budget at the one supplied."""
    return in_force({OUTPUT_BYTES: budget})


def bundle_set(*texts: str) -> list[Bundle]:
    """One bundle for each text, named in turn and each raising one warning."""
    return [
        Bundle(
            text,
            f"member{at}.bundle.md",
            [Diagnostic(WARNING, f"member {at} warns", code=COINCIDENT_HEADING)],
            f"member{at}.md",
        )
        for at, text in enumerate(texts)
    ]


def contents(folder: Path) -> dict[str, bytes]:
    """Every entry of a folder by name, a directory's bytes taken as empty."""
    return {
        one.name: b"" if one.is_dir() else one.read_bytes() for one in folder.iterdir()
    }


def test_a_set_whose_member_fails_validation_writes_no_bundle(tmp_path: Path) -> None:
    bundles = bundle_set("# One\n", "# Two, over the budget\n", "# Three\n")
    err = StringIO()
    with pytest.raises(Failure) as refused:
        publication(bundles, tmp_path / "run", outputs(16), Reporter(err), False)
    assert refused.value.diagnostic.code == RESOURCE_LIMIT
    assert list(tmp_path.iterdir()) == []
    assert err.getvalue() == ""


def test_a_set_whose_member_cannot_be_written_writes_no_bundle(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    bundles = bundle_set("# One\n", "# Two\n", "# Three\n")
    bundles[2] = Bundle("# Three\n", "absent/member2.bundle.md", [], "member2.md")
    (tmp_path / "run").mkdir()
    (tmp_path / "run" / "earlier.bundle.md").write_text("earlier bytes\n")
    original = Path.open

    def refuse(self: Path, *args: Any, **kwargs: Any) -> Any:
        if self.name == "member2.bundle.md":
            raise PermissionError("publication refused")
        return original(self, *args, **kwargs)

    monkeypatch.setattr(Path, "open", refuse)
    with pytest.raises(Failure) as refused:
        publication(
            bundles, tmp_path / "run", outputs(1024), Reporter(StringIO()), False
        )
    assert refused.value.diagnostic.code == PUBLICATION_FAILED
    assert "member2.bundle.md" in refused.value.diagnostic.message
    assert [path.name for path in tmp_path.iterdir()] == ["run"]
    assert contents(tmp_path / "run") == {"earlier.bundle.md": b"earlier bytes\n"}


@pytest.mark.parametrize("check", [False, True])
def test_two_bundles_deriving_one_name_publish_nothing(
    tmp_path: Path, check: bool
) -> None:
    bundles = bundle_set("# One\n", "# Two\n")
    bundles[1] = Bundle("# Two\n", "member0.bundle.md", [], "member_0.md")
    err = StringIO()
    with pytest.raises(Failure) as refused:
        publication(bundles, tmp_path / "run", outputs(1024), Reporter(err), check)
    assert refused.value.status == PUBLICATION_FAILURE
    assert refused.value.diagnostic.code == PUBLICATION_FAILED
    assert "'member0.md'" in refused.value.diagnostic.message
    assert "'member_0.md'" in refused.value.diagnostic.message
    assert list(tmp_path.iterdir()) == []
    assert err.getvalue() == ""


def test_a_set_is_published_whole_once_every_member_validates(tmp_path: Path) -> None:
    bundles = bundle_set("# One\n", "# Two\n", "# Three\n")
    err = StringIO()
    publication(bundles, tmp_path / "run", outputs(1024), Reporter(err), False)
    assert [path.name for path in tmp_path.iterdir()] == ["run"]
    assert contents(tmp_path / "run") == {
        "member0.bundle.md": b"# One\n",
        "member1.bundle.md": b"# Two\n",
        "member2.bundle.md": b"# Three\n",
    }
    assert err.getvalue().splitlines() == [
        f"{COINCIDENT_HEADING}: member {at} warns" for at in range(3)
    ]


def test_a_validation_only_set_validates_every_member_and_writes_none(
    tmp_path: Path,
) -> None:
    passing = bundle_set("# One\n", "# Two\n", "# Three\n")
    publication(passing, tmp_path / "run", outputs(1024), Reporter(StringIO()), True)
    assert list(tmp_path.iterdir()) == []
    failing = bundle_set("# One\n", "# Two\n", "# Three, over the budget\n")
    with pytest.raises(Failure) as refused:
        publication(failing, tmp_path / "run", outputs(16), Reporter(StringIO()), True)
    assert refused.value.diagnostic.code == RESOURCE_LIMIT
    assert list(tmp_path.iterdir()) == []


def test_a_set_leaves_every_file_it_does_not_produce_as_it_was(tmp_path: Path) -> None:
    (tmp_path / "notes.md").write_text("# Notes\n")
    (tmp_path / "other").mkdir()
    (tmp_path / "other" / "other.bundle.md").write_text("another run's bundle\n")
    (tmp_path / ".run.new.kept").write_text("a hidden file\n")
    before = contents(tmp_path)
    bundles = bundle_set("# One\n", "# Two\n")
    publication(bundles, tmp_path / "run", outputs(1024), Reporter(StringIO()), False)
    after = contents(tmp_path)
    assert {name: after[name] for name in before} == before
    assert sorted(set(after) - set(before)) == ["run"]
    assert contents(tmp_path / "other") == {
        "other.bundle.md": b"another run's bundle\n"
    }


def test_a_run_leaves_every_file_in_its_folder_it_does_not_produce(
    root: Path, tmp_path: Path
) -> None:
    folder = tmp_path / "published"
    folder.mkdir()
    (folder / "notes.md").write_text("# Notes\n")
    (folder / "docs_note.bundle.md").write_text("another run's bundle\n")
    before = contents(folder)
    assert invoke("-o", str(folder), "guide.md", cwd=root).status == SUCCESS
    after = contents(folder)
    assert {name: after[name] for name in before} == before
    assert sorted(set(after) - set(before)) == ["guide.bundles"]


def test_a_refused_swap_restores_the_earlier_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    earlier = tmp_path / "run"
    earlier.mkdir()
    (earlier / "member0.bundle.md").write_text("earlier bytes\n")
    rename = os.rename

    def refuse_new(source: Any, target: Any) -> None:
        if ".new." in str(source):
            raise OSError(13, "Permission denied")
        rename(source, target)

    monkeypatch.setattr(os, "rename", refuse_new)
    bundles = bundle_set("# One\n")
    with pytest.raises(Failure) as refused:
        publication(bundles, earlier, outputs(1024), Reporter(StringIO()), False)
    assert refused.value.status == PUBLICATION_FAILURE
    assert refused.value.diagnostic.code == PUBLICATION_FAILED
    assert [path.name for path in tmp_path.iterdir()] == ["run"]
    assert contents(earlier) == {"member0.bundle.md": b"earlier bytes\n"}


def test_a_refused_swap_that_cannot_restore_names_where_the_earlier_set_is(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    earlier = tmp_path / "run"
    earlier.mkdir()
    (earlier / "member0.bundle.md").write_text("earlier bytes\n")
    rename = os.rename

    def refuse_into_place(source: Any, target: Any) -> None:
        if Path(target) == earlier:
            raise OSError(13, "Permission denied")
        rename(source, target)

    monkeypatch.setattr(os, "rename", refuse_into_place)
    with pytest.raises(Failure) as refused:
        publication(
            bundle_set("# One\n"), earlier, outputs(1024), Reporter(StringIO()), False
        )
    assert refused.value.status == PUBLICATION_FAILURE
    assert refused.value.diagnostic.code == PUBLICATION_FAILED
    [aside] = [path for path in tmp_path.iterdir()]
    assert aside.name.startswith(".pf.old.")
    assert str(aside) in refused.value.diagnostic.message
    assert str(aside) in (refused.value.diagnostic.remedy or "")
    assert contents(aside) == {"member0.bundle.md": b"earlier bytes\n"}


def test_an_earlier_set_that_cannot_be_removed_warns_on_a_published_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    earlier = tmp_path / "run"
    earlier.mkdir()
    (earlier / "member0.bundle.md").write_text("earlier bytes\n")
    remove = shutil.rmtree

    def refuse_aside(path: Any, *arguments: Any, **options: Any) -> None:
        if Path(path).name.startswith(".pf.old."):
            raise OSError(13, "Permission denied")
        remove(path, *arguments, **options)

    monkeypatch.setattr(shutil, "rmtree", refuse_aside)
    err = StringIO()
    publication(bundle_set("# One\n"), earlier, outputs(1024), Reporter(err), False)
    assert contents(earlier) == {"member0.bundle.md": b"# One\n"}
    [aside] = [path for path in tmp_path.iterdir() if path != earlier]
    assert contents(aside) == {"member0.bundle.md": b"earlier bytes\n"}
    [warned] = [line for line in err.getvalue().splitlines() if "earlier set" in line]
    assert warned.startswith(f"{EARLIER_SET_RETAINED}: ")
    assert str(aside) in warned


def test_a_validation_only_run_still_reports_a_bundle_it_cannot_build(
    root: Path,
) -> None:
    written(root, "deep.md", f"{DECLARED}## Lead\n\n###### Deep\n")
    written(
        root, "guide.md", DECLARED + "# Guide\n\nIt needs [the deep one](deep.md).\n"
    )
    run = invoke("-c", "-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert [one["code"] for one in run.diagnostics()] == [HEADING_DEPTH_OVERFLOW]


@pytest.mark.parametrize(
    "written_as",
    ["[\u00ac  the rules](rules.md)", "[\u00ac \tthe rules](rules.md)"],
)
def test_the_blanks_after_the_mark_go_with_it(root: Path, written_as: str) -> None:
    written(root, "guide.md", DECLARED + f"# Guide\n\nSee {written_as}.\n")
    written(root, "rules.md", DECLARED + "# Rules\n\nEvery rule.\n")
    run = invoke("guide.md", cwd=root)
    assert run.status == SUCCESS
    assert f"See [the rules]({FROM_BUNDLE}rules.md)." in run.bundle


@pytest.mark.parametrize(
    ("label", "contains"),
    [
        ("\u00ac\u21c9 Rules", "dispatch mark"),
    ],
    ids=[
        "a deferred dispatch",
    ],
)
def test_a_link_stating_no_one_operation_is_refused_and_publishes_nothing(
    root: Path, label: str, contains: str
) -> None:
    written(
        root,
        "guide.md",
        DECLARED + f"# Guide\n\n## Run\n\nSee [{label}](rules.md#detail).\n",
    )
    written(root, "rules.md", DECLARED + "# Rules\n\n## Detail\n\nEvery rule.\n")
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert run.bundles == {}
    [reported] = run.diagnostics()
    assert reported["code"] == UNSUPPORTED_CONSTRUCT
    assert contains in reported["message"]


def test_an_arrow_label_names_the_link_and_points_at_the_composition_mark(
    root: Path,
) -> None:
    written(
        root,
        "guide.md",
        DECLARED + "# Guide\n\n## Run\n\nSee [\u2192](rules.md#detail).\n",
    )
    written(root, "rules.md", DECLARED + "# Rules\n\n## Detail\n\nEvery rule.\n")
    run = invoke("-d", "json", "guide.md", cwd=root)
    [reported] = run.diagnostics()
    assert reported["reference"] == "\u2192"
    assert reported["source"] == "guide.md:8"
    assert "\u21b3" in reported["remedy"]


def test_a_set_above_the_first_heading_takes_its_level(root: Path) -> None:
    written(
        root,
        "guide.md",
        DECLARED + "Run [\u2afd plan](plan.md) and [\u2afd check](check.md).\n\n"
        "# Guide\n\nBody.\n",
    )
    written(root, "plan.md", DECLARED + "# Plan\n\n1. Go.\n")
    written(root, "check.md", DECLARED + "# Check\n\n1. Go.\n")
    run = invoke("guide.md", cwd=root)
    assert run.status == SUCCESS
    assert run.bundle == (
        f"{opening('Guide')}Run [plan](#\u2afd-dispatch-set) and "
        "[check](#\u2afd-dispatch-set).\n\n"
        f"## \u2afd Dispatch Set\n\n"
        "[\u21c9 plan](plan.bundle.md)\n[\u21c9 check](check.bundle.md)\n\n"
        "# Guide\n\nBody.\n"
    )


def test_a_dispatch_in_a_linked_document_sits_under_its_shifted_section(
    root: Path,
) -> None:
    written(root, "guide.md", DECLARED + "# Guide\n\nSee [the notes](notes.md).\n")
    written(root, "notes.md", DECLARED + "Run [\u21c9 plan](plan.md).\n")
    written(root, "plan.md", DECLARED + "# Plan\n\n1. Go.\n")
    run = invoke("guide.md", cwd=root)
    assert run.status == SUCCESS
    assert run.bundle.endswith("# Notes\n\nRun [\u21c9 plan](plan.bundle.md).\n")


def test_a_picking_dispatch_of_its_own_document_warns_once(root: Path) -> None:
    written(
        root,
        "stage.md",
        "---\nprosiform:\n  epic:\n    choice: An epic.\n    group: {kinds: 1}\n"
        "  task:\n    choice: A task.\n    group: {kinds: 1}\n---\n# Stage\n\n"
        '## Run\n\nThen [⇉ other](#other "?").\n\n## Other\n\nDo it.\n',
    )
    written(root, "guide.md", DECLARED + '# Guide\n\n[⇉ Stage](stage.md#run "epic")\n')
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert [one["code"] for one in run.diagnostics()] == [DISPATCH_SELF]


def test_a_picking_dispatch_in_a_level_six_section_is_refused(kinds: Path) -> None:
    written(
        kinds,
        "guide.md",
        DECLARED + "# Guide\n\n## A\n\n### B\n\n#### C\n\n##### D\n\n###### E\n\n"
        'Run [⇉ the body](work-kind.md "?").\n',
    )
    run = invoke("-d", "json", "guide.md", cwd=kinds)
    assert run.status == INPUT_FAILURE
    assert run.bundles == {}
    [diagnostic] = run.diagnostics()
    assert diagnostic["code"] == HEADING_DEPTH_OVERFLOW


@pytest.mark.parametrize(
    ("link", "heading"),
    [
        ("", "In parallel"),
    ],
)
def test_a_heading_pf_does_not_emit_in_the_bundle_publishes(
    root: Path, link: str, heading: str
) -> None:
    written(
        root, "guide.md", DECLARED + f"# Guide\n\n{link}\n\n## {heading}\n\nText.\n"
    )
    written(root, "plan.md", DECLARED + "# Plan\n\n1. Go.\n")
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS
    assert run.diagnostics() == []
    assert f"## {heading}\n\nText.\n" in run.bundle


def test_an_empty_dispatch_reached_through_a_link_names_the_route(root: Path) -> None:
    written(root, "guide.md", DECLARED + "# Guide\n\nRead [the steps](steps.md).\n")
    written(root, "steps.md", DECLARED + "# Steps\n\nThen [\u21c9 ](plan.md).\n")
    written(root, "plan.md", DECLARED + "# Plan\n\n1. Go.\n")
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert run.bundles == {}
    [diagnostic] = run.diagnostics()
    assert diagnostic["code"] == UNSUPPORTED_CONSTRUCT
    assert diagnostic["reference"] == "\u21c9 "
    assert diagnostic["source"] == "steps.md:6"
    assert diagnostic["chain"] == ["guide.md", "steps.md", "plan.md"]


@pytest.mark.parametrize("mark", ["\u21c9", "\u2afd"])
def test_a_dispatch_in_an_absorbed_title_is_refused(root: Path, mark: str) -> None:
    """A title the file heading absorbs is no section, so it places no sub-section."""
    written(root, "guide.md", DECLARED + "# Guide\n\nRead [the note](note.md).\n")
    written(root, "note.md", DECLARED + f"# Note [{mark} Plan](plan.md)\n\nBody.\n")
    written(root, "plan.md", DECLARED + "# Plan\n\n1. Go.\n")
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert run.bundles == {}
    [diagnostic] = run.diagnostics()
    assert diagnostic["code"] == UNSUPPORTED_CONSTRUCT
    assert diagnostic["reference"] == "plan.md"
    assert diagnostic["source"] == "note.md:4"
    assert diagnostic["chain"] == ["guide.md", "note.md"]
    assert diagnostic["remedy"]


def test_a_dispatch_in_the_entry_s_own_title_still_publishes(root: Path) -> None:
    """The entry's title heads the bundle, so its link publishes in the heading."""
    written(root, "guide.md", DECLARED + "# Guide [\u21c9 Plan](plan.md)\n\nBody.\n")
    written(root, "plan.md", DECLARED + "# Plan\n\n1. Go.\n")
    run = invoke("guide.md", cwd=root)
    assert run.status == SUCCESS
    assert run.diagnostics() == []
    assert run.bundle.startswith(
        f"{opening('Guide \u21c9 Plan')}# Guide [\u21c9 Plan](plan.bundle.md)\n"
    )
    assert run.bundles["plan.bundle.md"] == f"{opening('Plan')}# Plan\n\n1. Go.\n"


def test_a_link_opening_with_two_dispatch_marks_is_refused_where_it_names_nothing(
    root: Path,
) -> None:
    written(
        root,
        "guide.md",
        DECLARED + "# Guide\n\nRead [\u21c9\u2afd a picture](plan.png).\n",
    )
    (root / "plan.png").write_text("Never opened.\n")
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert run.diagnostics()[0]["code"] == UNSUPPORTED_CONSTRUCT


@pytest.mark.parametrize("key", ["dispatch", "dispatched"])
def test_an_unknown_prosiform_key_fails(root: Path, key: str) -> None:
    written(
        root,
        "guide.md",
        f"---\nprosiform:\n  {key}: One rule.\n---\n# Guide\n",
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert run.diagnostics()[0]["code"] == INVALID_CONVERSION_METADATA


@pytest.mark.parametrize(
    "entry,side,clause",
    [
        ('{rules.md: "stub%zz.md"}', "stub%zz.md", "carries the escape '%zz'"),
        ('{rules.md: "stub%2Fx.md"}', "stub%2Fx.md", "decodes to a path separator"),
        ('{"/rules.md": stub.md}', "/rules.md", "names the root-relative path"),
        ('{"C:/rules.md": stub.md}', "C:/rules.md", "names the drive path"),
        ('{"rules\\\\x.md": stub.md}', "rules\\x.md", "with a backslash"),
        (
            '{rules.md: "https://example.com/stub.md"}',
            "https://example.com/stub.md",
            "carries a scheme or an authority, so it names no local document",
        ),
    ],
)
def test_a_subst_side_is_read_by_the_reference_grammar(
    root: Path, entry: str, side: str, clause: str
) -> None:
    written(
        root,
        "guide.md",
        "---\nprosiform:\n  default:\n    subst:\n      pairs:\n"
        f"        - {{a.md: b.md}}\n        - {entry}\n---\n# Guide\n",
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE, run.stderr
    [diagnostic] = run.diagnostics()
    assert diagnostic["code"] == INVALID_CONVERSION_METADATA
    message = diagnostic["message"]
    assert message.startswith(f"prosiform.default.subst.pairs[1] side {side!r} ")
    assert clause in message
    assert diagnostic["location"] == {"file": "guide.md", "line": 7, "column": 11}


def test_a_subst_pair_the_reference_grammar_reads_is_admitted(root: Path) -> None:
    """A side above the working directory, and one quoted for its colon, are read.

    No link of the guide names a key, so each pair is admitted and warns unused.
    """
    written(
        root,
        "guide.md",
        "---\nprosiform:\n  default:\n    subst:\n      pairs:\n"
        "        - {rules.md#Checks: ../stub.md}\n"
        "        - {a%20b.md: ./c.md}\n"
        '        - {"rules.md#Step 1: Setup": stub.md}\n'
        "---\n# Guide\n\nEvery step.\n",
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert [(one["code"], one["source"]) for one in run.diagnostics()] == [
        ("W_SUBST_UNUSED", "rules.md#Checks"),
        ("W_SUBST_UNUSED", "a%20b.md"),
        ("W_SUBST_UNUSED", "rules.md#Step 1: Setup"),
    ]


def routed(root: Path, pairs: str, fragment: str = "") -> None:
    """A work-kind document whose one alternative states the given pairs.

    The guide's link names the document, or its `fragment`, and picks
    the alternative. The guide declares the stub `mock`, which stands
    `stub.md` in for `checklist.md` in a run whose entry's title selects
    it. Every target a pair or a link names declares.
    """
    written(
        root,
        "guide.md",
        "---\nprosiform:\n  mock:\n    stub: The checklist is a stand-in.\n"
        "    subst: {scope: run, pairs: [{checklist.md: stub.md}]}\n---\n"
        f'# Guide\n\nSee [kind](work-kind.md{fragment} "epic").\n',
    )
    written(
        root,
        "work-kind.md",
        "---\nprosiform:\n  epic:\n    choice: Lists its tasks.\n"
        f"    subst: {{pairs: [{pairs}]}}\n"
        + "---\n# Work Kind\n\n## Populate\n\nPopulate [the body](body.md).\n\n"
        "## Review\n\nReview against [the checklist](checklist.md#steps).\n",
    )
    for name in ("body", "epic-body", "checklist", "epic-checklist", "stub"):
        title = name.replace("-", " ").title()
        written(root, f"{name}.md", f"{DECLARED}# {title}\n\n## Steps\n\nEach step.\n")


def test_a_routing_pair_naming_a_section_is_named_by_a_link_to_it(root: Path) -> None:
    routed(
        root,
        '{body.md: epic-body.md}, {"checklist.md#steps": epic-checklist.md}',
        "#populate",
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert run.diagnostics() == []


def test_a_routing_pair_no_link_of_its_document_names_warns_unused(
    root: Path,
) -> None:
    routed(
        root,
        "{body.md: epic-body.md}, {retired.md: epic-body.md}, "
        '{"checklist.md#other": epic-checklist.md}',
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert [(one["code"], one["source"]) for one in run.diagnostics()] == [
        (SUBST_UNUSED, "retired.md"),
        (SUBST_UNUSED, "checklist.md#other"),
    ]
    assert "names no link its document writes" in run.diagnostics()[0]["message"]
    assert "'work-kind.md'" in run.diagnostics()[0]["message"]


def test_a_stand_in_beside_a_routing_pair_still_warns(root: Path) -> None:
    routed(root, "{body.md: epic-body.md}")
    run = invoke("-d", "json", '[Guide](guide.md "mock")', cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert [
        (one["code"], one["source"], one.get("resolved")) for one in run.diagnostics()
    ] == [(SUBST_USED, "checklist.md#steps", "stub.md#steps")]


def test_a_stand_in_no_selected_link_uses_still_warns_unused(root: Path) -> None:
    """A stand-in is weighed against the run's references, not the document's links."""
    routed(root, "{body.md: epic-body.md}", "#populate")
    run = invoke("-d", "json", '[Guide](guide.md "mock")', cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert [(one["code"], one["source"]) for one in run.diagnostics()] == [
        (SUBST_UNUSED, "checklist.md")
    ]


@pytest.mark.parametrize(
    ("key", "identities", "expected"),
    [
        (("rules.md", None), {("rules.md", None)}, True),
        (("rules.md", None), {("rules.md", "steps")}, True),
        (("rules.md", "steps"), {("rules.md", "steps")}, True),
        (("rules.md", "steps"), {("rules.md", None)}, False),
        (("rules.md", "steps"), {("rules.md", "other")}, False),
        (("rules.md", None), {("docs/rules.md", None)}, False),
        (("rules.md", None), set(), False),
    ],
)
def test_a_link_names_a_key_for_its_section_or_its_whole_document(
    key: tuple[str, str | None],
    identities: set[tuple[str, str | None]],
    expected: bool,
) -> None:
    assert names(identities, key) is expected


def test_a_deferred_reference_naming_no_document_fails(root: Path) -> None:
    written(
        root, "guide.md", DECLARED + "# Guide\n\nSee [\u00ac the rules](rules.md).\n"
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert [one["code"] for one in run.diagnostics()] == [TARGET_NOT_FOUND]
    assert "names no document" in run.diagnostics()[0]["message"]
    assert run.bundle == ""


def test_a_heading_a_container_carries_confirms_a_deferral(root: Path) -> None:
    written(
        root,
        "guide.md",
        DECLARED + "# Guide\n\nSee [\u00ac the rules](rules.md#inner).\n",
    )
    written(
        root,
        "rules.md",
        DECLARED + "# Rules\n\n- item\n\n  ## Inner\n\n  Every rule.\n",
    )
    run = invoke("guide.md", cwd=root)
    assert run.status == SUCCESS
    assert f"See [the rules]({FROM_BUNDLE}rules.md#inner)." in run.bundle


def chained(root: Path) -> None:
    """A root holding a three-document chain of marked dependencies."""
    written(root, "alpha.md", DECLARED + "# Alpha\n\nSee [b](beta.md).\n")
    written(root, "beta.md", DECLARED + "# Beta\n\nSee [g](gamma.md).\n")
    written(root, "gamma.md", DECLARED + "# Gamma\n\nThe end.\n")


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("files", "2"),
        ("file-bytes", "16"),
        ("input-bytes", "60"),
        ("output-bytes", "64"),
        ("targets", "2"),
        ("links", "1"),
        ("depth", "1"),
    ],
)
def test_a_crossed_budget_fails_the_run_and_names_the_budget(
    root: Path, name: str, value: str
) -> None:
    chained(root)
    run = invoke("-d", "json", "--budget", f"{name}={value}", "alpha.md", cwd=root)
    assert run.status == INPUT_FAILURE
    reported = run.diagnostics()[0]
    assert reported["code"] == RESOURCE_LIMIT
    assert name in reported["message"]
    assert f"--budget {name}" in reported["remedy"]
    assert run.bundle == ""


def test_a_parsing_safety_budget_an_unselected_construct_crosses_names_the_source(
    root: Path,
) -> None:
    written(
        root,
        "guide.md",
        DECLARED
        + "# Guide\n\n## Alpha\n\nSelected.\n\n## Beta\n\n"
        + "> " * 12
        + "Deep.\n",
    )
    run = invoke("-d", "json", "--budget", "nesting=3", "guide.md#alpha", cwd=root)
    assert run.status == INPUT_FAILURE
    reported = run.diagnostics()[0]
    assert reported["code"] == RESOURCE_LIMIT
    assert reported["source"] == "guide.md"
    assert reported["reference"] == "guide.md"
    assert reported["chain"] == ["guide.md#alpha"]
    assert "cannot be safely indexed" in reported["message"]


def test_a_source_byte_budget_is_an_indexing_failure_too(root: Path) -> None:
    written(root, "guide.md", DECLARED + "# Guide\n\n## Alpha\n\nSelected.\n")
    run = invoke("-d", "json", "--budget", "file-bytes=8", "guide.md#alpha", cwd=root)
    assert run.status == INPUT_FAILURE
    reported = run.diagnostics()[0]
    assert reported["code"] == RESOURCE_LIMIT
    assert reported["source"] == "guide.md"
    assert "cannot be safely indexed" in reported["message"]


def test_a_source_crossing_the_file_budget_carries_no_location(root: Path) -> None:
    """The corpus holds the crossing's message, source and chain; no manifest
    can declare a field absent, so the missing location is held here."""
    chained(root)
    run = invoke("-d", "json", "--budget", "files=2", "alpha.md", cwd=root)
    assert run.status == INPUT_FAILURE
    reported = run.diagnostics()[0]
    assert reported["code"] == RESOURCE_LIMIT
    assert "location" not in reported


def scoped(root: Path) -> None:
    """A document whose unselected section carries every defect at once."""
    written(
        root,
        "guide.md",
        DECLARED + "# Guide\n\n## Alpha\n\nSee [gamma](other.md#gamma).\n\n"
        "## Beta\n\nSee [¬ gone](missing.md) and [¬ here](guide.md#beta).\n\n"
        "<div>raw</div>\n",
    )
    written(
        root,
        "other.md",
        DECLARED + "# Other\n\n## Gamma\n\nCited.\n\n## Delta\n\n<div>raw</div>\n",
    )


def test_an_unselected_self_link_does_not_fail_the_run(root: Path) -> None:
    written(
        root,
        "guide.md",
        DECLARED
        + "# Guide\n\n## Alpha\n\nSelected.\n\n"
        + "## Beta\n\nSee [¬ here](guide.md#beta).\n",
    )
    assert invoke("guide.md#alpha", cwd=root).status == SUCCESS


def test_the_same_sibling_fails_once_the_closure_includes_it(root: Path) -> None:
    written(
        root,
        "guide.md",
        DECLARED + "# Guide\n\n## Alpha\n\nSee [beta](guide.md#beta).\n\n"
        "## Beta\n\nSee [\u00ac gone](missing.md).\n",
    )
    run = invoke("-d", "json", "guide.md#alpha", cwd=root)
    assert run.status == INPUT_FAILURE
    reported = run.diagnostics()[0]
    assert reported["code"] == TARGET_NOT_FOUND
    assert reported["reference"] == "missing.md"


def test_a_profile_refusal_the_run_selected_still_fails(root: Path) -> None:
    scoped(root)
    run = invoke("-d", "json", "guide.md#beta", cwd=root)
    assert run.status == INPUT_FAILURE
    reported = run.diagnostics()[0]
    assert reported["code"] == RAW_HTML
    assert reported["chain"] == ["guide.md#beta"]


def test_a_refusal_in_a_reached_document_the_closure_selected_fails(
    root: Path,
) -> None:
    written(root, "guide.md", DECLARED + "# Guide\n\nSee [other](other.md).\n")
    written(root, "other.md", DECLARED + "# Other\n\n<div>raw</div>\n")
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    reported = run.diagnostics()[0]
    assert reported["code"] == RAW_HTML
    assert reported["source"] == "other.md:6"
    assert reported["chain"] == ["guide.md", "other.md"]


@pytest.mark.parametrize("value", ["1.5", "0x10", " 1", ""])
def test_a_budget_override_that_is_no_positive_decimal_integer_is_refused(
    root: Path, value: str
) -> None:
    run = invoke(f"--budget=files={value}", "guide.md", cwd=root)
    assert run.status == USAGE_FAILURE


def test_a_budget_stands_at_the_number_the_profile_declares(root: Path) -> None:
    assert FILES.default == 256
    assert invoke("guide.md", cwd=root).status == SUCCESS


def test_a_candidate_disagreeing_with_its_provenance_publishes_nothing(
    root: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    written(root, "guide.md", DECLARED + "# Guide\n\nBody.\n\nMore body.\n")
    assembling = assemble

    def dropping(groups: Sequence[Group]) -> str:
        return assembling(groups).replace("\n\nMore body.", "")

    monkeypatch.setattr("prosiform.cli.assemble", dropping)
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INTERNAL_ERROR
    assert run.bundle == ""
    assert [one["code"] for one in run.diagnostics()] == [UNEXPECTED_INTERNAL_ERROR]
    assert "no accidental omissions" in run.diagnostics()[0]["message"]


def unnamed(*arguments: object) -> tuple[str, list[tuple[str, str]]]:
    """Composition raising an error the contract names no outcome for."""
    raise RuntimeError("the composition reached a state the contract never names")


def test_an_error_the_contract_does_not_name_is_an_internal_error_as_text(
    root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("prosiform.cli.compose", unnamed)
    run = invoke("-d", "text", "guide.md", cwd=root)
    assert run.status == INTERNAL_ERROR
    assert run.bundle == ""
    assert run.stderr.splitlines() == [
        f"{UNEXPECTED_INTERNAL_ERROR}: unexpected internal error: "
        "RuntimeError('the composition reached a state the contract never names')"
    ]


def captured_for(root: Path, path: str) -> dict[str, Capture]:
    """What one source was when it was read, as discovery captures it."""
    return {path: read_document(root, entry(path, None), in_force({})).capture}


def test_a_source_nothing_wrote_passes_the_recheck(root: Path) -> None:
    recheck(root, captured_for(root, "guide.md"))


def test_a_source_written_after_the_read_fails_the_recheck(root: Path) -> None:
    captured = captured_for(root, "guide.md")
    (root / "guide.md").write_text("# Guide\n\nA line the run never read.\n")
    with pytest.raises(Failure) as raised:
        recheck(root, captured)
    assert raised.value.diagnostic.code == SOURCE_CHANGED
    assert raised.value.status == INPUT_FAILURE


def test_a_source_removed_after_the_read_fails_the_recheck(root: Path) -> None:
    captured = captured_for(root, "guide.md")
    (root / "guide.md").unlink()
    with pytest.raises(Failure) as raised:
        recheck(root, captured)
    assert raised.value.diagnostic.code == SOURCE_CHANGED


def test_a_source_resolving_elsewhere_fails_the_recheck(tmp_path: Path) -> None:
    for name in ("one", "two"):
        (tmp_path / name).mkdir()
        (tmp_path / name / "guide.md").write_text("# Guide\n")
    (tmp_path / "one").rename(tmp_path / "now")
    root = tmp_path / "now"
    captured = captured_for(root, "guide.md")
    (tmp_path / "now").rename(tmp_path / "old")
    (tmp_path / "two").rename(tmp_path / "now")
    with pytest.raises(Failure) as raised:
        recheck(root, captured)
    assert raised.value.diagnostic.code == SOURCE_CHANGED
    assert "identity changed" in raised.value.diagnostic.message


def writing_once(root: Path, write: Callable[[Path], object]) -> Callable[..., bytes]:
    """A read that writes the source tree once, as a run's first read returns."""
    reads: list[str] = []

    def reading(at: Path, path: str, **kwargs: Any) -> bytes:
        data = read_source(at, path, **kwargs)
        reads.append(path)
        if len(reads) == 1:
            write(root / path)
        return data

    return reading


def test_a_source_removed_during_the_run_publishes_nothing(
    root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        "prosiform.cli.read_source",
        writing_once(root, lambda path: path.unlink()),
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert run.bundle == ""
    assert [one["code"] for one in run.diagnostics()] == [SOURCE_CHANGED]


def test_a_title_the_allowed_source_root_cannot_contain_names_no_document(
    root: Path,
) -> None:
    (root.parent / "outside.md").write_text("# Outside\n")
    (root / "titled.md").write_text(DECLARED + "# ../outside\n\nBody.\n")
    run = invoke("-d", "json", "titled.md", cwd=root)
    assert run.status == SUCCESS
    assert run.diagnostics() == []


def test_an_unsafe_boundary_is_an_input_failure(tmp_path: Path) -> None:
    (tmp_path / "guide.md").write_text(
        DECLARED
        + "# Guide\n\n- The first list.\n\n[notes]: notes.md\n\n- The second list.\n"
    )
    run = invoke("-d", "json", "guide.md", cwd=tmp_path)
    assert run.status == INPUT_FAILURE
    assert run.bundle == ""
    one = run.diagnostics()[0]
    assert one["code"] == UNSAFE_BUNDLE_BOUNDARY
    assert one["reference"] == "guide.md"
    assert one["source"] == "guide.md"
    assert "is placed inside the list that" in one["message"]
    assert one["remedy"]


def test_the_source_changed_fault_fails_the_run_and_publishes_nothing(
    root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The fault writes to the tree, and the run's own recheck is what fails it."""
    monkeypatch.setenv(FAULT_VARIABLE, "source-changed")
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert run.bundle == ""
    assert [one["code"] for one in run.diagnostics()] == [SOURCE_CHANGED]
    assert (root / "guide.md").read_bytes() != (DECLARED + "# Guide\n").encode()


def test_a_run_asking_for_no_fault_meets_none(
    root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv(FAULT_VARIABLE, raising=False)
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS
    assert run.diagnostics() == []
    assert (root / "guide.md").read_bytes() == (DECLARED + "# Guide\n").encode()


@pytest.mark.parametrize("value", ["other", ""])
def test_a_fault_the_contract_does_not_declare_is_a_usage_failure(
    root: Path, monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    """The refusal names the value and the three faults the variable admits."""
    monkeypatch.setenv(FAULT_VARIABLE, value)
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == USAGE_FAILURE
    assert run.bundle == ""
    [refused] = run.diagnostics()
    assert refused["code"] == INVALID_USAGE
    assert repr(value) in refused["message"]
    for admitted in FAULTS:
        assert admitted in refused["message"]
    assert (root / "guide.md").read_bytes() == (DECLARED + "# Guide\n").encode()


def dispatching(root: Path, names: Sequence[str]) -> None:
    """A chain of documents, each dispatching the next."""
    for name, following in zip(names, names[1:], strict=False):
        written(
            root, name, f"{DECLARED}# {name}\n\n1. Run [\u21c9 next]({following}).\n"
        )
    written(root, names[-1], f"{DECLARED}# {names[-1]}\n\n1. Done.\n")


def steps(count: int) -> list[str]:
    """That many distinct document names, in chain order."""
    return [f"step{at}.md" for at in range(count)]


def test_a_dispatch_past_the_limit_warns_naming_the_chain(root: Path) -> None:
    chain = ["guide.md", *steps(LIMIT + 1)]
    dispatching(root, chain)
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS
    assert "Run [\u21c9 next](step0.bundle.md)." in run.bundle
    assert len(run.bundles) == len(chain)
    [warning] = run.diagnostics()
    assert warning["code"] == DISPATCH_DEPTH
    assert warning["severity"] == "warning"
    assert warning["chain"] == chain
    assert warning["location"] == {"file": "guide.md", "line": 6, "column": 1}
    assert [(one["file"], one["line"]) for one in warning["related"]] == [
        (one, 6) for one in chain[1:-1]
    ]


def test_a_deferred_link_in_a_dispatched_closure_is_no_hop(root: Path) -> None:
    chain = ["guide.md", *steps(LIMIT)]
    dispatching(root, chain)
    written(root, chain[-1], DECLARED + "# Last\n\n1. Later [¬ beyond](beyond.md).\n")
    written(root, "beyond.md", DECLARED + "# Beyond\n")
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS
    assert run.diagnostics() == []


def test_a_dispatch_a_bundled_dependency_carries_is_a_hop(root: Path) -> None:
    chain = ["guide.md", *steps(LIMIT)]
    dispatching(root, chain)
    written(root, chain[-1], DECLARED + "# Last\n\n1. See [shared](shared.md).\n")
    written(root, "shared.md", DECLARED + "# Shared\n\nRun [⇉ beyond](beyond.md).\n")
    written(root, "beyond.md", DECLARED + "# Beyond\n")
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert [one["code"] for one in run.diagnostics()] == [DISPATCH_DEPTH]


def test_two_links_dispatching_one_deep_target_warn_once(root: Path) -> None:
    dispatching(root, steps(LIMIT + 1))
    written(
        root,
        "guide.md",
        DECLARED + "# Guide\n\n1. Run [⇉ a](step0.md).\n2. Again [⇉ a](step0.md).\n",
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS
    assert [one["code"] for one in run.diagnostics()] == [DISPATCH_DEPTH]


def test_a_dispatch_of_the_entry_is_a_cycle(root: Path) -> None:
    written(root, "guide.md", DECLARED + "# Guide\n\nRun [⇉ plan](plan.md).\n")
    written(root, "plan.md", DECLARED + "# Plan\n\n1. Again [⇉ guide](guide.md).\n")
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    [refusal] = run.diagnostics()
    assert refusal["code"] == DISPATCH_CYCLE
    assert refusal["chain"] == ["guide.md", "plan.md", "guide.md"]


def test_a_section_dispatched_from_its_own_document_warns_once(root: Path) -> None:
    written(
        root,
        "guide.md",
        f"{DECLARED}# Guide\n\n1. Run [\u21c9 the steps](guide.md#steps).\n\n"
        "## Steps\n\n1. Go.\n",
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS
    [warning] = run.diagnostics()
    assert warning["code"] == DISPATCH_SELF
    assert warning["resolved"] == "guide.md#steps"
    assert warning["location"] == {"file": "guide.md", "line": 6, "column": 1}
    assert run.bundles["guide__steps.bundle.md"] == (
        f"{opening('Guide')}# Guide\n\n### Steps\n\n1. Go.\n"
    )


def test_a_directive_composing_a_section_of_its_own_document_warns(
    root: Path,
) -> None:
    written(
        root,
        "guide.md",
        DECLARED + "# Guide\n\n## Run\n\n1. Read.\n\n   [↳ Rules](#rules)\n\n"
        "## Reference\n\n### Rules\n\nEvery rule.\n",
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS
    [warning] = run.diagnostics()
    assert warning["code"] == COMPOSE_SELF
    assert warning["reference"] == "#rules"
    assert warning["resolved"] == "guide.md#rules"
    assert warning["location"] == {"file": "guide.md", "line": 10, "column": 1}


def test_a_deferred_directive_composing_its_own_document_raises_no_warning(
    root: Path,
) -> None:
    written(
        root,
        "guide.md",
        DECLARED + "# Guide\n\n## Run\n\n1. Read.\n\n   [¬↳ Rules](#rules)\n\n"
        "## Reference\n\n### Rules\n\nEvery rule.\n",
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS
    assert run.diagnostics() == []


def test_a_dispatched_target_whose_bundling_fails_publishes_nothing(
    root: Path,
) -> None:
    written(root, "guide.md", DECLARED + "# Guide\n\nRun [⇉ a](a.md).\n")
    written(root, "a.md", DECLARED + "# A\n\n1. See [\u00ac gone](gone.md).\n")
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert run.bundles == {}
    assert [one["code"] for one in run.diagnostics()] == [TARGET_NOT_FOUND]


def test_each_bundle_holds_the_file_budget_for_its_own_closure(root: Path) -> None:
    written(root, "guide.md", DECLARED + "# Guide\n\nRun [⇉ plan](plan.md).\n")
    written(
        root,
        "plan.md",
        DECLARED + "# Plan\n\n1. Read [a](a.md), [b](b.md) and [c](c.md).\n",
    )
    for name in ("a", "b", "c"):
        written(root, f"{name}.md", f"{DECLARED}# {name.upper()}\n")
    within = invoke("-d", "json", "--budget", "files=4", "guide.md", cwd=root)
    assert within.status == SUCCESS
    crossed = invoke("-d", "json", "--budget", "files=3", "guide.md", cwd=root)
    assert crossed.status == INPUT_FAILURE
    assert crossed.bundles == {}
    [fault] = crossed.diagnostics()
    assert fault["code"] == RESOURCE_LIMIT


def test_each_bundle_counts_expansion_depth_from_its_own_entry(root: Path) -> None:
    written(root, "guide.md", DECLARED + "# Guide\n\nSee [a](a.md).\n")
    written(root, "a.md", DECLARED + "# A\n\nRun [⇉ b](b.md).\n")
    written(root, "b.md", DECLARED + "# B\n\nSee [c](c.md).\n")
    written(root, "c.md", DECLARED + "# C\n")
    run = invoke("-d", "json", "--budget", "depth=1", "guide.md", cwd=root)
    assert run.status == SUCCESS
    assert sorted(run.bundles) == ["b.bundle.md", "guide.bundle.md"]


def test_a_dispatch_warning_reads_as_text(root: Path) -> None:
    chain = ["guide.md", *steps(LIMIT + 1)]
    dispatching(root, chain)
    run = invoke("guide.md", cwd=root)
    assert run.status == SUCCESS
    assert run.stderr.startswith(f"{DISPATCH_DEPTH}: ")
    assert f"  chain: {' → '.join(chain)}\n" in run.stderr
    assert f"  related: {chain[-2]}:6:1: dispatches '{chain[-1]}'" in run.stderr


def test_a_link_opening_with_a_guillemet_is_bundled(root: Path) -> None:
    written(root, "guide.md", DECLARED + "# Guide\n\nSee [» the rules](rules.md).\n")
    written(root, "rules.md", DECLARED + "# Rules\n\nEvery rule.\n")
    run = invoke("guide.md", cwd=root)
    assert run.status == SUCCESS
    assert "Every rule." in run.bundle


@pytest.mark.parametrize("mark", ["\u00ac", "\u21c9"])
@pytest.mark.parametrize(
    "use",
    [
        "[{mark} the diagram](plan.png)",
    ],
)
def test_an_operator_naming_no_document_under_the_root_is_refused(
    tmp_path: Path, mark: str, use: str
) -> None:
    allowed = tmp_path / "source"
    allowed.mkdir()
    (tmp_path / "outside.md").write_text("# Outside\n")
    (allowed / "plan.png").write_text("Never opened.\n")
    written(allowed, "guide.md", f"{DECLARED}# Guide\n\nSee {use.format(mark=mark)}.\n")
    run = invoke("-d", "json", "guide.md", cwd=allowed)
    assert run.status == INPUT_FAILURE
    assert run.bundle == ""
    [diagnostic] = run.diagnostics()
    assert diagnostic["code"] == UNSUPPORTED_CONSTRUCT
    assert diagnostic["source"] == "guide.md:6"


def test_a_section_carrying_both_operators_keeps_its_dispatches_inline(
    root: Path,
) -> None:
    written(
        root,
        "guide.md",
        DECLARED + "# Guide\n\n1. Plan [⇉ plan](plan.md).\n"
        "2. Review [⫽ code](code.md) and [⫽ tests](tests.md).\n"
        "3. Plan again [⇉ plan](plan.md) and also [⫽ plan](plan.md).\n",
    )
    for name in ("plan", "code", "tests"):
        written(root, f"{name}.md", f"{DECLARED}# {name}\n\nBody.\n")
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS
    assert run.diagnostics() == []
    assert sorted(run.bundles) == [
        "code.bundle.md",
        "guide.bundle.md",
        "plan.bundle.md",
        "tests.bundle.md",
    ]
    assert run.bundle == (
        f"{opening('Guide')}# Guide\n\n1. Plan [⇉ plan](plan.bundle.md).\n"
        "2. Review [code](#\u2afd-dispatch-set) and "
        "[tests](#\u2afd-dispatch-set).\n"
        "3. Plan again [⇉ plan](plan.bundle.md) and also "
        "[plan](#\u2afd-dispatch-set).\n\n"
        f"## \u2afd Dispatch Set\n\n"
        "[⇉ code](code.bundle.md)\n[\u21c9 tests](tests.bundle.md)\n"
        "[⇉ plan](plan.bundle.md)\n"
    )


@pytest.mark.parametrize(
    "body",
    [
        "- [A](a.md)\n  - [B](https://example.test/b.md)\n",
    ],
)
def test_a_parallel_target_of_any_shape_publishes_with_no_diagnostic(
    root: Path, body: str
) -> None:
    written(
        root,
        "guide.md",
        DECLARED + "# Guide\n\nRun [⫽ the reviews](plan.md#reviews).\n",
    )
    written(root, "plan.md", DECLARED + f"# Plan\n\n## Reviews\n\n{body}")
    written(root, "a.md", DECLARED + "# A\n\nA.\n")
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS
    assert run.diagnostics() == []
    assert "Run [\u21c9 the reviews](plan__reviews.bundle.md)." in run.bundle
    assert "Reviews" not in run.bundle
    assert sorted(run.bundles) == ["guide.bundle.md", "plan__reviews.bundle.md"]


@pytest.mark.parametrize("destination", ["image.png"])
def test_a_parallel_link_naming_no_markdown_under_the_root_is_refused(
    root: Path, destination: str
) -> None:
    written(
        root, "guide.md", f"{DECLARED}# Guide\n\nRun [⫽ the reviews]({destination}).\n"
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    [diagnostic] = run.diagnostics()
    assert diagnostic["code"] == UNSUPPORTED_CONSTRUCT
    assert diagnostic["reference"] == destination


def test_a_parallel_dispatch_is_a_hop_of_a_chain(root: Path) -> None:
    written(root, "guide.md", DECLARED + "# Guide\n\nRun [⫽ a](step0.md).\n")
    chain = ["guide.md", *steps(LIMIT + 1)]
    dispatching(root, chain[1:])
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS
    [warning] = run.diagnostics()
    assert warning["code"] == DISPATCH_DEPTH
    assert warning["chain"] == chain
    assert warning["location"] == {"file": "guide.md", "line": 6, "column": 1}


def test_a_parallel_dispatch_closing_a_cycle_is_refused(root: Path) -> None:
    written(root, "guide.md", DECLARED + "# Guide\n\nRun [⫽ plan](plan.md).\n")
    written(root, "plan.md", DECLARED + "# Plan\n\nRun [⫽ guide](guide.md).\n")
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert run.bundles == {}
    [diagnostic] = run.diagnostics()
    assert diagnostic["code"] == DISPATCH_CYCLE


def test_each_diagram_fence_is_read_once_per_parse_of_a_run(
    root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from markdown_it.token import Token

    from prosiform import source as source_module
    from prosiform.source import Diagram

    calls: dict[int, int] = {}
    read = source_module.read_diagram
    fences: list[Token] = []

    def counted(fence: Token) -> Diagram:
        calls[id(fence)] = calls.get(id(fence), 0) + 1
        fences.append(fence)
        return read(fence)

    monkeypatch.setattr(source_module, "read_diagram", counted)
    written(root, "docs/note.md", DECLARED + "# Note\n")
    written(
        root,
        "guide.md",
        DECLARED + "# Guide\n\n```mermaid\nsequenceDiagram\n"
        "link A: Note @ docs/note.md\n"
        'links B: {"Note": "docs/note.md", "Guide": "guide.md"}\n```\n\n'
        '```mermaid\nflowchart LR\nclick A href "docs/note.md"\n```\n',
    )
    run = invoke("guide.md", cwd=root)
    assert run.status == SUCCESS
    assert "@ #35;note" in run.bundle
    assert set(calls.values()) == {1}
    sources = [fence for fence in fences if "docs/note.md" in fence.content]
    assert len(sources) == 2


@pytest.mark.parametrize("mark", ["¬", "⇉", "⫽"])
def test_an_operator_naming_no_document_is_a_missing_target(
    root: Path, mark: str
) -> None:
    written(
        root, "guide.md", DECLARED + f"# Guide\n\nRun [{mark} Rules](missing.md).\n"
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert run.bundles == {}
    [reported] = run.diagnostics()
    assert reported["code"] == TARGET_NOT_FOUND
    assert reported["reference"] == "missing.md"
    assert reported["source"] == "guide.md:6"
    assert reported["chain"] == ["guide.md", "missing.md"]
    assert "names no document" in reported["message"]


@pytest.mark.parametrize("mark", ["¬", "⇉", "⫽"])
def test_an_operator_naming_a_silent_document_is_refused(root: Path, mark: str) -> None:
    written(root, "rules.md", "# Rules\n")
    written(root, "guide.md", DECLARED + f"# Guide\n\nRun [{mark} Rules](rules.md).\n")
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    [reported] = run.diagnostics()
    assert reported["code"] == UNSUPPORTED_CONSTRUCT
    assert reported["reference"] == "rules.md"
    assert "declares no prosiform" in reported["message"]


def test_an_entry_naming_no_document_is_a_missing_target(root: Path) -> None:
    run = invoke("-d", "json", "absent.md", cwd=root)
    assert run.status == INPUT_FAILURE
    [reported] = run.diagnostics()
    assert reported["code"] == TARGET_NOT_FOUND
    assert reported["reference"] == "absent.md"
    assert "names no document" in reported["message"]


def test_a_links_array_is_refused_naming_its_line(root: Path) -> None:
    """An array renders a menu whose entries are named by their positions."""
    written(
        root,
        "exchange.md",
        DECLARED + "# Exchange\n\n```mermaid\nsequenceDiagram\n    participant Server\n"
        '    links Server: ["docs/note.md", "guide.md"]\n```\n',
    )
    run = invoke("-d", "json", "exchange.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert run.bundles == {}
    [diagnostic] = run.diagnostics()
    assert diagnostic["code"] == UNSUPPORTED_CONSTRUCT
    assert diagnostic["source"] == "exchange.md:9"
    assert diagnostic["remedy"]


NOTE_ANCHOR = "<a href='docs/note.md'>the note</a>"


@pytest.mark.parametrize(
    "fence",
    [
        f'flowchart LR\n    A --> B\n    click B "docs/note.md" "{NOTE_ANCHOR}"\n',
        f'pie title Share\n    "{NOTE_ANCHOR}" : 40\n    "Other" : 60\n',
        f"sequenceDiagram\n    Alice->>Bob: hello\n"
        f"    Note over Alice,Bob: {NOTE_ANCHOR}\n",
    ],
    ids=["tooltip", "pie-label", "sequence-note"],
)
def test_an_anchor_mermaid_draws_as_no_anchor_is_carried(
    root: Path, fence: str
) -> None:
    """A tooltip, a pie label and a sequence note draw no anchor."""
    written(root, "map.md", DECLARED + f"# Map\n\n```mermaid\n{fence}```\n")
    run = invoke("-d", "json", "map.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert NOTE_ANCHOR in run.bundle


def test_an_anchor_in_a_label_beside_a_click_is_still_refused(root: Path) -> None:
    """A node statement on a click's line draws its label's anchor."""
    written(
        root,
        "map.md",
        DECLARED + "# Map\n\n```mermaid\nflowchart LR\n"
        '    A["<a href=\'docs/note.md\'>N</a>"]; click A "guide.md" '
        "\"<a href='guide.md'>tip</a>\"\n```\n",
    )
    run = invoke("-d", "json", "map.md", cwd=root)
    assert run.status == INPUT_FAILURE
    [diagnostic] = run.diagnostics()
    assert diagnostic["code"] == UNSUPPORTED_CONSTRUCT
    assert diagnostic["reference"] == "docs/note.md"
    assert diagnostic["source"] == "map.md:8"


def test_every_click_on_one_line_is_followed(root: Path) -> None:
    """Each statement of the line is read, so both destinations are rewritten."""
    written(root, "one.md", DECLARED + "# One\n")
    written(root, "two.md", DECLARED + "# Two\n")
    written(
        root,
        "map.md",
        DECLARED + "# Map\n\n```mermaid\nflowchart LR\n    A --> B\n"
        '    click A "one.md"; click B href "two.md" "Two"\n```\n',
    )
    run = invoke("map.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert '    click A "#one"; click B href "#two" "Two"\n' in run.bundle
    assert "\n# One\n" in run.bundle
    assert "\n# Two\n" in run.bundle


def flow(root: Path, *clicks: str, name: str = "guide.md") -> None:
    """One declaring guide whose Flow section holds a flowchart of these clicks."""
    lines = "".join(f"    {one}\n" for one in clicks)
    written(
        root,
        name,
        DECLARED + f"# Guide\n\n## Flow\n\n```mermaid\nflowchart LR\n{lines}```\n",
    )


@pytest.mark.parametrize("form", ["click Intake href", "click Intake"])
def test_a_dispatching_click_points_at_its_target_s_bundle_file(
    root: Path, form: str
) -> None:
    written(root, "intake.md", DECLARED + "# Intake\n\n1. Take it in.\n")
    flow(root, "Intake[⇉ Intake]", f'{form} "intake.md"')
    run = invoke("guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert f'    {form} "intake.bundle.md"\n' in run.bundle
    assert "# Intake" not in run.bundle
    assert run.bundles["intake.bundle.md"] == (
        f"{opening('Intake')}# Intake\n\n1. Take it in.\n"
    )


def test_a_dispatching_click_s_tooltip_tags_select_its_bundle_s_presets(
    root: Path,
) -> None:
    written(
        root,
        "intake.md",
        "---\nprosiform:\n  checks:\n    subst: {pairs: [{form.md: stub.md}]}\n---\n"
        "# Intake\n\nFill [the form](form.md).\n",
    )
    written(root, "form.md", DECLARED + "# Form\n\nThe full form.\n")
    written(root, "stub.md", DECLARED + "# Stub\n\nThe short form.\n")
    flow(root, "Intake[⇉ Intake]", 'click Intake "intake.md" "checks"')
    run = invoke("guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    file = bundle_file(BundleSelection("intake.md", presets=frozenset({"checks"})))
    assert f'    click Intake "{file}" "checks"\n' in run.bundle
    assert "The short form." in run.bundles[file]


def test_a_deferring_click_points_at_its_target_s_path(root: Path) -> None:
    written(root, "topic/review.md", DECLARED + "# Review\n\nReview it.\n")
    flow(root, "Review[¬ Review]", 'click Review "review.md"', name="topic/guide.md")
    run = invoke("topic/guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert f'    click Review "../{FROM_BUNDLE}topic/review.md"\n' in run.bundle
    assert "# Review" not in run.bundle


def test_a_deferring_click_carries_the_pick_token(root: Path) -> None:
    written(
        root,
        "kinds.md",
        "---\nprosiform:\n  epic:\n    choice: An epic.\n    group: {kinds: 1}\n"
        "  task:\n    choice: A task.\n    group: {kinds: 1}\n---\n# Kinds\n\nKinds.\n",
    )
    flow(root, "Kind[¬ Kind]", 'click Kind "kinds.md" "?"')
    run = invoke("guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert f'    click Kind "{FROM_BUNDLE}kinds.md" "?"\n' in run.bundle


def test_a_dispatching_click_carrying_the_pick_token_points_at_its_pick(
    root: Path,
) -> None:
    written(
        root,
        "kinds.md",
        "---\nprosiform:\n  epic:\n    choice: An epic.\n    group: {kinds: 1}\n"
        "  task:\n    choice: A task.\n    group: {kinds: 1}\n---\n# Kinds\n\nKinds.\n",
    )
    flow(root, "Kind[⇉ Kind]", 'click Kind "kinds.md" "?"')
    run = invoke("guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    epic, task = (
        bundle_file(BundleSelection("kinds.md", None, frozenset({kind})))
        for kind in ("epic", "task")
    )
    assert '    click Kind "#kind" "?"\n' in run.bundle
    assert f"[⇉ Kind]({epic}) — An epic.\n[⇉ Kind]({task}) — A task.\n" in run.bundle


def test_a_parallel_click_carrying_the_pick_token_is_refused(root: Path) -> None:
    written(
        root,
        "kinds.md",
        "---\nprosiform:\n  epic:\n    choice: An epic.\n"
        "  task:\n    choice: A task.\n---\n# Kinds\n\nKinds.\n",
    )
    flow(root, "Kind[⫽ Kind]", 'click Kind "kinds.md" "?"')
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert run.bundles == {}
    [reported] = run.diagnostics()
    assert reported["code"] == UNSUPPORTED_CONSTRUCT
    assert "pick token" in reported["message"]


def test_parallel_clicks_join_their_section_s_set(root: Path) -> None:
    written(root, "intake.md", DECLARED + "# Intake\n\nTake it in.\n")
    written(root, "review.md", DECLARED + "# Review\n\nReview it.\n")
    flow(
        root,
        "Intake[⫽ Take it in] --> Review(⫽ Review the draft)",
        'click Intake href "intake.md"',
        'click Review "review.md"',
    )
    run = invoke("guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert '    click Intake href "#⫽-dispatch-set"\n' in run.bundle
    assert '    click Review "#⫽-dispatch-set"\n' in run.bundle
    assert run.bundle.endswith(
        "### ⫽ Dispatch Set\n\n"
        "[⇉ Take it in](intake.bundle.md)\n"
        "[⇉ Review the draft](review.bundle.md)\n"
    )


def test_a_composing_click_points_at_its_contribution(root: Path) -> None:
    written(root, "plan.md", DECLARED + "# Plan\n\n## Steps\n\nStep one.\n")
    flow(root, "Plan[↳ Plan]", 'click Plan "plan.md#steps"')
    run = invoke("guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert '    click Plan "#plan"\n' in run.bundle
    assert run.bundle.endswith("```\n\n### Steps\n\n#### Plan\n\nStep one.\n")


def test_a_click_tooltip_selects_presets_as_a_link_title(root: Path) -> None:
    written(
        root,
        "rules.md",
        "---\nprosiform:\n  checks:\n    subst: {pairs: [{form.md: stub.md}]}\n---\n"
        "# Rules\n\nFill [the form](form.md).\n",
    )
    written(root, "form.md", DECLARED + "# Form\n\nThe full form.\n")
    written(root, "stub.md", DECLARED + "# Stub\n\nThe short form.\n")
    flow(root, 'click Rules "rules.md" "checks, draft"')
    run = invoke("guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert '    click Rules "#rules" "checks, draft"\n' in run.bundle
    assert "The short form." in run.bundle
    assert "The full form." not in run.bundle


def test_a_node_mark_followed_by_text_opens_an_ordinary_click(root: Path) -> None:
    written(root, "intake.md", DECLARED + "# Intake\n\nTake it in.\n")
    flow(root, "Intake[⇉Intake]", 'click Intake "intake.md"')
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert '    click Intake "#intake"\n' in run.bundle
    assert "# Intake\n\nTake it in.\n" in run.bundle
    assert run.diagnostics() == []


@pytest.mark.parametrize(
    ("tooltip", "tag"),
    [
        ("⇉", "⇉"),
        ("¬↳", "¬↳"),
        ("⇉, checks", "⇉"),
        ("checks, ¬ ⇉", "¬ ⇉"),
        ("¬ ?", "¬ ?"),
        ("↳ Given", "↳ given"),
        ("\u00a0⇉", "⇉"),
    ],
)
def test_a_tooltip_tag_stating_operator_marks_is_refused(
    root: Path, tooltip: str, tag: str
) -> None:
    """A tooltip is the title alone, so a tag of marks is refused, not ignored."""
    written(root, "intake.md", DECLARED + "# Intake\n\nTake it in.\n")
    flow(root, "Intake[Intake]", f'click Intake "intake.md" "{tooltip}"')
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert run.bundles == {}
    [reported] = run.diagnostics()
    assert reported["code"] == UNSUPPORTED_CONSTRUCT
    assert reported["source"] == "guide.md:11"
    assert reported["reference"] == "click Intake"
    assert repr(tag) in reported["message"]
    assert "start of the text of the element" in reported["remedy"]


@pytest.mark.parametrize("tooltip", ["with ↳ Given", "⇉Intake"])
def test_a_tooltip_tag_opening_with_no_operator_marks_is_a_title(
    root: Path, tooltip: str
) -> None:
    written(root, "intake.md", DECLARED + "# Intake\n\nTake it in.\n")
    flow(root, "Intake[Intake]", f'click Intake "intake.md" "{tooltip}"')
    run = invoke("guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert f'    click Intake "#intake" "{tooltip}"\n' in run.bundle
    assert "# Intake\n\nTake it in.\n" in run.bundle


@pytest.mark.parametrize(
    ("kind", "drawn", "lines"),
    [
        (
            "flowchart LR",
            "    Intake[⇉ Intake]\n",
            ('    click Intake "intake.md"', '    click Intake "https://example.com"'),
        ),
        (
            "classDiagram",
            "    class Intake\n",
            ('    link Intake "intake.md"', '    click Intake href "intake.md"'),
        ),
    ],
    ids=["click", "class-link"],
)
def test_a_second_link_on_one_element_is_refused_naming_both_lines(
    root: Path, kind: str, drawn: str, lines: tuple[str, str]
) -> None:
    written(root, "intake.md", DECLARED + "# Intake\n\nTake it in.\n")
    written(
        root,
        "guide.md",
        DECLARED
        + f"# Guide\n\n```mermaid\n{kind}\n{drawn}"
        + "".join(f"{one}\n" for one in lines)
        + "```\n",
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert run.bundles == {}
    [reported] = run.diagnostics()
    assert reported["code"] == UNSUPPORTED_CONSTRUCT
    assert reported["source"] == "guide.md:10"
    assert reported["reference"] == lines[1].split('"')[0].split()[0] + " Intake"
    assert "guide.md:9" in reported["message"]


@pytest.mark.parametrize("marks", ["¬ ⇉", "¬⇉", "⇉⫽", "⇉↳", "⫽↳"])
def test_a_node_text_stating_a_refused_combination_is_refused(
    root: Path, marks: str
) -> None:
    written(root, "plan.md", DECLARED + "# Plan\n\n## Steps\n\nStep one.\n")
    flow(root, f"Plan[{marks} Plan]", 'click Plan "plan.md#steps"')
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert run.bundles == {}
    [reported] = run.diagnostics()
    assert reported["code"] == UNSUPPORTED_CONSTRUCT
    assert reported["source"] == "guide.md:11"
    assert reported["chain"] == ["guide.md", "plan.md#steps"]
    assert reported["reference"] == "click Plan"
    assert "the link 'click Plan'" in reported["message"]


@pytest.mark.parametrize(
    ("clicks", "code", "named", "reference"),
    [
        (
            ["A[↳ A]", 'click A "plan.md"'],
            UNSUPPORTED_CONSTRUCT,
            "directive",
            "plan.md",
        ),
        (
            [
                "A[↳ A] --> B[¬↳ B]",
                'click A "plan.md#steps"',
                'click B "plan.md#steps"',
            ],
            UNSUPPORTED_CONSTRUCT,
            "directive",
            "plan.md#steps",
        ),
        (
            ["A[⇉ A]", 'click A "https://example.com/plan.md"'],
            UNSUPPORTED_CONSTRUCT,
            "link",
            "https://example.com/plan.md",
        ),
        (
            ["A[⇉ A]", 'click A "missing.md"'],
            TARGET_NOT_FOUND,
            "link",
            "missing.md",
        ),
        (
            ["A[⇉ A]", 'click A "notes.md"'],
            UNSUPPORTED_CONSTRUCT,
            "link",
            "notes.md",
        ),
    ],
    ids=["whole-document", "composed-and-deferred", "remote", "missing", "silent"],
)
def test_a_click_s_directive_and_target_refusals_name_the_click(
    root: Path, clicks: list[str], code: str, named: str, reference: str
) -> None:
    """A refusal reading a click's directive or target names it by keyword and node.

    The reference stays the destination the click names, as it does for
    a Markdown link reaching the same refusal.
    """
    written(root, "plan.md", DECLARED + "# Plan\n\n## Steps\n\nStep one.\n")
    written(root, "notes.md", "# Notes\n\nNothing declared.\n")
    flow(root, *clicks)
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert run.bundles == {}
    [reported] = run.diagnostics()
    assert reported["code"] == code
    assert reported["reference"] == reference
    assert f"the {named} 'click A'" in reported["message"]


def test_a_composing_click_in_the_preamble_is_refused_naming_it(root: Path) -> None:
    written(root, "plan.md", DECLARED + "# Plan\n\n## Steps\n\nStep one.\n")
    written(
        root,
        "guide.md",
        DECLARED + "```mermaid\nflowchart LR\n    A[↳ A]\n"
        '    click A "plan.md#steps"\n```\n'
        "\n# Guide\n\nGuide.\n",
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    [reported] = run.diagnostics()
    assert reported["code"] == UNSUPPORTED_CONSTRUCT
    assert reported["reference"] == "plan.md#steps"
    assert (
        "the link 'click A' is a composition directive in the preamble"
        in (reported["message"])
    )


def test_an_ordinary_click_carrying_the_pick_token_is_refused_naming_it(
    root: Path,
) -> None:
    written(
        root,
        "kinds.md",
        "---\nprosiform:\n  epic:\n    choice: An epic.\n"
        "  task:\n    choice: A task.\n---\n# Kinds\n\nKinds.\n",
    )
    flow(root, 'click Kind "kinds.md" "?"')
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    [reported] = run.diagnostics()
    assert reported["code"] == UNSUPPORTED_CONSTRUCT
    assert reported["reference"] == "click Kind"
    assert "the link 'click Kind' carries the pick token" in reported["message"]


def test_a_deferring_composing_click_carrying_no_tooltip_publishes_no_title(
    root: Path,
) -> None:
    written(root, "plan.md", DECLARED + "# Plan\n\n## Steps\n\nStep one.\n")
    flow(root, "Plan[¬↳ Plan]", 'click Plan "plan.md#steps"')
    run = invoke("guide.md", cwd=root)
    assert run.status == SUCCESS, run.stderr
    assert f"[↳ Steps]({FROM_BUNDLE}plan.md#steps)\n" in run.bundle
    assert '""' not in run.bundle


def test_a_gantt_click_carrying_a_tooltip_is_refused(root: Path) -> None:
    written(root, "freeze.md", DECLARED + "# Freeze\n\nFreeze it.\n")
    written(
        root,
        "guide.md",
        DECLARED + "# Guide\n\n```mermaid\ngantt\n"
        "    Freeze :freeze, 2026-11-02, 2d\n"
        '    click freeze href "freeze.md" "⇉"\n```\n',
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert run.bundles == {}
    [reported] = run.diagnostics()
    assert reported["code"] == UNSUPPORTED_CONSTRUCT
    assert reported["source"] == "guide.md:9"


def test_a_cycle_of_directives_names_each_earlier_directive_as_related(
    root: Path,
) -> None:
    """The closing directive is the location; each earlier one is related."""
    written(
        root,
        "guide.md",
        DECLARED + "# Guide\n\n## Prepare\n\nDo [↳ Steps](plan.md#steps).\n",
    )
    written(
        root,
        "plan.md",
        DECLARED + "# Plan\n\n## Steps\n\nDo [↳ Checks](review.md#checks).\n",
    )
    written(
        root,
        "review.md",
        DECLARED + '# Review\n\n## Checks\n\nDo [↳ Steps](plan.md#steps "checks").\n',
    )
    run = invoke("-d", "json", "guide.md", cwd=root)
    assert run.status == INPUT_FAILURE
    assert run.bundles == {}
    [reported] = run.diagnostics()
    assert reported["code"] == UNSUPPORTED_CONSTRUCT
    assert reported["location"] == {"file": "review.md", "line": 8, "column": 1}
    assert [(one["file"], one["line"]) for one in reported["related"]] == [
        ("guide.md", 8),
        ("plan.md", 8),
    ]


def test_a_multiplying_composition_fails_before_it_is_whole(root: Path) -> None:
    """The output budget is held as each contribution is composed.

    The figure the crossing reports stands below the bytes the whole
    bundle carries, so the run stopped at the first emission crossing it.
    """
    many = ", ".join(["[↳ Steps](call.md#steps)"] * 4)
    calls = ", ".join(["[↳ Inputs](read.md#inputs)"] * 4)
    written(root, "guide.md", DECLARED + f"# Guide\n\nRun {many}.\n")
    written(root, "call.md", DECLARED + f"# Call\n\n## Steps\n\nRead {calls}.\n")
    written(
        root, "read.md", DECLARED + "# Read\n\n## Inputs\n\n" + "A path. " * 40 + "\n"
    )
    whole = invoke("guide.md", cwd=root)
    assert whole.status == SUCCESS, whole.stderr
    size = len(whole.bundle.encode())
    run = invoke(
        "-d",
        "json",
        "--budget",
        f"output-bytes={size // 2}",
        "guide.md",
        cwd=root,
    )
    assert run.status == INPUT_FAILURE
    [reported] = run.diagnostics()
    assert reported["code"] == RESOURCE_LIMIT
    counted = int(reported["message"].split("reached ")[1].split(" ")[0])
    assert size // 2 < counted < size
