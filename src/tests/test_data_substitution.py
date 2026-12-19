"""Selected structured substitutions carry occurrence and publication evidence."""

import json
from io import StringIO
from pathlib import Path

import pytest

from prosiform import cli
from prosiform.closure import Substitution
from prosiform.diagnostics import PICKS_REQUIRED


def test_ordinary_and_copy_links_use_their_own_pairs(tmp_path: Path) -> None:
    (tmp_path / "entry.md").write_text(
        "---\nprosiform: {}\n---\n# Entry\n\n"
        '[↳ First copy](copy.md#step "first") and '
        '[↳ Second copy](copy.md#step "second").\n\n'
        "[Ordinary](copy.md#ordinary).\n"
    )
    (tmp_path / "copy.md").write_text(
        "---\nprosiform:\n"
        "  default: {data: {files: [logical.json, first.json, second.json]}}\n"
        "  first:\n"
        '    subst: {pairs: [{"logical.json#/value": "first.json#/first"}]}\n'
        "  second:\n"
        '    subst: {pairs: [{"logical.json#/value": "second.json#/second"}]}\n'
        "---\n# Copy\n\n## Step\n\n[Same](logical.json#/value).\n\n"
        "[↳ Insert](logical.json#/value).\n\n"
        "## Ordinary\n\n[Same](logical.json#/value).\n"
    )
    (tmp_path / "logical.json").write_text('{"value":null}')
    (tmp_path / "first.json").write_text('{"first":null}')
    (tmp_path / "second.json").write_text('{"second":null}')

    options = cli.parser().parse_args(["entry.md"])
    requested = cli.entered([cli.entry(options.entry, options.pick)])
    bundle, _ = cli.bundle_graph(
        tmp_path, requested, options, Substitution(), cli.Reads()
    )

    assert {(one.key, bool(one.placing)) for one in bundle.data} == {
        (("logical.json", "/value"), False),
        (("first.json", "/first"), False),
        (("first.json", "/first"), True),
        (("second.json", "/second"), False),
        (("second.json", "/second"), True),
    }
    assert bundle.text.count("[Same](#") == 3
    assert "[Same](#first-1)" in bundle.text
    assert "[Same](#second-1)" in bundle.text
    assert "[Same](#value)" in bundle.text
    assert any(one.redirect is None for one in bundle.data)
    for one in bundle.data:
        assert one.requested.reference.path == "logical.json"
        assert one.requested.pointer == ("value",)
        receipt = one.redirect
        if receipt is None:
            continue
        assert receipt.pair == ("copy.md", ("logical.json", "/value"))
        assert receipt.would == "logical.json#/value"
        assert receipt.resolved == "#".join(one.key)
        assert receipt.layer == "document"
        [origin] = receipt.origins
        assert origin.document == "copy.md"
        assert origin.preset == one.target.pointer[0]
        assert receipt.origin == f"copy.md:{one.location.line}"


@pytest.mark.parametrize("mode", [[], ["-c"]], ids=["build", "check"])
def test_failed_winner_preserves_existing_output(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, mode: list[str]
) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "entry.md").write_text(
        "---\nprosiform:\n  default:\n"
        "    data: {files: [logical.json, winner.json, fallback.json]}\n"
        "    subst:\n      pairs:\n"
        '        - "logical.json#/requested": "winner.json#/chosen"\n'
        "        - logical.json: fallback.json\n"
        "---\n# Review\n\n[Use](logical.json#%2Frequested).\n"
    )
    (tmp_path / "logical.json").write_text('{"requested":false}')
    (tmp_path / "fallback.json").write_text('{"requested":true}')
    winner = tmp_path / "winner.json"
    winner.write_text('{"chosen":null}')
    assert cli.main(["entry.md"], StringIO(), StringIO()) == cli.SUCCESS
    output = tmp_path / "entry.bundles" / "entry.bundle.md"
    original = output.read_bytes()
    assert b"\nnull\n" in original

    winner.write_text('{"other":null}')
    diagnostics = StringIO()
    assert (
        cli.main(["-d", "json", *mode, "entry.md"], StringIO(), diagnostics)
        == cli.INPUT_FAILURE
    )
    [failure] = [json.loads(line) for line in diagnostics.getvalue().splitlines()]
    assert failure["code"] == "E_TARGET_NOT_FOUND"
    assert failure["reference"] == "logical.json#%2Frequested"
    assert failure["resolved"] == "winner.json#/chosen"
    assert failure["chain"][-2:] == ["logical.json#/requested", "winner.json#/chosen"]
    assert output.read_bytes() == original


