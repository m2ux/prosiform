"""Hold `--verify` to the published set it names and the ledger inside it.

Each case publishes the ledger fixtures' run tree with `--ledger`, in
process over a copy, changes one file of the set, and verifies the run
folder. Each reported path is the path changed, and each exit status the
one the contract states. The build's own ledger reader is held to the
published ledger schema over the same cases, and the public example's
published set verifies through the installed command.
"""

import copy
import hashlib
import json
import os
import shutil
import subprocess
import sys
from collections.abc import Callable, Iterator
from functools import partial
from io import StringIO
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator
from ruamel.yaml import YAML

from prosiform import cli, source
from prosiform.diagnostics import INVALID_USAGE
from prosiform.ledger import DIGEST_FILE, LEDGER_FILE, Illegible, read

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "fixtures" / "ledger"
SCHEMA = json.loads((ROOT / "fixtures" / "ledger.schema.json").read_text("utf-8"))
EXAMPLE = ROOT / "example" / "build-ledger"
PF = Path(sys.executable).parent / "pf"

RUN = FIXTURES / "a-requested-ledger-names-each-bundle-s-sources" / "source"
ENTRY = '[Run](entry.md "recorded")'
FOLDER = "bundles/entry-recorded.bundles"
LEDGER = f"{FOLDER}/{LEDGER_FILE}"
DIGEST = f"{FOLDER}/{DIGEST_FILE}"
ALPHA = f"{FOLDER}/worker-alpha+small.bundle.md"
BETA = f"{FOLDER}/worker-beta+small.bundle.md"

VERIFICATION = [
    "an-unchanged-set-verifies",
    "a-changed-source-is-reported",
    "a-changed-bundle-is-reported",
    "a-set-without-a-ledger-is-refused",
    "a-missing-bundle-is-reported",
    "a-bundle-the-ledger-does-not-name-is-reported",
    "a-ledger-this-build-cannot-read-is-refused",
    "a-changed-ledger-is-reported",
    "a-ledger-without-its-digest-is-reported",
]
"""The corpus's verification fixtures, each a published set and one change."""


def run(root: Path, *arguments: str, form: str = "json") -> tuple[int, str, str]:
    """The command in process from `root`."""
    out, err = StringIO(), StringIO()
    with pytest.MonkeyPatch.context() as patch:
        patch.chdir(root)
        status = cli.main(["-d", form, *arguments], out, err)
    return status, out.getvalue(), err.getvalue()


def reports(err: str) -> list[dict[str, Any]]:
    """The JSON diagnostics a run wrote."""
    return [json.loads(line) for line in err.splitlines()]


def published(tmp_path: Path) -> Path:
    """A copy of the run tree with its set published beside its ledger."""
    root = tmp_path / "run"
    shutil.copytree(RUN, root)
    status, _out, err = run(root, "--ledger", "-o", "bundles", ENTRY)
    assert status == cli.SUCCESS, err
    return root


def verify(root: Path) -> tuple[int, list[dict[str, Any]], str]:
    """The published folder verified: its status, diagnostics and output."""
    status, out, err = run(root, "--verify", FOLDER)
    return status, reports(err), out


def rewritten(root: Path, change: Callable[[str], str]) -> None:
    """The ledger changed by `change`, and its digest rewritten to match."""
    ledger = root / LEDGER
    data = change(ledger.read_text("utf-8")).encode("utf-8")
    ledger.write_bytes(data)
    (root / DIGEST).write_text(
        f"{hashlib.sha256(data).hexdigest()}  {LEDGER_FILE}\n", encoding="utf-8"
    )


def appended(path: Path) -> None:
    with path.open("a", encoding="utf-8") as handle:
        handle.write("One more line.\n")


def removed(root: Path, *paths: str) -> None:
    for path in paths:
        (root / path).unlink()


def undecodable(root: Path) -> None:
    """A ledger that is not UTF-8, its digest rewritten to match."""
    data = b"schema: \xff\n"
    (root / LEDGER).write_bytes(data)
    (root / DIGEST).write_text(
        f"{hashlib.sha256(data).hexdigest()}  {LEDGER_FILE}\n", encoding="utf-8"
    )


def changed_model(root: Path) -> None:
    """The ledger edited after publication, its digest kept."""
    text = (root / LEDGER).read_text("utf-8")
    (root / LEDGER).write_text(
        text.replace('model: "gpt-6.1-sol"', 'model: "gpt-6.1"', 1), encoding="utf-8"
    )


