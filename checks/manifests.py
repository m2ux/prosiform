#!/usr/bin/env python3
"""Read and validate a fixture manifest against the corpus schema.

A fixture is a directory under `fixtures/` holding `manifest.toml`, the
source tree that manifest names and the bundles it expects back. The manifest
is the whole declaration, and `fixtures/manifest.schema.json` is the shape
it must take: a JSON Schema document, so the schema is data every reader
of the corpus reads rather than code any one of them owns.

TOML's value model is a subset of JSON's, so a parsed manifest validates
directly. A ledger a fixture expects, read as data, validates the same way
against `fixtures/ledger.schema.json`. Reading needs the standard library
and `jsonschema`, which the locked development group carries.
"""

import json
import tomllib
from collections.abc import Iterator, Sequence
from functools import cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent

CORPUS = ROOT / "fixtures"
SCHEMA = CORPUS / "manifest.schema.json"
LEDGER_SCHEMA = CORPUS / "ledger.schema.json"
MANIFEST_NAME = "manifest.toml"

CATALOGUES = {"error": "errorCode", "warning": "warningCode", "info": "infoCode"}


@cache
def schema() -> dict[str, Any]:
    """The corpus manifest schema."""
    with SCHEMA.open("rb") as handle:
        document: dict[str, Any] = json.load(handle)
    return document


@cache
def ledger_schema() -> dict[str, Any]:
    """The build ledger's schema, which every ledger a fixture expects holds to."""
    with LEDGER_SCHEMA.open("rb") as handle:
        document: dict[str, Any] = json.load(handle)
    return document


def ledger_errors(ledger: Any) -> list[str]:
    """Every way one ledger, as data, departs from the ledger schema."""
    validator = Draft202012Validator(ledger_schema())
    errors = [
        f"{'.'.join(str(part) for part in error.absolute_path) or '(root)'}: "
        f"{error.message}"
        for error in validator.iter_errors(ledger)
    ]
    if not errors and ledger["schema"] == 2:
        errors.extend(data_evidence_errors(ledger))
    return errors


def data_evidence_errors(ledger: dict[str, Any]) -> Iterator[str]:
    """Check the relationships between schema 2 selection records and sources."""
    sources = {row["path"]: row["use"] for row in ledger["sources"]}
    for index, bundle in enumerate(ledger["bundles"]):
        for ordinal, selection in enumerate(bundle.get("data", ())):
            at = f"bundles.{index}.data.{ordinal}"
            requested, effective = selection["requested"], selection["effective"]
            if selection["writer"] not in sources:
                yield f"{at}.writer: names a source the ledger does not hold"
            if sources.get(effective["path"]) != "content":
                yield f"{at}.effective.path: names no content source"
            substitution = selection.get("substitution")
            if substitution is None:
                if requested != effective:
                    yield f"{at}: changes the requested target without a substitution"
                continue
            key, replacement = substitution["key"], substitution["substitute"]
            pointer = requested["pointer"]
            if (
                key["path"] != requested["path"]
                or key.get("pointer", pointer) != pointer
            ):
                yield f"{at}.substitution.key: does not name the requested target"
            if (
                replacement["path"] != effective["path"]
                or replacement.get("pointer", pointer) != effective["pointer"]
            ):
                yield f"{at}.substitution.substitute: differs from the effective target"


def severities() -> list[str]:
    """The severities a diagnostic may carry, in the order the schema lists them."""
    declared: list[str] = schema()["$defs"]["diagnostic"]["properties"]["severity"][
        "enum"
    ]
    return declared


def catalogue(severity: str) -> set[str]:
    """The codes a diagnostic of one severity may name.

    A diagnostic is named by its severity and its code together, so the
    severity selects the catalogue.
    """
    codes: list[str] = schema()["$defs"][CATALOGUES[severity]]["enum"]
    return set(codes)


def statuses() -> list[int]:
    """The exit statuses a run may produce, in the order the schema lists them.

    The categories are the contract's, so a reader of the corpus takes them
    from the schema as it takes the code catalogues, rather than carrying a
    copy of its own.
    """
    declared: list[int] = schema()["$defs"]["expected"]["properties"]["exit_status"][
        "enum"
    ]
    return declared


