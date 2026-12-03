"""Audit active authoring guidance for file-only invocation.

The invocation guide is the contract an author copies: the prosiform
declaration, file-relative links, the working-directory bound, short flags,
fragment names and combined destinations. The same guide and the repository
readme recommend hyphens in source paths, because a derived filename writes
each directory separator as an underscore.

Worked commands are copied as written. Each names a file this repository
holds, passes only options the contract declares, and leaves an output
path as an output.
"""

import re
import shlex
import shutil
import tomllib
from io import StringIO
from pathlib import Path

import pytest
from documents import ROOT

from prosiform.cli import main as bundle_main
from prosiform.cli import parser as command_parser
from prosiform.entry import published

GUIDE = ROOT / "invocation.md"
README = ROOT / "README.md"
BUNDLES = ROOT / "docs" / "running" / "bundles.md"
SOURCES = ROOT / "docs" / "writing" / "sources.md"
FRONTMATTER = ROOT / "docs" / "writing" / "frontmatter.md"
SURFACES = (GUIDE, README)

# Each authoring statement, beside the document that states it. The guide
# keeps the command line; the architecture pages state the rules it links to.
INSTRUCTIONS = (
    (GUIDE, "pf [OPTIONS] REF [--pick ALTERNATIVE]"),
    (
        FRONTMATTER,
        "Every key in `prosiform` is a [**preset**](../glossary.md#sources) name",
    ),
    (SOURCES, "the target's own declaration then decides whether it is bundled"),
    (SOURCES, "An entry reference resolves from it, and every path a diagnostic names"),
    (GUIDE, "`-o DIR`"),
    (GUIDE, "a section written as `document#fragment`"),
    (BUNDLES, "A section adds `__` and the fragment before that suffix."),
    (
        BUNDLES,
        "A selection carries the effective named presets its destination declares.",
    ),
    (BUNDLES, "its parent directories mirror the source directories"),
)

FENCE = re.compile(r"```bash\n(.*?)```", re.DOTALL)
TAKES_VALUE = frozenset({"-o", "-d", "--budget", "--pick"})
SWITCH = frozenset({"-c", "-C", "-v", "-h"})


def logical_lines(block: str) -> list[str]:
    """One command per line, a trailing backslash joined to the next line."""
    lines: list[str] = []
    pending = ""
    for raw in block.splitlines():
        stripped = raw.strip()
        if not stripped:
            continue
        line = f"{pending} {stripped}".strip() if pending else stripped
        pending = ""
        if line.endswith("\\"):
            pending = line[:-1].rstrip()
            continue
        lines.append(line)
    if pending:
        lines.append(pending)
    return lines


def commands(path: Path) -> list[tuple[Path, list[str]]]:
    """Each `pf` command in one document, beside the directory it runs in."""
    found: list[tuple[Path, list[str]]] = []
    for block in FENCE.findall(path.read_text(encoding="utf-8")):
        cwd = ROOT
        for line in logical_lines(block):
            if line.startswith("cd "):
                cwd = ROOT / line.removeprefix("cd ").strip()
                continue
            if line == "pf" or line.startswith("pf "):
                found.append((cwd, shlex.split(line)[1:]))
    return found


def source_paths(argv: list[str]) -> list[str]:
    """The single entry destination, with option values excluded.

    A link entry names the destination it publishes; a plain path names
    itself.
    """
    found: list[str] = []
    tokens = iter(argv)
    for token in tokens:
        option, equal, value = token.partition("=")
        if option in TAKES_VALUE:
            if not equal:
                next(tokens)
        elif token.startswith("-"):
            assert token in SWITCH, token
        else:
            assert not found, "one entry per command"
            link = published(token)
            destination = token if link is None else link.destination
            found.append(destination.partition("#")[0])
    return found


def test_the_authoring_statements_are_stated_where_they_are_owned() -> None:
    missing = [
        f"{path.relative_to(ROOT).as_posix()}: {sentence}"
        for path, sentence in INSTRUCTIONS
        if sentence not in path.read_text(encoding="utf-8")
    ]
    assert missing == []


