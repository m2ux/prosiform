"""In-process capture, provenance and budget evidence for structured links."""

from pathlib import Path
from typing import Any

import pytest

from prosiform import cli, source
from prosiform.access import read_source
from prosiform.closure import Substitution
from prosiform.diagnostics import Location
from prosiform.structured import Number


def built(root: Path, *arguments: str) -> cli.Bundled:
    options = cli.parser().parse_args([*arguments, "entry.md"])
    requested = cli.entered([cli.entry(options.entry, options.pick)])
    entry, _children = cli.bundle_graph(
        root, requested, options, Substitution(), cli.Reads()
    )
    return entry


def test_duplicate_links_retain_each_occurrence_and_one_capture(tmp_path: Path) -> None:
    raw = b'{"/":0.00000000000001234567890123456789}'
    (tmp_path / "policy.json").write_bytes(raw)
    (tmp_path / "entry.md").write_text(
        "---\nprosiform:\n  default: {data: {files: [policy.json]}}\n---\n"
        "# Review\n\n[First](policy.json#/~1)\n\n[Again](./policy.json#%2F~1)\n"
    )
    first = built(tmp_path, "--budget", "targets=2")
    left, right = first.data
    assert left.location == Location("entry.md", 7, 1)
    assert right.location == Location("entry.md", 9, 1)
    assert left.target.reference.original == "policy.json#/~1"
    assert right.target.reference.original == "./policy.json#%2F~1"
    assert left.key == right.key == ("policy.json", "/~1")
    assert (
        left.selection.value
        == right.selection.value
        == Number("0.00000000000001234567890123456789")
    )
    capture = first.captured["policy.json"]
    assert left.selection.capture is right.selection.capture is capture
    assert capture.digest == source.hashed(raw)
    assert "[First](#key-)" in first.text and "[Again](#key-)" in first.text
    assert first.text.count("```json") == 1

    with pytest.raises(cli.Failure) as refused:
        built(tmp_path, "--budget", "targets=1")
    diagnostic = refused.value.diagnostic
    assert diagnostic.code == "E_RESOURCE_LIMIT"
    assert diagnostic.reference == "policy.json#/~1"
    assert diagnostic.location == left.location


def test_settings_and_data_share_one_physical_source_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "policy.yaml").write_text("policy: {data: {files: [policy.yaml]}}\n")
    (tmp_path / "entry.md").write_text(
        "---\nprosiform:\n  default: {use: [{policy.yaml: [policy]}]}\n---\n"
        "# Review\n\n[File list](policy.yaml#/policy/data/files)\n"
    )
    paths = []

    def counted(*args: Any, **kwargs: Any) -> bytes:
        paths.append(args[1])
        return read_source(*args, **kwargs)

    monkeypatch.setattr(source, "read_source", counted)
    result = built(tmp_path, "--budget", "files=2")
    assert paths == ["policy.yaml"]
    [only] = result.data
    assert only.selection.value == ["policy.yaml"]
    assert only.selection.capture is result.captured["policy.yaml"]


@pytest.mark.parametrize("destination", ["absent.md", "policy.json#/flag"])
def test_selected_absorbed_title_checks_references(
    tmp_path: Path, destination: str
) -> None:
    (tmp_path / "entry.md").write_text(
        "---\nprosiform: {}\n---\n# Entry\n\n[Rules](rules.md).\n"
    )
    (tmp_path / "rules.md").write_text(
        "---\nprosiform:\n  default: {data: {files: [policy.json]}}\n---\n"
        f"# Rules [Linked title]({destination})\n\n## Step\n\nFollow the rules.\n"
    )
    (tmp_path / "policy.json").write_text("{}")
    with pytest.raises(cli.Failure) as refused:
        built(tmp_path)
    diagnostic = refused.value.diagnostic
    assert diagnostic.code == "E_TARGET_NOT_FOUND"
    assert diagnostic.reference == destination
    assert diagnostic.location == Location("rules.md", 5, 1)

    (tmp_path / "entry.md").write_text(
        "---\nprosiform: {}\n---\n# Entry\n\n[Rules](rules.md#step).\n"
    )
    partial = built(tmp_path)
    assert "Follow the rules." in partial.text
    assert not partial.data


