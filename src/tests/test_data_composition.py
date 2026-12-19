"""Evidence retained for scoped literal copies and independent bundle runs."""

from collections.abc import Iterator
from pathlib import Path

import pytest

from prosiform import candidate, cli
from prosiform.closure import BundleSelection, Substitution
from prosiform.data_links import INLINE_CONTRIBUTION
from prosiform.provenance import Generated, Literal, Located, Part, Placing, Record


def graph(
    root: Path, destination: str
) -> tuple[cli.Bundled, dict[BundleSelection, cli.Bundled]]:
    options = cli.parser().parse_args([destination])
    requested = cli.entered([cli.entry(options.entry, options.pick)])
    return cli.bundle_graph(root, requested, options, Substitution(), cli.Reads())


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
