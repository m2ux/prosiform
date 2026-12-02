"""Resolve preset imports through a run: grammar, origins, conflicts, cycles and reach.

Each tree is written for the case it exercises and bundled through the
command, so every outcome is the one an author meets. The frozen W00
controls of the import contract are restated in `test_import_capture`,
whose `tree` this module reuses for the inline and imported control.
"""

from pathlib import Path
from typing import Any

import pytest
from test_cli import Run, invoke, written
from test_import_capture import tree

from prosiform import cli
from prosiform.closure import resolve
from prosiform.diagnostics import INVALID_USAGE
from prosiform.imports import IMPORT_CYCLE, Resolver
from prosiform.limits import FILE_BYTES, FILES, INPUT_BYTES, in_force
from prosiform.metadata import INVALID_CONVERSION_METADATA, Conversion
from prosiform.source import TARGET_NOT_FOUND, Capture, declaration

SUBST_UNUSED = "W_SUBST_UNUSED"
PRESET_UNUSED = "W_PRESET_UNUSED"
STUB_OFF_ENTRY = "E_STUB_OFF_ENTRY"
RESOURCE_LIMIT = "E_RESOURCE_LIMIT"
ALTERNATIVE_UNRESOLVED = "E_ALTERNATIVE_UNRESOLVED"


def document(settings: str, body: str = "# Document\n\nBody.\n") -> str:
    """A document whose frontmatter states `settings` under `prosiform`."""
    return f"---\nprosiform:\n{settings}---\n{body}"


PLAIN = "---\nprosiform: {}\n---\n"


def sources(root: Path, held: dict[str, str]) -> None:
    """Write each document of a tree, a plain declaring page where none is given."""
    for name, text in held.items():
        written(root, name, text)


def run(root: Path, *arguments: str) -> Run:
    """One run over `root`, its diagnostics as JSON lines."""
    return invoke("-d", "json", *arguments, cwd=root)


def codes(one: Run) -> list[str]:
    """The code of each diagnostic a run reported, in order."""
    return [diagnostic["code"] for diagnostic in one.diagnostics()]


def refusal(one: Run, status: int, code: str) -> dict[str, Any]:
    """The one diagnostic a refused run reports, held to its status and code."""
    assert one.status == status, one.stderr
    assert one.bundles == {}
    [diagnostic] = one.diagnostics()
    assert diagnostic["code"] == code, diagnostic
    return diagnostic


def at(diagnostic: dict[str, Any]) -> tuple[str, int, int]:
    """A diagnostic's location as its file, line and column."""
    location = diagnostic["location"]
    return (location["file"], location["line"], location["column"])


# The import list and its entries


@pytest.mark.parametrize(
    ("imports", "line"),
    [
        ("    imports: {path: settings.md, preset: strict}\n", 4),
        ("    imports:\n      - settings.md\n", 5),
        ("    imports:\n      - {path: settings.md}\n", 5),
        ("    imports:\n      - {path: settings.md, preset: strict, scope: run}\n", 5),
        ("    imports:\n      - {path: '', preset: strict}\n", 5),
        ("    imports:\n      - {path: settings.md, preset: '  '}\n", None),
        ('    imports:\n      - {path: "settings.md\\nother.md", preset: strict}\n', 5),
        ("    imports:\n      - {path: settings.md, preset: 7}\n", 5),
        ("    imports:\n      - {path: [settings.md], preset: strict}\n", 5),
    ],
)
def test_a_malformed_import_list_or_entry_is_refused_at_the_entry(
    tmp_path: Path, imports: str, line: int | None
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document("  default:\n" + imports),
            "settings.md": document("  strict:\n    levels: {judgement: opus}\n"),
        },
    )
    one = run(tmp_path, "entry.md")
    if line is None:
        # A blank name is a string holding no line break; no preset matches it.
        refusal(one, 1, TARGET_NOT_FOUND)
        return
    diagnostic = refusal(one, 1, INVALID_CONVERSION_METADATA)
    assert at(diagnostic)[:2] == ("entry.md", line)
    assert "prosiform.default.imports" in diagnostic["message"]


# Lexical origins


def test_an_imported_key_resolves_from_its_declaring_documents_folder(
    tmp_path: Path,
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  default:\n"
                "    imports: [{path: settings/shared.md, preset: strict}]\n",
                "# Entry\n\nRead [the base](rules/base.md).\n",
            ),
            "settings/shared.md": document(
                "  strict:\n    subst: {pairs: [{../rules/base.md: strict.md}]}\n"
            ),
            "rules/base.md": PLAIN + "# Base\n\nThe base rules.\n",
            "rules/strict.md": PLAIN + "# Strict\n\nThe strict rules.\n",
            "settings/strict.md": PLAIN + "# Wrong\n\nNot the substitute.\n",
        },
    )
    one = run(tmp_path, "entry.md")
    assert one.status == 0, one.stderr
    assert "The strict rules." in one.bundle
    assert "The base rules." not in one.bundle
    assert "Not the substitute." not in one.bundle


def test_an_imported_section_key_is_looked_up_before_a_whole_document_key(
    tmp_path: Path,
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  default:\n    imports: [{path: settings.md, preset: keys}]\n",
                "# Entry\n\nRead [the checks](rules.md#checks).\n",
            ),
            "settings.md": document(
                "  keys:\n    subst:\n      pairs:\n"
                "        - {rules.md: whole.md}\n"
                "        - {rules.md#checks: section.md#replaced}\n"
            ),
            "rules.md": PLAIN + "# Rules\n\n## Checks\n\nThe ordinary checks.\n",
            "whole.md": PLAIN + "# Whole\n\nThe whole replacement.\n",
            "section.md": PLAIN
            + "# Section\n\n## Replaced\n\nThe section replacement.\n",
        },
    )
    one = run(tmp_path, "entry.md")
    assert one.status == 0, one.stderr
    assert "The section replacement." in one.bundle
    assert "The whole replacement." not in one.bundle


