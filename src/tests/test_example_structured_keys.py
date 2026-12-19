"""Hold the published structured-keys example to its runnable commands."""

import json
import re
import shutil
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator
from ruamel.yaml import YAML

ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / "example" / "structured-keys"
PF = Path(sys.executable).with_name("pf")
REVIEW = '[Review](entry.md "review")'
BUNDLES = Path("out/entry-review.bundles")
BUNDLE = "entry-review.bundle.md"
LEDGER = "ledger.yaml"
SOURCE = "policy.json"
CAP = f"{SOURCE}#/review/rating_cap"


@pytest.fixture
def example(tmp_path: Path) -> Path:
    """The published files staged in a fresh directory."""
    return shutil.copytree(EXAMPLE, tmp_path / "structured-keys")


def pf(root: Path, *arguments: str) -> subprocess.CompletedProcess[bytes]:
    """Run the installed command from the example's own directory."""
    return subprocess.run(
        [str(PF), "-d", "json", *arguments],
        cwd=root,
        capture_output=True,
        check=False,
    )


def diagnostics(result: subprocess.CompletedProcess[bytes]) -> list[dict[str, Any]]:
    """The diagnostics printed by one process."""
    return [json.loads(line) for line in result.stderr.splitlines()]


def build(root: Path) -> dict[str, bytes]:
    """The bundle set written with the documented preset."""
    result = pf(root, "--ledger", "-o", "out", REVIEW)
    assert result.returncode == 0, result.stderr
    assert [item["code"] for item in diagnostics(result)] == ["W_RESOURCE_PORTABILITY"]
    return {path.name: path.read_bytes() for path in (root / BUNDLES).iterdir()}


def test_the_example_preserves_values_placements_and_resource_links(
    example: Path,
) -> None:
    files = build(example)
    assert set(files) == {BUNDLE, LEDGER, f"{LEDGER}.sha256"}

    bundle = files[BUNDLE].decode()
    fence = "```"
    values = re.findall(rf"^{fence}json\n(.*?)\n{fence}$", bundle, re.M | re.S)
    assert values == ["true", "7", '["trial"]']
    assert "## escalation\n\n### review" in bundle.split("# Structured data")[0]
    assert "[Escalation](#review)" in bundle
    assert "[Rating cap](#cap)" in bundle
    assert "[Review labels](#labels)\n[Labels again](#labels)" in bundle
    for link in (
        "[Full policy](policy.json)",
        "[Source notes](README.md#running-it)",
        "[Getting started](https://github.com/m2ux/prosiform/blob/main/docs/getting-started.md)",
    ):
        assert link in bundle


def test_the_example_ledger_traces_requests_and_the_winning_pairs(
    example: Path,
) -> None:
    files = build(example)
    dry = pf(example, "-c", "--ledger", "-o", "out", REVIEW)
    assert dry.returncode == 0, dry.stderr
    assert dry.stdout == files[LEDGER]

    ledger = YAML(typ="safe").load(files[LEDGER].decode())
    schema = json.loads((ROOT / "fixtures" / "ledger.schema.json").read_text())
    Draft202012Validator(schema).validate(ledger)
    assert ledger["schema"] == 2
    assert {row["path"]: row["sha256"] for row in ledger["sources"]} == {
        path: sha256((example / path).read_bytes()).hexdigest()
        for path in ("entry.md", "trial.json", "exceptions.yaml")
    }
    [bundle] = ledger["bundles"]
    assert bundle["selected"] == ["review"]
    assert bundle["sha256"] == sha256(files[BUNDLE]).hexdigest()
    assert [
        (row["requested"], row["effective"], row["placement"]["kind"])
        for row in bundle["data"]
    ] == [
        ({"path": SOURCE, "pointer": ["review", requested]}, destination, placement)
        for requested, destination, placement in (
            ("rating_cap", {"path": "exceptions.yaml", "pointer": ["cap"]}, "reusable"),
            (
                "labels",
                {"path": "trial.json", "pointer": ["review", "labels"]},
                "reusable",
            ),
            (
                "labels",
                {"path": "trial.json", "pointer": ["review", "labels"]},
                "reusable",
            ),
            (
                "escalation",
                {"path": "trial.json", "pointer": ["review", "escalation"]},
                "inline",
            ),
        )
    ]
    assert [
        (row["key"], row["substitute"], row["declared"], row["preset"])
        for row in bundle["substitutions"]
    ] == [
        (CAP, "exceptions.yaml#/cap", "entry.md", "review"),
        (SOURCE, "trial.json", "entry.md", "review"),
    ]
    for row in bundle["data"]:
        assert row["writer"] == "entry.md"
        [origin] = row["substitution"]["declarations"]
        assert (origin["declared"], origin["preset"]) == ("entry.md", "review")

    verified = pf(example, "--verify", str(BUNDLES))
    assert (verified.returncode, verified.stdout, verified.stderr) == (0, b"", b"")


@pytest.mark.parametrize(
    "missing_file", [False, True], ids=["missing-key", "missing-file"]
)
def test_the_same_entry_needs_the_preset(example: Path, missing_file: bool) -> None:
    previous = build(example)
    if missing_file:
        (example / SOURCE).unlink()
    assert build(example) == previous

    for options in (("-c",), ("-o", "out")):
        result = pf(example, *options, "entry.md")
        assert result.returncode == 1
        [diagnostic] = diagnostics(result)
        assert diagnostic["code"] == "E_TARGET_NOT_FOUND"
        assert diagnostic["reference"] == CAP
        assert diagnostic["location"] == {"file": "entry.md", "line": 16, "column": 1}
        assert ("names no document" if missing_file else "names no key") in diagnostic[
            "message"
        ]

    assert {
        path.name: path.read_bytes() for path in (example / BUNDLES).iterdir()
    } == previous
    assert not (example / "out/entry.bundles").exists()


@pytest.mark.parametrize(
    ("requested", "replacement", "code", "status"),
    [
        ("labels", "labels/0", "E_TARGET_NOT_FOUND", 1),
        ("escalation", "escalation/value", "E_TARGET_NOT_FOUND", 1),
        ("labels", "labels~2", "E_INVALID_USAGE", 2),
    ],
)
def test_data_pointer_refusals_match_the_reference_guide(
    example: Path, requested: str, replacement: str, code: str, status: int
) -> None:
    entry = example / "entry.md"
    pointer = f"{SOURCE}#/review/{replacement}"
    entry.write_text(
        entry.read_text().replace(f"{SOURCE}#/review/{requested}", pointer, 1)
    )
    result = pf(example, "-c", REVIEW)
    assert result.returncode == status
    [diagnostic] = diagnostics(result)
    assert (diagnostic["reference"], diagnostic["code"]) == (pointer, code)
    assert diagnostic["location"]["file"] == "entry.md"
