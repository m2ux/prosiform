"""Resolve preset imports through a run: grammar, origins, conflicts, cycles and reach.

Each tree is bundled through the command. The imported and inline trees
state the same settings through the two supported authoring forms.
"""

from collections import Counter
from pathlib import Path
from textwrap import dedent
from typing import Any

import pytest
from test_cli import Run, invoke, written

from prosiform import cli
from prosiform import imports as resolution
from prosiform.closure import resolve
from prosiform.diagnostics import INVALID_USAGE
from prosiform.imports import IMPORT_CYCLE, Resolver
from prosiform.limits import FILE_BYTES, FILES, INPUT_BYTES, in_force
from prosiform.metadata import INVALID_CONVERSION_METADATA, Conversion, Preset, loaded
from prosiform.source import TARGET_NOT_FOUND, Capture, declaration, hashed

SUBST_UNUSED = "W_SUBST_UNUSED"
STUB_OFF_ENTRY = "E_STUB_OFF_ENTRY"
RESOURCE_LIMIT = "E_RESOURCE_LIMIT"
ALTERNATIVE_UNRESOLVED = "E_ALTERNATIVE_UNRESOLVED"


def yaml_settings(declarations: str) -> str:
    """A YAML settings file from consistently indented declarations."""
    return dedent(declarations)


def document(settings: str, body: str = "# Document\n\nBody.\n") -> str:
    """A document whose frontmatter states `settings` under `prosiform`."""
    return f"---\nprosiform:\n{settings}---\n{body}"


SETTINGS = """models:
  levels:
    judgement: gpt-6.1-sol
strict:
  subst:
    pairs:
      - rules.md: strict-rules.md
"""

PROPOSED_ENTRY = """---
prosiform:
  default:
    use:
      - shared/settings.yaml: [models]
---
# Run Review

Run [\u21c9 Review Subject](worker.md).
"""

PROPOSED_WORKER = """---
prosiform:
  default:
    level: judgement
    use:
      - shared/settings.yaml: [strict]
---
# Review Subject

Review the [subject](subject.md) under the [rules](shared/rules.md).
"""

INLINE_ENTRY = """---
prosiform:
  default:
    levels:
      judgement: gpt-6.1-sol
---
# Run Review

Run [\u21c9 Review Subject](worker.md).
"""

INLINE_WORKER = """---
prosiform:
  default:
    level: judgement
    subst:
      pairs:
        - shared/rules.md: strict-rules.md
---
# Review Subject

Review the [subject](subject.md) under the [rules](shared/rules.md).
"""


def tree(root: Path, form: str) -> None:
    """One frozen control tree: `proposed` imports, `inline` states in place."""
    proposed = form == "proposed"
    written(root, "entry.md", PROPOSED_ENTRY if proposed else INLINE_ENTRY)
    written(root, "worker.md", PROPOSED_WORKER if proposed else INLINE_WORKER)
    written(root, "subject.md", "# Subject\n\nThe subject under review.\n")
    written(root, "shared/rules.md", "# Rules\n\nThe ordinary rules.\n")
    written(root, "shared/strict-rules.md", "# Strict Rules\n\nThe strict rules.\n")
    if proposed:
        written(root, "shared/settings.yaml", SETTINGS)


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
        ("    use: {settings.yaml: [strict]}\n", 4),
        ("    use:\n      - settings.yaml\n", 5),
        ("    use:\n      - {}\n", 5),
        ("    use:\n      - {from: settings.yaml, presets: [strict]}\n", 5),
        (
            "    use:\n      - {settings.yaml: [strict], other.yaml: [strict]}\n",
            5,
        ),
        ("    use:\n      - {'': [strict]}\n", 5),
        ("    use:\n      - {settings.yaml: ['  ']}\n", None),
        (
            '    use:\n      - {"settings.yaml\\nother.md": [strict]}\n',
            5,
        ),
        ("    use:\n      - {7: [strict]}\n", 5),
    ],
)
def test_a_malformed_import_list_or_entry_is_refused_at_the_entry(
    tmp_path: Path, imports: str, line: int | None
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document("  default:\n" + imports),
            "settings.yaml": yaml_settings(
                "  strict:\n    levels: {judgement: opus}\n"
            ),
        },
    )
    one = run(tmp_path, "entry.md")
    if line is None:
        # A blank name is a string holding no line break; no preset matches it.
        refusal(one, 1, TARGET_NOT_FOUND)
        return
    diagnostic = refusal(one, 1, INVALID_CONVERSION_METADATA)
    assert at(diagnostic)[:2] == ("entry.md", line)
    assert "prosiform.default.use" in diagnostic["message"]


def test_the_former_imports_field_is_refused(tmp_path: Path) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  default:\n    imports: [{settings.yaml: [strict]}]\n"
            )
        },
    )
    diagnostic = refusal(run(tmp_path, "entry.md"), 1, INVALID_CONVERSION_METADATA)
    assert "unknown field prosiform.default.imports" in diagnostic["message"]


@pytest.mark.parametrize(
    ("imports", "location", "first"),
    [
        (
            "      - {settings.yaml: [strict]}\n      - {./settings.yaml: [strict]}\n",
            ("entry.md", 6, 9),
            ("entry.md", 5, 9),
        ),
        (
            "      - {settings.yaml: [strict, ' STRICT']}\n",
            ("entry.md", 5, 34),
            ("entry.md", 5, 26),
        ),
    ],
    ids=["one-file-two-entries", "one-name-twice"],
)
def test_a_repeated_import_is_refused_with_the_first_related(
    tmp_path: Path,
    imports: str,
    location: tuple[str, int, int],
    first: tuple[str, int, int],
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document("  default:\n    use:\n" + imports),
            "settings.yaml": yaml_settings(
                "  strict:\n    levels: {judgement: opus}\n"
            ),
        },
    )
    diagnostic = refusal(run(tmp_path, "entry.md"), 1, INVALID_CONVERSION_METADATA)
    assert at(diagnostic) == location
    [related] = diagnostic["related"]
    assert (related["file"], related["line"], related["column"]) == first


# Lexical origins