def test_one_preset_importing_another_of_the_same_document_resolves_as_any_import(
    tmp_path: Path,
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  default:\n    imports: [{path: entry.md, preset: strict}]\n"
                "  strict:\n    subst: {pairs: [{rules.md: strict-rules.md}]}\n",
                "# Entry\n\nRead [the rules](rules.md).\n",
            ),
            "rules.md": PLAIN + "# Rules\n\nThe ordinary rules.\n",
            "strict-rules.md": PLAIN + "# Strict\n\nThe strict rules.\n",
        },
    )
    one = run(tmp_path, "entry.md")
    assert one.status == 0, one.stderr
    assert "The strict rules." in one.bundle
    assert PRESET_UNUSED not in codes(one)


def test_a_chain_within_one_file_flattens_into_the_receiving_preset(
    tmp_path: Path,
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  default:\n    imports: [{path: entry.md, preset: first}]\n"
                "  first:\n    imports: [{path: entry.md, preset: second}]\n"
                "  second:\n    subst: {pairs: [{rules.md: strict-rules.md}]}\n",
                "# Entry\n\nRead [the rules](rules.md).\n",
            ),
            "rules.md": PLAIN + "# Rules\n\nThe ordinary rules.\n",
            "strict-rules.md": PLAIN + "# Strict\n\nThe strict rules.\n",
        },
    )
    one = run(tmp_path, "entry.md")
    assert one.status == 0, one.stderr
    assert "The strict rules." in one.bundle
    assert codes(one) == []


def test_a_subst_pair_naming_the_import_path_leaves_the_import_reading_it(
    tmp_path: Path,
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  default:\n"
                "    imports: [{path: settings.md, preset: strict}]\n"
                "    subst: {pairs: [{settings.md: other.md}]}\n",
                "# Entry\n\nRead [the rules](rules.md) and [settings](settings.md).\n",
            ),
            "settings.md": document(
                "  strict:\n    subst: {pairs: [{rules.md: strict-rules.md}]}\n"
            ),
            "other.md": document(
                "  strict:\n    subst: {pairs: [{rules.md: other-rules.md}]}\n"
            ),
            "rules.md": PLAIN + "# Rules\n\nThe ordinary rules.\n",
            "strict-rules.md": PLAIN + "# Strict\n\nThe strict rules.\n",
            "other-rules.md": PLAIN + "# Other\n\nThe other rules.\n",
        },
    )
    one = run(tmp_path, "entry.md")
    assert one.status == 0, one.stderr
    assert "The strict rules." in one.bundle
    assert "The other rules." not in one.bundle


# One identity, one resolution


def declared(root: Path, name: str) -> Conversion:
    """The settings one document of a tree declares, as a run decodes them."""
    return declaration(
        (root / name).read_text(),
        file=name,
        max_bytes=in_force({}).of(FILE_BYTES),
        max_depth=64,
    )


def diamond(root: Path) -> None:
    """A receiving preset importing two presets that each import one declaration."""
    sources(
        root,
        {
            "entry.md": document(
                "  default:\n"
                "    imports:\n"
                "      - {path: left.md, preset: left}\n"
                "      - {path: right.md, preset: right}\n",
                "# Entry\n\nRead [the rules](rules.md).\n",
            ),
            "left.md": document(
                "  left:\n    imports: [{path: base.md, preset: base}]\n"
            ),
            "right.md": document(
                "  right:\n    imports: [{path: base.md, preset: base}]\n"
            ),
            "base.md": document(
                "  base:\n    subst: {pairs: [{rules.md: strict-rules.md}]}\n"
            ),
            "rules.md": PLAIN + "# Rules\n\nThe ordinary rules.\n",
            "strict-rules.md": PLAIN + "# Strict\n\nThe strict rules.\n",
        },
    )


def test_a_declaration_reached_along_two_chains_is_one_origin(tmp_path: Path) -> None:
    diamond(tmp_path)
    imports = Resolver(tmp_path, in_force({}), lambda _document, _preset: None)
    conversion = declared(tmp_path, "entry.md")
    flat = imports.flatten("entry.md", conversion, (), 0, ())
    [pair] = flat.default.substs
    [origin] = pair.origins
    assert (origin.document, origin.preset) == ("base.md", "base")
    assert origin.imports == (
        ("entry.md", "default"),
        ("left.md", "left"),
        ("right.md", "right"),
    )
    assert flat.default.imported == (
        ("left.md", "left"),
        ("base.md", "base"),
        ("right.md", "right"),
    )
    assert set(imports.targets) == {"left.md", "right.md", "base.md"}
    one = run(tmp_path, "entry.md")
    assert one.status == 0, one.stderr
    assert "The strict rules." in one.bundle


def test_a_preset_importing_itself_is_a_cycle(tmp_path: Path) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  default:\n    imports: [{path: entry.md, preset: Default}]\n"
            )
        },
    )
    diagnostic = refusal(run(tmp_path, "entry.md"), 1, IMPORT_CYCLE)
    assert diagnostic["chain"] == ["entry.md default", "entry.md default"]
    assert at(diagnostic) == ("entry.md", 4, 15)
    assert "related" not in diagnostic


