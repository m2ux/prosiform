"""Capture the one preset an import names, read from a real target file.

The trees restate the frozen W00 controls of the import contract: the
`proposed` tree, whose entry imports `models` and whose worker imports
`strict` from `shared/settings.md`, and the `inline` tree stating those
settings in place. The released build refuses `imports` metadata, so the
capture service is held here directly, against the files a run reads, and
each refusal against the code and location the contract names.
"""

from pathlib import Path

import pytest
from test_cli import invoke, written

from prosiform import cli
from prosiform.closure import resolve
from prosiform.diagnostics import Diagnostic, Location
from prosiform.imports import Imported, Refused, capture
from prosiform.limits import FILE_BYTES, in_force
from prosiform.metadata import (
    INVALID_CONVERSION_METADATA,
    RESOURCE_LIMIT,
    Import,
)
from prosiform.source import (
    SOURCE_OUTSIDE_ROOT,
    SOURCE_SYMLINK,
    TARGET_NOT_FOUND,
    hashed,
)

LIMITS = in_force({})

SETTINGS = """---
prosiform:
  models:
    levels:
      judgement: gpt-6.1-sol
  strict:
    subst:
      pairs:
        - rules.md: strict-rules.md
---
# Shared Settings

Settings other documents import. No link names this document, so no bundle carries it.
"""
"""The frozen control's `shared/settings.md`."""

PROPOSED_ENTRY = """---
prosiform:
  default:
    imports:
      - path: shared/settings.md
        preset: models
---
# Run Review

Run [\u21c9 Review Subject](worker.md).
"""