def test_an_imported_key_resolves_from_its_declaring_files_folder(
    tmp_path: Path,
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  default:\n    use: [{settings/shared.yaml: [strict]}]\n",
                "# Entry\n\nRead [the base](rules/base.md).\n",
            ),
            "settings/shared.yaml": yaml_settings(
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
                "  default:\n    use: [{settings.yaml: [keys]}]\n",
                "# Entry\n\nRead [the checks](rules.md#checks).\n",
            ),
            "settings.yaml": yaml_settings(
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


def test_a_chain_within_one_file_flattens_into_the_receiving_preset(
    tmp_path: Path,
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  default:\n    use: [{settings.yaml: [first]}]\n",
                "# Entry\n\nRead [the rules](rules.md).\n",
            ),
            "settings.yaml": (
                "first:\n  use: [{settings.yaml: [second]}]\n"
                "second:\n  subst: {pairs: [{rules.md: strict-rules.md}]}\n"
            ),
            "strict-rules.md": PLAIN + "# Strict\n\nThe strict rules.\n",
        },
    )
    one = run(tmp_path, "entry.md")
    assert one.status == 0, one.stderr
    assert "The strict rules." in one.bundle


def test_a_subst_pair_naming_the_import_path_leaves_the_import_reading_it(
    tmp_path: Path,
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  default:\n"
                "    use: [{settings.yaml: [strict]}]\n"
                "    subst: {pairs: [{settings.yaml: other.md}]}\n",
                "# Entry\n\n"
                "Read [the rules](rules.md) and [settings](settings.yaml).\n",
            ),
            "settings.yaml": yaml_settings(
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
                "    use:\n"
                "      - {left.yaml: [left]}\n"
                "      - {right.yaml: [right]}\n",
                "# Entry\n\nRead [the rules](rules.md).\n",
            ),
            "left.yaml": yaml_settings("  left:\n    use: [{base.yaml: [base]}]\n"),
            "right.yaml": yaml_settings("  right:\n    use: [{base.yaml: [base]}]\n"),
            "base.yaml": yaml_settings(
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
    assert (origin.document, origin.preset) == ("base.yaml", "base")
    assert origin.imports == (
        ("entry.md", "default"),
        ("left.yaml", "left"),
        ("right.yaml", "right"),
    )
    assert set(imports.targets) == {"left.yaml", "right.yaml", "base.yaml"}
    one = run(tmp_path, "entry.md")
    assert one.status == 0, one.stderr
    assert "The strict rules." in one.bundle


def test_a_preset_importing_itself_is_a_cycle(tmp_path: Path) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document("  default:\n    use: [{settings.yaml: [strict]}]\n"),
            "settings.yaml": ("strict:\n  use: [{settings.yaml: [strict]}]\n"),
        },
    )
    diagnostic = refusal(run(tmp_path, "entry.md"), 1, IMPORT_CYCLE)
    assert diagnostic["chain"] == ["settings.yaml strict", "settings.yaml strict"]
    assert at(diagnostic) == ("settings.yaml", 2, 26)
    assert "related" not in diagnostic


@pytest.mark.parametrize("selector", ["second", "'sec*'"])
def test_an_import_cycle_names_related_locations(tmp_path: Path, selector: str) -> None:
    to_second = f"first:\n  use: [{{cycle-b.yaml: [{selector}]}}]\n"
    sources(
        tmp_path,
        {
            "cycle-a.md": document("  default:\n    use: [{cycle-a.yaml: [first]}]\n"),
            "cycle-a.yaml": to_second,
            "cycle-b.yaml": ("second:\n  use: [{cycle-a.yaml: [first]}]\n"),
        },
    )
    diagnostic = refusal(run(tmp_path, "cycle-a.md"), 1, IMPORT_CYCLE)
    assert [
        (one["file"], one["line"], one["column"]) for one in diagnostic["related"]
    ] == [("cycle-b.yaml", 2, 25)]


def selecting(selectors: str, body: str = "# Document\n\nBody.\n") -> str:
    """An entry importing the given YAML selector list from one file."""
    return document(
        f"  default:\n    use: [{{settings.yaml: [{selectors}]}}]\n",
        body,
    )


@pytest.mark.parametrize(
    ("selectors", "settings", "code", "related"),
    [
        ("'strict-*'", "lenient: {}\n", TARGET_NOT_FOUND, []),
        (
            "'a*'",
            "Alpha: {}\nother: {}\n' alpha ': {}\n",
            INVALID_CONVERSION_METADATA,
            [("settings.yaml", 1), ("settings.yaml", 3)],
        ),
        (
            "'strict*', STRICT",
            "strict: {}\n",
            INVALID_CONVERSION_METADATA,
            [("entry.md", 4)],
        ),
        (
            "'*'",
            "'bad*name': {}\n",
            INVALID_CONVERSION_METADATA,
            [("settings.yaml", 1)],
        ),
        (
            "'strict*'",
            "strict:\n  stub: [Review]\n",
            INVALID_CONVERSION_METADATA,
            [("entry.md", 4)],
        ),
    ],
)
def test_a_wildcard_refusal_locates_the_selection_and_related_declarations(
    tmp_path: Path,
    selectors: str,
    settings: str,
    code: str,
    related: list[tuple[str, int]],
) -> None:
    sources(tmp_path, {"entry.md": selecting(selectors), "settings.yaml": settings})
    for options in ((), ("--presets",)):
        diagnostic = refusal(run(tmp_path, *options, "entry.md"), 1, code)
        where = ("settings.yaml", 2) if "[Review]" in settings else ("entry.md", 4)
        assert at(diagnostic)[:2] == where
        related_locations = diagnostic.get("related", [])
        assert [(one["file"], one["line"]) for one in related_locations] == related
        if selectors == "'strict*', STRICT":
            [first] = related_locations
            assert first["column"] < at(diagnostic)[2]