def test_two_documents_importing_each_other_name_the_chain_from_the_return(
    tmp_path: Path,
) -> None:
    sources(
        tmp_path,
        {
            "cycle-a.md": document(
                "  default:\n    imports:\n      - path: cycle-a.md\n"
                "        preset: first\n"
                "  first:\n    imports:\n      - path: cycle-b.md\n"
                "        preset: second\n"
            ),
            "cycle-b.md": document(
                "  second:\n    imports:\n      - path: cycle-a.md\n"
                "        preset: first\n"
            ),
        },
    )
    diagnostic = refusal(run(tmp_path, "cycle-a.md"), 1, IMPORT_CYCLE)
    assert diagnostic["chain"] == [
        "cycle-a.md first",
        "cycle-b.md second",
        "cycle-a.md first",
    ]
    assert at(diagnostic) == ("cycle-a.md", 9, 9)
    assert [
        (one["file"], one["line"], one["column"]) for one in diagnostic["related"]
    ] == [("cycle-b.md", 5, 9)]


# Conflicts


def conflicting(root: Path, entry: str, **more: str) -> dict[str, Any]:
    """The invalid usage one tree's flattening refuses."""
    sources(
        root,
        {
            "entry.md": entry,
            "settings.md": document(
                "  strict:\n    subst: {pairs: [{rules.md: strict-rules.md}]}\n"
                "  lenient:\n    subst: {pairs: [{rules.md: lenient-rules.md}]}\n"
                "  fast:\n    levels: {judgement: haiku}\n"
                "  slow:\n    levels: {judgement: opus}\n"
                "  nested:\n    imports: [{path: settings.md, preset: lenient}]\n"
            ),
            "rules.md": PLAIN + "# Rules\n\nThe ordinary rules.\n",
            "strict-rules.md": PLAIN + "# Strict\n\nThe strict rules.\n",
            "lenient-rules.md": PLAIN + "# Lenient\n\nThe lenient rules.\n",
            **more,
        },
    )
    return refusal(run(root, "entry.md"), 2, INVALID_USAGE)


def test_an_import_and_the_receiving_presets_own_pair_apart_are_refused(
    tmp_path: Path,
) -> None:
    diagnostic = conflicting(
        tmp_path,
        document(
            "  default:\n"
            "    imports: [{path: settings.md, preset: strict}]\n"
            "    subst: {pairs: [{rules.md: lenient-rules.md}]}\n",
            "# Entry\n\nRead [the rules](rules.md).\n",
        ),
    )
    assert at(diagnostic)[0] == "entry.md"
    [related] = diagnostic["related"]
    assert related["file"] == "settings.md"


def test_two_imports_mapping_one_level_apart_are_refused(tmp_path: Path) -> None:
    diagnostic = conflicting(
        tmp_path,
        document(
            "  default:\n"
            "    imports:\n"
            "      - {path: settings.md, preset: fast}\n"
            "      - {path: settings.md, preset: slow}\n",
            "# Entry\n\nBody.\n",
        ),
    )
    assert "levels" in diagnostic["message"]
    assert at(diagnostic)[0] == "settings.md"
    assert diagnostic["related"][0]["file"] == "settings.md"


def test_a_nested_import_and_a_direct_one_apart_are_refused(tmp_path: Path) -> None:
    diagnostic = conflicting(
        tmp_path,
        document(
            "  default:\n"
            "    imports:\n"
            "      - {path: settings.md, preset: strict}\n"
            "      - {path: settings.md, preset: nested}\n",
            "# Entry\n\nRead [the rules](rules.md).\n",
        ),
    )
    assert "rules.md -> lenient-rules.md" in diagnostic["message"]


def test_imported_levels_apart_refuse_on_a_preset_the_entry_does_not_put_in_force(
    tmp_path: Path,
) -> None:
    conflicting(
        tmp_path,
        document(
            "  unused:\n"
            "    imports:\n"
            "      - {path: settings.md, preset: fast}\n"
            "      - {path: settings.md, preset: slow}\n",
            "# Entry\n\nBody.\n",
        ),
    )


def test_two_imports_stating_one_value_coalesce(tmp_path: Path) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  default:\n"
                "    imports:\n"
                "      - {path: settings.md, preset: strict}\n"
                "      - {path: other.md, preset: strict}\n",
                "# Entry\n\nRead [the rules](rules.md).\n",
            ),
            "settings.md": document(
                "  strict:\n    subst: {pairs: [{rules.md: strict-rules.md}]}\n"
            ),
            "other.md": document(
                "  strict:\n    subst: {pairs: [{./rules.md: ./strict-rules.md}]}\n"
            ),
            "rules.md": PLAIN + "# Rules\n\nThe ordinary rules.\n",
            "strict-rules.md": PLAIN + "# Strict\n\nThe strict rules.\n",
        },
    )
    one = run(tmp_path, "--ledger", "entry.md")
    assert one.status == 0, one.stderr
    assert "The strict rules." in one.bundle
    assert codes(one) == []


def test_default_and_a_selected_preset_importing_one_key_apart_take_the_selected(
    tmp_path: Path,
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": PLAIN + '# Entry\n\nRead [the worker](worker.md "tight").\n',
            "worker.md": document(
                "  default:\n    imports: [{path: settings.md, preset: lenient}]\n"
                "  tight:\n    imports: [{path: settings.md, preset: strict}]\n",
                "# Worker\n\nRead [the rules](rules.md).\n",
            ),
            "settings.md": document(
                "  strict:\n    subst: {pairs: [{rules.md: strict-rules.md}]}\n"
                "  lenient:\n    subst: {pairs: [{rules.md: lenient-rules.md}]}\n"
            ),
            "rules.md": PLAIN + "# Rules\n\nThe ordinary rules.\n",
            "strict-rules.md": PLAIN + "# Strict\n\nThe strict rules.\n",
            "lenient-rules.md": PLAIN + "# Lenient\n\nThe lenient rules.\n",
        },
    )
    one = run(tmp_path, "entry.md")
    assert one.status == 0, one.stderr
    assert "The strict rules." in one.bundle
    assert "The lenient rules." not in one.bundle


