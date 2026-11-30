"""Assert every fixture the corpus holds is a fixture the schema describes.

A fixture is a directory holding a manifest. Each one is validated against
`fixtures/manifest.schema.json`, and each path its manifest names is
required to exist, so a malformed fixture fails as a fixture rather than
as a bundling. Each ledger a fixture expects holds to
`fixtures/ledger.schema.json`, so the corpus states no ledger the
published schema refuses.
"""

from pathlib import Path

import pytest
from manifests import (
    CORPUS,
    MANIFEST_NAME,
    errors,
    fixtures,
    identity,
    ledger_errors,
    missing_files,
    read,
)
from ruamel.yaml import YAML

FIXTURES = fixtures()


def test_the_corpus_holds_a_fixture() -> None:
    assert FIXTURES, f"no directory under {CORPUS} holds a {MANIFEST_NAME}"


@pytest.mark.parametrize("fixture", FIXTURES, ids=identity)
def test_a_fixture_manifest_matches_the_schema(fixture: Path) -> None:
    manifest = read(fixture / MANIFEST_NAME)
    assert errors(manifest) == []
    assert missing_files(fixture, manifest) == []


LEDGERS = [
    fixture
    for fixture in FIXTURES
    if "ledger" in read(fixture / MANIFEST_NAME)["expected"]
]


def test_the_corpus_holds_a_ledger() -> None:
    assert LEDGERS, "no fixture of the corpus declares a ledger"


@pytest.mark.parametrize("fixture", LEDGERS, ids=identity)
def test_each_expected_ledger_matches_the_ledger_schema(fixture: Path) -> None:
    declared = read(fixture / MANIFEST_NAME)["expected"]["ledger"]["file"]
    ledger = YAML(typ="safe", pure=True).load((fixture / declared).read_text("utf-8"))
    assert ledger_errors(ledger) == []