def test_a_wildcard_reaching_its_own_declaration_is_a_located_cycle(
    tmp_path: Path,
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": selecting("strict"),
            "settings.yaml": ("base: {}\nstrict:\n  use: [{settings.yaml: ['*']}]\n"),
        },
    )
    diagnostic = refusal(run(tmp_path, "entry.md"), 1, IMPORT_CYCLE)
    assert at(diagnostic) == ("settings.yaml", 3, 26)
    assert diagnostic["chain"] == ["settings.yaml strict", "settings.yaml strict"]


@pytest.mark.parametrize("name", [" Straße?[X]End ", "Straße?middle[X]beforeEnd"])
def test_a_wildcard_compares_whole_normalized_names_with_literal_punctuation(
    tmp_path: Path,
    name: str,
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": selecting("' STRASSE?**[X]*end '"),
            "settings.yaml": (
                "'preStraße?[X]End': {stub: Wrong prefix}\n"
                "'Straße?[X]End-tail': {stub: Wrong suffix}\n"
                "'StraßeQ[X]End': {stub: Question mark is literal}\n"
                "'Straße?XEnd': {stub: Brackets are literal}\n"
                f"'{name}': {{}}\n"
            ),
        },
    )
    one = run(tmp_path, "entry.md")
    assert one.status == 0, one.stderr


def test_a_broad_wildcard_matches_an_exact_list_with_one_capture_per_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    names = [f"unit-{index:04}" for index in reversed(range(1024))]
    body = (
        "# Review\n\nRead [the checks](policy.md#checks).\n\n## Checks\n\nEvidence.\n"
    )
    catalog = "".join(f"{name}: {{}}\n" for name in names[:-1]) + (
        "unit-0000: {subst: {pairs: [{'policy.md#checks': 'entry.md#checks'}]}}\n"
    )
    sources(
        tmp_path,
        {
            "entry.md": selecting("'relay-r*', relay-left", body),
            "settings.yaml": (
                "relay-left:\n  use: [{leaf.yaml: ['*']}]\n"
                "relay-right:\n  use: [{leaf.yaml: ['*']}]\n"
            ),
            "leaf.yaml": catalog,
        },
    )
    reads: list[str] = []
    flattened: list[tuple[str, str]] = []
    read, combined = resolution.read, resolution.combined

    def capture(*args: Any) -> Any:
        reads.append(args[1].path)
        return read(*args)

    def flatten(*args: Any) -> Preset:
        frame = args[0]
        flattened.append((frame.document, frame.preset.name))
        return combined(*args)

    monkeypatch.setattr(resolution, "read", capture)
    monkeypatch.setattr(resolution, "combined", flatten)
    controls: list[tuple[tuple[str, ...], Run]] = []
    for options in ((), ("--presets",)):
        wildcard = run(tmp_path, *options, "entry.md")
        assert wildcard.status == 0, wildcard.stderr
        if not options:
            assert "Read [the checks](#checks)." in wildcard.bundle
        assert reads == ["settings.yaml", "leaf.yaml"]
        assert [name for path, name in flattened if path == "leaf.yaml"] == names
        assert [name for path, name in flattened if path == "settings.yaml"] == [
            "relay-right",
            "relay-left",
        ]
        assert Counter(flattened) == {
            ("entry.md", "default"): 1,
            ("settings.yaml", "relay-left"): 1,
            ("settings.yaml", "relay-right"): 1,
            **{("leaf.yaml", name): 1 for name in names},
        }
        controls.append((options, wildcard))
        reads.clear()
        flattened.clear()
    settings = tmp_path / "settings.yaml"
    settings.write_text(settings.read_text().replace("'*'", ", ".join(names)))
    (tmp_path / "entry.md").write_text(selecting("relay-right, relay-left", body))
    for mode, wildcard in controls:
        assert run(tmp_path, *mode, "entry.md") == wildcard


@pytest.mark.parametrize(("selectors", "limit"), [("fast", 4), ("'*'", 8)])
def test_import_step_budget_refuses_the_first_step_over_the_limit(
    tmp_path: Path, selectors: str, limit: int
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": selecting(selectors),
            "settings.yaml": "fast: {levels: {review: opus}}\na: {}\nb: {}\n",
        },
    )
    for options in (("-c", "--ledger"), ("--presets",)):
        at_limit = run(
            tmp_path, "--budget", f"import-steps={limit}", *options, "entry.md"
        )
        assert at_limit.status == 0, at_limit.stderr
        if "--ledger" in options:
            ledger = loaded(at_limit.stdout, file="ledger.yaml", max_depth=64)
            assert isinstance(ledger, dict)
            assert ledger["invocation"]["budgets"]["import-steps"] == limit
        past = run(
            tmp_path, "--budget", f"import-steps={limit - 1}", *options, "entry.md"
        )
        diagnostic = refusal(past, 1, RESOURCE_LIMIT)
        assert past.stdout == ""
        assert f"reached {limit} preset selector" in diagnostic["message"]
        assert at(diagnostic)[:2] == ("entry.md", 4)
        assert diagnostic["chain"] == ["entry.md", "settings.yaml"]


def test_cached_wildcard_matches_charge_each_edge_and_merged_origin(
    tmp_path: Path,
) -> None:
    relays, leaves = 12, 8
    sources(
        tmp_path,
        {
            "entry.md": selecting("'relay-*'"),
            "settings.yaml": "".join(
                f"relay-{index}:\n  use: [{{leaf.yaml: ['*']}}]\n"
                for index in range(relays)
            ),
            "leaf.yaml": "".join(
                f"leaf-{index}: {{levels: {{review: opus}}}}\n"
                for index in range(leaves)
            ),
        },
    )
    # Two wildcard scans, then every relay and leaf edge. Each leaf origin
    # takes two steps at the relay, then three at the entry.
    limit = 2 * relays + leaves + relays * leaves * (1 + 2 + 3)
    for options in (("-c",), ("--presets",)):
        full = run(tmp_path, "--budget", f"import-steps={limit}", *options, "entry.md")
        assert full.status == 0, full.stderr
        past = run(
            tmp_path, "--budget", f"import-steps={limit - 1}", *options, "entry.md"
        )
        error = refusal(past, 1, RESOURCE_LIMIT)
        assert f"reached {limit} preset selector" in error["message"]
        assert at(error)[:2] == ("entry.md", 4)

    nested = run(tmp_path, "--budget", "import-steps=16", "entry.md")
    error = refusal(nested, 1, RESOURCE_LIMIT)
    assert "reached 17 preset selector" in error["message"]
    assert at(error) == ("settings.yaml", 2, 22)
    assert error["chain"] == ["entry.md", "settings.yaml", "leaf.yaml"]