def test_two_presets_one_tag_list_selects_importing_one_key_apart_are_refused(
    tmp_path: Path,
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": PLAIN
            + '# Entry\n\nRead [the worker](worker.md "tight, loose").\n',
            "worker.md": document(
                "  tight:\n    imports: [{path: settings.md, preset: strict}]\n"
                "  loose:\n    imports: [{path: settings.md, preset: lenient}]\n",
                "# Worker\n\nRead [the rules](rules.md).\n",
            ),
            "settings.md": document(
                "  strict:\n    subst: {pairs: [{rules.md: strict-rules.md}]}\n"
                "  lenient:\n    subst: {pairs: [{rules.md: lenient-rules.md}]}\n"
            ),
            "rules.md": PLAIN + "# Rules\n\nThe ordinary rules.\n",
            "strict-rules.md": PLAIN + "# Strict\n\nThe strict rules.\n",
            "lenient-rules.md": PLAIN + "# Lenient\n\nThe lenient rules.\n",
        },
    )
    diagnostic = refusal(run(tmp_path, "entry.md"), 2, INVALID_USAGE)
    assert at(diagnostic)[0] == "settings.md"
    assert diagnostic["related"][0]["file"] == "settings.md"


def test_two_including_references_whose_presets_import_one_key_apart_are_refused(
    tmp_path: Path,
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": PLAIN
            + '# Entry\n\nRead [one](worker.md "tight") and '
            + '[two](worker.md#more "loose").\n',
            "worker.md": document(
                "  tight:\n    imports: [{path: settings.md, preset: strict}]\n"
                "  loose:\n    imports: [{path: settings.md, preset: lenient}]\n",
                "# Worker\n\nRead [the rules](rules.md).\n\n## More\n\nMore.\n",
            ),
            "settings.md": document(
                "  strict:\n    subst: {pairs: [{rules.md: strict-rules.md}]}\n"
                "  lenient:\n    subst: {pairs: [{rules.md: lenient-rules.md}]}\n"
            ),
            "rules.md": PLAIN + "# Rules\n\nThe ordinary rules.\n",
            "strict-rules.md": PLAIN + "# Strict\n\nThe strict rules.\n",
            "lenient-rules.md": PLAIN + "# Lenient\n\nThe lenient rules.\n",
        },
    )
    refusal(run(tmp_path, "entry.md"), 2, INVALID_USAGE)


def layered(root: Path) -> None:
    """An imported writer-local pair, an entry run pair and a stub pair for one key."""
    sources(
        root,
        {
            "entry.md": document(
                "  fixture:\n    subst: {scope: run, pairs: []}\n"
                "    imports: [{path: settings.md, preset: run}]\n"
                "  recorded:\n    stub: Reads the recorded rules.\n"
                "    subst: {scope: run, pairs: []}\n"
                "    imports: [{path: settings.md, preset: stub}]\n",
                "# Entry\n\nRun [⇉ the worker](worker.md).\n",
            ),
            "worker.md": document(
                "  default:\n    imports: [{path: settings.md, preset: local}]\n",
                "# Worker\n\nRead [the rules](rules.md).\n",
            ),
            "settings.md": document(
                "  local:\n    subst: {pairs: [{rules.md: local-rules.md}]}\n"
                "  run:\n    subst: {pairs: [{rules.md: run-rules.md}]}\n"
                "  stub:\n    subst: {pairs: [{rules.md: stub-rules.md}]}\n"
            ),
            "rules.md": PLAIN + "# Rules\n\nThe ordinary rules.\n",
            "local-rules.md": PLAIN + "# Local\n\nThe local rules.\n",
            "run-rules.md": PLAIN + "# Run\n\nThe run rules.\n",
            "stub-rules.md": PLAIN + "# Stub\n\nThe stub rules.\n",
        },
    )


@pytest.mark.parametrize(
    ("entry", "carried"),
    [
        ('[Run](entry.md "fixture, recorded")', "The stub rules."),
        ('[Run](entry.md "fixture")', "The run rules."),
        ("entry.md", "The local rules."),
    ],
)
def test_an_imported_writer_local_pair_yields_to_the_run_pair_and_the_stub(
    tmp_path: Path, entry: str, carried: str
) -> None:
    layered(tmp_path)
    one = run(tmp_path, entry)
    assert one.status == 0, one.stderr
    [worker] = [text for name, text in one.bundles.items() if name.startswith("worker")]
    assert carried in worker


# Scope and reach


def test_an_imported_preset_bundles_as_its_inline_control(tmp_path: Path) -> None:
    tree(tmp_path / "inline", "inline")
    tree(tmp_path / "proposed", "proposed")
    inline = run(tmp_path / "inline", "entry.md")
    imported = run(tmp_path / "proposed", "entry.md")
    assert (inline.status, imported.status) == (0, 0), imported.stderr
    assert imported.bundles == inline.bundles
    assert codes(imported) == codes(inline) == []
    assert "Shared Settings" not in "".join(imported.bundles.values())


def scoped(root: Path, settings: str) -> None:
    """The run-scope or stub control, its entry receiving the imported pair."""
    tree(root, "proposed")
    written(
        root,
        "entry.md",
        document(settings, "# Run Review\n\nRun [\u21c9 Review Subject](worker.md).\n"),
    )
    written(
        root,
        "worker.md",
        PLAIN
        + "# Review Subject\n\nReview the [subject](subject.md) under the "
        + "[rules](shared/rules.md).\n",
    )


def inline(root: Path, settings: str, entry: str) -> Run:
    """The run of a control's inline counterpart, its pair stated in place."""
    scoped(root, settings)
    (root / "shared/settings.md").unlink()
    return run(root, entry)


