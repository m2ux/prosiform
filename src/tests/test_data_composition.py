"""Evidence retained for scoped literal copies and independent bundle runs."""

from collections.abc import Iterator
from pathlib import Path

import pytest

from prosiform import candidate, cli
from prosiform.closure import BundleSelection, Substitution
from prosiform.data_links import INLINE_CONTRIBUTION
from prosiform.provenance import Generated, Literal, Located, Part, Placing, Record


def graph(
    root: Path, destination: str, *arguments: str
) -> tuple[cli.Bundled, dict[BundleSelection, cli.Bundled]]:
    options = cli.parser().parse_args([destination, *arguments])
    requested = cli.entered([cli.entry(options.entry, options.pick)])
    return cli.bundle_graph(root, requested, options, Substitution(), cli.Reads())


def test_grouped_preamble_data_link_counts_toward_link_limit(tmp_path: Path) -> None:
    docs = tmp_path / "docs"
    docs.mkdir()
    (tmp_path / "entry.md").write_text(
        "---\nprosiform: {}\n---\n# Review\n\n[Step](docs/rules.md#step).\n"
    )
    (docs / "rules.md").write_text(
        "---\nprosiform:\n  default:\n    group: {checks: 2}\n"
        "    data: {files: [policy.json]}\n---\n# Rules\n\n"
        '```mermaid\nflowchart LR\n  Flag[Flag]\n  click Flag "policy.json#/flag"\n'
        "```\n\n"
        "## Step\n\nFinish.\n"
    )
    (docs / "policy.json").write_text('{"flag":true}')

    with pytest.raises(cli.Failure) as refused:
        graph(tmp_path, "entry.md", "--budget", "links=1")
    assert refused.value.diagnostic.code == "E_RESOURCE_LIMIT"
    assert refused.value.diagnostic.reference == "policy.json#/flag"
    result, _ = graph(tmp_path, "entry.md", "--budget", "links=2")
    assert [one.key for one in result.data] == [("docs/policy.json", "/flag")]


def test_preamble_depth_uses_the_route_that_groups_it(tmp_path: Path) -> None:
    docs = tmp_path / "docs"
    docs.mkdir()
    prefix = "---\nprosiform: {}\n---\n"
    (tmp_path / "entry.md").write_text(
        prefix + "# Review\n\n[Guide](guide.md) and [Overview](docs/rules.md#other).\n"
    )
    (tmp_path / "guide.md").write_text(
        prefix + '# Guide\n\n[Step](docs/rules.md#step "grouped").\n'
    )
    (docs / "rules.md").write_text(
        "---\nprosiform:\n  default: {data: {files: [policy.json]}}\n"
        "  grouped: {group: {checks: 2}}\n---\n"
        "# Rules\n\n[Cap](policy.json#/cap).\n\n"
        "## Other\n\nOverview.\n\n## Step\n\nFollow the rule.\n"
    )
    (docs / "policy.json").write_text('{"cap":true}')

    with pytest.raises(cli.Failure) as refused:
        graph(tmp_path, "entry.md", "--budget", "depth=2")
    assert refused.value.diagnostic.code == "E_RESOURCE_LIMIT"
    assert refused.value.diagnostic.chain == (
        "entry.md",
        "guide.md",
        "docs/rules.md#step",
        "docs/policy.json#/cap",
    )
    result, _ = graph(tmp_path, "entry.md", "--budget", "depth=3")
    assert [one.key for one in result.data] == [("docs/policy.json", "/cap")]


@pytest.mark.parametrize("section", ["other", "deep"])
@pytest.mark.parametrize("mark", ["", "↳ "])
def test_data_depth_uses_nearest_reference_selecting_its_region(
    tmp_path: Path, section: str, mark: str
) -> None:
    (tmp_path / "entry.md").write_text(
        "---\nprosiform: {}\n---\n# Review\n\n"
        f"[Guide](guide.md) and [Selection](policy.md#{section}).\n"
    )
    (tmp_path / "guide.md").write_text(
        f"---\nprosiform: {{}}\n---\n# Guide\n\n[{mark}Deep](policy.md#deep).\n"
    )
    writer = tmp_path / "policy.md"
    text = (
        "---\nprosiform: {default: {data: {files: [policy.json]}}}\n---\n"
        "# Policy\n\n## Other\n\nOverview.\n\n## Deep\n\n[Cap](policy.json#/cap).\n"
    )
    writer.write_text(text)
    (tmp_path / "policy.json").write_text('{"cap":true}')

    if section == "other":
        with pytest.raises(cli.Failure) as refused:
            graph(tmp_path, "entry.md", "--budget", "depth=2")
        assert refused.value.diagnostic.code == "E_RESOURCE_LIMIT"
        assert refused.value.diagnostic.reference == "policy.json#/cap"
        assert refused.value.diagnostic.chain == (
            "entry.md",
            "guide.md",
            "policy.md#deep",
            "policy.json#/cap",
        )
        (tmp_path / "policy.json").write_text("{}")
        with pytest.raises(cli.Failure) as absent:
            graph(tmp_path, "entry.md")
        assert absent.value.diagnostic.code == "E_TARGET_NOT_FOUND"
        assert absent.value.diagnostic.chain == refused.value.diagnostic.chain
        writer.write_text(text.replace("policy.json#/cap", "missing.md"))
        with pytest.raises(cli.Failure) as missing_markdown:
            graph(tmp_path, "entry.md")
        assert missing_markdown.value.diagnostic.code == "E_TARGET_NOT_FOUND"
        assert missing_markdown.value.diagnostic.chain == (
            *refused.value.diagnostic.chain[:-1],
            "missing.md",
        )
    else:
        result, _ = graph(tmp_path, "entry.md", "--budget", "depth=2")
        assert {one.key for one in result.data} == {("policy.json", "/cap")}