# Conflicts


def conflicting(root: Path, entry: str, **more: str) -> dict[str, Any]:
    """The invalid usage one tree's flattening refuses."""
    sources(
        root,
        {
            "entry.md": entry,
            "settings.yaml": yaml_settings(
                "  strict:\n    subst: {pairs: [{rules.md: strict-rules.md}]}\n"
                "  lenient:\n    subst: {pairs: [{rules.md: lenient-rules.md}]}\n"
                "  fast:\n    levels: {judgement: haiku}\n"
                "  slow:\n    levels: {judgement: opus}\n"
                "  nested:\n    use: [{settings.yaml: [lenient]}]\n"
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
            "    use: [{settings.yaml: [strict]}]\n"
            "    subst: {pairs: [{rules.md: lenient-rules.md}]}\n",
            "# Entry\n\nRead [the rules](rules.md).\n",
        ),
    )
    assert at(diagnostic)[0] == "entry.md"
    [related] = diagnostic["related"]
    assert related["file"] == "settings.yaml"


def test_two_imports_mapping_one_level_apart_are_refused(tmp_path: Path) -> None:
    diagnostic = conflicting(
        tmp_path,
        document(
            "  default:\n    use:\n      - {settings.yaml: [fast, slow]}\n",
            "# Entry\n\nBody.\n",
        ),
    )
    assert "levels" in diagnostic["message"]
    assert at(diagnostic)[0] == "settings.yaml"
    assert diagnostic["related"][0]["file"] == "settings.yaml"


def test_a_nested_import_and_a_direct_one_apart_are_refused(tmp_path: Path) -> None:
    diagnostic = conflicting(
        tmp_path,
        document(
            "  default:\n    use:\n      - {settings.yaml: [strict, nested]}\n",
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
            "  unused:\n    use:\n      - {settings.yaml: [fast, slow]}\n",
            "# Entry\n\nBody.\n",
        ),
    )


def test_two_imports_stating_one_value_coalesce(tmp_path: Path) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  default:\n"
                "    use:\n"
                "      - {settings.yaml: [strict]}\n"
                "      - {other.yaml: [strict]}\n",
                "# Entry\n\nRead [the rules](rules.md).\n",
            ),
            "settings.yaml": yaml_settings(
                "  strict:\n    subst: {pairs: [{rules.md: strict-rules.md}]}\n"
            ),
            "other.yaml": yaml_settings(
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
                "  default:\n    use: [{settings.yaml: [lenient]}]\n"
                "  tight:\n    use: [{settings.yaml: [strict]}]\n",
                "# Worker\n\nRead [the rules](rules.md).\n",
            ),
            "settings.yaml": yaml_settings(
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
                "  tight:\n    use: [{settings.yaml: [strict]}]\n"
                "  loose:\n    use: [{settings.yaml: [lenient]}]\n",
                "# Worker\n\nRead [the rules](rules.md).\n",
            ),
            "settings.yaml": yaml_settings(
                "  strict:\n    subst: {pairs: [{rules.md: strict-rules.md}]}\n"
                "  lenient:\n    subst: {pairs: [{rules.md: lenient-rules.md}]}\n"
            ),
            "rules.md": PLAIN + "# Rules\n\nThe ordinary rules.\n",
            "strict-rules.md": PLAIN + "# Strict\n\nThe strict rules.\n",
            "lenient-rules.md": PLAIN + "# Lenient\n\nThe lenient rules.\n",
        },
    )
    diagnostic = refusal(run(tmp_path, "entry.md"), 2, INVALID_USAGE)
    assert at(diagnostic)[0] == "settings.yaml"
    assert diagnostic["related"][0]["file"] == "settings.yaml"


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
                "  tight:\n    use: [{settings.yaml: [strict]}]\n"
                "  loose:\n    use: [{settings.yaml: [lenient]}]\n",
                "# Worker\n\nRead [the rules](rules.md).\n\n## More\n\nMore.\n",
            ),
            "settings.yaml": yaml_settings(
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
                "    use: [{settings.yaml: [run]}]\n"
                "  recorded:\n    stub: Reads the recorded rules.\n"
                "    subst: {scope: run, pairs: []}\n"
                "    use: [{settings.yaml: [stub]}]\n",
                "# Entry\n\nRun [⇉ the worker](worker.md).\n",
            ),
            "worker.md": document(
                "  default:\n    use: [{settings.yaml: [local]}]\n",
                "# Worker\n\nRead [the rules](rules.md).\n",
            ),
            "settings.yaml": yaml_settings(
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
    (root / "shared/settings.yaml").unlink()
    return run(root, entry)


FIXTURE = (
    "  fixture:\n    subst:\n      scope: run\n      pairs: []\n"
    "    use:\n      - shared/settings.yaml: [strict]\n"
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
    "    use:\n      - shared/settings.yaml: [strict]\n"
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
        "    use:\n      - shared/settings.yaml: [strict]\n",
    )
    diagnostic = refusal(
        run(tmp_path, '[Run](entry.md "recorded")'), 1, INVALID_CONVERSION_METADATA
    )
    assert at(diagnostic)[0] == "entry.md"


def test_imported_stub_origin_is_reported_with_local_pairs_needing_scope(
    tmp_path: Path,
) -> None:
    scoped(
        tmp_path,
        "  recorded:\n    subst: {pairs: [{rules.md: strict-rules.md}]}\n"
        "    use: [{settings.yaml: [trial]}]\n",
    )
    written(tmp_path, "settings.yaml", "trial: {stub: Reviews the recorded rules.}\n")
    diagnostic = refusal(run(tmp_path, "entry.md"), 1, INVALID_CONVERSION_METADATA)
    assert at(diagnostic)[0] == "entry.md"
    [origin] = diagnostic["related"]
    assert origin["file"] == "settings.yaml"


@pytest.mark.parametrize("request_scope", [False, True])
@pytest.mark.parametrize("own_mapping", [False, True])
@pytest.mark.parametrize("local_empty", [False, True])
def test_imported_stub_and_scope_compose_and_empty_pairs_alone_are_neutral(
    tmp_path: Path,
    request_scope: bool,
    own_mapping: bool,
    local_empty: bool,
) -> None:
    named = "stub, 'scope-*'" if request_scope else "stub, neutral"
    own = "    subst: {pairs: []}\n" if local_empty else ""
    worker = document(
        f"  recorded:\n{own}    use: [{{settings.yaml: [{named}]}}]\n",
    )
    stub = "  subst: {pairs: []}\n" if own_mapping else ""
    sources(
        tmp_path,
        {
            "entry.md": worker,
            "settings.yaml": (
                f"stub:\n  stub: Reviews the recorded service.\n{stub}"
                "scope-run: {subst: {scope: run, pairs: []}}\n"
                "neutral: {subst: {pairs: []}}\n"
            ),
        },
    )
    result = run(tmp_path, '[Review](entry.md "recorded")')
    if own_mapping and not request_scope:
        diagnostic = refusal(result, 1, INVALID_CONVERSION_METADATA)
        assert at(diagnostic)[:2] == ("entry.md", 4 if local_empty else 3)
        assert diagnostic["related"][0]["file"] == "settings.yaml"
    else:
        assert result.status == 0, result.stderr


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


@pytest.mark.parametrize("cached", [False, True])
def test_inactive_run_data_is_permitted_until_selected_off_the_entry(
    tmp_path: Path,
    cached: bool,
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": PLAIN + "# Entry\n\n[Local worker](worker.md).\n",
            "worker.md": document("  review: {use: [{settings.yaml: [remote]}]}\n"),
            "settings.yaml": "remote: {data: {files: [missing.json], scope: run}}\n",
        },
    )
    assert run(tmp_path, "-c", "entry.md").status == 0
    assert run(tmp_path, "-c", '[Review](worker.md "review")').status == 0
    links = "[Local worker](worker.md).\n\n" if cached else ""
    written(
        tmp_path,
        "entry.md",
        PLAIN + f'# Entry\n\n{links}[Global worker](worker.md "review").\n',
    )
    diagnostic = refusal(run(tmp_path, "-c", "entry.md"), 2, INVALID_USAGE)
    assert diagnostic["reference"] == "worker.md"
    assert diagnostic["location"]["file"] == "entry.md"
    assert diagnostic["related"] == [
        {
            "file": "settings.yaml",
            "line": 1,
            "column": 47,
            "message": "prosiform.review.data.scope is declared here",
        }
    ]