FIXTURE = (
    "  fixture:\n    subst:\n      scope: run\n      pairs: []\n"
    "    imports:\n      - path: shared/settings.md\n        preset: strict\n"
)
INLINE_FIXTURE = (
    "  fixture:\n    subst:\n      scope: run\n"
    "      pairs: [{shared/rules.md: strict-rules.md}]\n"
)
INLINE_RECORDED = (
    "  recorded:\n    stub: Reads the strict rules in place of the ordinary ones.\n"
    "    subst:\n      scope: run\n"
    "      pairs: [{shared/rules.md: strict-rules.md}]\n"
)
RECORDED = (
    "  recorded:\n    stub: Reads the strict rules in place of the ordinary ones.\n"
    "    subst:\n      scope: run\n      pairs: []\n"
    "    imports:\n      - path: shared/settings.md\n        preset: strict\n"
)


def test_a_run_scoped_entry_preset_receiving_imported_pairs_bundles_as_inline(
    tmp_path: Path,
) -> None:
    scoped(tmp_path / "proposed", FIXTURE)
    one = run(tmp_path / "proposed", '[Run](entry.md "fixture")')
    assert one.status == 0, one.stderr
    assert one.stderr == ""
    stated = inline(tmp_path / "inline", INLINE_FIXTURE, '[Run](entry.md "fixture")')
    assert stated.status == 0, stated.stderr
    assert one.bundles == stated.bundles


def test_a_stub_receiving_imported_pairs_stands_in_with_one_warning(
    tmp_path: Path,
) -> None:
    scoped(tmp_path / "proposed", RECORDED)
    one = run(tmp_path / "proposed", '[Run](entry.md "recorded")')
    assert one.status == 0, one.stderr
    assert codes(one) == ["W_SUBST_USED"]
    stated = inline(tmp_path / "inline", INLINE_RECORDED, '[Run](entry.md "recorded")')
    assert codes(stated) == ["W_SUBST_USED"]
    assert one.bundles == stated.bundles


def test_a_stub_receiving_imported_pairs_without_run_scope_is_refused(
    tmp_path: Path,
) -> None:
    scoped(
        tmp_path,
        "  recorded:\n    stub: Reads the strict rules.\n"
        "    imports:\n      - path: shared/settings.md\n        preset: strict\n",
    )
    diagnostic = refusal(
        run(tmp_path, '[Run](entry.md "recorded")'), 1, INVALID_CONVERSION_METADATA
    )
    assert at(diagnostic)[0] == "entry.md"


@pytest.mark.parametrize(
    ("settings", "code", "status"),
    [(FIXTURE, INVALID_USAGE, 2), (RECORDED, STUB_OFF_ENTRY, 1)],
)
@pytest.mark.parametrize("cached", [False, True])
def test_a_run_scoped_receiving_preset_activated_off_the_entry_is_refused(
    tmp_path: Path, settings: str, code: str, status: int, cached: bool
) -> None:
    tree(tmp_path, "proposed")
    name = settings.split(":")[0].strip()
    written(tmp_path, "worker.md", document(settings, "# Worker\n\nBody.\n"))
    links = f'Read [the worker](worker.md "{name}").\n'
    if cached:
        links = "Read [the worker](worker.md).\n\n" + links
    written(tmp_path, "entry.md", PLAIN + "# Entry\n\n" + links)
    refusal(run(tmp_path, "entry.md"), status, code)


def test_imported_levels_on_a_dispatched_target_publish_no_model(
    tmp_path: Path,
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  default:\n    levels: {judgement: opus}\n",
                "# Entry\n\nRun [⇉ the worker](worker.md).\n",
            ),
            "worker.md": document(
                "  default:\n    level: judgement\n"
                "    imports: [{path: settings.md, preset: models}]\n",
                "# Worker\n\nBody.\n",
            ),
            "settings.md": document("  models:\n    levels: {judgement: haiku}\n"),
        },
    )
    one = run(tmp_path, "entry.md")
    assert one.status == 0, one.stderr
    assert " on opus" in one.bundle
    assert "haiku" not in one.bundle


def test_a_composed_copy_and_a_brief_route_by_their_own_imports(
    tmp_path: Path,
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": PLAIN
            + '# Entry\n\n[↳ Checks](part.md#checks "tight")\n\n'
            + 'Run [⇉ the worker](worker.md "briefed").\n',
            "part.md": document(
                "  tight:\n    imports: [{path: settings.md, preset: strict}]\n",
                "# Part\n\n## Checks\n\nRead [the rules](rules.md).\n",
            ),
            "worker.md": document(
                "  briefed:\n    brief: '#given'\n"
                "    imports: [{path: settings.md, preset: strict}]\n",
                "# Worker\n\n## Given\n\nRead [the rules](rules.md).\n\n"
                "## Work\n\nWork.\n",
            ),
            "settings.md": document(
                "  strict:\n    subst: {pairs: [{rules.md: strict-rules.md}]}\n"
            ),
            "rules.md": PLAIN + "# Rules\n\nThe ordinary rules.\n",
            "strict-rules.md": PLAIN + "# Strict\n\nThe strict rules.\n",
        },
    )
    one = run(tmp_path, "entry.md")
    assert one.status == 0, one.stderr
    assert "The ordinary rules." not in "".join(one.bundles.values())
    assert all(
        "strict-rules.md" in text or "The strict rules." in text
        for text in one.bundles.values()
    )


def deferring(root: Path, link: str, worker: str) -> None:
    """An entry deferring to a worker whose import names `absent.md` or settings."""
    sources(
        root,
        {
            "entry.md": PLAIN + f"# Entry\n\n{link}\n",
            "worker.md": worker,
            "settings.md": document(
                "  strict:\n    subst: {pairs: [{rules.md: strict-rules.md}]}\n"
                "  fast:\n    levels: {judgement: haiku}\n"
                "  slow:\n    levels: {judgement: opus}\n"
            ),
            "rules.md": PLAIN + "# Rules\n\nThe ordinary rules.\n",
            "strict-rules.md": PLAIN + "# Strict\n\nThe strict rules.\n",
            "codex.md": PLAIN + "# Codex\n\nCodex.\n",
        },
    )


