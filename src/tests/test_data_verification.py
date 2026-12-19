"""Read order and source identity evidence for structured ledger verification."""

import json
from io import StringIO
from pathlib import Path

import pytest
from ruamel.yaml import YAML

from prosiform import cli
from prosiform.access import read_source
from prosiform.ledger import DIGEST_FILE, LEDGER_FILE, digest


@pytest.fixture
def published_data(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "entry.md").write_text(
        "---\nprosiform: {}\n---\n# Entry\n\n[⇉ Child](docs/child.md).\n"
    )
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "child.md").write_text(
        "---\nprosiform:\n  default:\n"
        "    data: {files: [../placeholder%23source.json, ../policy%25set.json]}\n"
        '    subst: {pairs: [{"../placeholder%23source.json#/review~1cap": '
        '"policy%25set.json"}]}\n'
        "---\n# Child\n\nRead the policy,\n"
        "then [↳ cap](../placeholder%23source.json#%2Freview~1cap).\n"
    )
    (tmp_path / "policy%set.json").write_text('{"review/cap":true}')
    diagnostics = StringIO()
    assert cli.main(["--ledger", "entry.md"], StringIO(), diagnostics) == cli.SUCCESS
    assert diagnostics.getvalue() == ""
    return tmp_path / "entry.bundles"


def test_escaped_relative_placeholder_and_multiline_inline_use_verify(
    published_data: Path,
) -> None:
    stdout, stderr = StringIO(), StringIO()
    status = cli.main(["--verify", published_data.name], stdout, stderr)
    assert (status, stdout.getvalue(), stderr.getvalue()) == (cli.SUCCESS, "", "")


@pytest.mark.parametrize(
    ("keys", "value", "reason"),
    [
        (("reference",), "../placeholder%23source.json#/other", ".reference"),
        (("reference",), "../placeholder%23source.json#/review~2cap", ".reference"),
        (("requested", "path"), "other.json", ".reference"),
        (("effective", "path"), "./policy%set.json", ".effective.path"),
        (("effective", "pointer", 0), "other", ".substitution.substitute"),
        (("placement", "callers", 0, "source"), "unknown.md", ".placement.callers"),
        (("placement", "callers", 0, "source"), "entry.md", ".placement.callers"),
        (("placement", "callers", 0, "line"), 100, ".placement.callers"),
        (("substitution", "owner"), "entry.md", ".substitution.owner"),
        (
            ("substitution", "declarations", 0, "declared"),
            "unknown.yaml",
            ".declarations[0].declared",
        ),
    ],
)
def test_invalid_data_evidence_precedes_source_and_bundle_reads(
    published_data: Path,
    monkeypatch: pytest.MonkeyPatch,
    keys: tuple[str | int, ...],
    value: str | int,
    reason: str,
) -> None:
    ledger = published_data / LEDGER_FILE
    yaml = YAML(typ="safe")
    data = yaml.load(ledger.read_text())
    [selection] = data["bundles"][1]["data"]
    row = selection
    for key in keys[:-1]:
        row = row[key]
    row[keys[-1]] = value
    if keys == ("effective", "path"):
        selection["substitution"]["substitute"]["path"] = value
        data["sources"][-1]["path"] = value
    with ledger.open("w") as stream:
        yaml.dump(data, stream)
    (published_data / DIGEST_FILE).write_text(digest(ledger.read_bytes()))

    reads = []

    def observed(root: Path, path: str) -> bytes:
        reads.append(path)
        return read_source(root, path)

    monkeypatch.setattr(cli, "read_source", observed)
    stdout, stderr = StringIO(), StringIO()
    status = cli.main(["-d", "json", "--verify", published_data.name], stdout, stderr)
    assert status == cli.INPUT_FAILURE
    assert stdout.getvalue() == ""
    assert reads == [DIGEST_FILE, LEDGER_FILE]
    [diagnostic] = [json.loads(line) for line in stderr.getvalue().splitlines()]
    assert diagnostic["code"] == cli.LEDGER_MISMATCH
    assert diagnostic["source"] == f"{published_data.name}/{LEDGER_FILE}"
    assert reason in diagnostic["message"]