def test_an_unchanged_set_verifies_with_both_streams_empty(tmp_path: Path) -> None:
    status, found, out = verify(published(tmp_path))
    assert (status, found, out) == (cli.SUCCESS, [], "")


CHANGES: dict[str, tuple[Callable[[Path], object], str, str, str]] = {
    "a changed source": (
        lambda root: appended(root / "worker.md"),
        cli.LEDGER_MISMATCH,
        "worker.md",
        "the source 'worker.md' differs from the bytes the ledger records",
    ),
    "a changed bundle": (
        lambda root: appended(root / ALPHA),
        cli.LEDGER_MISMATCH,
        ALPHA,
        "the bundle 'worker-alpha+small.bundle.md' differs",
    ),
    "a missing source": (
        lambda root: (root / "beta.md").unlink(),
        cli.LEDGER_MISMATCH,
        "beta.md",
        "the source 'beta.md' is not where the ledger records it",
    ),
    "a missing bundle": (
        lambda root: (root / BETA).unlink(),
        cli.LEDGER_MISMATCH,
        BETA,
        "is not in the folder the ledger records it in",
    ),
    "an unlisted bundle": (
        lambda root: shutil.copyfile(
            root / ALPHA, root / FOLDER / "worker-gamma+small.bundle.md"
        ),
        cli.LEDGER_MISMATCH,
        f"{FOLDER}/worker-gamma+small.bundle.md",
        "the ledger records no bundle of that name",
    ),
    "a set without a ledger": (
        lambda root: removed(root, LEDGER, DIGEST),
        cli.LEDGER_NOT_FOUND,
        LEDGER,
        "holds no ledger.yaml",
    ),
    "a ledger this build cannot read": (
        lambda root: rewritten(
            root, lambda text: text.replace("schema: 1\n", "schema: 3\n", 1)
        ),
        cli.LEDGER_MISMATCH,
        LEDGER,
        "states schema 3, and this build reads schemas 1 and 2",
    ),
    "a changed ledger": (
        changed_model,
        cli.LEDGER_MISMATCH,
        LEDGER,
        "differs from the digest written with it",
    ),
    "a ledger without its digest": (
        lambda root: (root / DIGEST).unlink(),
        cli.LEDGER_MISMATCH,
        DIGEST,
        "holds a ledger and no ledger.yaml.sha256",
    ),
}
"""Each change to a published set, the code reporting it, the path and the text."""


@pytest.mark.parametrize("case", CHANGES)
def test_each_change_is_reported_by_the_path_changed(tmp_path: Path, case: str) -> None:
    change, code, path, text = CHANGES[case]
    root = published(tmp_path)
    change(root)
    status, [diagnostic], out = verify(root)
    assert status == cli.INPUT_FAILURE
    assert out == ""
    assert (diagnostic["severity"], diagnostic["code"]) == ("error", code)
    assert diagnostic["source"] == path
    assert text in diagnostic["message"]


def test_every_difference_is_reported_in_a_diagnostic_of_its_own(
    tmp_path: Path,
) -> None:
    root = published(tmp_path)
    appended(root / "worker.md")
    appended(root / ALPHA)
    (root / BETA).unlink()
    (root / "small.md").unlink()
    shutil.copyfile(root / ALPHA, root / FOLDER / "notes.txt")
    status, found, _out = verify(root)
    assert status == cli.INPUT_FAILURE
    assert [one["source"] for one in found] == [
        "worker.md",
        "small.md",
        ALPHA,
        BETA,
        f"{FOLDER}/notes.txt",
    ]
    assert {one["code"] for one in found} == {cli.LEDGER_MISMATCH}


def test_the_text_format_names_the_path_and_both_hashes(tmp_path: Path) -> None:
    root = published(tmp_path)
    recorded = hashlib.sha256((root / ALPHA).read_bytes()).hexdigest()
    appended(root / ALPHA)
    found = hashlib.sha256((root / ALPHA).read_bytes()).hexdigest()
    status, _out, err = run(root, "--verify", FOLDER, form="text")
    assert status == cli.INPUT_FAILURE
    assert err == (
        "E_LEDGER_MISMATCH: the bundle 'worker-alpha+small.bundle.md' differs from "
        f"the bytes the ledger records: recorded {recorded}, found {found}\n"
        f"  source: {ALPHA}\n"
        "  remedy: rebuild the bundle set\n"
    )