def test_imported_run_data_makes_an_entry_choice_relevant(tmp_path: Path) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  Review:\n"
                "    choice: Selects shared review data.\n"
                "    use: [{settings.yaml: [remote]}]\n"
                "  Ordinary: {choice: Reviews without shared data.}\n"
            ),
            "settings.yaml": "remote: {data: {files: [missing.json], scope: run}}\n",
        },
    )
    pending = run(tmp_path, "-c", "entry.md")
    assert pending.status == 5
    [diagnostic] = pending.diagnostics()
    assert diagnostic["code"] == "I_CHOICE_REQUIRED"
    assert diagnostic["required_groups"] == [None]
    assert run(tmp_path, "-c", "--pick", "Review", "entry.md").status == 0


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
                "  default:\n    use: [{settings.yaml: [models]}]\n",
                "# Worker\n\nBody.\n",
            ),
            "settings.yaml": yaml_settings(
                "  models:\n    level: judgement\n    levels: {judgement: haiku}\n"
            ),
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
                "  tight:\n    use: [{settings.yaml: [strict]}]\n",
                "# Part\n\n## Checks\n\nRead [the rules](rules.md).\n",
            ),
            "worker.md": document(
                "  briefed:\n    use: [{settings.yaml: [strict, given]}]\n",
                "# Worker\n\n## Given\n\nBrief text. Read [the rules](rules.md).\n\n"
                "## Work\n\nWork.\n",
            ),
            "settings.yaml": yaml_settings(
                "  strict:\n    subst: {pairs: [{rules.md: strict-rules.md}]}\n"
                "  given:\n    brief: '#given'\n"
            ),
            "rules.md": PLAIN + "# Rules\n\nThe ordinary rules.\n",
            "strict-rules.md": PLAIN + "# Strict\n\nThe strict rules.\n",
        },
    )
    one = run(tmp_path, "entry.md")
    assert one.status == 0, one.stderr
    assert "The ordinary rules." not in "".join(one.bundles.values())
    assert "Brief text." in one.bundle
    assert all(
        "strict-rules.md" in text or "The strict rules." in text
        for text in one.bundles.values()
    )