@pytest.mark.parametrize("preamble_body", ["", "Overview.\n\n"])
def test_absorbed_grouped_preamble_title_checks_data(
    tmp_path: Path, preamble_body: str
) -> None:
    docs = tmp_path / "docs"
    docs.mkdir()
    (tmp_path / "entry.md").write_text(
        '---\nprosiform: {}\n---\n# Entry\n\n[Step](docs/rules.md#step "profile").\n'
    )
    (docs / "rules.md").write_text(
        "---\nprosiform:\n  profile:\n"
        "    group: {checks: 2}\n    data: {files: [policy.json]}\n"
        "---\n# [Rules](policy.json#/flag)\n\n"
        f"{preamble_body}## Step\n\nFinish.\n"
    )
    policy = docs / "policy.json"
    policy.write_text("{}")
    with pytest.raises(cli.Failure) as refused:
        built(tmp_path)
    diagnostic = refused.value.diagnostic
    assert diagnostic.code == "E_TARGET_NOT_FOUND"
    assert diagnostic.reference == "policy.json#/flag"
    assert diagnostic.chain == (
        "entry.md",
        "docs/rules.md#step",
        "docs/policy.json#/flag",
    )

    policy.write_text('{"flag":true}')
    with pytest.raises(cli.Failure) as over_budget:
        built(tmp_path, "--budget", "links=1")
    assert over_budget.value.diagnostic.code == "E_RESOURCE_LIMIT"
    result = built(tmp_path, "--budget", "links=2", "--budget", "depth=2")
    [contribution] = result.data
    assert contribution.key == ("docs/policy.json", "/flag")
    assert contribution.selection.value is True
    assert any(record.preamble for record in result.records) == bool(preamble_body)


@pytest.mark.parametrize("placement", ["copy", "brief"])
@pytest.mark.parametrize("destination", ["absent.md", "policy.json#/flag"])
def test_copy_and_brief_titles_check_selected_references(
    tmp_path: Path, placement: str, destination: str
) -> None:
    link = (
        '[↳ Rules](rules.md#step-linked-title "profile")'
        if placement == "copy"
        else '[⇉ Rules](rules.md#work "profile")'
    )
    declaration = "---\nprosiform: {}\n---\n"
    (tmp_path / "entry.md").write_text(f"{declaration}# Entry\n\n{link}.\n")
    (tmp_path / "rules.md").write_text(
        "---\nprosiform:\n  profile:\n"
        '    brief: "#step-linked-title"\n    data: {files: [policy.json]}\n'
        "---\n# Rules\n\n"
        f"## Step [Linked title]({destination})\n\nFollow the rules.\n\n"
        "## Work\n\nComplete the work.\n"
    )
    policy = tmp_path / "policy.json"
    policy.write_text("{}")
    with pytest.raises(cli.Failure) as refused:
        built(tmp_path)
    diagnostic = refused.value.diagnostic
    assert diagnostic.code == "E_TARGET_NOT_FOUND"
    assert diagnostic.reference == destination
    assert diagnostic.location is not None
    assert (diagnostic.location.file, diagnostic.location.line) == ("rules.md", 9)

    if destination == "absent.md":
        (tmp_path / destination).write_text(f"{declaration}# Target\n\nRead this.\n")
        assert "Read this." in built(tmp_path).text
    else:
        policy.write_text('{"flag":true}')
        [contribution] = built(tmp_path).data
        assert contribution.key == ("policy.json", "/flag")
        assert contribution.selection.value is True


@pytest.mark.parametrize("malformed", [False, True])
def test_a_later_preset_supplies_the_effective_section_and_file(
    tmp_path: Path, malformed: bool
) -> None:
    start = "---\nprosiform: {}\n---\n"
    (tmp_path / "entry.md").write_text(
        start + "# Entry\n\n[Writer](writer.md) and [Selector](selector.md).\n"
    )
    (tmp_path / "writer.md").write_text(
        "---\nprosiform:\n  live:\n    subst:\n      pairs:\n"
        '        - "placeholder.md#missing": "resolved.md#available"\n'
        "        - absent.md: present.md\n---\n# Writer\n\n"
        "[Section](placeholder.md#missing) and [File](absent.md).\n"
    )
    (tmp_path / "selector.md").write_text(
        start + '# Selector\n\n[Choose the writer](writer.md "live").\n'
    )
    (tmp_path / "placeholder.md").write_text(
        "---\nprosiform: [\n---\n# Placeholder\n"
        if malformed
        else start + "# Placeholder\n"
    )
    (tmp_path / "resolved.md").write_text(
        start + "# Resolved\n\n## Available\n\nSection.\n"
    )
    (tmp_path / "present.md").write_text(start + "# Present\n\nFile.\n")
    result = built(tmp_path)
    assert "[Section](#available) and [File](#present)." in result.text
    assert "Placeholder" not in result.text

    (tmp_path / "selector.md").write_text(
        start + "# Selector\n\n[Writer](writer.md).\n"
    )
    with pytest.raises(cli.Failure) as refused:
        built(tmp_path)
    diagnostic = refused.value.diagnostic
    assert diagnostic.reference == "placeholder.md#missing"
    if malformed:
        assert diagnostic.code == "E_INVALID_FRONTMATTER"
        assert diagnostic.location == Location("placeholder.md", 3, 1)
    else:
        assert diagnostic.code == "E_TARGET_NOT_FOUND"