REFUSALS: dict[str, Callable[[Path], object]] = {
    "states another schema": lambda root: rewritten(
        root, lambda text: text.replace("schema: 1\n", "schema: 3\n", 1)
    ),
    "names a bundle twice": lambda root: rewritten(
        root,
        lambda text: text.replace(
            '"worker-beta+small.bundle.md"', '"worker-alpha+small.bundle.md"'
        ),
    ),
    "names a source twice": lambda root: rewritten(
        root, lambda text: text.replace('path: "small.md"', 'path: "beta.md"')
    ),
    "departs from the schema": lambda root: rewritten(
        root, lambda text: text.replace('use: "metadata"', 'use: "opened"')
    ),
    "does not parse": lambda root: rewritten(root, lambda text: text + "schema: 1\n"),
    "is not UTF-8": undecodable,
    "keys a mapping by a collection": lambda root: rewritten(
        root, lambda text: text + "? [x]\n: 1\n"
    ),
    "differs from its digest": lambda root: appended(root / LEDGER),
    "has no digest": lambda root: (root / DIGEST).unlink(),
    "has a digest naming another file": lambda root: (root / DIGEST).write_text(
        (root / DIGEST).read_text("utf-8").replace(LEDGER_FILE, "other.yaml"),
        encoding="utf-8",
    ),
}
"""Each ledger refused or reported before any source or bundle is read."""


@pytest.mark.parametrize("case", REFUSALS)
def test_a_ledger_refused_is_refused_before_any_other_file_is_opened(
    tmp_path: Path, case: str
) -> None:
    root = published(tmp_path)
    for name in ("worker.md", "small.md", "beta.md"):
        (root / name).unlink()
    (root / BETA).unlink()
    shutil.copyfile(root / ALPHA, root / FOLDER / "worker-gamma+small.bundle.md")
    REFUSALS[case](root)
    status, [diagnostic], _out = verify(root)
    assert status == cli.INPUT_FAILURE
    assert diagnostic["code"] == cli.LEDGER_MISMATCH
    assert diagnostic["source"] in (LEDGER, DIGEST)


def test_a_source_reached_through_a_symbolic_link_is_refused_with_the_build_s_code(
    tmp_path: Path,
) -> None:
    root = published(tmp_path)
    (root / "held").mkdir()
    (root / "worker.md").rename(root / "held" / "worker.md")
    (root / "worker.md").symlink_to(root / "held" / "worker.md")
    status, [diagnostic], _out = verify(root)
    assert status == cli.INPUT_FAILURE
    assert (diagnostic["code"], diagnostic["source"]) == (
        source.SOURCE_SYMLINK,
        "worker.md",
    )


def test_an_absolute_source_path_is_refused_with_the_build_s_code(
    tmp_path: Path,
) -> None:
    root = published(tmp_path)
    outside = (tmp_path / "outside.md").as_posix()
    rewritten(root, lambda text: text.replace('path: "small.md"', f'path: "{outside}"'))
    status, [diagnostic], _out = verify(root)
    assert status == cli.INPUT_FAILURE
    assert (diagnostic["code"], diagnostic["source"]) == (
        source.SOURCE_OUTSIDE_ROOT,
        outside,
    )


def test_a_source_above_the_working_directory_verifies_as_the_build_read_it(
    tmp_path: Path,
) -> None:
    (tmp_path / "doc.md").write_text(
        "---\nprosiform: {}\n---\n# Up\n\nText.\n", encoding="utf-8"
    )
    root = tmp_path / "inner"
    root.mkdir()
    status, _out, err = run(root, "--ledger", "-o", "out", "../doc.md")
    assert status == cli.SUCCESS, err
    [folder] = (root / "out").iterdir()
    named = f"out/{folder.name}"
    assert run(root, "--verify", named) == (cli.SUCCESS, "", "")
    appended(tmp_path / "doc.md")
    status, _out, err = run(root, "--verify", named)
    assert status == cli.INPUT_FAILURE
    [diagnostic] = reports(err)
    assert (diagnostic["code"], diagnostic["source"]) == (
        cli.LEDGER_MISMATCH,
        "../doc.md",
    )


def test_a_path_no_file_system_can_name_is_an_input_failure(tmp_path: Path) -> None:
    root = published(tmp_path)
    rewritten(root, lambda text: text.replace('path: "small.md"', 'path: "bad\\0.md"'))
    status, [diagnostic], _out = verify(root)
    assert status == cli.INPUT_FAILURE
    assert (diagnostic["code"], diagnostic["source"]) == (
        source.SOURCE_ACCESS,
        "bad\0.md",
    )