PROPOSED_WORKER = """---
prosiform:
  default:
    level: judgement
    imports:
      - path: shared/settings.md
        preset: strict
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
        written(root, "shared/settings.md", SETTINGS)


def entry(path: str, preset: str, line: int = 5) -> Import:
    """One import entry written in `entry.md`."""
    return Import(path, preset, Location("entry.md", line, 9))


def refused(root: Path, declaring: str, one: Import) -> Diagnostic:
    """The diagnostic one refused capture reports."""
    with pytest.raises(Refused) as raised:
        capture(root, declaring, one, LIMITS)
    return raised.value.diagnostic


def settings(root: Path, presets: str, name: str = "settings.md") -> None:
    """A target document declaring `presets`, indented under `prosiform`."""
    written(root, name, f"---\nprosiform:\n{presets}---\n# Settings\n\nBody.\n")


# Real source capture and direct-level projection


def test_an_import_captures_the_named_levels_from_the_real_target(
    tmp_path: Path,
) -> None:
    tree(tmp_path, "proposed")
    one = entry("shared/settings.md", "models")
    assert one == Import("shared/settings.md", "models", Location("entry.md", 5, 9))
    imported = capture(tmp_path, "entry.md", one, LIMITS)
    assert imported.preset.name == "models"
    assert imported.preset.levels == (("judgement", "gpt-6.1-sol"),)
    assert imported.preset.substs == ()
    assert imported.document == "shared/settings.md"
    data = (tmp_path / "shared/settings.md").read_bytes()
    assert imported.capture.identity == str(tmp_path / "shared/settings.md")
    assert imported.capture.digest == hashed(data)
    assert imported.capture.size == len(data)
    assert imported.capture.walk == "shared/settings.md"
    assert imported.identity == (str(tmp_path / "shared/settings.md"), "models")


def test_captured_levels_are_the_levels_the_inline_control_builds_with(
    tmp_path: Path,
) -> None:
    inline, proposed = tmp_path / "inline", tmp_path / "proposed"
    tree(inline, "inline")
    tree(proposed, "proposed")
    built = invoke("-d", "json", "entry.md", cwd=inline)
    assert built.status == 0, built.stderr
    assert " on gpt-6.1-sol" in built.bundle
    stated = cli.read_document(inline, resolve("entry.md"), LIMITS)
    one = entry("shared/settings.md", "models")
    imported = capture(proposed, "entry.md", one, LIMITS)
    assert imported.preset.levels == stated.source.conversion.default.levels


def test_the_released_build_still_refuses_imports_metadata(tmp_path: Path) -> None:
    tree(tmp_path, "proposed")
    run = invoke("-d", "json", "entry.md", cwd=tmp_path)
    assert run.status == 1
    assert run.bundle == ""
    [refusal] = run.diagnostics()
    assert refusal["code"] == INVALID_CONVERSION_METADATA
    assert refusal["message"] == "unknown field prosiform.default.imports"


def test_a_capture_carries_no_body_and_no_other_preset(tmp_path: Path) -> None:
    tree(tmp_path, "proposed")
    one = Import("shared/settings.md", "strict", Location("worker.md", 6, 9))
    imported = capture(tmp_path, "worker.md", one, LIMITS)
    assert set(vars(imported)) == {"preset", "document", "capture"}
    assert imported.preset.name == "strict"
    assert imported.preset.levels == ()
    assert [(pair.original, pair.substitute) for pair in imported.preset.substs] == [
        ("rules.md", "strict-rules.md")
    ]
    assert "Shared Settings" not in repr(imported)


# Origins


def test_a_captured_setting_keeps_its_declaring_document_as_origin(
    tmp_path: Path,
) -> None:
    tree(tmp_path, "proposed")
    one = Import("shared/settings.md", "strict", Location("worker.md", 6, 9))
    assert one.location == Location("worker.md", 6, 9)
    imported = capture(tmp_path, "worker.md", one, LIMITS)
    [pair] = imported.preset.substs
    assert pair.location == Location("shared/settings.md", 9, 11)
    assert imported.preset.location == Location("shared/settings.md", 6, 3)


def test_a_path_resolves_from_the_declaring_documents_folder(tmp_path: Path) -> None:
    tree(tmp_path, "proposed")
    written(tmp_path, "docs/worker.md", PROPOSED_WORKER)
    imported = capture(
        tmp_path,
        "docs/worker.md",
        Import("../shared/settings.md", "strict", Location("docs/worker.md", 6, 9)),
        LIMITS,
    )
    assert imported.document == "shared/settings.md"
    assert imported.capture.walk == "docs/../shared/settings.md"
    assert imported.capture.identity == str(tmp_path / "shared/settings.md")


def test_one_document_may_import_its_own_preset(tmp_path: Path) -> None:
    settings(tmp_path, "  default: {}\n  models:\n    levels: {judgement: opus}\n")
    imported = capture(
        tmp_path,
        "settings.md",
        Import("settings.md", "models", Location("settings.md", 3, 9)),
        LIMITS,
    )
    assert imported.document == "settings.md"
    assert imported.preset.levels == (("judgement", "opus"),)


# Target selection


def test_a_name_differing_in_case_and_surrounding_space_selects_its_preset(
    tmp_path: Path,
) -> None:
    tree(tmp_path, "proposed")
    imported = capture(
        tmp_path, "entry.md", entry("shared/settings.md", " Strict "), LIMITS
    )
    assert imported.preset.name == "strict"
    assert imported.identity[1] == "strict"


def test_a_name_two_declarations_match_is_refused_naming_both(
    tmp_path: Path,
) -> None:
    settings(
        tmp_path,
        "  strict:\n    levels: {judgement: opus}\n"
        "  Strict:\n    levels: {judgement: opus}\n",
    )
    said = refused(tmp_path, "entry.md", entry("settings.md", "strict"))
    assert said.code == INVALID_CONVERSION_METADATA
    assert said.location == Location("entry.md", 5, 9)
    assert said.related is not None
    assert [(at.file, at.line, at.column) for at in said.related] == [
        ("settings.md", 3, 3),
        ("settings.md", 5, 3),
    ]


def test_a_preset_the_target_does_not_declare_is_refused_listing_its_presets(
    tmp_path: Path,
) -> None:
    tree(tmp_path, "proposed")
    said = refused(tmp_path, "entry.md", entry("shared/settings.md", "lenient"))
    assert said.code == TARGET_NOT_FOUND
    assert said.location == Location("entry.md", 5, 9)
    assert "'models', 'strict'" in said.message


def test_a_document_declaring_no_prosiform_is_refused(tmp_path: Path) -> None:
    written(tmp_path, "plain.md", "# Plain\n\nNo frontmatter.\n")
    said = refused(tmp_path, "entry.md", entry("plain.md", "strict"))
    assert said.code == TARGET_NOT_FOUND
    assert "declaring no prosiform" in said.message


def test_a_missing_target_is_refused(tmp_path: Path) -> None:
    said = refused(tmp_path, "entry.md", entry("shared/missing.md", "strict"))
    assert said.code == TARGET_NOT_FOUND
    assert said.location == Location("entry.md", 5, 9)
    assert said.reference == "shared/missing.md"


def test_an_undeclared_default_is_refused_and_never_synthesized(
    tmp_path: Path,
) -> None:
    tree(tmp_path, "proposed")
    said = refused(tmp_path, "entry.md", entry("shared/settings.md", "default"))
    assert said.code == TARGET_NOT_FOUND


def test_a_declared_pure_default_is_captured_alone(tmp_path: Path) -> None:
    settings(
        tmp_path,
        "  default:\n    levels: {judgement: opus}\n"
        "  other:\n    levels: {routine: haiku}\n",
    )
    imported = capture(tmp_path, "entry.md", entry("settings.md", "Default"), LIMITS)
    assert imported.preset.name == "default"
    assert imported.preset.levels == (("judgement", "opus"),)


def test_a_named_preset_is_captured_without_the_targets_default(
    tmp_path: Path,
) -> None:
    settings(
        tmp_path,
        "  default:\n    levels: {judgement: opus}\n"
        "  other:\n    levels: {routine: haiku}\n",
    )
    imported = capture(tmp_path, "entry.md", entry("settings.md", "other"), LIMITS)
    assert imported.preset.levels == (("routine", "haiku"),)


@pytest.mark.parametrize(
    "path",
    [
        "https://example.com/settings.md",
        "//example.com/settings.md",
        "settings.md#strict",
        "settings.md#",
        "settings.md?x=1",
        "shared/",
        "shared/..",
        ".",
        "shared/settings.md/.",
        "shared/settings.md/%2e",
        "shared/settings.md/",
        "settings.txt",
    ],
)
def test_a_path_naming_no_local_markdown_document_is_refused(
    tmp_path: Path, path: str
) -> None:
    tree(tmp_path, "proposed")
    said = refused(tmp_path, "entry.md", entry(path, "strict"))
    assert said.code == INVALID_CONVERSION_METADATA
    assert said.location == Location("entry.md", 5, 9)


@pytest.mark.parametrize("path", ["/shared/settings.md", "C:/settings.md"])
def test_an_absolute_or_drive_path_is_refused_as_outside_the_root(
    tmp_path: Path, path: str
) -> None:
    tree(tmp_path, "proposed")
    said = refused(tmp_path, "entry.md", entry(path, "strict"))
    assert said.code == SOURCE_OUTSIDE_ROOT
    assert said.location == Location("entry.md", 5, 9)


def test_a_substitution_pair_never_redirects_an_import(tmp_path: Path) -> None:
    tree(tmp_path, "proposed")
    settings(tmp_path, "  strict:\n    levels: {judgement: other}\n", "elsewhere.md")
    written(
        tmp_path,
        "entry.md",
        "---\nprosiform:\n  default:\n    subst:\n      pairs:\n"
        "        - shared/settings.md: elsewhere.md\n---\n# Entry\n",
    )
    imported = capture(
        tmp_path, "entry.md", entry("shared/settings.md", "models"), LIMITS
    )
    assert imported.document == "shared/settings.md"


# Symbolic links and source change


def test_a_symbolic_link_target_is_refused(tmp_path: Path) -> None:
    tree(tmp_path, "proposed")
    (tmp_path / "linked.md").symlink_to(tmp_path / "shared/settings.md")
    said = refused(tmp_path, "entry.md", entry("linked.md", "strict"))
    assert said.code == SOURCE_SYMLINK
    assert said.location == Location("entry.md", 5, 9)


def test_a_target_reached_through_a_linked_folder_is_refused(tmp_path: Path) -> None:
    tree(tmp_path, "proposed")
    (tmp_path / "alias").symlink_to(tmp_path / "shared")
    said = refused(tmp_path, "entry.md", entry("alias/settings.md", "strict"))
    assert said.code == SOURCE_SYMLINK


def test_a_target_changed_before_publication_is_refused(tmp_path: Path) -> None:
    tree(tmp_path, "proposed")
    imported = capture(
        tmp_path, "entry.md", entry("shared/settings.md", "strict"), LIMITS
    )
    cli.recheck(tmp_path, {imported.document: imported.capture})
    written(tmp_path, "shared/settings.md", SETTINGS.replace("sol", "luna"))
    with pytest.raises(cli.Failure) as raised:
        cli.recheck(tmp_path, {imported.document: imported.capture})
    assert raised.value.diagnostic.code == cli.SOURCE_CHANGED


def test_a_target_past_the_byte_budget_is_refused(tmp_path: Path) -> None:
    tree(tmp_path, "proposed")
    size = len(SETTINGS.encode())
    at = in_force({FILE_BYTES: size})
    assert isinstance(
        capture(tmp_path, "entry.md", entry("shared/settings.md", "strict"), at),
        Imported,
    )
    with pytest.raises(Refused) as raised:
        capture(
            tmp_path,
            "entry.md",
            entry("shared/settings.md", "strict"),
            in_force({FILE_BYTES: size - 1}),
        )
    assert raised.value.diagnostic.code == RESOURCE_LIMIT


# Purity


@pytest.mark.parametrize(
    ("field", "stated", "line"),
    [
        ("group", "    group: {stages: 1}\n", 4),
        ("choice", "    choice: the strict path\n", 4),
        ("stub", "    stub: stands in for the rules\n", 4),
        ("brief", "    brief: '#given'\n", 4),
        ("level", "    level: judgement\n", 4),
        ("subst.scope", "    subst: {scope: document, pairs: []}\n", 4),
    ],
)
def test_an_impure_target_is_refused_naming_the_field(
    tmp_path: Path, field: str, stated: str, line: int
) -> None:
    settings(tmp_path, "  strict:\n    levels: {judgement: opus}\n" + stated)
    said = refused(tmp_path, "entry.md", entry("settings.md", "strict"))
    assert said.code == INVALID_CONVERSION_METADATA
    assert said.location == Location("entry.md", 5, 9)
    assert said.related is not None
    [impure] = said.related
    assert impure.message == f"prosiform.strict.{field}"
    assert (impure.file, impure.line) == ("settings.md", line + 1)


def test_a_pure_target_stating_pairs_and_levels_is_captured(tmp_path: Path) -> None:
    settings(
        tmp_path,
        "  strict:\n    levels: {judgement: opus}\n"
        "    subst:\n      pairs:\n        - rules.md: strict-rules.md\n",
    )
    imported = capture(tmp_path, "entry.md", entry("settings.md", "strict"), LIMITS)
    assert imported.preset.levels == (("judgement", "opus"),)
    assert len(imported.preset.substs) == 1
