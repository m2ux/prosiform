"""Evidence for overlap diagnostics, retained output and bounded comparisons."""

import json
from io import StringIO
from pathlib import Path

import pytest

from prosiform import cli
from prosiform.closure import Substitution


@pytest.mark.parametrize("mode", [[], ["-c"]], ids=["build", "check"])
@pytest.mark.parametrize("descendant_first", [False, True])
@pytest.mark.parametrize("separator", ["\n", " "], ids=["multiline", "same-line"])
def test_conflict_locates_both_uses_and_retains_output(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mode: list[str],
    descendant_first: bool,
    separator: str,
) -> None:
    monkeypatch.chdir(tmp_path)
    ancestor = "[Parent](policy.json#/parent)"
    descendant = "[Flag](policy.json#%2Fparent/flag)"
    links = (descendant, ancestor) if descendant_first else (ancestor, descendant)
    source = (
        "---\nprosiform:\n  default:\n"
        "    data: {files: [policy.json, replacement.json]}\n"
        "    subst:\n      pairs:\n"
        '        - "policy.json#/parent/flag": "replacement.json#/flag"\n'
        f"---\n# Review\n\nÉdit {links[0]}{separator}then {links[1]}.\n"
    )
    (tmp_path / "entry.md").write_text(source)
    (tmp_path / "policy.json").write_text('{"parent":{"flag":false,"sibling":3}}')
    replacement = tmp_path / "replacement.json"
    replacement.write_text('{"flag":false}')
    assert cli.main(["--ledger", "entry.md"], StringIO(), StringIO()) == cli.SUCCESS
    published = tmp_path / "entry.bundles"
    snapshot = {file.name: file.read_bytes() for file in published.iterdir()}
    assert b'"sibling":3' in snapshot["entry.bundle.md"]

    replacement.write_text('{"flag":0}')
    stderr = StringIO()
    assert (
        cli.main(["--ledger", "-d", "json", *mode, "entry.md"], StringIO(), stderr)
        == cli.USAGE_FAILURE
    )
    [failure] = [json.loads(line) for line in stderr.getvalue().splitlines()]
    assert failure["code"] == "E_INVALID_USAGE"
    assert failure["reference"] == "policy.json#%2Fparent/flag"
    assert failure["resolved"] == "replacement.json#/flag"
    descended = source.index(descendant)
    descended_line = source.count("\n", 0, descended) + 1
    assert failure["location"] == {
        "file": "entry.md",
        "line": descended_line,
        "column": descended - source.rfind("\n", 0, descended),
    }
    assert failure["source"] == f"entry.md:{descended_line}"
    [related] = failure["related"]
    enclosed = source.index(ancestor)
    assert (related["file"], related["line"], related["column"]) == (
        "entry.md",
        source.count("\n", 0, enclosed) + 1,
        enclosed - source.rfind("\n", 0, enclosed),
    )
    assert "policy.json#/parent" in related["message"]
    assert "different types" in failure["message"]
    assert {file.name: file.read_bytes() for file in published.iterdir()} == snapshot


def test_copies_of_one_authored_pointer_report_both_effective_targets(
    tmp_path: Path,
) -> None:
    (tmp_path / "entry.md").write_text(
        "---\nprosiform: {}\n---\n# Entry\n\n"
        '[↳ First copy](copy.md#step "first") and '
        '[↳ Second copy](copy.md#step "second").\n'
    )
    (tmp_path / "copy.md").write_text(
        "---\nprosiform:\n"
        "  default: {data: {files: [logical.json, first.json, second.json]}}\n"
        "  first:\n"
        '    subst: {pairs: [{"logical.json#/value": "first.json#/value"}]}\n'
        "  second:\n"
        '    subst: {pairs: [{"logical.json#/value": "second.json#/value"}]}\n'
        "---\n# Copy\n\n## Step\n\n[Value](logical.json#/value).\n"
    )
    (tmp_path / "first.json").write_text('{"value":true}')
    (tmp_path / "second.json").write_text('{"value":false}')
    options = cli.parser().parse_args(["entry.md"])
    requested = cli.entered([cli.entry(options.entry, options.pick)])

    with pytest.raises(cli.Failure) as refused:
        cli.bundle_graph(tmp_path, requested, options, Substitution(), cli.Reads())

    failure = refused.value.diagnostic
    assert failure.code == "E_INVALID_USAGE"
    assert failure.reference == "logical.json#/value"
    assert failure.resolved == "second.json#/value"
    assert failure.location is not None and failure.location.file == "copy.md"
    assert failure.related is not None
    [related] = failure.related
    assert (related.file, related.line, related.column) == (
        failure.location.file,
        failure.location.line,
        failure.location.column,
    )
    assert "first.json#/value" in related.message


def test_nested_comparison_holds_at_the_configured_depth(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    steps = 35
    arrays = 1_100
    leaf = "[" * arrays + "false" + "]" * arrays
    pointer = "/parent" + "/step" * steps
    (tmp_path / "entry.md").write_text(
        "---\nprosiform:\n  default:\n"
        "    data: {files: [policy.json, replacement.json]}\n"
        "    subst:\n      pairs:\n"
        f'        - "policy.json#{pointer}/values": "replacement.json#/values"\n'
        "---\n# Review\n\n[Parent](policy.json#/parent)\n\n"
        f"[Nearest](policy.json#{pointer})\n\n"
        f"[Leaf](policy.json#{pointer}/values)\n"
    )
    (tmp_path / "policy.json").write_text(
        '{"parent":' + '{"step":' * steps + '{"values":' + leaf + "}" * (steps + 2)
    )
    replacement = tmp_path / "replacement.json"
    replacement.write_text('{"values":' + leaf + "}")
    limit = steps + arrays + 2
    arguments = ["-c", "-d", "json", "--budget", f"nesting={limit}", "entry.md"]
    errors = StringIO()
    assert cli.main(arguments, StringIO(), errors) == cli.SUCCESS, errors.getvalue()

    replacement.write_text('{"values":' + leaf.replace("false", "0") + "}")
    errors = StringIO()
    assert cli.main(arguments, StringIO(), errors) == cli.USAGE_FAILURE
    [failure] = [json.loads(line) for line in errors.getvalue().splitlines()]
    assert failure["code"] == "E_INVALID_USAGE"
    assert "different types" in failure["message"]
    [related] = failure["related"]
    assert f"policy.json#{pointer}" in related["message"]