def test_the_digest_is_read_before_the_ledger(tmp_path: Path) -> None:
    root = published(tmp_path)
    (root / DIGEST).unlink()
    (root / LEDGER).chmod(0)
    try:
        status, [diagnostic], _out = verify(root)
    finally:
        (root / LEDGER).chmod(0o644)
    assert status == cli.INPUT_FAILURE
    assert (diagnostic["code"], diagnostic["source"]) == (cli.LEDGER_MISMATCH, DIGEST)


def test_a_bundle_that_is_a_symbolic_link_is_reported(tmp_path: Path) -> None:
    root = published(tmp_path)
    (root / ALPHA).rename(root / "alpha-bundle.md")
    (root / ALPHA).symlink_to(root / "alpha-bundle.md")
    status, [diagnostic], _out = verify(root)
    assert status == cli.INPUT_FAILURE
    assert (diagnostic["code"], diagnostic["source"]) == (cli.LEDGER_MISMATCH, ALPHA)


def test_a_name_that_is_no_folder_is_reported_as_holding_no_ledger(
    tmp_path: Path,
) -> None:
    status, [diagnostic], _out = verify(tmp_path)
    assert status == cli.INPUT_FAILURE
    assert (diagnostic["code"], diagnostic["source"]) == (cli.LEDGER_NOT_FOUND, FOLDER)


@pytest.mark.parametrize(
    "beside",
    [
        ("entry.md",),
        ("-o", "out"),
        ("-c",),
        ("--ledger",),
        ("--pick", "beta"),
        ("--budget", "depth=4"),
        ("--presets", "entry.md"),
        ("-C",),
        ("-v",),
        ("-h",),
        ("--verify", FOLDER),
    ],
)
def test_verify_beside_any_other_option_is_invalid_usage(
    tmp_path: Path, beside: tuple[str, ...]
) -> None:
    root = published(tmp_path)
    status, out, err = run(root, "--verify", FOLDER, *beside)
    assert status == cli.USAGE_FAILURE
    [diagnostic] = reports(err)
    assert diagnostic["code"] == INVALID_USAGE
    assert out == ""


@pytest.mark.parametrize("fixture", VERIFICATION)
def test_each_verification_fixture_declares_the_status_its_run_returns(
    tmp_path: Path, fixture: str
) -> None:
    root = tmp_path / fixture
    shutil.copytree(FIXTURES / fixture / "source", root)
    status, found, out = verify(root)
    declared = (FIXTURES / fixture / "manifest.toml").read_text("utf-8")
    assert f"exit_status = {status}\n" in declared
    assert out == ""
    assert len(found) == (0 if status == cli.SUCCESS else 1)


def test_the_example_s_published_set_verifies(tmp_path: Path) -> None:
    root = tmp_path / "build-ledger"
    shutil.copytree(EXAMPLE, root, ignore=shutil.ignore_patterns("README.md"))

    def pf(*arguments: str) -> subprocess.CompletedProcess[bytes]:
        return subprocess.run(
            [str(PF), "-d", "json", *arguments],
            cwd=root,
            capture_output=True,
            check=False,
        )

    built = pf("--ledger", "-o", "out", "entry.md")
    assert built.returncode == cli.SUCCESS, built.stderr.decode()
    verified = pf("--verify", "out/entry.bundles")
    assert (verified.returncode, verified.stdout, verified.stderr) == (0, b"", b"")
    appended(root / "rules.md")
    changed = pf("--verify", "out/entry.bundles")
    assert changed.returncode == cli.INPUT_FAILURE
    [diagnostic] = [json.loads(line) for line in changed.stderr.decode().splitlines()]
    assert (diagnostic["code"], diagnostic["source"]) == (
        cli.LEDGER_MISMATCH,
        "rules.md",
    )


def enriched(ledger: dict[str, Any]) -> dict[str, Any]:
    """A valid ledger carrying every optional field the schema states."""
    whole = copy.deepcopy(ledger)
    imports = [{"document": "entry.md", "preset": "default"}]
    also = [{"declared": "entry.md", "preset": "trial", "imports": imports}]
    whole["levels"][0].update(imports=imports, also=also)
    bundle = whole["bundles"][0]
    bundle.update(level="judgement", model="opus")
    bundle["content"][0].update(
        group={"name": "guide", "depth": 2},
        choices=[{"group": "harness", "alternative": "beta"}, {"alternative": "x"}],
    )
    bundle["substitutions"][0].update(imports=imports, also=also)
    bundle["briefs"] = [{"target": "worker.md", "section": "brief"}]
    return whole


def without(old: dict[str, Any], key: str) -> dict[str, Any]:
    """A mapping with one key removed."""
    return {name: value for name, value in old.items() if name != key}