def test_worked_commands_name_files_this_repository_holds() -> None:
    checked = 0
    for document in SURFACES:
        for cwd, argv in commands(document):
            for name in source_paths(argv):
                assert "_" not in name
                assert (cwd / name).is_file(), f"{document.relative_to(ROOT)}: {name}"
                checked += 1
    assert checked > 0


@pytest.mark.parametrize("document", SURFACES, ids=lambda path: path.name)
def test_worked_commands_bundle_from_their_documented_directory(
    document: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Copy the documented source tree so publishing never edits the corpus."""
    for index, (cwd, argv) in enumerate(commands(document)):
        if not source_paths(argv):
            continue
        copied = tmp_path / str(index)
        shutil.copytree(cwd, copied)
        monkeypatch.chdir(copied)
        stdout, stderr = StringIO(), StringIO()
        assert bundle_main(argv, stdout, stderr) == 0, stderr.getvalue()
        assert stdout.getvalue() == ""
        if "-c" not in argv:
            assert list(copied.glob("*.bundles/**/*.bundle.md"))


@pytest.mark.parametrize(
    "block",
    re.findall(
        r"```toml\n(.*?)```", (ROOT / "fixtures/README.md").read_text(), re.DOTALL
    ),
)
def test_documented_manifest_invocations_use_the_bundler_grammar(block: str) -> None:
    """The fixture-authoring templates must reach bundling, not usage refusal."""
    invocation = tomllib.loads(block).get("invocation")
    if invocation is None:
        return
    arguments = invocation["arguments"]
    parsed = command_parser().parse_args(arguments)
    if not parsed.version:
        assert parsed.entry == "guide.md"


@pytest.mark.parametrize(
    "name",
    [
        "docs/writing/dispatch.md",
        "docs/glossary.md",
        "docs/writing/composition.md",
        "evals/diagram-following/README.md",
    ],
)
def test_dispatch_guidance_names_the_published_heading(name: str) -> None:
    from prosiform.dispatch import PARALLEL

    text = (ROOT / name).read_text()
    assert PARALLEL in text
    assert "<section title> dispatch set" not in text
    assert "<title> dispatch set" not in text
    assert "Give each of these to its own sub-agent" not in text
    assert "under one instruction" not in text


def test_architecture_module_inventory_matches_the_package() -> None:
    text = (ROOT / "docs/internals/architecture.md").read_text()
    documented = set(re.findall(r"^\| `([a-z_]+)` \|", text, re.MULTILINE))
    implemented = {
        path.stem
        for path in (ROOT / "src/prosiform").glob("*.py")
        if path.stem != "__init__"
    }
    assert documented == implemented


def test_focused_deferred_command_uses_the_current_grammar() -> None:
    text = (ROOT / "docs/writing/composition.md").read_text()
    [command] = re.findall(r"`(pf [^`]*fetch.md#implementation\)')`", text)
    parsed = command_parser().parse_args(shlex.split(command)[1:])
    generated = "[↳ Implementation](../fetch.md#implementation)"
    assert parsed.entry == generated
    assert f"\n{generated}\n" in text


def test_budget_reproduction_supplies_one_explicit_entry() -> None:
    text = (ROOT / "docs/maintaining/output-budget.md").read_text()
    lines = [line for line in text.splitlines() if line.startswith("<build> ")]
    assert len(lines) == 2
    for line in lines:
        parsed = command_parser().parse_args(shlex.split(line)[1:])
        assert parsed.entry == "work-planner/modes/plan-mode.md"


@pytest.mark.parametrize(
    "fixture",
    sorted((ROOT / "fixtures/public-choice-examples").iterdir()),
    ids=lambda path: path.name,
)
def test_public_choice_fixtures_carry_the_shipped_example_sources(
    fixture: Path,
) -> None:
    """The corpus observes the same source bytes the public example ships."""
    example = ROOT / "example/local-choice-groups"
    shipped = {
        path.relative_to(example): path.read_bytes()
        for path in example.rglob("*.md")
        if path.name != "README.md"
    }
    source = fixture / "source"
    captured = {
        path.relative_to(source): path.read_bytes() for path in source.rglob("*.md")
    }
    assert captured == shipped