def deferring(root: Path, link: str, worker: str) -> None:
    """An entry deferring to a worker whose import names one settings file."""
    sources(
        root,
        {
            "entry.md": PLAIN + f"# Entry\n\n{link}\n",
            "worker.md": worker,
            "settings.yaml": yaml_settings(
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
    "  default:\n    use: [{absent.yaml: [strict]}]\n",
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
    "    use: [{settings.yaml: [strict]}]\n"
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
            GROUPED.replace("settings.yaml", "absent.yaml"),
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
            + "    use:\n"
            + "      - {settings.yaml: [fast, slow]}\n",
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
            "settings.yaml": yaml_settings(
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
                "  default:\n    use: [{settings.yaml: [shared]}]\n",
                "# One\n\nRead [the rules](rules.md).\n",
            ),
            "two.md": document(
                "  default:\n    use: [{settings.yaml: [shared]}]\n",
                "# Two\n\nNo link names a key.\n",
            ),
            "settings.yaml": yaml_settings(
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
    assert "shared in 'settings.yaml'" in warning["message"]


@pytest.mark.parametrize("budget", [FILES, FILE_BYTES, INPUT_BYTES])
def test_a_target_counts_toward_each_budget_at_and_one_past_it(
    tmp_path: Path, budget: Any
) -> None:
    """The entry bundle opens the entry, the worker it dispatches to and the
    settings both import; the worker bundle opens the worker and the settings.
    The subject and rules declare nothing, so neither is opened as a source."""
    tree(tmp_path, "proposed")
    settings = tmp_path / "shared/settings.yaml"
    settings.write_text(settings.read_text() + "# " + "x" * 4096 + "\n")
    sizes = {
        name: (tmp_path / name).stat().st_size
        for name in ("entry.md", "worker.md", "shared/settings.yaml")
    }
    limit = (
        3
        if budget is FILES
        else sizes["shared/settings.yaml"]
        if budget is FILE_BYTES
        else sum(sizes.values())
    )
    at_limit = run(tmp_path, "--budget", f"{budget.name}={limit}", "entry.md")
    assert at_limit.status == 0, at_limit.stderr
    past = run(tmp_path, "--budget", f"{budget.name}={limit - 1}", "entry.md")
    assert past.status == 1
    assert codes(past) == [RESOURCE_LIMIT]


@pytest.mark.parametrize("budget", [FILES, FILE_BYTES, INPUT_BYTES])
def test_a_target_crossing_a_budget_carries_no_location(
    tmp_path: Path, budget: Any
) -> None:
    """The corpus holds the crossing's message, source and chain; no manifest
    can declare a field absent, so the missing import-entry location is held here."""
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  default:\n    use: [{shared/settings.yaml: [models]}]\n"
            ),
            "shared/settings.yaml": yaml_settings(
                "  models:\n    levels: {judgement: opus}\n"
            )
            + "# "
            + "x" * 256
            + "\n",
        },
    )
    entry, settings = (
        (tmp_path / name).stat().st_size
        for name in ("entry.md", "shared/settings.yaml")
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
    assert "location" not in diagnostic


def test_a_listed_target_crossing_file_bytes_carries_no_location(
    tmp_path: Path,
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  default:\n    use: [{shared/settings.yaml: [models]}]\n"
            ),
            "shared/settings.yaml": yaml_settings(
                "  models:\n"
                "    levels: {judgement: opus, drafting: sonnet, checking: haiku}\n"
            )
            + "# "
            + "x" * 90
            + "\n",
        },
    )
    listed = run(tmp_path, "--presets", "entry.md", "--budget", "file-bytes=90")
    diagnostic = refusal(listed, 1, RESOURCE_LIMIT)
    assert "location" not in diagnostic


def test_a_resolver_reads_each_target_once(tmp_path: Path) -> None:
    diamond(tmp_path)
    imports = Resolver(tmp_path, in_force({}), lambda _document, _preset: None)
    conversion = declared(tmp_path, "entry.md")
    imports.flatten("entry.md", conversion, (), 0, ())
    assert imports.size == sum(
        (tmp_path / name).stat().st_size
        for name in ("left.yaml", "right.yaml", "base.yaml")
    )
    target = imports.targets[resolve("base.yaml").path]
    assert target.capture.digest == hashed((tmp_path / "base.yaml").read_bytes())
    assert target.capture.walk == "base.yaml"
    again = imports.flatten("entry.md", conversion, (), 0, ())
    assert again == imports.flatten("entry.md", again, (), 0, ())


def test_data_permissions_coalesce_files_and_provenance_across_chains(
    tmp_path: Path,
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  local:\n"
                "    data: {files: [own.json]}\n"
                "    use: [{left.yaml: [part]}, {right.yaml: [part]}]\n"
                "  global:\n"
                "    use: [{shared/policy.yaml: [for-run]}]\n"
            ),
            "left.yaml": (
                "part:\n  data: {files: [shared/common.json]}\n"
                "  use: [{shared/policy.yaml: [local]}]\n"
            ),
            "right.yaml": "part: {use: [{shared/policy.yaml: [local]}]}\n",
            "shared/policy.yaml": (
                "local: {data: {files: [common.json, local.json]}}\n"
                "for-run: {data: {files: [common.json], scope: run}}\n"
            ),
        },
    )
    resolver = Resolver(tmp_path, in_force({}), lambda _document, _preset: None)
    local, global_ = resolver.flatten(
        "entry.md", declared(tmp_path, "entry.md"), (), 0, ()
    ).presets
    assert local.data is not None and global_.data is not None
    assert local.data.scope == "document" and global_.data.scope == "run"
    assert [one.path for one in local.data.files] == [
        "own.json",
        "shared/common.json",
        "shared/local.json",
    ]
    assert [one.path for one in global_.data.files] == ["shared/common.json"]
    _, common, extra = local.data.files
    assert [one.document for one in common.origins] == [
        "left.yaml",
        "shared/policy.yaml",
    ]
    assert (
        common.origins[1].imports
        == extra.origins[0].imports
        == (
            ("entry.md", "local"),
            ("left.yaml", "part"),
            ("right.yaml", "part"),
        )
    )
    assert common.origins[1].stated == "common.json"
    assert global_.data.files[0].origins[0].imports == (("entry.md", "global"),)
    assert set(resolver.targets) == {"left.yaml", "right.yaml", "shared/policy.yaml"}


@pytest.mark.parametrize("imports_first", [False, True])
def test_data_file_order_follows_local_and_imported_declarations(
    tmp_path: Path, imports_first: bool
) -> None:
    local = "    data: {files: [local.json, common.json]}\n"
    use = "    use: [{config/shared.yaml: ['part-*']}]\n"
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  review:\n" + (use + local if imports_first else local + use)
            ),
            "config/shared.yaml": (
                "part-first: {data: {files: [imported.json, ../common.json]}}\n"
                "part-second: {data: {files: [other.json]}}\n"
            ),
        },
    )
    resolver = Resolver(tmp_path, in_force({}), lambda _document, _preset: None)
    [preset] = resolver.flatten(
        "entry.md", declared(tmp_path, "entry.md"), (), 0, ()
    ).presets
    assert preset.data is not None
    assert [one.path for one in preset.data.files] == (
        ["config/imported.json", "common.json", "config/other.json", "local.json"]
        if imports_first
        else ["local.json", "common.json", "config/imported.json", "config/other.json"]
    )
    common = next(one for one in preset.data.files if one.path == "common.json")
    assert {one.document for one in common.origins} == {
        "entry.md",
        "config/shared.yaml",
    }