def variants(value: Any, schema: dict[str, Any]) -> Iterator[Callable[[Any], Any]]:
    """Each change of one value the schema decides, as a function of the value.

    A function returns the changed value; one of a mapping or a list
    changes a copy of it.
    """
    yield lambda _old: "text"
    yield lambda _old: 7
    yield lambda _old: True
    yield lambda _old: None
    if "const" in schema:
        yield lambda _old: 2
        yield lambda _old: 1.0
    if "enum" in schema:
        yield lambda _old: "other"
    if schema.get("type") == "string":
        yield lambda _old: ""
        if "pattern" in schema:
            yield lambda _old: "not/a.bundle.md"
    if schema.get("type") == "integer":
        yield lambda _old: 0
        yield lambda _old: 1.5
        yield lambda _old: 4.0
        yield lambda _old: "1"
    if schema.get("type") == "object":
        for key in schema.get("required", []):
            yield partial(without, key=key)
        yield lambda old: {**old, "unstated": "x"}
        extra = schema.get("additionalProperties")
        if isinstance(extra, dict):
            yield lambda old: {**old, "named": 0}
            yield lambda old: {**old, "named": "x"}
    if schema.get("type") == "array":
        yield lambda old: [*old, {"unstated": 1}]
        yield lambda old: [*old, 7]
        if schema.get("minItems"):
            yield lambda _old: []
        if "maxItems" in schema:
            yield lambda old: [*old, *old]


def children(
    value: Any, schema: dict[str, Any]
) -> Iterator[tuple[Any, dict[str, Any]]]:
    """The keys or indices of `value` the schema states, each with its schema."""
    if isinstance(value, dict):
        for key in value:
            inner = schema.get("properties", {}).get(key)
            if inner is None and isinstance(schema.get("additionalProperties"), dict):
                inner = schema["additionalProperties"]
            if inner is not None:
                yield key, inner
    elif isinstance(value, list) and value:
        yield 0, schema.get("items", {})
        yield len(value) - 1, schema.get("items", {})


def cases(document: Any, schema: dict[str, Any]) -> Iterator[Any]:
    """Every document one change of one decided value makes of `document`."""

    def walk(path: tuple[Any, ...], value: Any, at: dict[str, Any]) -> Iterator[Any]:
        for change in variants(value, at):
            changed = copy.deepcopy(document)
            if path:
                holder = changed
                for step in path[:-1]:
                    holder = holder[step]
                holder[path[-1]] = change(copy.deepcopy(value))
            else:
                changed = change(changed)
            yield changed
        for key, inner in children(value, at):
            yield from walk((*path, key), value[key], inner)

    yield from walk((), document, schema)


def accepted(document: Any) -> bool:
    """Whether the build's reader reads `document`'s YAML text."""
    out = StringIO()
    writer = YAML(typ="safe", pure=True)
    writer.representer.ignore_aliases = lambda _data: True
    writer.dump(document, out)
    try:
        read(out.getvalue())
    except Illegible:
        return False
    return True


def test_the_reader_and_the_published_schema_decide_the_same_cases(
    tmp_path: Path,
) -> None:
    root = published(tmp_path)
    ledger = YAML(typ="safe", pure=True).load((root / LEDGER).read_text("utf-8"))
    validator = Draft202012Validator(SCHEMA)
    held = 0
    for document in (ledger, enriched(ledger)):
        assert validator.is_valid(document)
        assert accepted(document)
        for case in cases(document, SCHEMA):
            assert accepted(case) == validator.is_valid(case), case
            held += 1
    assert held > 500


def test_the_reader_reads_the_ledger_under_the_frontmatter_rules(
    tmp_path: Path,
) -> None:
    root = published(tmp_path)
    text = (root / LEDGER).read_text("utf-8")
    assert read(text) == YAML(typ="safe", pure=True).load(text)
    aliased = text.replace('profile: "', 'profile: &named "', 1).replace(
        'tool: "pf"', "tool: *named", 1
    )
    for refused in (
        aliased,
        text + "schema: 1\n",
        "!ledger\n" + text,
        "%YAML 1.1\n---\n" + text,
    ):
        with pytest.raises(Illegible):
            read(refused)


def test_a_ledger_root_that_is_no_mapping_is_refused() -> None:
    for text in ("", "- 1\n", "text\n"):
        with pytest.raises(Illegible):
            read(text)


def test_verification_publishes_nothing(tmp_path: Path) -> None:
    root = published(tmp_path)
    before = sorted(os.walk(root))
    verify(root)
    assert sorted(os.walk(root)) == before
