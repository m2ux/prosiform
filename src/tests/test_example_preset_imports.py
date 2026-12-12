"""Run the preset-imports example through the command line and hold its claims.

Each case runs the installed `pf` command as a process over a copy of
`example/preset-imports/`, with the command lines its README gives. The
imported run and the inline run write the same complete set of bundles, byte
for byte. The imported run's ledger holds to the published schema and
records the settings sources, origins and lifted brief. The listing is
empty for the worker's implicit default. Unmatched selectors, malformed
values and conflicting contributions are refused before publication.
"""

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from ruamel.yaml import YAML

ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / "example" / "preset-imports"
SCHEMA = ROOT / "fixtures" / "ledger.schema.json"

PF = Path(sys.executable).parent / "pf"
"""The command the build installs, run as a caller runs it."""

ENTRY = "entry.md"
BUNDLES = ["entry.bundle.md", "worker.bundle.md"]
LEDGER_FILES = {"ledger.yaml", "ledger.yaml.sha256"}


def example_copy(tmp_path: Path) -> Path:
    """A copy of the example, its README aside, to run in."""
    copy = tmp_path / "preset-imports"
    shutil.copytree(EXAMPLE, copy, ignore=shutil.ignore_patterns("README.md"))
    return copy


def pf(cwd: Path, *arguments: str) -> subprocess.CompletedProcess[bytes]:
    """The command run from `cwd` with JSON diagnostics."""
    return subprocess.run(
        [str(PF), "-d", "json", *arguments],
        cwd=cwd,
        capture_output=True,
        check=False,
    )


def diagnostics(result: subprocess.CompletedProcess[bytes]) -> list[dict[str, Any]]:
    """The diagnostics a run reported, in order."""
    return [json.loads(line) for line in result.stderr.decode().splitlines() if line]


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


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def runs(tmp_path: Path) -> tuple[Path, dict[str, bytes], dict[str, bytes]]:
    """The copy, and the run folders the imported and inline runs write."""
    root = example_copy(tmp_path)
    imported = pf(root, "--ledger", "-o", "out", ENTRY)
    inline = pf(root / "inline", "-o", "../out-inline", ENTRY)
    for result in (imported, inline):
        assert result.returncode == 0, result.stderr.decode()
        assert diagnostics(result) == []
    return (
        root,
        files(root / "out" / "entry.bundles"),
        files(root / "out-inline" / "entry.bundles"),
    )


def test_the_command_the_build_installs_is_present() -> None:
    assert PF.is_file(), f"no pf beside {sys.executable}"


def test_the_imported_and_inline_runs_write_the_same_bundles(tmp_path: Path) -> None:
    root, imported, inline = runs(tmp_path)
    assert sorted(inline) == BUNDLES
    assert sorted(imported) == sorted([*BUNDLES, *LEDGER_FILES])
    assert {path: imported[path] for path in BUNDLES} == inline
    assert set(files(root / "out")) == {f"entry.bundles/{path}" for path in imported}
    assert set(files(root / "out-inline")) == {
        f"entry.bundles/{path}" for path in inline
    }


def test_the_bundles_read_as_the_readme_states(tmp_path: Path) -> None:
    _root, imported, _inline = runs(tmp_path)
    entry = imported["entry.bundle.md"].decode()
    worker = imported["worker.bundle.md"].decode()
    assert "[Review the Change](#review-the-change)" in entry
    assert (
        "## Review the Change\n\nGive the reviewer the proposed change.\n\n"
        "[⇉ Review the Change](worker.bundle.md) on opus"
    ) in entry
    assert "[review rules](#strict-review-rules)" in worker
    assert "# Strict Review Rules" in worker
    assert "# Shared Settings" not in entry + worker