@pytest.mark.parametrize(
    ("first", "second", "field"),
    [
        ("group: {reviews: 1}", "group: {reviews: 2}", "group"),
        (
            "choice: {group: Harness, states: Run it.}",
            "choice: {group: interface, states: Run it.}",
            "choice",
        ),
        ("stub: Read it.", "stub: Write it.", "stub"),
        ("brief: '#summary'", "brief: '#notes'", "brief"),
        ("level: writing", "level: review", "level"),
        (
            "subst: {scope: document, pairs: []}",
            "subst: {scope: run, pairs: []}",
            "subst.scope",
        ),
    ],
)
def test_two_unequal_scalar_values_refuse_with_both_origins(
    tmp_path: Path, first: str, second: str, field: str
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  local:\n"
                "    use: [{wrapper.yaml: [nested]}, "
                "{fields.yaml: ['role-*']}]\n"
            ),
            "wrapper.yaml": ("nested:\n  use: [{first.yaml: [base]}]\n"),
            "first.yaml": f"base:\n  {first}\n",
            "fields.yaml": f"role-other:\n  {second}\n",
        },
    )
    for options in ((), ("-c",)):
        diagnostic = refusal(run(tmp_path, *options, "entry.md"), 2, INVALID_USAGE)
        assert field in diagnostic["message"]
        assert at(diagnostic)[:2] == ("fields.yaml", 2)
        [other] = diagnostic["related"]
        assert (other["file"], other["line"]) == ("first.yaml", 2)


@pytest.mark.parametrize(
    ("name", "first", "second"),
    [
        ("default", "choice: Plan it.", "stub: Review it."),
        ("named", "stub: Review it.", "subst: {scope: document, pairs: []}"),
        ("named", "level: review", "level: plan"),
    ],
)
def test_mixed_inline_and_imported_fields_refuse_before_receiver_validation(
    tmp_path: Path, name: str, first: str, second: str
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document(
                f"  {name}:\n    {first}\n    use: [{{settings.yaml: [part]}}]\n"
            ),
            "settings.yaml": f"part:\n  {second}\n",
        },
    )
    for options in ((), ("-c",)):
        diagnostic = refusal(run(tmp_path, *options, "entry.md"), 2, INVALID_USAGE)
        assert at(diagnostic)[:2] == ("entry.md", 4)
        [other] = diagnostic["related"]
        assert (other["file"], other["line"]) == ("settings.yaml", 2)


@pytest.mark.parametrize(
    ("fields", "role"),
    [
        ("group: {reviews: 0}", "group"),
        ("choice: [Plan it.]", "choice"),
        ("stub: {states: Review it.}", "stub"),
        ("brief: other.md", "brief"),
        ("level: [review]", "level"),
        ("levels: {review: []}", "levels"),
        ("subst: {scope: unchecked, pairs: []}", "subst"),
        ("choice: Plan it.\n  stub: Review it.", "stub"),
        ("stub: Review it.\n  subst: {scope: document, pairs: []}", "subst"),
    ],
)
def test_intrinsically_invalid_roles_report_the_yaml_declaration(
    tmp_path: Path, fields: str, role: str
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": selecting("'part*'"),
            "settings.yaml": f"part:\n  {fields}\n",
        },
    )
    for options in ((), ("-c",)):
        diagnostic = refusal(
            run(tmp_path, *options, "entry.md"), 1, INVALID_CONVERSION_METADATA
        )
        assert role in diagnostic["message"]
        assert at(diagnostic)[:2] == ("settings.yaml", 1 + len(fields.splitlines()))
        assert "entry.md" in {one["file"] for one in diagnostic["related"]}


@pytest.mark.parametrize(
    ("local", "role", "message"),
    [
        ("  default:\n", "stub: Review it.", "no stub"),
        ("  default:\n", "choice: Plan it.", "no alternative"),
        ("  'Red, Blue':\n", "choice: Plan it.", "without a comma"),
        (
            "  Red: {choice: First pick.}\n  ' RED ':\n",
            "choice: Second pick.",
            "repeats",
        ),
        ("  default:\n", "subst: {scope: run, pairs: []}", "document scope"),
    ],
)
def test_imported_roles_report_receiving_name_restrictions(
    tmp_path: Path, local: str, role: str, message: str
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": document(local + "    use: [{settings.yaml: [part]}]\n"),
            "settings.yaml": f"part:\n  {role}\n",
        },
    )
    for options in ((), ("-c",), ("--presets",)):
        diagnostic = refusal(
            run(tmp_path, *options, "entry.md"), 1, INVALID_CONVERSION_METADATA
        )
        assert message in diagnostic["message"]
        assert at(diagnostic)[0] == "entry.md"
        assert "settings.yaml" in {one["file"] for one in diagnostic["related"]}


def test_equal_fields_coalesce_with_physical_origins_and_receiving_membership(
    tmp_path: Path,
) -> None:
    fields = (
        "  group: {reviews: 1}\n"
        "  choice: {group: ' HARNESS ', states: Plan it.}\n"
        "  level: review\n"
        "  brief: '#summary'\n"
        "  subst: {scope: document, pairs: []}\n"
    )
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  Local:\n"
                "    use: [{left.yaml: [part]}, "
                "{right.yaml: [part]}, "
                "{same.yaml: [other]}]\n"
            ),
            "left.yaml": "part:\n  use: [{same.yaml: [base]}]\n",
            "right.yaml": "part:\n  use: [{same.yaml: [base]}]\n",
            "same.yaml": "base:\n"
            + fields
            + "other:\n"
            + fields.replace(" HARNESS ", "harness"),
        },
    )
    imports = Resolver(tmp_path, in_force({}), lambda _document, _preset: None)
    [preset] = imports.flatten(
        "entry.md", declared(tmp_path, "entry.md"), (), 0, ()
    ).presets
    assert preset.membership is not None
    assert preset.membership.preset == "Local"
    assert (preset.choice, preset.choice_group, preset.level, preset.brief) == (
        "Plan it.",
        "harness",
        "review",
        "#summary",
    )
    for _field_name, origins in preset.field_origins:
        first, second = origins
        assert (first.preset, second.preset) == ("base", "other")
        assert first.imports == (
            ("entry.md", "Local"),
            ("left.yaml", "part"),
            ("right.yaml", "part"),
        )
        assert second.imports == (("entry.md", "Local"),)


