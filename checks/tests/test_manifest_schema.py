"""Assert the schema describes a complete fixture declaration and nothing else.

A fixture declares its invocation, its expected exit status and its
expected diagnostics in one manifest. The schema requires all three, so a
manifest leaving one out is rejected as malformed rather than running with
an expectation nobody stated. The
source tree the run is confined to is declared beside the invocation's
arguments, and a manifest naming none declares a run supplied no allowed
source root. A diagnostic's code comes from the catalogue its severity
selects, so a fixture cannot expect a failure the contract does not
define, and cannot declare a warning where an error belongs.

A run writes its bundles to files, and a manifest names each by the
fixture-relative path holding its expected bytes. That path sits under
`expected/` and carries the bundle's own name, so a declaration naming
another directory or another kind of file is rejected, and a run writing no
bundle declares none. Standard output carries no bundle: a manifest
declares the text it carries where the whole of a response is a build's
own, and declaring none states that the stream is empty.

A diagnostic about a reference declares the fields that reference
carries, the inclusion chain among them, and a chain reaching nothing is
no chain. A diagnostic under a code naming several faults declares the
text its message carries, so the fixture states which fault it is.

A fixture declaring behaviour the build has yet to deliver names the work
that delivers it. The schema states that name's shape, so the marker is
read by a tool rather than by a person, and a flag or a sentence in its
place is rejected.
"""

from typing import Any

import pytest
from manifests import CORPUS, catalogue, errors, ledger_errors
from ruamel.yaml import YAML

DECLARATIONS = {
    "invocation": ("invocation", "arguments"),
    "expected exit status": ("expected", "exit_status"),
    "expected diagnostics": ("expected", "diagnostics"),
}


def complete() -> dict[str, Any]:
    """A manifest declaring all five things, with one diagnostic."""
    return {
        "description": "A reference outside the allowed source root fails.",
        "clauses": ["Reference normalization and path identity"],
        "invocation": {"cwd": "source", "arguments": ["guide.md"]},
        "expected": {
            "exit_status": 1,
            "diagnostics": [
                {
                    "severity": "error",
                    "code": "E_SOURCE_OUTSIDE_ROOT",
                    "reference": "../outside.md",
                    "source": "guide.md:3",
                }
            ],
        },
    }


def succeeding() -> dict[str, Any]:
    """A manifest for a successful run, with one warning beside it."""
    return {
        "description": "A bundle carrying a resource reference warns on its "
        "portability and succeeds.",
        "clauses": ["Resources are text"],
        "invocation": {"cwd": "source", "arguments": ["guide.md"]},
        "expected": {
            "exit_status": 0,
            "bundles": ["expected/guide.bundle.md"],
            "diagnostics": [
                {
                    "severity": "warning",
                    "code": "W_RESOURCE_PORTABILITY",
                    "reference": "diagram.png",
                    "source": "guide.md:5",
                }
            ],
        },
    }


def without(table: str, field: str) -> dict[str, Any]:
    manifest = complete()
    del manifest[table][field]
    return manifest


def test_a_complete_manifest_validates() -> None:
    assert errors(complete()) == []


def test_a_manifest_naming_no_working_directory_validates() -> None:
    """A run started in the fixture's own directory is a run a manifest declares."""
    assert errors(without("invocation", "cwd")) == []


@pytest.mark.parametrize(("declaration", "field"), sorted(DECLARATIONS.items()))
def test_a_manifest_missing_one_declaration_fails(
    declaration: str, field: tuple[str, str]
) -> None:
    table, name = field
    assert errors(without(table, name)), (
        f"a manifest declaring no {declaration} passed validation"
    )


def test_a_manifest_missing_every_declaration_fails() -> None:
    manifest = complete()
    del manifest["invocation"]
    del manifest["expected"]
    assert len(errors(manifest)) == 2


def test_a_manifest_declaring_a_warning_validates() -> None:
    assert errors(succeeding()) == []