MISSING = document(
    "  default:\n    imports: [{path: absent.md, preset: strict}]\n",
    "# Worker\n\nRead [the rules](rules.md).\n",
)


def test_a_plain_deferral_resolves_no_import_and_its_later_run_does(
    tmp_path: Path,
) -> None:
    deferring(tmp_path, "[¬ Later](worker.md).", MISSING)
    one = run(tmp_path, "entry.md")
    assert one.status == 0, one.stderr
    refusal(run(tmp_path, "worker.md"), 1, TARGET_NOT_FOUND)


GROUPED = (
    "  Codex:\n    choice: {group: Harness, states: Run Codex.}\n"
    "    imports: [{path: settings.md, preset: strict}]\n"
)


def test_a_selector_deferral_validates_its_targets_imports(tmp_path: Path) -> None:
    deferring(
        tmp_path,
        '[¬ Later](worker.md "?harness").',
        document(GROUPED, "# Worker\n\nRead [the rules](rules.md).\n"),
    )
    one = run(tmp_path, "entry.md")
    assert one.status == 0, one.stderr
    written(
        tmp_path,
        "worker.md",
        document(
            GROUPED.replace("settings.md", "absent.md"),
            "# Worker\n\nRead [the rules](rules.md).\n",
        ),
    )
    refusal(run(tmp_path, "entry.md"), 1, TARGET_NOT_FOUND)


def test_a_selector_deferral_refuses_its_targets_imported_levels_apart(
    tmp_path: Path,
) -> None:
    deferring(
        tmp_path,
        '[¬ Later](worker.md "?harness").',
        document(
            GROUPED
            + "    levels: {judgement: opus}\n"
            + "  default:\n"
            + "    imports:\n"
            + "      - {path: settings.md, preset: fast}\n"
            + "      - {path: settings.md, preset: slow}\n",
            "# Worker\n\nRead [the rules](rules.md).\n",
        ),
    )
    refusal(run(tmp_path, "entry.md"), 2, INVALID_USAGE)


def test_an_alternative_whose_imported_pair_routes_content_is_relevant(
    tmp_path: Path,
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": PLAIN + "# Entry\n\nRead [the worker](worker.md).\n",
            "worker.md": document(
                GROUPED
                + "  Claude:\n    choice: {group: Harness, states: Run Claude.}\n",
                "# Worker\n\nRead [the rules](rules.md).\n",
            ),
            "settings.md": document(
                "  strict:\n    subst: {pairs: [{rules.md: strict-rules.md}]}\n"
            ),
            "rules.md": PLAIN + "# Rules\n\nThe ordinary rules.\n",
            "strict-rules.md": PLAIN + "# Strict\n\nThe strict rules.\n",
        },
    )
    refusal(run(tmp_path, "entry.md"), 2, ALTERNATIVE_UNRESOLVED)
    written(
        tmp_path,
        "entry.md",
        PLAIN + '# Entry\n\nRead [the worker](worker.md "Codex").\n',
    )
    picked = run(tmp_path, "entry.md")
    assert picked.status == 0, picked.stderr
    assert "The strict rules." in picked.bundle


# Warnings and budgets


def test_an_imported_pair_warns_once_where_no_importer_names_its_key(
    tmp_path: Path,
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": PLAIN + "# Entry\n\nRead [one](one.md) and [two](two.md).\n",
            "one.md": document(
                "  default:\n    imports: [{path: settings.md, preset: shared}]\n",
                "# One\n\nRead [the rules](rules.md).\n",
            ),
            "two.md": document(
                "  default:\n    imports: [{path: settings.md, preset: shared}]\n",
                "# Two\n\nNo link names a key.\n",
            ),
            "settings.md": document(
                "  shared:\n    subst:\n      pairs:\n"
                "        - {rules.md: strict-rules.md}\n"
                "        - {notes.md: strict-notes.md}\n"
            ),
            "rules.md": PLAIN + "# Rules\n\nThe ordinary rules.\n",
            "strict-rules.md": PLAIN + "# Strict\n\nThe strict rules.\n",
            "strict-notes.md": PLAIN + "# Notes\n\nThe strict notes.\n",
        },
    )
    one = run(tmp_path, "entry.md")
    assert one.status == 0, one.stderr
    [warning] = one.diagnostics()
    assert warning["code"] == SUBST_UNUSED
    assert warning["source"] == "notes.md"
    assert "prosiform.shared in 'settings.md'" in warning["message"]


def test_an_imported_preset_of_a_bundled_document_is_not_unused(
    tmp_path: Path,
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  default:\n    imports: [{path: settings.md, preset: strict}]\n",
                "# Entry\n\nRead [the rules](rules.md) and [settings](settings.md).\n",
            ),
            "settings.md": document(
                "  strict:\n    subst: {pairs: [{rules.md: strict-rules.md}]}\n",
                "# Settings\n\nThe settings page.\n",
            ),
            "rules.md": PLAIN + "# Rules\n\nThe ordinary rules.\n",
            "strict-rules.md": PLAIN + "# Strict\n\nThe strict rules.\n",
        },
    )
    one = run(tmp_path, "entry.md")
    assert one.status == 0, one.stderr
    assert "The settings page." in one.bundle
    assert codes(one) == []