def test_the_imported_ledger_traces_each_setting_to_its_declaration(
    tmp_path: Path,
) -> None:
    root, imported, _inline = runs(tmp_path)
    ledger = loaded(imported["ledger.yaml"])
    schema = json.loads(SCHEMA.read_text())
    assert list(Draft202012Validator(schema).iter_errors(ledger)) == []

    assert ledger["levels"] == [
        {
            "name": "judgement",
            "model": "opus",
            "declared": "settings.yaml",
            "preset": "models",
            "imports": [{"document": ENTRY, "preset": "default"}],
        }
    ]
    assert ledger["sources"] == [
        {"path": path, "sha256": sha256((root / path).read_bytes()), "use": use}
        for path, use in [
            ("entry.md", "content"),
            ("worker.md", "content"),
            ("subject.md", "content"),
            ("strict-rules.md", "content"),
            ("policy.yaml", "metadata"),
            ("settings.yaml", "metadata"),
        ]
    ]
    entry, worker = ledger["bundles"]
    for bundle in (entry, worker):
        assert bundle["sha256"] == sha256(imported[bundle["file"]])
    assert entry["briefs"] == [{"target": "worker.md", "section": "given"}]
    assert "substitutions" not in entry
    assert worker["substitutions"] == [
        {
            "key": "rules.md",
            "substitute": "strict-rules.md",
            "kind": "routing",
            "declared": "policy.yaml",
            "preset": "strict",
            "scope": "document",
            "imports": [
                {"document": "worker.md", "preset": "default"},
                {"document": "settings.yaml", "preset": "review-policy"},
            ],
        }
    ]


def test_the_listing_of_an_importing_default_has_no_selectable_presets(
    tmp_path: Path,
) -> None:
    root = example_copy(tmp_path)
    before = files(root)
    result = pf(root, "--presets", "worker.md")
    assert result.returncode == 0, result.stderr.decode()
    assert json.loads(result.stdout) == {}
    assert files(root) == before


def refused(root: Path, status: int = 1) -> dict[str, Any]:
    """The one diagnostic a run of the copy refuses with, nothing published."""
    result = pf(root, "-o", "out", ENTRY)
    assert result.returncode == status, result.stderr.decode()
    assert files(root / "out") == {}
    [diagnostic] = diagnostics(result)
    return diagnostic


def test_an_import_selector_matching_no_preset_is_refused(tmp_path: Path) -> None:
    root = example_copy(tmp_path)
    worker = root / "worker.md"
    worker.write_text(worker.read_text().replace("'review-*'", "'lenient-*'", 1))
    diagnostic = refused(root)
    assert diagnostic["code"] == "E_TARGET_NOT_FOUND"
    assert "'models', 'review-policy'" in diagnostic["message"]
    assert diagnostic["location"]["file"] == "worker.md"


def test_verification_reports_an_edited_nested_yaml_source(tmp_path: Path) -> None:
    root = example_copy(tmp_path)
    built = pf(root, "--ledger", "-o", "out", "entry.md")
    assert built.returncode == 0, built.stderr
    current = pf(root, "--verify", "out/entry.bundles")
    assert current.returncode == 0, current.stderr.decode()
    policy = root / "policy.yaml"
    policy.write_text(policy.read_text() + "# Edited after publication\n")
    verified = pf(root, "--verify", "out/entry.bundles")
    assert verified.returncode == 1, verified.stderr
    [diagnostic] = diagnostics(verified)
    assert (diagnostic["code"], diagnostic["source"]) == (
        "E_LEDGER_MISMATCH",
        "policy.yaml",
    )


def test_an_import_of_a_malformed_level_is_refused(tmp_path: Path) -> None:
    root = example_copy(tmp_path)
    policy = root / "policy.yaml"
    policy.write_text(
        policy.read_text().replace("strict:\n", "strict:\n  level: [judgement]\n", 1)
    )
    diagnostic = refused(root)
    assert diagnostic["code"] == "E_INVALID_CONVERSION_METADATA"
    assert "strict.level" in diagnostic["message"]
    assert diagnostic["location"]["file"] == "policy.yaml"
    assert "settings.yaml" in {one["file"] for one in diagnostic["related"]}


def test_two_levels_in_the_worker_preset_report_both_declarations(
    tmp_path: Path,
) -> None:
    root = example_copy(tmp_path)
    policy = root / "policy.yaml"
    policy.write_text(
        policy.read_text().replace("strict:\n", "strict:\n  level: drafting\n", 1)
    )
    diagnostic = refused(root, status=2)
    assert diagnostic["code"] == "E_INVALID_USAGE"
    assert diagnostic["location"]["file"] == "policy.yaml"
    [other] = diagnostic["related"]
    assert other["file"] == "worker.md"