def test_an_unknown_error_code_fails() -> None:
    manifest = complete()
    manifest["expected"]["diagnostics"][0]["code"] = "E_NOT_IN_THE_CATALOGUE"
    assert errors(manifest), "a code outside the catalogue passed validation"


def test_an_unknown_warning_code_fails() -> None:
    manifest = succeeding()
    manifest["expected"]["diagnostics"][0]["code"] = "W_NOT_IN_THE_CATALOGUE"
    assert errors(manifest), "a code outside the catalogue passed validation"


@pytest.mark.parametrize("code", sorted(catalogue("error")))
def test_every_code_in_the_error_catalogue_is_accepted(code: str) -> None:
    manifest = complete()
    manifest["expected"]["diagnostics"][0]["code"] = code
    assert errors(manifest) == []


@pytest.mark.parametrize("code", sorted(catalogue("warning")))
def test_every_code_in_the_warning_catalogue_is_accepted(code: str) -> None:
    manifest = succeeding()
    manifest["expected"]["diagnostics"][0]["code"] = code
    assert errors(manifest) == []


@pytest.mark.parametrize("code", sorted(catalogue("warning")))
def test_an_error_naming_a_warning_code_fails(code: str) -> None:
    manifest = complete()
    manifest["expected"]["diagnostics"][0]["code"] = code
    assert errors(manifest), f"an error diagnostic named {code} and validated"


@pytest.mark.parametrize("code", sorted(catalogue("error")))
def test_a_warning_naming_an_error_code_fails(code: str) -> None:
    manifest = succeeding()
    manifest["expected"]["diagnostics"][0]["code"] = code
    assert errors(manifest), f"a warning diagnostic named {code} and validated"


def test_a_diagnostic_naming_no_severity_fails() -> None:
    manifest = complete()
    del manifest["expected"]["diagnostics"][0]["severity"]
    assert errors(manifest), "a diagnostic belonging to no catalogue validated"


def test_a_diagnostic_naming_no_code_fails() -> None:
    manifest = complete()
    del manifest["expected"]["diagnostics"][0]["code"]
    assert errors(manifest)


def test_an_unknown_field_fails() -> None:
    manifest = complete()
    manifest["runner"] = "src"
    assert errors(manifest), "a field the schema does not describe passed validation"


def test_an_exit_status_outside_the_declared_categories_fails() -> None:
    manifest = complete()
    manifest["expected"]["exit_status"] = 6
    assert errors(manifest)


def test_a_bundle_path_leaving_the_fixture_fails() -> None:
    manifest = succeeding()
    manifest["expected"]["bundles"] = ["../elsewhere/guide.bundle.md"]
    assert errors(manifest)


def test_a_diagnostic_location_is_declarable() -> None:
    """A warning whose defect stands at a link states the coordinate it stands at."""
    manifest = succeeding()
    manifest["expected"]["diagnostics"][0]["location"] = {
        "file": "guide.md",
        "line": 3,
        "column": 1,
    }
    assert errors(manifest) == []


@pytest.mark.parametrize(
    "coordinate",
    [
        {"file": "guide.md", "line": 3},
        {"file": "guide.md", "line": 0, "column": 1},
        {"file": "guide.md", "line": 3, "column": 0},
        {"file": "../outside.md", "line": 3, "column": 1},
        {"file": "guide.md", "line": 3, "column": 1, "offset": 4},
    ],
)
def test_a_location_that_is_no_source_coordinate_fails(
    coordinate: dict[str, object],
) -> None:
    manifest = succeeding()
    manifest["expected"]["diagnostics"][0]["location"] = coordinate
    assert errors(manifest), f"{coordinate} passed as a source coordinate"