@pytest.mark.parametrize("budget", [FILES, FILE_BYTES, INPUT_BYTES])
def test_a_target_counts_toward_each_budget_at_and_one_past_it(
    tmp_path: Path, budget: Any
) -> None:
    """The entry bundle opens the entry, the worker it dispatches to and the
    settings both import; the worker bundle opens the worker and the settings.
    The subject and rules declare nothing, so neither is opened as a source."""
    tree(tmp_path, "proposed")
    settings = tmp_path / "shared/settings.md"
    settings.write_text(settings.read_text() + "x" * 4096 + "\n")
    sizes = {
        name: (tmp_path / name).stat().st_size
        for name in ("entry.md", "worker.md", "shared/settings.md")
    }
    limit = (
        3
        if budget is FILES
        else sizes["shared/settings.md"]
        if budget is FILE_BYTES
        else sum(sizes.values())
    )
    at_limit = run(tmp_path, "--budget", f"{budget.name}={limit}", "entry.md")
    assert at_limit.status == 0, at_limit.stderr
    past = run(tmp_path, "--budget", f"{budget.name}={limit - 1}", "entry.md")
    assert past.status == 1
    assert codes(past) == [RESOURCE_LIMIT]


@pytest.mark.parametrize("budget", [FILES, FILE_BYTES, INPUT_BYTES])
def test_a_target_crossing_a_budget_is_reported_as_a_source(
    tmp_path: Path, budget: Any
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  default:\n"
                "    imports: [{path: shared/settings.md, preset: models}]\n"
            ),
            "shared/settings.md": document(
                "  models:\n    levels: {judgement: opus}\n",
                "# Settings\n\n" + "x" * 256 + "\n",
            ),
        },
    )
    entry, settings = (
        (tmp_path / name).stat().st_size for name in ("entry.md", "shared/settings.md")
    )
    limit = (
        1
        if budget is FILES
        else entry
        if budget is FILE_BYTES
        else entry + settings - 1
    )
    past = run(tmp_path, "--budget", f"{budget.name}={limit}", "entry.md")
    diagnostic = refusal(past, 1, RESOURCE_LIMIT)
    assert diagnostic["message"].startswith(
        "the source 'shared/settings.md' cannot be safely indexed: "
    )
    assert budget.name in diagnostic["message"]
    assert diagnostic["reference"] == "shared/settings.md"
    assert diagnostic["source"] == "shared/settings.md"
    assert diagnostic["chain"] == ["entry.md", "shared/settings.md"]
    assert "location" not in diagnostic


def test_a_listed_target_crossing_file_bytes_is_reported_as_a_source(
    tmp_path: Path,
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  default:\n"
                "    imports: [{path: shared/settings.md, preset: models}]\n"
            ),
            "shared/settings.md": document(
                "  models:\n"
                "    levels: {judgement: opus, drafting: sonnet, checking: haiku}\n"
            ),
        },
    )
    listed = run(tmp_path, "--presets", "entry.md", "--budget", "file-bytes=90")
    diagnostic = refusal(listed, 1, RESOURCE_LIMIT)
    assert diagnostic["message"].startswith(
        "the source 'shared/settings.md' cannot be safely indexed: "
    )
    assert diagnostic["source"] == "shared/settings.md"
    assert diagnostic["chain"] == ["entry.md", "shared/settings.md"]
    assert "location" not in diagnostic


def test_a_resolver_reads_each_target_once(tmp_path: Path) -> None:
    diamond(tmp_path)
    imports = Resolver(tmp_path, in_force({}), lambda _document, _preset: None)
    conversion = declared(tmp_path, "entry.md")
    imports.flatten("entry.md", conversion, (), 0, ())
    assert imports.size == sum(
        (tmp_path / name).stat().st_size for name in ("left.md", "right.md", "base.md")
    )
    assert resolve("base.md").path in imports.targets
    again = imports.flatten("entry.md", conversion, (), 0, ())
    assert again == imports.flatten("entry.md", again, (), 0, ())


def test_an_import_target_changed_before_publication_refuses_the_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tree(tmp_path, "proposed")
    held = cli.recheck

    def changing(root: Path, captured: dict[str, Capture]) -> None:
        settings = tmp_path / "shared/settings.md"
        assert "shared/settings.md" in captured
        settings.write_text(settings.read_text() + "\nChanged.\n")
        held(root, captured)

    monkeypatch.setattr(cli, "recheck", changing)
    diagnostic = refusal(run(tmp_path, "entry.md"), 1, "E_SOURCE_CHANGED")
    assert "shared/settings.md" in diagnostic["message"]


# Review findings: walks, cache keys, deferred reads and usage


@pytest.mark.parametrize("linked", [False, True])
def test_a_second_walk_to_a_target_already_read_is_held_to_access(
    tmp_path: Path, linked: bool
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  default:\n"
                "    imports:\n"
                "      - {path: settings.md, preset: fast}\n"
                "      - {path: folder/../settings.md, preset: fast}\n",
                "# Entry\n\nBody.\n",
            ),
            "settings.md": document("  fast:\n    levels: {judgement: haiku}\n"),
            "real/note.md": PLAIN + "# Note\n",
        },
    )
    if linked:
        (tmp_path / "folder").symlink_to("real")
        refusal(run(tmp_path, "entry.md"), 1, "E_SOURCE_SYMLINK")
    else:
        refusal(run(tmp_path, "entry.md"), 1, TARGET_NOT_FOUND)
        (tmp_path / "folder").mkdir()
        one = run(tmp_path, "entry.md")
        assert one.status == 0, one.stderr


