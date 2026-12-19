"""Hold the ledger option's publication to the bundle set's own boundary.

Each run is the command in process over a copy of a ledger fixture's
source tree. A run asked for its ledger writes the same bundles as the
run without it and adds the ledger and its digest to the folder that
swap publishes; a check run writes the ledger to standard output alone;
and a run that fails, at any point up to the swap, leaves the earlier
set standing and publishes no bundle, ledger or digest.
"""

import hashlib
import shutil
from io import BytesIO, StringIO, TextIOWrapper
from pathlib import Path
from typing import IO, Any

import pytest
from ruamel.yaml import YAML

from prosiform import cli
from prosiform.entry import published
from prosiform.ledger import DIGEST_FILE, LEDGER_FILE, Unrecorded

FIXTURES = Path(__file__).resolve().parents[2] / "fixtures" / "ledger"

PUBLISHING = {
    "a-requested-ledger-names-each-bundle-s-sources": ('[Run](entry.md "recorded")',),
    "a-ledger-leaves-the-bundles-unchanged": ("entry.md",),
    "links-from-two-sources-to-one-bundle-are-two-rows": (
        "--budget",
        "depth=4",
        "entry.md",
    ),
    "a-requested-ledger-is-published-with-its-digest": (
        '[Pick](entry.md "?")',
        "--pick",
        "beta",
    ),
}
"""Each corpus fixture whose run publishes, with its command line's tail."""

RUN = "a-requested-ledger-names-each-bundle-s-sources"
RUN_ENTRY = PUBLISHING[RUN]
RUN_FOLDER = "entry-recorded.bundles"
FAILING = "a-failing-run-publishes-no-ledger"


def tree(tmp_path: Path, fixture: str) -> Path:
    """A copy of one fixture's source tree, to run in."""
    root = tmp_path / fixture
    shutil.copytree(FIXTURES / fixture / "source", root)
    return root


def run(
    root: Path, *arguments: str, stdout: IO[str] | None = None
) -> tuple[int, str, str]:
    """The command over `root`, writing under `root/out`."""
    out = StringIO() if stdout is None else stdout
    err = StringIO()
    with pytest.MonkeyPatch.context() as patch:
        patch.chdir(root)
        status = cli.main(["-d", "json", "-o", "out", *arguments], out, err)
    written = out.getvalue() if isinstance(out, StringIO) else ""
    return status, written, err.getvalue()


def folder(root: Path) -> dict[str, bytes]:
    """Every file under the output folder, by its path within it."""
    out = root / "out"
    if not out.exists():
        return {}
    return {
        path.relative_to(out).as_posix(): path.read_bytes()
        for path in sorted(out.rglob("*"))
        if path.is_file()
    }


def earlier(root: Path) -> dict[str, bytes]:
    """An earlier set standing at the run's folder, as a published run leaves one."""
    status, _out, err = run(root, "--ledger", *RUN_ENTRY)
    assert status == cli.SUCCESS, err
    return folder(root)


@pytest.mark.parametrize("fixture", PUBLISHING)
def test_a_ledger_leaves_the_bundles_diagnostics_and_status_unchanged(
    tmp_path: Path, fixture: str
) -> None:
    plain = tree(tmp_path / "plain", fixture)
    asked = tree(tmp_path / "asked", fixture)
    without = run(plain, *PUBLISHING[fixture])
    with_ledger = run(asked, "--ledger", *PUBLISHING[fixture])
    assert with_ledger == without
    bundles, ledgered = folder(plain), folder(asked)
    (run_folder,) = {name.split("/")[0] for name in bundles}
    assert ledgered == {
        **bundles,
        f"{run_folder}/{LEDGER_FILE}": ledgered[f"{run_folder}/{LEDGER_FILE}"],
        f"{run_folder}/{DIGEST_FILE}": ledgered[f"{run_folder}/{DIGEST_FILE}"],
    }
    expected = FIXTURES / fixture / "expected"
    for name, data in bundles.items():
        assert data == (expected / name.split("/")[1]).read_bytes()


def test_the_digest_is_the_checksum_line_of_the_published_ledger(
    tmp_path: Path,
) -> None:
    published = earlier(tree(tmp_path, RUN))
    ledger = published[f"{RUN_FOLDER}/{LEDGER_FILE}"]
    assert published[f"{RUN_FOLDER}/{DIGEST_FILE}"] == (
        f"{hashlib.sha256(ledger).hexdigest()}  {LEDGER_FILE}\n".encode()
    )


def test_a_check_run_writes_the_ledger_it_would_publish_and_nothing_else(
    tmp_path: Path,
) -> None:
    root = tree(tmp_path, RUN)
    status, out, err = run(root, "-c", "--ledger", *RUN_ENTRY)
    assert status == cli.SUCCESS, err
    assert folder(root) == {}
    published = earlier(root)
    assert out.encode() == published[f"{RUN_FOLDER}/{LEDGER_FILE}"]


def test_a_check_run_whose_standard_output_refuses_the_ledger_fails_publication(
    tmp_path: Path,
) -> None:
    class Refusing(StringIO):
        def write(self, text: str) -> int:
            raise OSError(32, "Broken pipe")

    root = tree(tmp_path, RUN)
    status, _out, err = run(root, "-c", "--ledger", *RUN_ENTRY, stdout=Refusing())
    assert status == cli.PUBLICATION_FAILURE
    assert cli.PUBLICATION_FAILED in err
    assert folder(root) == {}


def test_a_failing_run_publishes_no_ledger_and_leaves_the_earlier_set(
    tmp_path: Path,
) -> None:
    root = tree(tmp_path, FAILING)
    status, out, err = run(root, "--ledger", "entry.md")
    assert status == cli.USAGE_FAILURE
    assert "E_ALTERNATIVE_UNRESOLVED" in err
    assert (out, folder(root)) == ("", {})