@pytest.mark.parametrize(
    "name",
    [
        "guide.bundle.md",
        "nested/guide.bundle.md",
        "notes_rules+guide__run.bundle.md",
        "My Note.bundle.md",
        "notes_[draft](page.md).bundle.md",
    ],
)
def test_a_bundle_named_as_the_run_names_it_validates(name: str) -> None:
    manifest = succeeding()
    manifest["expected"]["bundles"] = [f"expected/{name}"]
    assert errors(manifest) == []


@pytest.mark.parametrize(
    "path",
    [
        "expected/stdout.md",
        "guide.bundle.md",
        "source/guide.bundle.md",
        "expected/nested/../guide.bundle.md",
        "expected/nested/./guide.bundle.md",
    ],
)
def test_a_bundle_path_outside_the_expected_bundles_fails(path: str) -> None:
    manifest = succeeding()
    manifest["expected"]["bundles"] = [path]
    assert errors(manifest), f"{path} passed as a bundle"


def test_an_empty_bundle_list_fails() -> None:
    manifest = succeeding()
    manifest["expected"]["bundles"] = []
    assert errors(manifest), "a declaration naming no bundle passed validation"


def test_a_bundle_named_twice_fails() -> None:
    manifest = succeeding()
    manifest["expected"]["bundles"] = ["expected/guide.bundle.md"] * 2
    assert errors(manifest), "one bundle declared twice passed validation"


def test_a_manifest_declaring_standard_output_as_bytes_fails() -> None:
    manifest = succeeding()
    manifest["expected"]["stdout"] = "expected/stdout.md"
    assert errors(manifest), "standard output declared as bytes passed validation"


def test_an_empty_diagnostic_list_is_a_declaration() -> None:
    manifest = complete()
    manifest["expected"]["diagnostics"] = []
    assert errors(manifest) == []


def test_a_diagnostic_declaring_an_inclusion_chain_validates() -> None:
    manifest = complete()
    manifest["expected"]["diagnostics"][0]["chain"] = ["guide.md", "../outside.md"]
    assert errors(manifest) == []


def test_an_empty_inclusion_chain_fails() -> None:
    manifest = complete()
    manifest["expected"]["diagnostics"][0]["chain"] = []
    assert errors(manifest), "a chain reaching nothing passed validation"


def carrying_text() -> dict[str, Any]:
    """A manifest declaring the text an informational response carries."""
    manifest = complete()
    manifest["expected"]["exit_status"] = 0
    manifest["expected"]["diagnostics"] = []
    manifest["expected"]["stdout_contains"] = ["prosiform ", "(prosiform-markdown)"]
    return manifest


def test_a_manifest_declaring_the_text_standard_output_carries_validates() -> None:
    assert errors(carrying_text()) == []


def test_a_manifest_declaring_no_standard_output_validates() -> None:
    """Standard output declared absent is an empty stream."""
    manifest = carrying_text()
    del manifest["expected"]["stdout_contains"]
    assert errors(manifest) == []


def test_an_empty_text_declaration_fails() -> None:
    manifest = carrying_text()
    manifest["expected"]["stdout_contains"] = []
    assert errors(manifest), "a declaration naming no text passed validation"


def test_a_text_entry_declared_twice_fails() -> None:
    manifest = carrying_text()
    manifest["expected"]["stdout_contains"] = ["prosiform ", "prosiform "]
    assert errors(manifest), "one entry declared twice passed validation"


def test_a_text_declaration_as_a_bare_string_fails() -> None:
    manifest = carrying_text()
    manifest["expected"]["stdout_contains"] = "prosiform "
    assert errors(manifest), "a bare string passed where the text is listed"


def test_a_malformed_json_expectation_is_refused() -> None:
    manifest = complete()
    manifest["expected"]["stdout_json"] = "{"
    assert any("expected.stdout_json" in error for error in errors(manifest))


@pytest.mark.parametrize(
    "conflict",
    [
        {"stdout_contains": ["text"]},
        {"ledger": {"file": "expected/ledger.yaml", "to": "stdout"}},
    ],
)
def test_a_json_expectation_requires_its_own_stdout(conflict: dict[str, Any]) -> None:
    manifest = complete()
    manifest["expected"].update(stdout_json="{}", **conflict)
    assert errors(manifest)


