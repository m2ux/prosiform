"""Assert the runner decides a fixture from its manifest and locates a difference.

Each fixture here is written for the run that reads it and validated
against the corpus schema first, so the runner is exercised on real
manifests without any corpus fixture's expected bytes standing in as a
result it was never compared against.

The build under test is a canned program the test configures: it replays
bytes on standard output, bytes on standard error, a bundle written into
the directory it runs in and an exit status, and knows nothing of the
contract. That is the point. The runner invokes
whatever configuration names, so the comparison is the whole of what these
tests exercise, and a fixture's verdict against a real build is a thing
only a real build can produce.
"""

import hashlib
import json
import shlex
import shutil
from pathlib import Path
from typing import Any

import pytest
from manifests import (
    CORPUS,
    MANIFEST_NAME,
    errors,
    identity,
    missing_files,
    read,
)
from runner import (
    BUILD,
    BUILD_TIMEOUT,
    BUNDLES,
    DIAGNOSTICS,
    EXIT_STATUS,
    INVOCATION,
    LEDGER,
    MANIFEST,
    STDOUT_JSON,
    STDOUT_TEXT,
    BuildNotConfigured,
    Result,
    State,
    run_fixture,
)

RUNNER = Path(__file__).resolve().parent.parent / "runner.py"

IMPLEMENTATION_NAMES = (
    "python",
    "pytest",
    "pyproject",
    "cargo",
    "rust",
    "node",
    "npm",
    "src/prosiform",
    "import prosiform",
)

OUTSIDE_ROOT = {
    "severity": "error",
    "code": "E_SOURCE_OUTSIDE_ROOT",
    "reference": "../outside.md",
    "source": "guide.md:3",
}
NESTED_TARGET = {
    "severity": "error",
    "code": "E_NESTED_SECTION_TARGET",
    "reference": "guide.md#nested",
}
INVALID_USAGE = {
    "severity": "error",
    "code": "E_INVALID_USAGE",
}
TARGET_NOT_FOUND = {
    "severity": "error",
    "code": "E_TARGET_NOT_FOUND",
    "reference": "procedure.md#review",
    "resolved": "procedure.md",
}
INTERNAL_ERROR = {
    "severity": "error",
    "code": "E_UNEXPECTED_INTERNAL_ERROR",
}
BUNDLE_NAME = "guide.bundle.md"
RUN_FOLDER = "guide.bundles"


def write_fixture(
    directory: Path,
    *,
    arguments: tuple[str, ...] = ("guide.md",),
    exit_status: int = 0,
    bundle: bytes | None = None,
    stdout_contains: tuple[str, ...] = (),
    stdout_json: str | None = None,
    diagnostics: tuple[dict[str, Any], ...] = (),
    complete: bool = True,
    source: bool = True,
    root: str | None = "source",
    fault: str | None = None,
) -> Path:
    """A fixture directory declaring the result its run must produce.

    A fixture declaring a run supplied no allowed source root names none,
    which is what `root` leaves out, and carries no source tree, which is
    what `source` leaves out.
    """
    directory.mkdir(parents=True, exist_ok=True)
    if source:
        (directory / "source").mkdir(parents=True, exist_ok=True)
        (directory / "source" / "guide.md").write_bytes(b"# Guide\n")
    if bundle is not None:
        (directory / "expected").mkdir(parents=True, exist_ok=True)
        (directory / "expected" / BUNDLE_NAME).write_bytes(bundle)

    declared = ", ".join(json.dumps(argument) for argument in arguments)
    lines = [
        'description = "A fixture written for one run of the runner."',
        "",
        "clauses = [",
        '  "Validation and failure contract",',
        "]",
        "",
    ]
    if fault is not None:
        lines.extend([f"fault = {json.dumps(fault)}", ""])
    lines.append("[invocation]")
    if root is not None:
        lines.append(f"cwd = {json.dumps(root)}")
    lines.extend(
        [
            f"arguments = [{declared}]",
            "",
            "[expected]",
        ]
    )
    if stdout_contains:
        declared_text = ", ".join(json.dumps(entry) for entry in stdout_contains)
        lines.append(f"stdout_contains = [{declared_text}]")
    if stdout_json is not None:
        lines.append(f"stdout_json = {json.dumps(stdout_json)}")
    if bundle is not None:
        lines.append(f'bundles = ["expected/{BUNDLE_NAME}"]')
    if complete:
        lines.append(f"exit_status = {exit_status}")
    if diagnostics:
        for diagnostic in diagnostics:
            lines.append("")
            lines.append("[[expected.diagnostics]]")
            lines.extend(
                f"{name} = {json.dumps(value)}" for name, value in diagnostic.items()
            )
    else:
        lines.append("diagnostics = []")
    (directory / MANIFEST_NAME).write_text("\n".join(lines) + "\n", encoding="utf-8")

    manifest = read(directory / MANIFEST_NAME)
    if complete:
        assert errors(manifest) == []
        assert missing_files(directory, manifest) == []
    return directory