def read(manifest_path: Path) -> dict[str, Any]:
    """One manifest, parsed."""
    with manifest_path.open("rb") as handle:
        manifest: dict[str, Any] = tomllib.load(handle)
    return manifest


def errors(manifest: dict[str, Any]) -> list[str]:
    """Schema and JSON expectation errors, each naming its field."""
    validator = Draft202012Validator(schema())
    found = [
        f"{'.'.join(str(part) for part in error.absolute_path) or '(root)'}: "
        f"{error.message}"
        for error in validator.iter_errors(manifest)
    ]
    if not found and "stdout_json" in manifest["expected"]:
        try:
            json.loads(manifest["expected"]["stdout_json"])
        except json.JSONDecodeError as invalid:
            found.append(f"expected.stdout_json: {invalid}")
    return found


def missing_files(fixture: Path, manifest: dict[str, Any]) -> list[str]:
    """Every path the manifest names that the fixture does not hold.

    The schema states a path's shape; whether the fixture carries what the
    path names is a fact about the directory.
    """
    missing = []
    root = manifest.get("invocation", {}).get("cwd")
    if isinstance(root, str) and not (fixture / root).is_dir():
        missing.append(f"invocation.cwd: {root} is not a directory")
    for bundle in manifest.get("expected", {}).get("bundles", []):
        if isinstance(bundle, str) and not (fixture / bundle).is_file():
            missing.append(f"expected.bundles: {bundle} is not a file")
    declared = manifest.get("expected", {}).get("ledger")
    ledger = declared.get("file") if isinstance(declared, dict) else None
    if isinstance(ledger, str) and not (fixture / ledger).is_file():
        missing.append(f"expected.ledger.file: {ledger} is not a file")
    return missing


def identity(fixture: Path, corpus: Path = CORPUS) -> str:
    """A fixture's identity: its path under the corpus.

    A directory outside the corpus is identified by its absolute path, so
    a fixture written for one run still names itself.
    """
    resolved = fixture.resolve()
    try:
        return resolved.relative_to(corpus.resolve()).as_posix()
    except ValueError:
        return resolved.as_posix()


def fixtures(corpus: Path = CORPUS) -> list[Path]:
    """Every fixture directory in the corpus, in path order.

    A fixture is any directory holding a manifest, so a family is a
    directory and a fixture's identity is its path under the corpus.
    """
    return sorted(path.parent for path in corpus.rglob(MANIFEST_NAME))


class UnknownFixture(ValueError):
    """Identities a request names that no fixture of the corpus carries.

    `names` holds each such identity, in the order the request gave them.
    """

    def __init__(self, names: Sequence[str]) -> None:
        self.names = tuple(names)
        super().__init__("no fixture carries the identity " + ", ".join(self.names))


def selected(names: Sequence[str], corpus: Path = CORPUS) -> list[Path]:
    """The fixtures carrying the named identities, in path order.

    A name is matched as `identity` writes it, whole, so a family directory,
    which holds fixtures and is none, carries no identity. A request naming
    any identity no fixture carries raises `UnknownFixture` naming each, so
    a request the corpus cannot answer is never read as a run of nothing.
    """
    carried = {identity(fixture, corpus): fixture for fixture in fixtures(corpus)}
    unknown = [name for name in names if name not in carried]
    if unknown:
        raise UnknownFixture(unknown)
    return sorted({carried[name] for name in names})


def declared_codes(severity: str, corpus: Path = CORPUS) -> set[str]:
    """Every code the corpus's fixtures declare at one severity.

    A fixture states a diagnostic by naming its severity and its code
    together, so the codes the corpus reaches are read from the manifests
    that carry them rather than from a list held beside the corpus. A
    fixture added anywhere is counted by being a fixture.

    A fixture awaiting later work declares its diagnostics like any
    other: the expectation is the corpus's the moment the manifest
    carries it, whatever the build under test currently produces.
    """
    return {
        diagnostic["code"]
        for fixture in fixtures(corpus)
        for diagnostic in read(fixture / MANIFEST_NAME)
        .get("expected", {})
        .get("diagnostics", [])
        if diagnostic.get("severity") == severity
    }