@pytest.mark.parametrize("cached", [False, True])
@pytest.mark.parametrize(
    ("role", "code"),
    [
        ("stub: Read it.", STUB_OFF_ENTRY),
        ("subst: {scope: run, pairs: []}", INVALID_USAGE),
    ],
)
def test_imported_entry_roles_refuse_explicit_cold_and_cached_off_entry_selection(
    tmp_path: Path,
    cached: bool,
    role: str,
    code: str,
) -> None:
    first = "[Worker](worker.md).\n\n" if cached else ""
    sources(
        tmp_path,
        {
            "entry.md": PLAIN + f'# Entry\n\n{first}[Check](worker.md "local").\n',
            "worker.md": document("  local:\n    use: [{settings.yaml: [part]}]\n"),
            "settings.yaml": f"part:\n  {role}\n",
        },
    )
    diagnostic = refusal(
        run(tmp_path, "entry.md"), 1 if code == STUB_OFF_ENTRY else 2, code
    )
    assert at(diagnostic)[0] == "entry.md"
    [origin] = diagnostic["related"]
    assert (origin["file"], origin["line"]) == ("settings.yaml", 2)


@pytest.mark.parametrize("options", [(), ("-c",)])
def test_picking_dispatch_locates_run_data_refusal(
    tmp_path: Path, options: tuple[str, ...]
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": PLAIN + '# Review\n\nSend [⇉ Review](worker.md "?").\n',
            "worker.md": document(
                "  global:\n"
                "    choice: Uses the shared policy.\n"
                "    data: {files: [policy.json], scope: run}\n"
                "  local:\n"
                "    choice: Uses local layout.\n"
                "    group: {review: 2}\n",
                "# Worker\n\n## Work\n\nProceed.\n",
            ),
        },
    )
    diagnostic = refusal(run(tmp_path, *options, "entry.md"), 2, INVALID_USAGE)
    assert at(diagnostic)[:2] == ("entry.md", 6)
    assert diagnostic["chain"] == ["entry.md", "worker.md"]
    [related] = diagnostic["related"]
    assert (related["file"], related["line"]) == ("worker.md", 5)


def test_an_import_target_changed_before_publication_refuses_the_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tree(tmp_path, "proposed")
    held = cli.recheck

    def changing(root: Path, captured: dict[str, Capture]) -> None:
        settings = tmp_path / "shared/settings.yaml"
        assert "shared/settings.yaml" in captured
        settings.write_text(settings.read_text() + "\n# Changed.\n")
        held(root, captured)

    monkeypatch.setattr(cli, "recheck", changing)
    diagnostic = refusal(run(tmp_path, "entry.md"), 1, "E_SOURCE_CHANGED")
    assert "shared/settings.yaml" in diagnostic["message"]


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
                "    use: [{settings.yaml: [fast]}]\n"
                "  other:\n"
                "    use: [{folder/../settings.yaml: [fast]}]\n",
                "# Entry\n\nBody.\n",
            ),
            "settings.yaml": yaml_settings("  fast:\n    levels: {judgement: haiku}\n"),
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
                "  strict:\n    use: [{settings.yaml: [one]}]\n"
                "  Strict:\n    use: [{settings.yaml: [two]}]\n",
                "# Worker\n\nRead [the rules](rules.md).\n",
            ),
            "settings.yaml": yaml_settings(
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


def test_an_equal_declaration_one_importer_uses_raises_no_warning(
    tmp_path: Path,
) -> None:
    sources(
        tmp_path,
        {
            "entry.md": PLAIN + "# Entry\n\nRead [one](one.md) and [two](two.md).\n",
            "one.md": document(
                "  default:\n    use:\n      - {a.yaml: [a]}\n      - {b.yaml: [b]}\n",
                "# One\n\nRead [the rules](rules.md).\n",
            ),
            "two.md": document(
                "  default:\n    use: [{b.yaml: [b]}]\n",
                "# Two\n\nNo link names the key.\n",
            ),
            "a.yaml": yaml_settings(
                "  a:\n    subst: {pairs: [{rules.md: strict-rules.md}]}\n"
            ),
            "b.yaml": yaml_settings(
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
    assert sorted(reads) == ["base.yaml", "left.yaml", "right.yaml"]


def test_a_long_acyclic_chain_within_one_file_flattens_within_the_budgets(
    tmp_path: Path,
) -> None:
    length = 2000
    presets = "".join(
        f"p{at}:\n  use: [{{settings.yaml: [p{at + 1}]}}]\n" for at in range(length)
    )
    sources(
        tmp_path,
        {
            "entry.md": document(
                "  default:\n    use: [{settings.yaml: [p0]}]\n",
                "# Entry\n\nRead [the rules](rules.md).\n",
            ),
            "settings.yaml": (
                f"{presets}p{length}:\n"
                "  subst: {pairs: [{rules.md: strict-rules.md}]}\n"
            ),
            "rules.md": PLAIN + "# Rules\n\nThe ordinary rules.\n",
            "strict-rules.md": PLAIN + "# Strict\n\nThe strict rules.\n",
        },
    )
    one = run(tmp_path, "--budget", "import-steps=2100000", "entry.md")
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
                "    use:\n"
                "      - {a.yaml: [a]}\n"
                "      - {sub/b.yaml: [b]}\n",
                "# Entry\n\nNo link names the key.\n",
            ),
            "a.yaml": yaml_settings(
                "  a:\n    subst: {pairs: [{rules.md: strict-rules.md}]}\n"
            ),
            "sub/b.yaml": yaml_settings(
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
    assert "b in 'sub/b.yaml'" in one.diagnostics()[1]["message"]