def replaying(
    directory: Path,
    stdout: bytes,
    stderr: bytes,
    status: int,
    bundle: bytes | None = None,
) -> str:
    """A configured build that replays one canned result and nothing else.

    A canned bundle is written into the run's folder in the directory the
    build runs in, under the name the fixture declares.
    """
    canned = directory / "canned"
    canned.mkdir(parents=True, exist_ok=True)
    out = canned / "stdout"
    err = canned / "stderr"
    out.write_bytes(stdout)
    err.write_bytes(stderr)
    script = f"cat {shlex.quote(str(out))}; cat {shlex.quote(str(err))} >&2; "
    if bundle is not None:
        written = canned / "bundle"
        written.write_bytes(bundle)
        script += (
            f"mkdir {RUN_FOLDER}; "
            f"cat {shlex.quote(str(written))} > {RUN_FOLDER}/{BUNDLE_NAME}; "
        )
    script += f"exit {status}"
    return shlex.join(["/bin/sh", "-c", script])


def publishing(name: str, text: str) -> str:
    """A configured build that writes one file, and the folder holding it."""
    folder = shlex.quote(str(Path(name).parent))
    script = f"mkdir -p {folder}; printf %s {shlex.quote(text)} > {shlex.quote(name)}"
    return shlex.join(["/bin/sh", "-c", script])


def recording(record: Path) -> str:
    """A configured build that writes the arguments it was given, one per line."""
    script = (
        'for argument in "$0" "$@"; do printf "%s\\n" "$argument"; done '
        f"> {shlex.quote(str(record))}"
    )
    return shlex.join(["/bin/sh", "-c", script])


def diagnostic_lines(*diagnostics: dict[str, Any]) -> bytes:
    """A diagnostic stream: one JSON object per line."""
    return b"".join(
        json.dumps(diagnostic).encode("utf-8") + b"\n" for diagnostic in diagnostics
    )


def configure(monkeypatch: pytest.MonkeyPatch, command: str) -> None:
    monkeypatch.setenv(BUILD, command)


def detail_of(result: Result, expectation: str) -> str:
    """Everything the report says about one expectation."""
    differences = [
        difference
        for difference in result.differences
        if difference.expectation == expectation
    ]
    assert differences, f"no difference named {expectation}: {result.report()}"
    return "\n".join(
        difference.summary + "\n" + "\n".join(difference.detail)
        for difference in differences
    )