def test_two_receiving_presets_one_name_matches_flatten_apart(tmp_path: Path) -> None:
    sources(
        tmp_path,
        {
            "entry.md": PLAIN + '# Entry\n\nRead [the worker](worker.md "strict").\n',
            "worker.md": document(
                "  strict:\n    imports: [{path: settings.md, preset: one}]\n"
                "  Strict:\n    imports: [{path: settings.md, preset: two}]\n",
                "# Worker\n\nRead [the rules](rules.md).\n",
            ),
            "settings.md": document(
                "  one:\n    subst: {pairs: [{rules.md: strict-rules.md}]}\n"
                "  two:\n    subst: {pairs: [{rules.md: lenient-rules.md}]}\n"
            ),
            "rules.md": PLAIN + "# Rules\n\nThe ordinary rules.\n",
            "strict-rules.md": PLAIN + "# Strict\n\nThe strict rules.\n",
            "lenient-rules.md": PLAIN + "# Lenient\n\nThe lenient rules.\n",
        },
    )
    imports = Resolver(tmp_path, in_force({}), lambda _document, _preset: None)
    flat = imports.flatten("worker.md", declared(tmp_path, "worker.md"), (), 0, ())
    assert [
        (preset.name, [pair.substitute for pair in preset.substs])
        for preset in flat.presets
    ] == [("strict", ["strict-rules.md"]), ("Strict", ["lenient-rules.md"])]
    refusal(run(tmp_path, "entry.md"), 2, INVALID_USAGE)


def test_a_target_also_deferred_to_is_one_capture_counted_once(tmp_path: Path) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  default:\n    imports: [{path: settings.md, preset: fast}]\n",
                "# Entry\n\nLater, [\u00ac the settings](settings.md).\n",
            ),
            "settings.md": document(
                "  fast:\n    levels: {judgement: haiku}\n", "# Settings\n\nBody.\n"
            ),
        },
    )
    limit = sum(
        (tmp_path / name).stat().st_size for name in ("entry.md", "settings.md")
    )
    at_limit = run(tmp_path, "--budget", f"input-bytes={limit}", "entry.md")
    assert at_limit.status == 0, at_limit.stderr
    past = run(tmp_path, "--budget", f"input-bytes={limit - 1}", "entry.md")
    assert codes(past) == [RESOURCE_LIMIT]


def test_an_equal_declaration_one_importer_uses_raises_no_warning(
    tmp_path: Path,
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": PLAIN + "# Entry\n\nRead [one](one.md) and [two](two.md).\n",
            "one.md": document(
                "  default:\n"
                "    imports:\n"
                "      - {path: a.md, preset: a}\n"
                "      - {path: b.md, preset: b}\n",
                "# One\n\nRead [the rules](rules.md).\n",
            ),
            "two.md": document(
                "  default:\n    imports: [{path: b.md, preset: b}]\n",
                "# Two\n\nNo link names the key.\n",
            ),
            "a.md": document(
                "  a:\n    subst: {pairs: [{rules.md: strict-rules.md}]}\n"
            ),
            "b.md": document(
                "  b:\n    subst: {pairs: [{rules.md: strict-rules.md}]}\n"
            ),
            "rules.md": PLAIN + "# Rules\n\nThe ordinary rules.\n",
            "strict-rules.md": PLAIN + "# Strict\n\nThe strict rules.\n",
        },
    )
    one = run(tmp_path, "entry.md")
    assert one.status == 0, one.stderr
    assert codes(one) == []


def test_each_target_document_is_read_once_per_bundle(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    diamond(tmp_path)
    import prosiform.imports as imports_module
    from prosiform.access import read_source

    reads: list[str] = []

    def counting(*arguments: Any, **named: Any) -> Any:
        reads.append(arguments[1])
        return read_source(*arguments, **named)

    monkeypatch.setattr(imports_module, "read_source", counting)
    one = run(tmp_path, "entry.md")
    assert one.status == 0, one.stderr
    assert sorted(reads) == ["base.md", "left.md", "right.md"]


def test_a_long_acyclic_chain_within_one_file_flattens_within_the_budgets(
    tmp_path: Path,
) -> None:
    length = 2000
    presets = "".join(
        f"  p{at}:\n    imports: [{{path: entry.md, preset: p{at + 1}}}]\n"
        for at in range(length)
    )
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  default:\n    imports: [{path: entry.md, preset: p0}]\n"
                + presets
                + f"  p{length}:\n"
                + "    subst: {pairs: [{rules.md: strict-rules.md}]}\n",
                "# Entry\n\nRead [the rules](rules.md).\n",
            ),
            "rules.md": PLAIN + "# Rules\n\nThe ordinary rules.\n",
            "strict-rules.md": PLAIN + "# Strict\n\nThe strict rules.\n",
        },
    )
    one = run(tmp_path, "entry.md")
    assert one.status == 0, one.stderr
    assert "The strict rules." in one.bundle


def test_each_equal_declaration_warns_with_its_own_spelling_of_the_key(
    tmp_path: Path,
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  default:\n"
                "    imports:\n"
                "      - {path: a.md, preset: a}\n"
                "      - {path: sub/b.md, preset: b}\n",
                "# Entry\n\nNo link names the key.\n",
            ),
            "a.md": document(
                "  a:\n    subst: {pairs: [{rules.md: strict-rules.md}]}\n"
            ),
            "sub/b.md": document(
                "  b:\n    subst: {pairs: [{../rules.md: strict-rules.md}]}\n"
            ),
            "rules.md": PLAIN + "# Rules\n\nThe ordinary rules.\n",
            "strict-rules.md": PLAIN + "# Strict\n\nThe strict rules.\n",
        },
    )
    one = run(tmp_path, "entry.md")
    assert one.status == 0, one.stderr
    assert [(warning["code"], warning["source"]) for warning in one.diagnostics()] == [
        (SUBST_UNUSED, "rules.md"),
        (SUBST_UNUSED, "../rules.md"),
    ]
    assert "prosiform.b in 'sub/b.md'" in one.diagnostics()[1]["message"]