def test_a_diagnostic_declaring_the_text_its_message_carries_validates() -> None:
    manifest = complete()
    manifest["expected"]["diagnostics"][0]["message_contains"] = ["../outside.md"]
    assert errors(manifest) == []


def test_a_diagnostic_declaring_no_message_text_validates() -> None:
    assert "message_contains" not in complete()["expected"]["diagnostics"][0]
    assert errors(complete()) == []


def test_an_empty_message_text_declaration_fails() -> None:
    manifest = complete()
    manifest["expected"]["diagnostics"][0]["message_contains"] = []
    assert errors(manifest), "a declaration naming no text passed validation"


def test_a_whole_message_field_fails() -> None:
    """The message itself is one build's wording, so no manifest declares it."""
    manifest = complete()
    manifest["expected"]["diagnostics"][0]["message"] = "a reference outside the root"
    assert errors(manifest), "a whole message passed validation"


def test_a_manifest_declaring_an_absent_path_fails() -> None:
    """Every file a run writes is compared, so no path is declared absent."""
    manifest = complete()
    manifest["expected"]["absent"] = ["bundle.md"]
    assert errors(manifest)


def test_a_manifest_awaiting_an_epic_validates() -> None:
    manifest = complete()
    manifest["awaiting"] = "I00:E03"
    assert errors(manifest) == []


def test_a_manifest_awaiting_a_task_validates() -> None:
    manifest = complete()
    manifest["awaiting"] = "I00:E03:W02"
    assert errors(manifest) == []


def test_a_manifest_awaiting_nothing_validates() -> None:
    assert "awaiting" not in complete()
    assert errors(complete()) == []


@pytest.mark.parametrize(
    "named",
    ["", "E03", "I0:E03", "I00-E03", "I00:E03:W2", "later", "I00:E03 section"],
)
def test_awaiting_naming_no_work_fails(named: str) -> None:
    manifest = complete()
    manifest["awaiting"] = named
    assert errors(manifest), f"{named!r} passed as the work a fixture awaits"


def test_awaiting_as_a_flag_fails() -> None:
    manifest = complete()
    manifest["awaiting"] = True
    assert errors(manifest), "a bare flag passed where the work is named"


def test_a_manifest_naming_a_fault_validates() -> None:
    for named in ("source-changed", "internal", "cleanup-refused"):
        manifest = complete()
        manifest["fault"] = named
        assert errors(manifest) == [], f"{named!r} refused as a fault a run performs"


def test_a_manifest_naming_an_unrecognized_fault_validates() -> None:
    """A fixture states the refusal of a fault the contract does not name."""
    manifest = complete()
    manifest["fault"] = "unrecognized"
    assert errors(manifest) == []


def test_a_manifest_naming_no_fault_validates() -> None:
    assert "fault" not in complete()
    assert errors(complete()) == []


@pytest.mark.parametrize("named", ["", "source_changed", "SOURCE-CHANGED", "other"])
def test_a_fault_outside_the_declared_set_fails(named: str) -> None:
    manifest = complete()
    manifest["fault"] = named
    assert errors(manifest), f"{named!r} passed as a fault the contract declares"


def test_a_fault_as_a_flag_fails() -> None:
    manifest = complete()
    manifest["fault"] = True
    assert errors(manifest), "a bare flag passed where the fault is named"


@pytest.fixture
def structured_ledger() -> dict[str, Any]:
    fixture = CORPUS / "structured-keys/a-substitution-records-both-paths"
    ledger: dict[str, Any] = YAML(typ="safe").load(
        (fixture / "expected/ledger.yaml").read_text()
    )
    assert ledger_errors(ledger) == []
    return ledger