def test_data_swap_leaves_a_separate_markdown_route_visible(tmp_path: Path) -> None:
    (tmp_path / "entry.md").write_text(
        "---\nprosiform:\n  default:\n"
        "    data: {files: [policy.json, current.json]}\n"
        "    subst: {pairs: [{policy.json: alias.md}]}\n"
        "  review:\n    subst: {scope: run, pairs: [{policy.json: current.json}]}\n"
        "---\n# Review\n\n[Resource](policy.json) and [Flag](policy.json#/flag).\n"
    )
    (tmp_path / "alias.md").write_text("---\nprosiform: {}\n---\n# Alias\n")
    (tmp_path / "current.json").write_text('{"flag":true}')

    def build(destination: str) -> cli.Bundled:
        options = cli.parser().parse_args([destination])
        requested = cli.entered([cli.entry(options.entry, options.pick)])
        bundle, _ = cli.bundle_graph(
            tmp_path, requested, options, Substitution(), cli.Reads()
        )
        return bundle

    selected = build('[Review](entry.md "review")')
    assert "[Resource](#alias)" in selected.text
    assert "[Flag](#flag)" in selected.text
    [flag] = selected.data
    assert flag.key == ("current.json", "/flag")
    assert flag.selection.value is True

    with pytest.raises(cli.Failure) as refused:
        build("entry.md")
    diagnostic = refused.value.diagnostic
    assert diagnostic.code == "E_INVALID_USAGE"
    assert diagnostic.reference == "policy.json#/flag"
    assert diagnostic.resolved == "alias.md#/flag"


def test_local_data_substitutions_make_a_choice_relevant(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "entry.md").write_text(
        "---\nprosiform:\n"
        "  default:\n"
        "    data: {files: [policy.json]}\n"
        '    subst: {pairs: [{"policy.json#/cap": "#/ordinary"}]}\n'
        "  conservative:\n"
        "    choice: {group: profile, states: Use the conservative cap.}\n"
        '    subst: {pairs: [{"policy.json#/cap": "#/conservative"}]}\n'
        "  permissive:\n"
        "    choice: {group: profile, states: Use the permissive cap.}\n"
        '    subst: {pairs: [{"policy.json#/cap": "#/permissive"}]}\n'
        "---\n# Review\n\nRead the [cap](policy.json#%2Fcap).\n"
    )
    (tmp_path / "policy.json").write_text(
        '{"ordinary":2,"conservative":1,"permissive":3,"override":4}'
    )
    (tmp_path / "driver.md").write_text(
        '---\nprosiform: {}\n---\n# Driver\n\n[⇉ Review](entry.md "?profile").\n'
    )
    (tmp_path / "shadow.md").write_text(
        "---\nprosiform:\n  fixed:\n"
        '    subst: {scope: run, pairs: [{"policy.json#/cap": "#/override"}]}\n'
        "---\n# Shadow\n\n[Review](entry.md).\n"
    )

    diagnostics = StringIO()
    status = cli.main(["-d", "json", "entry.md"], StringIO(), diagnostics)
    assert status == PICKS_REQUIRED
    question = json.loads(diagnostics.getvalue())
    assert question["code"] == "I_CHOICE_REQUIRED"
    assert question["required_groups"] == ["profile"]
    assert cli.main(["--pick", "conservative", "entry.md"], StringIO(), StringIO()) == (
        cli.SUCCESS
    )
    picked = tmp_path / "entry-conservative.bundles" / "entry-conservative.bundle.md"
    text = picked.read_text()
    assert "[cap](#conservative)" in text
    assert "\n1\n" in text

    assert cli.main(["driver.md"], StringIO(), StringIO()) == cli.SUCCESS
    dispatched = tmp_path / "driver.bundles"
    for alternative, cap in (("conservative", 1), ("permissive", 3)):
        text = (dispatched / f"entry-{alternative}.bundle.md").read_text()
        assert f"[cap](#{alternative})" in text
        assert f"\n{cap}\n" in text

    assert cli.main(['[Shadow](shadow.md "fixed")'], StringIO(), StringIO()) == (
        cli.SUCCESS
    )
    shadowed = tmp_path / "shadow-fixed.bundles" / "shadow-fixed.bundle.md"
    text = shadowed.read_text()
    assert "[cap](#override)" in text
    assert "\n4\n" in text


@pytest.mark.parametrize("preset", ["default", "exact"])
def test_current_exact_data_route_shadows_local_file_swaps(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, preset: str
) -> None:
    monkeypatch.chdir(tmp_path)
    exact = "" if preset == "default" else "  exact:\n"
    (tmp_path / "entry.md").write_text(
        "---\nprosiform:\n"
        "  default:\n"
        "    data: {files: [policy.json, actual.json, fallback.json]}\n"
        f"{exact}"
        '    subst: {pairs: [{"policy.json#/cap": "actual.json#/cap"}]}\n'
        "  proposed:\n"
        "    choice: Read the fallback policy.\n"
        "    subst: {pairs: [{policy.json: fallback.json}]}\n"
        "---\n# Review\n\nRead the [cap](policy.json#/cap).\n"
    )
    (tmp_path / "actual.json").write_text('{"cap":4}')
    (tmp_path / "fallback.json").write_text('{"cap":1}')
    destination = "entry.md" if preset == "default" else '[Review](entry.md "exact")'
    assert cli.main([destination], StringIO(), StringIO()) == cli.SUCCESS
    stem = "entry" if preset == "default" else "entry-exact"
    output = tmp_path / f"{stem}.bundles" / f"{stem}.bundle.md"
    assert "\n4\n" in output.read_text()