def test_a_passing_fixture_is_decided_from_its_manifest(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(tmp_path / "fixture", exit_status=0, bundle=b"# Guide\n")
    configure(monkeypatch, replaying(tmp_path, b"", b"", 0, b"# Guide\n"))
    result = run_fixture(fixture)
    assert result.passed, result.report()
    assert result.report().endswith(": pass")
    assert not (fixture / "source" / BUNDLE_NAME).exists()


def test_a_failure_fixture_is_decided_from_its_manifest(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(
        tmp_path / "fixture",
        exit_status=1,
        diagnostics=(OUTSIDE_ROOT,),
    )
    configure(
        monkeypatch,
        replaying(tmp_path, b"", diagnostic_lines(dict(OUTSIDE_ROOT)), 1),
    )
    result = run_fixture(fixture)
    assert result.passed, result.report()


def test_a_diagnostic_carrying_more_than_the_manifest_declares_passes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A manifest binds the fields it declares, so a fuller diagnostic still holds."""
    fixture = write_fixture(
        tmp_path / "fixture",
        exit_status=1,
        diagnostics=(NESTED_TARGET,),
    )
    emitted = dict(NESTED_TARGET)
    emitted["message"] = "a fragment naming a container-nested heading"
    emitted["remedy"] = "name a document-level heading"
    configure(monkeypatch, replaying(tmp_path, b"", diagnostic_lines(emitted), 1))
    result = run_fixture(fixture)
    assert result.passed, result.report()


def test_the_run_receives_the_allowed_root_and_the_diagnostic_format(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(
        tmp_path / "fixture",
        arguments=('[Alpha](guide.md#alpha "checks,?")', "--pick", "draft"),
    )
    record = tmp_path / "argv"
    configure(monkeypatch, recording(record))
    run_fixture(fixture)
    assert record.read_text(encoding="utf-8").splitlines() == [
        "-d",
        "json",
        '[Alpha](guide.md#alpha "checks,?")',
        "--pick",
        "draft",
    ]


def test_a_fixture_declaring_no_argument_runs_the_bare_command(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(tmp_path / "fixture", arguments=())
    record = tmp_path / "argv"
    configure(monkeypatch, recording(record))
    run_fixture(fixture)
    [shell] = record.read_text(encoding="utf-8").splitlines()
    assert shell not in ("-d", "json")


def test_the_verdict_follows_the_configured_build(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Configuration alone decides what runs, and the program need not be the tool."""
    fixture = write_fixture(tmp_path / "fixture", exit_status=0)
    configure(monkeypatch, "/bin/true")
    assert run_fixture(fixture).passed
    configure(monkeypatch, "/bin/false")
    assert not run_fixture(fixture).passed


def test_an_unconfigured_build_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """No build, no verdict: an absent configuration is never a passing fixture."""
    fixture = write_fixture(tmp_path / "fixture")
    monkeypatch.delenv(BUILD, raising=False)
    with pytest.raises(BuildNotConfigured):
        run_fixture(fixture)
    monkeypatch.setenv(BUILD, "   ")
    with pytest.raises(BuildNotConfigured):
        run_fixture(fixture)


def test_a_malformed_fixture_is_refused_without_invoking_the_build(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(tmp_path / "fixture", complete=False)
    record = tmp_path / "argv"
    configure(monkeypatch, recording(record))
    result = run_fixture(fixture)
    assert result.state is State.FAILED_IN_ITSELF
    assert "exit_status" in detail_of(result, MANIFEST)
    assert not record.exists()


def test_a_run_writing_nothing_where_no_bundle_is_declared_holds(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A validation-only run declares no bundle, and writing none meets it."""
    fixture = write_fixture(tmp_path / "fixture", arguments=("-c", "guide.md"))
    configure(monkeypatch, "/bin/true")
    result = run_fixture(fixture)
    assert result.passed, result.report()


def test_a_file_no_bundle_declares_names_the_expectation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A run that writes when its manifest declares no bundle fails."""
    fixture = write_fixture(tmp_path / "fixture", arguments=("-c", "guide.md"))
    configure(monkeypatch, publishing("../guide/bundle.md", "# Guide\n"))
    result = run_fixture(fixture)
    assert not result.passed
    detail = detail_of(result, BUNDLES)
    assert "the run wrote bundle.md, which the manifest declares no bundle" in detail
    assert "8 bytes written" in detail


def test_a_file_the_run_writes_is_removed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A corpus run leaves the fixture directory as its manifest declares it."""
    fixture = write_fixture(tmp_path / "fixture", bundle=b"# Guide\n")
    configure(monkeypatch, publishing("../guide/bundle.md", "# Guide\n"))
    assert not run_fixture(fixture).passed
    assert not (fixture / "guide").exists()


def test_the_result_carries_each_file_the_run_wrote(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(tmp_path / "fixture", bundle=b"# Guide\n")
    configure(monkeypatch, replaying(tmp_path, b"", b"", 0, b"# Other\n"))
    written = run_fixture(fixture).written
    assert [(one.folder, one.name, one.data) for one in written] == [
        (RUN_FOLDER, BUNDLE_NAME, b"# Other\n")
    ]


def test_a_file_written_outside_a_folder_of_the_run_is_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(tmp_path / "fixture", bundle=b"# Guide\n")
    configure(monkeypatch, publishing(f"../{BUNDLE_NAME}", "# Guide\n"))
    detail = detail_of(run_fixture(fixture), BUNDLES)
    assert f"the run wrote {BUNDLE_NAME} outside a folder of its own" in detail
    assert not (fixture / BUNDLE_NAME).exists()


def test_a_folder_named_for_no_declared_bundle_is_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(tmp_path / "fixture", bundle=b"# Guide\n")
    configure(monkeypatch, publishing(f"../other.bundles/{BUNDLE_NAME}", "# Guide\n"))
    detail = detail_of(run_fixture(fixture), BUNDLES)
    assert "into other.bundles, which names no bundle the manifest" in detail
    assert not (fixture / "other.bundles").exists()


def test_a_folder_missing_the_run_folder_suffix_is_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(tmp_path / "fixture", bundle=b"# Guide\n")
    configure(monkeypatch, publishing(f"../guide/{BUNDLE_NAME}", "# Guide\n"))
    detail = detail_of(run_fixture(fixture), BUNDLES)
    assert "into guide, which names no bundle the manifest declares" in detail
    assert not (fixture / "guide").exists()


def test_a_declared_bundle_the_run_does_not_write_is_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(tmp_path / "fixture", bundle=b"# Guide\n")
    configure(monkeypatch, "/bin/true")
    detail = detail_of(run_fixture(fixture), BUNDLES)
    assert f"the run wrote no {BUNDLE_NAME}" in detail


def test_a_bundle_is_matched_by_name_wherever_the_run_writes_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A run whose -o names a folder above its working directory writes there."""
    fixture = write_fixture(
        tmp_path / "fixture",
        arguments=("-o", "..", "guide.md"),
        bundle=b"# Guide\n",
    )
    configure(monkeypatch, publishing(f"../{RUN_FOLDER}/{BUNDLE_NAME}", "# Guide\n"))
    result = run_fixture(fixture)
    assert result.passed, result.report()
    assert not (fixture / RUN_FOLDER).exists()


def test_a_declared_bundle_path_the_fixture_does_not_hold_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(tmp_path / "fixture", bundle=b"# Guide\n")
    (fixture / "expected" / BUNDLE_NAME).unlink()
    record = tmp_path / "argv"
    configure(monkeypatch, recording(record))
    result = run_fixture(fixture)
    assert f"expected/{BUNDLE_NAME} is not a file" in detail_of(result, MANIFEST)
    assert not record.exists()


def test_standard_output_carrying_bytes_no_declaration_names_is_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Standard output carries no bundle, so a run writing a bundle there fails."""
    fixture = write_fixture(tmp_path / "fixture")
    configure(monkeypatch, replaying(tmp_path, b"# Guide\n", b"", 0))
    detail = detail_of(run_fixture(fixture), STDOUT_TEXT)
    assert "standard output carries 8 bytes where the manifest declares none" in detail


def test_a_fixture_naming_a_root_it_does_not_hold_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Every other fixture names a root that is a directory it carries."""
    fixture = write_fixture(tmp_path / "fixture")
    shutil.rmtree(fixture / "source")
    record = tmp_path / "argv"
    configure(monkeypatch, recording(record))
    result = run_fixture(fixture)
    assert not result.passed
    assert "source is not a directory" in detail_of(result, MANIFEST)
    assert not record.exists()


def test_a_fixture_naming_no_root_is_run_with_none(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A manifest naming no root declares a run supplied no allowed source root."""
    fixture = write_fixture(
        tmp_path / "fixture",
        root=None,
        source=False,
        exit_status=2,
        diagnostics=(INVALID_USAGE,),
    )
    record = tmp_path / "argv"
    configure(monkeypatch, recording(record))
    run_fixture(fixture)
    assert record.read_text(encoding="utf-8").splitlines() == [
        "-d",
        "json",
        "guide.md",
    ]


def test_the_runner_names_no_implementation_or_language() -> None:
    """A mechanical guard on AC2: the runner carries no build's name.

    It catches the obvious regression. The whole of the criterion is the
    read of the runner recorded with this task.
    """
    source = RUNNER.read_text(encoding="utf-8").lower()
    assert [name for name in IMPLEMENTATION_NAMES if name in source] == []


def test_a_fixture_is_identified_by_its_path_under_the_corpus() -> None:
    assert identity(CORPUS / "identity" / "whole-document") == "identity/whole-document"


def test_a_differing_exit_status_names_the_expectation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(tmp_path / "fixture", exit_status=0)
    configure(monkeypatch, replaying(tmp_path, b"", b"", 1))
    result = run_fixture(fixture)
    assert not result.passed
    assert "expected 0, the run exited 1" in detail_of(result, EXIT_STATUS)


def test_differing_bundle_bytes_are_located(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(tmp_path / "fixture", bundle=b"# Guide\n\nAlpha\n")
    configure(monkeypatch, replaying(tmp_path, b"", b"", 0, b"# Guide\n\nBeta\n"))
    detail = detail_of(run_fixture(fixture), BUNDLES)
    assert f"{BUNDLE_NAME}: the bytes differ" in detail
    assert "15 bytes expected, 14 produced" in detail
    assert "first difference at byte 9, expected line 3 column 1" in detail
    assert "Alpha" in detail
    assert "Beta" in detail


def test_a_bundle_differing_only_in_newline_spelling_is_located(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The preservation invariant turns on newline spelling, so a report shows it."""
    fixture = write_fixture(tmp_path / "fixture", bundle=b"# Guide\r\n")
    configure(monkeypatch, replaying(tmp_path, b"", b"", 0, b"# Guide\n"))
    detail = detail_of(run_fixture(fixture), BUNDLES)
    assert "first difference at byte 7, expected line 1 column 8" in detail
    assert "expected b'# Guide\\r\\n'" in detail
    assert "produced b'# Guide\\n'" in detail


def test_a_bundle_missing_its_trailing_newline_is_located(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(tmp_path / "fixture", bundle=b"# Guide\n")
    configure(monkeypatch, replaying(tmp_path, b"", b"", 0, b"# Guide"))
    detail = detail_of(run_fixture(fixture), BUNDLES)
    assert "first difference at byte 7" in detail
    assert "the run's output ends 1 byte early" in detail
    assert "expected b'# Guide\\n'" in detail


def test_a_bundle_carrying_more_than_expected_is_located(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(tmp_path / "fixture", bundle=b"# Guide\n")
    configure(monkeypatch, replaying(tmp_path, b"", b"", 0, b"# Guide\ntrailing\n"))
    detail = detail_of(run_fixture(fixture), BUNDLES)
    assert "the run's output carries 9 bytes beyond the end" in detail


def test_an_output_carrying_the_declared_text_passes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A response whose whole is the build's own is stated by what it carries."""
    fixture = write_fixture(
        tmp_path / "fixture",
        arguments=("-v",),
        stdout_contains=("prosiform ", "(prosiform-markdown)"),
    )
    configure(
        monkeypatch,
        replaying(tmp_path, b"prosiform 9.4.1 (prosiform-markdown)\n", b"", 0),
    )
    result = run_fixture(fixture)
    assert result.passed, result.report()


def test_an_output_missing_the_declared_text_names_what_is_absent(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The same declaration refuses a response that states another profile."""
    fixture = write_fixture(
        tmp_path / "fixture",
        arguments=("-v",),
        stdout_contains=("prosiform ", "(prosiform-markdown)"),
    )
    configure(
        monkeypatch,
        replaying(tmp_path, b"prosiform 9.4.1 (skill-markdown-v2)\n", b"", 0),
    )
    detail = detail_of(run_fixture(fixture), STDOUT_TEXT)
    assert "the output does not carry 1 declared text" in detail
    assert "'(prosiform-markdown)' is absent" in detail
    assert "skill-markdown-v2" in detail


def test_an_output_declared_as_text_is_not_held_to_bytes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Two builds whose responses differ in every other byte both hold."""
    fixture = write_fixture(
        tmp_path / "fixture",
        arguments=("-v",),
        stdout_contains=("prosiform ",),
    )
    configure(monkeypatch, replaying(tmp_path, b"prosiform 0.1.0\n", b"", 0))
    assert run_fixture(fixture).passed
    configure(
        monkeypatch, replaying(tmp_path, b"prosiform 17.0.3-rc4 (a build)\n", b"", 0)
    )
    assert run_fixture(fixture).passed


def test_json_stdout_accepts_a_different_layout(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(
        tmp_path / "fixture", stdout_json='{"groups": [null], "presets": ["A"]}'
    )
    configure(
        monkeypatch,
        replaying(tmp_path, b'{ "presets":["A"],\n"groups":[null] }\n', b"", 0),
    )
    result = run_fixture(fixture)
    assert result.passed, result.report()


@pytest.mark.parametrize(
    ("output", "message"),
    [
        (b'{"groups":[null,"Profile"]}', "groups.0: expected 'Profile', written None"),
        (
            b'{"groups":["Profile",null]}\nextra',
            "standard output is not one UTF-8 JSON value",
        ),
    ],
)
def test_json_stdout_locates_a_difference(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, output: bytes, message: str
) -> None:
    fixture = write_fixture(
        tmp_path / "fixture", stdout_json='{"groups": ["Profile", null]}'
    )
    configure(monkeypatch, replaying(tmp_path, output, b"", 0))
    assert message in detail_of(run_fixture(fixture), STDOUT_JSON)


def test_a_message_carrying_the_declared_text_passes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(
        tmp_path / "fixture",
        exit_status=2,
        diagnostics=(
            {**INVALID_USAGE, "message_contains": ["#stop", "document#fragment"]},
        ),
    )
    emitted = dict(INVALID_USAGE)
    emitted["message"] = (
        "the entry reference '#stop' names a fragment alone, and a fragment "
        "alone names no document; name the section as document#fragment"
    )
    configure(monkeypatch, replaying(tmp_path, b"", diagnostic_lines(emitted), 2))
    result = run_fixture(fixture)
    assert result.passed, result.report()


def test_a_message_declaration_tells_two_faults_under_one_code_apart(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """One code names several faults, so the fixture states which one it is."""
    fixture = write_fixture(
        tmp_path / "fixture",
        exit_status=2,
        diagnostics=(
            {**INVALID_USAGE, "message_contains": ["#stop", "document#fragment"]},
        ),
    )
    emitted = dict(INVALID_USAGE)
    emitted["message"] = "the command line names no entry reference"
    configure(monkeypatch, replaying(tmp_path, b"", diagnostic_lines(emitted), 2))
    detail = detail_of(run_fixture(fixture), DIAGNOSTICS)
    assert "diagnostic 1's message does not carry 2 declared texts" in detail
    assert "'#stop' is absent" in detail
    assert "'document#fragment' is absent" in detail
    assert "names no entry reference" in detail


def test_a_diagnostic_carrying_no_message_is_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(
        tmp_path / "fixture",
        exit_status=2,
        diagnostics=({**INVALID_USAGE, "message_contains": ["document#fragment"]},),
    )
    configure(
        monkeypatch, replaying(tmp_path, b"", diagnostic_lines(dict(INVALID_USAGE)), 2)
    )
    detail = detail_of(run_fixture(fixture), DIAGNOSTICS)
    assert "diagnostic 1 carries no message" in detail
    assert "expected text 'document#fragment'" in detail


def test_a_diagnostic_declaring_no_message_text_reads_no_message(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Absence compares nothing, so a fixture stating only a code still holds."""
    fixture = write_fixture(
        tmp_path / "fixture", exit_status=2, diagnostics=(INVALID_USAGE,)
    )
    emitted = dict(INVALID_USAGE)
    emitted["message"] = "any wording this build chooses"
    configure(monkeypatch, replaying(tmp_path, b"", diagnostic_lines(emitted), 2))
    assert run_fixture(fixture).passed


def test_a_missing_diagnostic_is_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(
        tmp_path / "fixture",
        exit_status=1,
        diagnostics=(OUTSIDE_ROOT, NESTED_TARGET),
    )
    configure(
        monkeypatch,
        replaying(tmp_path, b"", diagnostic_lines(dict(OUTSIDE_ROOT)), 1),
    )
    detail = detail_of(run_fixture(fixture), DIAGNOSTICS)
    assert "the run emits 1 diagnostic where 2 diagnostics are expected" in detail
    assert (
        "position 2: error E_NESTED_SECTION_TARGET expected, the run emits none"
        in detail
    )


def test_an_extra_diagnostic_is_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(
        tmp_path / "fixture", exit_status=1, diagnostics=(OUTSIDE_ROOT,)
    )
    stream = diagnostic_lines(dict(OUTSIDE_ROOT), dict(NESTED_TARGET))
    configure(monkeypatch, replaying(tmp_path, b"", stream, 1))
    detail = detail_of(run_fixture(fixture), DIAGNOSTICS)
    assert "the run emits 2 diagnostics where 1 diagnostic is expected" in detail
    assert (
        "position 2: error E_NESTED_SECTION_TARGET produced, "
        "which no expectation declares" in detail
    )


def test_diagnostics_out_of_order_are_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(
        tmp_path / "fixture",
        exit_status=1,
        diagnostics=(OUTSIDE_ROOT, NESTED_TARGET),
    )
    stream = diagnostic_lines(dict(NESTED_TARGET), dict(OUTSIDE_ROOT))
    configure(monkeypatch, replaying(tmp_path, b"", stream, 1))
    detail = detail_of(run_fixture(fixture), DIAGNOSTICS)
    assert "the expected diagnostics are emitted in another order" in detail
    assert (
        "expected 1 error E_SOURCE_OUTSIDE_ROOT, 2 error E_NESTED_SECTION_TARGET"
        in detail
    )
    assert (
        "produced 1 error E_NESTED_SECTION_TARGET, 2 error E_SOURCE_OUTSIDE_ROOT"
        in detail
    )


def test_a_diagnostic_carrying_another_code_is_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(
        tmp_path / "fixture", exit_status=1, diagnostics=(OUTSIDE_ROOT,)
    )
    stream = diagnostic_lines(dict(NESTED_TARGET))
    configure(monkeypatch, replaying(tmp_path, b"", stream, 1))
    detail = detail_of(run_fixture(fixture), DIAGNOSTICS)
    assert (
        "position 1: error E_SOURCE_OUTSIDE_ROOT expected, "
        "error E_NESTED_SECTION_TARGET produced" in detail
    )


def test_a_declared_diagnostic_field_that_differs_is_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(
        tmp_path / "fixture", exit_status=1, diagnostics=(OUTSIDE_ROOT,)
    )
    emitted = dict(OUTSIDE_ROOT)
    emitted["reference"] = "outside.md"
    del emitted["source"]
    configure(monkeypatch, replaying(tmp_path, b"", diagnostic_lines(emitted), 1))
    detail = detail_of(run_fixture(fixture), DIAGNOSTICS)
    assert "diagnostic 1 carries another reference" in detail
    assert "expected '../outside.md'" in detail
    assert "produced 'outside.md'" in detail
    assert "diagnostic 1 carries no source" in detail


def test_a_declared_resolved_identity_that_differs_is_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(
        tmp_path / "fixture", exit_status=1, diagnostics=(TARGET_NOT_FOUND,)
    )
    emitted = dict(TARGET_NOT_FOUND)
    emitted["resolved"] = "docs/procedure.md"
    configure(monkeypatch, replaying(tmp_path, b"", diagnostic_lines(emitted), 1))
    detail = detail_of(run_fixture(fixture), DIAGNOSTICS)
    assert "diagnostic 1 carries another resolved" in detail
    assert "expected 'procedure.md'" in detail
    assert "produced 'docs/procedure.md'" in detail


def test_a_declared_inclusion_chain_that_differs_is_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    declared = {**OUTSIDE_ROOT, "chain": ["guide.md", "../outside.md"]}
    fixture = write_fixture(
        tmp_path / "fixture", exit_status=1, diagnostics=(declared,)
    )
    emitted = dict(declared)
    emitted["chain"] = ["guide.md"]
    configure(monkeypatch, replaying(tmp_path, b"", diagnostic_lines(emitted), 1))
    detail = detail_of(run_fixture(fixture), DIAGNOSTICS)
    assert "diagnostic 1 carries another chain" in detail


def test_a_declared_inclusion_chain_the_run_omits_is_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    declared = {**OUTSIDE_ROOT, "chain": ["guide.md", "../outside.md"]}
    fixture = write_fixture(
        tmp_path / "fixture", exit_status=1, diagnostics=(declared,)
    )
    emitted = dict(OUTSIDE_ROOT)
    configure(monkeypatch, replaying(tmp_path, b"", diagnostic_lines(emitted), 1))
    detail = detail_of(run_fixture(fixture), DIAGNOSTICS)
    assert "diagnostic 1 carries no chain" in detail


def test_a_standard_error_line_that_is_not_a_diagnostic_is_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(tmp_path / "fixture", exit_status=0)
    configure(monkeypatch, replaying(tmp_path, b"", b"resolving guide.md\n", 0))
    detail = detail_of(run_fixture(fixture), DIAGNOSTICS)
    assert "standard error carries a line that is not a JSON diagnostic" in detail
    assert "line 1: b'resolving guide.md'" in detail


def test_every_expectation_that_differed_is_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(
        tmp_path / "fixture",
        exit_status=0,
        bundle=b"# Guide\n",
        diagnostics=(OUTSIDE_ROOT,),
    )
    configure(monkeypatch, replaying(tmp_path, b"", b"", 1, b"# Other\n"))
    result = run_fixture(fixture)
    named = {difference.expectation for difference in result.differences}
    assert named == {EXIT_STATUS, BUNDLES, DIAGNOSTICS}
    report = result.report()
    assert report.startswith(f"{identity(fixture)}: output moved")
    for expectation in named:
        assert f"  {expectation}: " in report


def test_a_run_that_does_not_complete_is_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(tmp_path / "fixture")
    monkeypatch.setenv(BUILD_TIMEOUT, "0.2")
    configure(monkeypatch, shlex.join(["/bin/sh", "-c", "sleep 5"]))
    result = run_fixture(fixture)
    assert result.state is State.FAILED_IN_ITSELF
    assert "the run did not complete within 0.2 seconds" in detail_of(
        result, INVOCATION
    )


def test_a_run_meeting_its_manifest_is_met(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(tmp_path / "fixture", bundle=b"# Guide\n")
    configure(monkeypatch, replaying(tmp_path, b"", b"", 0, b"# Guide\n"))
    assert run_fixture(fixture).state is State.MET


def test_a_run_whose_output_moved_is_told_from_one_that_failed_in_itself(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Both runs differ from the same manifest; only the first is drift."""
    moved = write_fixture(tmp_path / "moved", bundle=b"# Guide\n")
    configure(monkeypatch, replaying(tmp_path / "a", b"", b"", 0, b"# Other\n"))
    drifted = run_fixture(moved)

    crashed = write_fixture(tmp_path / "crashed", bundle=b"# Guide\n")
    stderr = diagnostic_lines(INTERNAL_ERROR)
    configure(monkeypatch, replaying(tmp_path / "b", b"", stderr, 4, b"# Other\n"))
    broken = run_fixture(crashed)

    assert (drifted.passed, broken.passed) == (False, False)
    assert drifted.state is State.MOVED
    assert broken.state is State.FAILED_IN_ITSELF
    assert drifted.report().startswith(f"{identity(moved)}: output moved")
    assert broken.report().startswith(f"{identity(crashed)}: run failed in itself")
    assert "the contract's unexpected internal error" in detail_of(broken, INVOCATION)


def test_a_declared_internal_error_meets_its_manifest(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A fixture stating the internal error is the run's outcome is met by it."""
    fixture = write_fixture(
        tmp_path / "fixture",
        exit_status=4,
        diagnostics=(INTERNAL_ERROR,),
        fault="internal",
    )
    configure(
        monkeypatch, replaying(tmp_path, b"", diagnostic_lines(INTERNAL_ERROR), 4)
    )
    result = run_fixture(fixture)
    assert result.state is State.MET, result.report()


def test_a_run_ended_by_a_signal_failed_in_itself(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(tmp_path / "fixture")
    configure(monkeypatch, shlex.join(["/bin/sh", "-c", "kill -KILL $$"]))
    result = run_fixture(fixture)
    assert result.state is State.FAILED_IN_ITSELF
    assert "the run ended on signal 9" in detail_of(result, INVOCATION)


def faulting(record: Path) -> str:
    """A configured build that writes the fault its environment names, if any."""
    script = f'printf "%s" "${{PROSIFORM_FAULT-absent}}" > {shlex.quote(str(record))}'
    return shlex.join(["/bin/sh", "-c", script])


def test_the_run_receives_the_fault_the_manifest_names_through_its_environment(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A declared fault reaches the run as a variable, and adds no argument."""
    fixture = write_fixture(tmp_path / "fixture", fault="source-changed")
    record = tmp_path / "fault"
    configure(monkeypatch, faulting(record))
    run_fixture(fixture)
    assert record.read_text(encoding="utf-8") == "source-changed"
    configure(monkeypatch, recording(record))
    run_fixture(fixture)
    written = record.read_text(encoding="utf-8").splitlines()
    assert written[-3:] == ["-d", "json", "guide.md"]


def test_a_run_meeting_no_fault_carries_no_variable(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The variable is absent, whatever the corpus's own environment carries."""
    fixture = write_fixture(tmp_path / "fixture")
    record = tmp_path / "fault"
    monkeypatch.setenv("PROSIFORM_FAULT", "internal")
    configure(monkeypatch, faulting(record))
    run_fixture(fixture)
    assert record.read_text(encoding="utf-8") == "absent"


def test_a_fixture_declaring_a_fault_runs_in_a_copy_of_itself(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A fault writes to the tree it runs over, and the fixture is left as it was."""
    fixture = write_fixture(tmp_path / "fixture", fault="source-changed")
    configure(monkeypatch, publishing("guide.md", "other bytes"))
    result = run_fixture(fixture)
    assert result.passed, result.report()
    assert (fixture / "source" / "guide.md").read_bytes() == b"# Guide\n"


def test_a_fault_points_the_run_at_the_copy(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The allowed source root the run is given is the copy's, not the fixture's."""
    fixture = write_fixture(tmp_path / "fixture", fault="internal")
    record = tmp_path / "argv"
    configure(
        monkeypatch, shlex.join(["/bin/sh", "-c", f"pwd > {shlex.quote(str(record))}"])
    )
    run_fixture(fixture)
    written = record.read_text(encoding="utf-8").splitlines()
    given = Path(written[0])
    assert given.name == "source"
    assert given != (fixture / "source").resolve()


LEDGER_DATA: dict[str, Any] = {
    "schema": 1,
    "build": {"tool": "pf", "version": "1.0.0", "profile": "prosiform-markdown"},
    "invocation": {"entry": "guide.md", "picks": [], "budgets": {"files": 256}},
    "sources": [{"path": "guide.md", "sha256": "0" * 64, "use": "content"}],
    "bundles": [
        {
            "file": BUNDLE_NAME,
            "sha256": "1" * 64,
            "role": "entry",
            "document": "guide.md",
            "selected": [],
            "content": [
                {"source": "guide.md", "lines": [1, 1], "presets": ["default"]}
            ],
        }
    ],
}


def ledger_text(**build: str) -> bytes:
    """A ledger holding to the ledger schema, its build fields overridden."""
    return json.dumps(
        {**LEDGER_DATA, "build": {**LEDGER_DATA["build"], **build}}
    ).encode()


def checksum(ledger: bytes) -> bytes:
    return f"{hashlib.sha256(ledger).hexdigest()}  ledger.yaml\n".encode()


def ledger_fixture(directory: Path, to: str) -> Path:
    """A fixture whose run writes its bundle and declares its ledger written `to`."""
    fixture = write_fixture(
        directory,
        arguments=("--ledger", "guide.md"),
        bundle=None if to == "stdout" else b"# Guide\n",
    )
    (fixture / "expected").mkdir(exist_ok=True)
    (fixture / "expected" / "ledger.yaml").write_bytes(ledger_text())
    with (fixture / MANIFEST_NAME).open("a", encoding="utf-8") as manifest:
        manifest.write(
            f'\n[expected.ledger]\nfile = "expected/ledger.yaml"\nto = "{to}"\n'
        )
    assert errors(read(fixture / MANIFEST_NAME)) == []
    return fixture


def ledgering(directory: Path, files: dict[str, bytes], stdout: bytes = b"") -> str:
    """A configured build writing each file into its run folder, and `stdout`."""
    canned = directory / "canned"
    canned.mkdir(parents=True, exist_ok=True)
    (canned / "stdout").write_bytes(stdout)
    script = f"cat {shlex.quote(str(canned / 'stdout'))}; mkdir -p {RUN_FOLDER}; "
    for name, data in files.items():
        (canned / name).write_bytes(data)
        script += f"cat {shlex.quote(str(canned / name))} > {RUN_FOLDER}/{name}; "
    return shlex.join(["/bin/sh", "-c", script])


def published_ledger(directory: Path, ledger: bytes, digest: bytes) -> str:
    """A configured build publishing its bundle, `ledger` and `digest`."""
    return ledgering(
        directory,
        {
            BUNDLE_NAME: b"# Guide\n",
            "ledger.yaml": ledger,
            "ledger.yaml.sha256": digest,
        },
    )


def test_a_published_ledger_and_its_digest_meet_the_declaration(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The version belongs to the build, so a ledger naming another one passes."""
    fixture = ledger_fixture(tmp_path / "fixture", "folder")
    ledger = ledger_text(version="2.3.4")
    configure(monkeypatch, published_ledger(tmp_path, ledger, checksum(ledger)))
    result = run_fixture(fixture)
    assert result.passed, result.report()


def test_a_differing_ledger_is_located_by_its_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = ledger_fixture(tmp_path / "fixture", "folder")
    ledger = ledger_text(profile="another")
    configure(monkeypatch, published_ledger(tmp_path, ledger, checksum(ledger)))
    detail = detail_of(run_fixture(fixture), LEDGER)
    assert "build.profile: expected 'prosiform-markdown', written 'another'" in detail


def test_a_ledger_departing_from_the_schema_is_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = ledger_fixture(tmp_path / "fixture", "stdout")
    configure(monkeypatch, ledgering(tmp_path, {}, ledger_text(tool="other")))
    detail = detail_of(run_fixture(fixture), LEDGER)
    assert "departs from the ledger schema" in detail
    assert "build.tool" in detail


def test_a_digest_that_is_not_the_checksum_line_is_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = ledger_fixture(tmp_path / "fixture", "folder")
    ledger = ledger_text()
    digest = checksum(ledger).replace(b"  ", b" ")
    configure(monkeypatch, published_ledger(tmp_path, ledger, digest))
    detail = detail_of(run_fixture(fixture), LEDGER)
    assert "ledger.yaml.sha256 is not the checksum line for ledger.yaml" in detail


def test_a_ledger_on_standard_output_meets_the_declaration(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = ledger_fixture(tmp_path / "fixture", "stdout")
    configure(monkeypatch, ledgering(tmp_path, {}, ledger_text()))
    result = run_fixture(fixture)
    assert result.passed, result.report()


def test_a_ledger_no_declaration_names_is_a_file_no_bundle_declares(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(tmp_path / "fixture", bundle=b"# Guide\n")
    configure(
        monkeypatch,
        ledgering(tmp_path, {BUNDLE_NAME: b"# Guide\n", "ledger.yaml": ledger_text()}),
    )
    detail = detail_of(run_fixture(fixture), BUNDLES)
    assert "the run wrote ledger.yaml, which the manifest declares no bundle" in detail


def test_a_ledger_written_beside_no_bundle_is_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = ledger_fixture(tmp_path / "fixture", "folder")
    ledger = ledger_text()
    (tmp_path / "ledger.yaml").write_bytes(ledger)
    (tmp_path / "ledger.yaml.sha256").write_bytes(checksum(ledger))
    script = (
        f"mkdir {RUN_FOLDER} other.bundles; printf '# Guide\\n' > "
        f"{RUN_FOLDER}/{BUNDLE_NAME}; "
        f"cat {shlex.quote(str(tmp_path / 'ledger.yaml'))} > "
        "other.bundles/ledger.yaml; "
        f"cat {shlex.quote(str(tmp_path / 'ledger.yaml.sha256'))} > "
        f"{RUN_FOLDER}/ledger.yaml.sha256"
    )
    configure(monkeypatch, shlex.join(["/bin/sh", "-c", script]))
    detail = detail_of(run_fixture(fixture), LEDGER)
    assert "the run wrote ledger.yaml into other.bundles" in detail


def test_a_ledger_declaration_that_is_no_table_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = write_fixture(tmp_path / "fixture")
    with (fixture / MANIFEST_NAME).open("a", encoding="utf-8") as manifest:
        manifest.write('ledger = "expected/ledger.yaml"\n')
    configure(monkeypatch, "/bin/true")
    result = run_fixture(fixture)
    assert result.state == State.FAILED_IN_ITSELF
    assert "expected.ledger" in detail_of(result, MANIFEST)


def test_a_declared_ledger_the_run_does_not_write_is_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fixture = ledger_fixture(tmp_path / "fixture", "folder")
    configure(monkeypatch, ledgering(tmp_path, {BUNDLE_NAME: b"# Guide\n"}))
    detail = detail_of(run_fixture(fixture), LEDGER)
    assert "the run wrote no ledger.yaml into its folder" in detail
    assert "the run wrote no ledger.yaml.sha256 into its folder" in detail