@pytest.mark.parametrize("change", ["version", "source", "pointer", "file-to-key"])
def test_corpus_ledger_requires_closed_structured_evidence(
    change: str, structured_ledger: dict[str, Any]
) -> None:
    ledger = structured_ledger
    first = ledger["bundles"][0]["data"][0]
    if change == "version":
        ledger["schema"] = 1
    elif change == "source":
        first["writer"] = "substituted-placeholder.md"
    elif change == "pointer":
        first["substitution"]["substitute"]["pointer"] = ["other"]
    else:
        first["substitution"]["key"].pop("pointer")
    assert ledger_errors(ledger)


@pytest.mark.parametrize(
    ("keys", "value", "message"),
    [
        (("reference",), "original.json#/other", ".reference:"),
        (("reference",), "other.json#/rule", ".reference:"),
        (
            ("placement", "callers", 0, "source"),
            "missing.md",
            ".placement.callers.0.source:",
        ),
        (
            ("placement", "callers", 0, "source"),
            "other.markdown",
            ".placement.callers: does not end",
        ),
        (
            ("placement", "callers", 0, "line"),
            14,
            ".placement.callers: does not end",
        ),
        (("substitution", "owner"), "missing.md", ".substitution.owner: names no"),
        (("substitution", "owner"), "other.markdown", ".substitution.owner: disagrees"),
        (
            ("substitution", "declarations", 0, "declared"),
            "missing.yaml",
            ".declarations.0.declared:",
        ),
        (
            ("substitution", "declarations", 0, "imports", 0, "document"),
            "other.markdown",
            ".declarations.0: does not reach",
        ),
        (
            ("substitution", "declarations", 0, "imports", 1, "document"),
            "missing.yaml",
            ".declarations.0.imports.1.document:",
        ),
    ],
)
def test_corpus_checks_structured_evidence_relationships(
    structured_ledger: dict[str, Any],
    keys: tuple[str | int, ...],
    value: str | int,
    message: str,
) -> None:
    ledger = structured_ledger
    for path in ("other.markdown", "outer.yaml", "settings.yaml"):
        ledger["sources"].append({"path": path, "sha256": "a" * 64, "use": "metadata"})
    first = ledger["bundles"][0]["data"][0]
    first["placement"] = {
        "kind": "inline",
        "callers": [{"source": "entry.md", "line": 12, "cell": 0, "position": 0}],
    }
    [origin] = first["substitution"]["declarations"]
    origin.update(
        declared="settings.yaml",
        imports=[
            {"document": "entry.md", "preset": "default"},
            {"document": "outer.yaml", "preset": "rules"},
        ],
    )
    assert ledger_errors(ledger) == []

    target = first
    for key in keys[:-1]:
        target = target[key]
    target[keys[-1]] = value
    assert any(message in error for error in ledger_errors(ledger))


@pytest.mark.parametrize("layer", ["document", "configuration", "trial"])
def test_corpus_resolves_escaped_requested_keys_from_a_nested_writer(
    structured_ledger: dict[str, Any], layer: str
) -> None:
    ledger = structured_ledger
    writer = "docs/writer.MARKDOWN"
    ledger["sources"].append({"path": writer, "sha256": "a" * 64, "use": "content"})
    first = ledger["bundles"][0]["data"][0]
    first.update(
        writer=writer,
        reference="../../rules%23old.json#%2Fbin~1name%2F~0~0%2F",
        requested={"path": "../rules#old.json", "pointer": ["bin/name", "~~", ""]},
    )
    owner = writer
    if layer != "document":
        owner = "entry#scope.md"
        ledger["sources"].append({"path": owner, "sha256": "a" * 64, "use": "content"})
        ledger["bundles"][0]["document"] = "entry%23scope.md#review"
    pair = first["substitution"]
    scope = "document" if layer == "document" else "run"
    pair.update(owner=owner, layer=layer, scope=scope)
    pair["key"] = first["requested"]
    pair["declarations"][0]["declared"] = owner
    assert ledger_errors(ledger) == []
