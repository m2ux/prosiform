"""Run the build-ledger example through the command line and hold its ledger.

Each case runs the installed `pf` command as a process over a copy of
`example/build-ledger/`, with the command lines its README gives. Each
ledger the runs write is held to the published ledger schema and to the
facts the README states: the sources and their hashes, the bundles and
their hashes, the level map, the brief and the dispatch. The bundles a run
writes are the same bytes with `--ledger` and without it, and a check run
writes the ledger the publishing run publishes and nothing else.
"""

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator
from ruamel.yaml import YAML

ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / "example" / "build-ledger"
SCHEMA = ROOT / "fixtures" / "ledger.schema.json"

PF = Path(sys.executable).parent / "pf"
"""The command the build installs, run as a caller runs it."""

ENTRY = "entry.md"
TRIAL = '[Review](entry.md "trial")'
SOURCES = ["entry.md", "worker.md", "rules.md"]
"""The sources the README names, in the ledger's order."""


def example_copy(tmp_path: Path) -> Path:
    """A copy of the example, its README aside, to run in."""
    copy = tmp_path / "build-ledger"
    shutil.copytree(EXAMPLE, copy, ignore=shutil.ignore_patterns("README.md"))
    return copy


def pf(root: Path, *arguments: str) -> subprocess.CompletedProcess[bytes]:
    """The command run from `root` with JSON diagnostics."""
    return subprocess.run(
        [str(PF), "-d", "json", *arguments],
        cwd=root,
        capture_output=True,
        check=False,
    )


def codes(result: subprocess.CompletedProcess[bytes]) -> set[str]:
    """The diagnostic codes a run reported."""
    return {
        json.loads(line)["code"] for line in result.stderr.decode().splitlines() if line
    }


def files(folder: Path) -> dict[str, bytes]:
    """Every file beneath `folder`, by its path from it."""
    if not folder.exists():
        return {}
    return {
        path.relative_to(folder).as_posix(): path.read_bytes()
        for path in sorted(folder.rglob("*"))
        if path.is_file()
    }


def loaded(ledger: bytes) -> dict[str, Any]:
    """A ledger's bytes read as data."""
    data: dict[str, Any] = YAML(typ="safe").load(ledger.decode())
    return data


def published(tmp_path: Path, *entry: str) -> tuple[Path, dict[str, bytes]]:
    """The copy run with `--ledger` into `out`, and the run folder it wrote."""
    root = example_copy(tmp_path)
    result = pf(root, "--ledger", "-o", "out", *entry)
    assert result.returncode == 0, result.stderr.decode()
    [run_folder] = (root / "out").iterdir()
    return root, files(run_folder)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def test_the_command_the_build_installs_is_present() -> None:
    assert PF.is_file(), f"no pf beside {sys.executable}"


def test_a_run_publishes_its_bundles_with_its_ledger_and_digest(
    tmp_path: Path,
) -> None:
    root, folder = published(tmp_path, ENTRY)
    assert (root / "out" / "entry.bundles").is_dir()
    assert sorted(folder) == [
        "entry.bundle.md",
        "ledger.yaml",
        "ledger.yaml.sha256",
        "worker.bundle.md",
    ]
    ledger = folder["ledger.yaml"]
    assert folder["ledger.yaml.sha256"] == f"{sha256(ledger)}  ledger.yaml\n".encode()


@pytest.mark.parametrize("entry", [ENTRY, TRIAL])
def test_each_ledger_matches_the_published_schema(tmp_path: Path, entry: str) -> None:
    _root, folder = published(tmp_path, entry)
    schema = json.loads(SCHEMA.read_text())
    errors = list(
        Draft202012Validator(schema).iter_errors(loaded(folder["ledger.yaml"]))
    )
    assert errors == []


def test_the_ledger_states_the_facts_the_readme_states(tmp_path: Path) -> None:
    root, folder = published(tmp_path, ENTRY)
    ledger = loaded(folder["ledger.yaml"])

    assert ledger["build"]["tool"] == "pf"
    assert ledger["invocation"]["entry"] == ENTRY
    assert ledger["levels"] == [
        {"name": "judgement", "model": "opus", "declared": ENTRY, "preset": "default"}
    ]
    assert ledger["sources"] == [
        {"path": path, "sha256": sha256((root / path).read_bytes()), "use": "content"}
        for path in SOURCES
    ]

    entry, worker = ledger["bundles"]
    for bundle in (entry, worker):
        assert bundle["sha256"] == sha256(folder[bundle["file"]])
    assert (entry["file"], entry["role"], entry["document"]) == (
        "entry.bundle.md",
        "entry",
        ENTRY,
    )
    assert (worker["file"], worker["role"], worker["document"]) == (
        "worker.bundle.md",
        "dispatched",
        "worker.md",
    )
    assert (worker["level"], worker["model"]) == ("judgement", "opus")

    assert [region["source"] for region in entry["content"]] == [
        "entry.md",
        "worker.md",
    ]
    assert [region["source"] for region in worker["content"]] == [
        "worker.md",
        "rules.md",
    ]
    assert entry["briefs"] == [{"target": "worker.md", "section": "given"}]
    assert entry["dispatches"] == [
        {
            "target": "worker.md",
            "source": ENTRY,
            "title": "",
            "level": "judgement",
            "model": "opus",
            "bundle": "worker.bundle.md",
        }
    ]
    assert "dispatches" not in worker


def test_the_ledger_records_the_model_the_build_published(tmp_path: Path) -> None:
    _root, folder = published(tmp_path / "default", ENTRY)
    _trial_root, trial = published(tmp_path / "trial", TRIAL)
    ledger, trial_ledger = loaded(folder["ledger.yaml"]), loaded(trial["ledger.yaml"])

    assert [level["model"] for level in trial_ledger["levels"]] == ["haiku"]
    assert trial_ledger["sources"] == ledger["sources"]
    entry, worker = trial_ledger["bundles"]
    assert entry["file"] == "entry-trial.bundle.md"
    assert entry["dispatches"][0]["model"] == worker["model"] == "haiku"
    assert b"on haiku" in trial["entry-trial.bundle.md"]
    assert trial["worker.bundle.md"] == folder["worker.bundle.md"]


def test_the_bundles_are_the_same_bytes_without_the_ledger(tmp_path: Path) -> None:
    root = example_copy(tmp_path)
    with_ledger = pf(root, "--ledger", "-o", "with", ENTRY)
    without = pf(root, "-o", "without", ENTRY)
    assert with_ledger.returncode == without.returncode == 0
    assert with_ledger.stdout == without.stdout
    assert codes(with_ledger) == codes(without) == {"W_PRESET_UNUSED"}
    ledger_files = {"entry.bundles/ledger.yaml", "entry.bundles/ledger.yaml.sha256"}
    bundles = {
        path: data
        for path, data in files(root / "with").items()
        if path not in ledger_files
    }
    assert bundles == files(root / "without")
    assert set(files(root / "with")) - set(bundles) == ledger_files


def test_a_check_run_writes_the_published_ledger_and_nothing_else(
    tmp_path: Path,
) -> None:
    _root, folder = published(tmp_path / "published", ENTRY)
    root = example_copy(tmp_path / "check")
    result = pf(root, "-c", "--ledger", "-o", "out", ENTRY)
    assert result.returncode == 0, result.stderr.decode()
    assert result.stdout == folder["ledger.yaml"]
    assert files(root / "out") == {}