@pytest.mark.parametrize("missing", ["parent", "child"])
@pytest.mark.parametrize("mode", [(), ("-c",)], ids=["build", "check"])
def test_a_failed_structured_rebuild_keeps_every_published_file(
    tmp_path: Path, missing: str, mode: tuple[str, ...]
) -> None:
    frontmatter = "---\nprosiform: {default: {data: {files: [policy.json]}}}\n---\n"
    entry = tmp_path / "entry.md"
    entry.write_text(
        frontmatter + "# Entry\n\n[Parent](policy.json#/parent).\n\n"
        "[⇉ Child](child.md).\n"
    )
    (tmp_path / "child.md").write_text(
        frontmatter + "# Child\n\n[Child](policy.json#/child).\n"
    )
    policy = tmp_path / "policy.json"
    policy.write_text('{"parent":true,"child":false}')
    status, _, diagnostics = run(tmp_path, "--ledger", "entry.md")
    assert status == cli.SUCCESS, diagnostics
    standing = folder(tmp_path)
    assert set(standing) == {
        f"entry.bundles/{name}"
        for name in ("entry.bundle.md", "child.bundle.md", LEDGER_FILE, DIGEST_FILE)
    }

    entry.write_text(entry.read_text() + "\nDraft text.\n")
    policy.write_text('{"child":false}' if missing == "parent" else '{"parent":true}')
    status, stdout, diagnostics = run(tmp_path, *mode, "--ledger", "entry.md")
    assert status == cli.INPUT_FAILURE
    assert f"policy.json#/{missing}" in diagnostics
    assert "E_TARGET_NOT_FOUND" in diagnostics
    assert stdout == ""
    assert folder(tmp_path) == standing
    assert [path.name for path in (tmp_path / "out").iterdir()] == ["entry.bundles"]


def unprojectable(*_held: Any, **_named: Any) -> Any:
    raise Unrecorded("missing.md", "entry-recorded.bundle.md")


def test_a_ledger_the_run_cannot_project_fails_publication_and_publishes_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tree(tmp_path, RUN)
    standing = earlier(root)
    monkeypatch.setattr(cli, "project", unprojectable)
    status, out, err = run(root, "--ledger", *RUN_ENTRY)
    assert status == cli.PUBLICATION_FAILURE
    assert cli.PUBLICATION_FAILED in err
    assert f"{RUN_FOLDER}/{LEDGER_FILE}" in err
    assert out == ""
    assert folder(root) == standing
    assert sorted(path.name for path in (root / "out").iterdir()) == [RUN_FOLDER]


@pytest.mark.parametrize("refused", [LEDGER_FILE, DIGEST_FILE])
def test_a_ledger_file_refused_once_the_bundles_are_staged_publishes_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, refused: str
) -> None:
    root = tree(tmp_path, RUN)
    standing = earlier(root)
    opening = Path.open

    def refusing(path: Path, *held: Any, **named: Any) -> Any:
        if path.name == refused and path.parent.name.startswith(".pf.new."):
            raise PermissionError(13, "Permission denied")
        return opening(path, *held, **named)

    monkeypatch.setattr(Path, "open", refusing)
    status, _out, err = run(root, "--ledger", *RUN_ENTRY)
    monkeypatch.undo()
    assert status == cli.PUBLICATION_FAILURE
    assert cli.PUBLICATION_FAILED in err
    assert refused in err
    assert folder(root) == standing
    assert sorted(path.name for path in (root / "out").iterdir()) == [RUN_FOLDER]


def test_a_folder_the_run_cannot_write_publishes_no_ledger(tmp_path: Path) -> None:
    root = tree(tmp_path, RUN)
    (root / "out").mkdir()
    (root / "out").chmod(0o555)
    try:
        status, _out, err = run(root, "--ledger", *RUN_ENTRY)
    finally:
        (root / "out").chmod(0o755)
    assert status == cli.PUBLICATION_FAILURE
    assert cli.PUBLICATION_FAILED in err
    assert folder(root) == {}


def test_a_check_run_writes_the_ledger_bytes_whatever_the_stream_encoding(
    tmp_path: Path,
) -> None:
    root = tree(tmp_path, RUN)
    stream = BytesIO()
    text = TextIOWrapper(stream, encoding="utf-16-le", newline="\r\n")
    status, _out, err = run(root, "-c", "--ledger", *RUN_ENTRY, stdout=text)
    assert status == cli.SUCCESS, err
    written = stream.getvalue()
    text.detach()
    assert written == earlier(root)[f"{RUN_FOLDER}/{LEDGER_FILE}"]


def test_a_deferral_label_with_brackets_publishes_one_link(tmp_path: Path) -> None:
    root = tmp_path / "tree"
    root.mkdir()
    (root / "entry.md").write_text(
        "---\nprosiform: {}\n---\n# Entry\n\n"
        'Hand on [¬ R\\]view \\\\ it](review.md "deep").\n',
        encoding="utf-8",
    )
    (root / "review.md").write_text(
        '---\nprosiform:\n  deep: {}\n---\n# Review\n\nReview "it".\n',
        encoding="utf-8",
    )
    status, out, err = run(root, "-c", "--ledger", "entry.md")
    assert status == cli.SUCCESS, err
    ledger = YAML(typ="safe", pure=True).load(out)
    [row] = ledger["bundles"][0]["deferrals"]
    assert row["published"] == '[R\\]view \\\\ it](../../review.md "deep")'
    link = published(row["published"])
    assert link is not None
    assert link.destination == "../../review.md"