def test_data_depth_keeps_the_selecting_route_through_intermediate_documents(
    tmp_path: Path,
) -> None:
    prefix = "---\nprosiform: {}\n---\n"
    (tmp_path / "entry.md").write_text(
        prefix + "# Review\n\n[Guide](guide.md) and [Overview](policy.md#overview).\n"
    )
    (tmp_path / "guide.md").write_text(prefix + "# Guide\n\n[Deep](policy.md#deep).\n")
    (tmp_path / "policy.md").write_text(
        prefix + "# Policy\n\n## Overview\n\nOverview.\n\n"
        "## Deep\n\n[Consumer](consumer.md).\n"
    )
    (tmp_path / "consumer.md").write_text(
        "---\nprosiform: {default: {data: {files: [policy.json]}}}\n---\n"
        "# Consumer\n\n[Cap](policy.json#/cap).\n"
    )
    (tmp_path / "policy.json").write_text('{"cap":true}')

    with pytest.raises(cli.Failure) as refused:
        graph(tmp_path, "entry.md", "--budget", "depth=3")
    assert refused.value.diagnostic.code == "E_RESOURCE_LIMIT"
    assert refused.value.diagnostic.chain == (
        "entry.md",
        "guide.md",
        "policy.md#deep",
        "consumer.md",
        "policy.json#/cap",
    )
    result, _ = graph(tmp_path, "entry.md", "--budget", "depth=4")
    assert [one.key for one in result.data] == [("policy.json", "/cap")]


def test_copies_keep_distinct_placements_and_one_source_capture(tmp_path: Path) -> None:
    (tmp_path / "entry.md").write_text(
        "---\nprosiform: {}\n---\n# Review\n\n"
        '[↳ First](copy.md#step "first") and [↳ Again](copy.md#step "second").\n'
    )
    (tmp_path / "copy.md").write_text(
        "---\nprosiform:\n  first: {data: {files: [policy.json]}}\n"
        "  second: {data: {files: [policy.json]}}\n---\n# Copy\n\n"
        "## Step\n\n[↳ Value](policy.json#/review/cap).\n"
    )
    (tmp_path / "policy.json").write_text('{"review":{"cap":false}}')

    result, _ = graph(tmp_path, "entry.md")
    first, second = result.data
    assert first.location == second.location
    assert first.key == second.key == ("policy.json", "/review/cap")
    assert (
        first.selection.capture
        is second.selection.capture
        is result.captured["policy.json"]
    )
    assert first.placing[-1] == second.placing[-1]
    assert first.placing[0] != second.placing[0]
    literals = [
        part
        for record in result.records
        for part in record.parts
        if isinstance(part, Literal)
    ]
    assert [(one.placing, one.text) for one in literals] == [
        (first.placing, "false"),
        (second.placing, "false"),
    ]


def test_dispatched_and_deferred_uses_have_distinct_run_permissions(
    tmp_path: Path,
) -> None:
    (tmp_path / "entry.md").write_text(
        "---\nprosiform:\n  review:\n    data: {scope: run, files: [policy.json]}\n"
        "---\n# Review\n\n[⇉ Now](child.md#work) and [¬ Later](child.md#work).\n"
    )
    (tmp_path / "child.md").write_text(
        "---\nprosiform: {}\n---\n# Child\n\n## Work\n\n[↳ Cap](policy.json#/cap).\n"
    )
    (tmp_path / "policy.json").write_text('{"cap":true}')

    entry, dispatched = graph(tmp_path, '[Review](entry.md "review")')
    [child] = dispatched.values()
    assert not entry.data and "policy.json" not in entry.captured
    assert child.run_files == entry.run_files == frozenset({"policy.json"})
    assert child.data[0].selection.value is True
    [handoff] = entry.deferrals
    assert handoff.target == ("child.md", "work")
    assert handoff.carries == ("review",)

    with pytest.raises(cli.Failure) as refused:
        graph(tmp_path, '[Later](child.md#work "review")')
    diagnostic = refused.value.diagnostic
    assert diagnostic.code == "E_INVALID_USAGE"
    assert diagnostic.reference == "policy.json#/cap"


def test_candidate_reads_inline_adjacencies_once_per_record() -> None:
    class CountedParts(tuple[Part, ...]):
        visits = 0

        def __iter__(self) -> Iterator[Part]:
            for part in super().__iter__():
                self.visits += 1
                yield part

    headings: dict[str, Generated] = {}
    links: dict[Located, str] = {}
    expected: dict[Placing, tuple[str, str]] = {}
    parts: list[Part] = []
    target = ("policy.json", "/cap")
    for index in range(32):
        anchor = f"policy-{index}"
        site = ("entry.md", 6, 0, index)
        heading = Generated("policy.json", 3, INLINE_CONTRIBUTION)
        headings[anchor] = heading
        links[site] = anchor
        expected[(site,)] = target
        parts.extend((heading, Literal("true", target, (site,))))
    counted = CountedParts(parts)
    record = Record("entry.md", None, tuple(headings.values()), counted)
    reached = {anchor: (record, heading) for anchor, heading in headings.items()}

    candidate.contributions(reached, {(): links}, expected)
    assert counted.visits == len(parts)

    with pytest.raises(candidate.Invalid) as mismatch:
        candidate.contributions(
            reached, {(): links}, {**expected, (site,): ("policy.json", "/other")}
        )
    assert mismatch.value.invariant == candidate.TARGET_INTEGRITY

    links.pop(site)
    with pytest.raises(candidate.Invalid) as incomplete:
        candidate.contributions(reached, {(): links}, expected)
    assert incomplete.value.invariant == candidate.EXACTLY_ONCE
