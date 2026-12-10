"""Region reads one invocation shares across its bundles and trial graphs.

A traversal reads each selected region of a document under an unrecorded
mapping. The tests count those reads over a run whose dispatched targets
share one closure, with its picks given and when it stops for entry
choices, and hold the held results to the route each caller asks along.
"""

from collections import Counter
from collections.abc import Callable, Iterator
from contextlib import chdir
from io import StringIO
from pathlib import Path
from typing import Any

import pytest

from prosiform import cli
from prosiform.closure import DECLARING, Declarations, Probed, Reference, Substitution
from prosiform.source import regions

STEPS = 10
TOPICS = 6
WORKFLOW = (
    "---\nprosiform:\n"
    "  claude:\n    choice: {group: harness, states: The run uses Claude.}\n"
    "    subst: {scope: run, pairs: [{harness.md: harness-claude.md}]}\n"
    "  codex:\n    choice: {group: harness, states: The run uses Codex.}\n"
    "    subst: {scope: run, pairs: [{harness.md: harness-codex.md}]}\n"
    "  fixture:\n    choice: {group: profile, states: The run uses fixtures.}\n"
    "    subst: {scope: run, pairs: [{profile.md: profile-fixture.md}]}\n"
    "  production:\n    choice: {group: profile, states: The run uses production.}\n"
    "    subst: {scope: run, pairs: [{profile.md: profile-production.md}]}\n"
    "---\n# Workflow\n\nRead the [harness](harness.md) and the "
    "[profile](profile.md).\n\n## Steps\n\n"
    + "".join(f"- [⇉ Step {n}](steps/step-{n}.md)\n" for n in range(1, STEPS + 1))
)
DECLARED = "---\nprosiform: {}\n---\n"
ENTRY = '[Workflow](workflow.md "?harness, ?profile")'


def shared_closure(root: Path) -> None:
    """A workflow dispatching each step, every step reading one shared closure."""
    (root / "steps").mkdir()
    (root / "shared").mkdir()
    (root / "workflow.md").write_text(WORKFLOW)
    for group, names in (
        ("harness", ("claude", "codex")),
        ("profile", ("fixture", "production")),
    ):
        (root / f"{group}.md").write_text(f"{DECLARED}# {group}\n\nUnset.\n")
        for name in names:
            (root / f"{group}-{name}.md").write_text(
                f"{DECLARED}# {group}\n\n{name}.\n"
            )
    for n in range(1, STEPS + 1):
        (root / "steps" / f"step-{n}.md").write_text(
            f"{DECLARED}# Step {n}\n\nApply the [rules](../shared/rules.md) under "
            "the [harness](../harness.md) and the [profile](../profile.md).\n"
        )
    (root / "shared" / "rules.md").write_text(
        f"{DECLARED}# Rules\n\n- [Topic 1](topic-1.md)\n- [Topic 2](topic-2.md)\n"
    )
    for k in range(1, TOPICS + 1):
        onward = f"[Topic {k + 2}](topic-{k + 2}.md)" if k + 2 <= TOPICS else "Done."
        (root / "shared" / f"topic-{k}.md").write_text(
            f"{DECLARED}# Topic {k}\n\n{onward}\n\n## Part\n\nText.\n"
        )


def counting(monkeypatch: pytest.MonkeyPatch) -> Counter[tuple[Any, ...]]:
    """Count each traversal read by document, selection and mapping.

    Every bundle holds its own declaration answers, and in this tree they
    agree, so each read is computed once for the whole run.

    A traversal reads under a mapping `Substitution.unrecorded` made, so
    only reads under such a mapping are counted; a recording mapping's
    reads are composition's. Each marked record is kept, so no identity
    counted names another record.
    """
    unrecorded: set[int] = set()
    kept: list[object] = []
    made = Substitution.unrecorded

    def marking(self: Substitution) -> Substitution:
        mapping = made(self)
        kept.append(mapping.redirects)
        unrecorded.add(id(mapping.redirects))
        return mapping

    monkeypatch.setattr(Substitution, "unrecorded", marking)
    counted: Counter[tuple[Any, ...]] = Counter()

    def counted_read(name: str, read: Callable[..., Iterator[Any]]) -> None:
        def reading(
            path: str,
            source: object,
            tokens: Any,
            chosen: Any,
            chain: object,
            declarations: object,
            substitution: Substitution,
        ) -> Iterator[Any]:
            if id(substitution.redirects) in unrecorded:
                selected = regions(tokens) if chosen is None else chosen.regions
                counted[
                    (
                        name,
                        path,
                        tuple(token.map and tuple(token.map) for token in selected),
                        substitution.value_of(path),
                    )
                ] += 1
            yield from read(
                path, source, tokens, chosen, chain, declarations, substitution
            )

        monkeypatch.setattr(cli, name, reading)

    counted_read("required", cli.required)
    counted_read("dispatches", cli.dispatches)
    counted_read("withheld", cli.withheld)
    return counted


@pytest.mark.parametrize(
    ("picks", "status"), [(("--pick", "claude", "--pick", "fixture"), 0), ((), 5)]
)
def test_each_region_is_read_once_across_bundles_and_trial_graphs(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    picks: tuple[str, ...],
    status: int,
) -> None:
    shared_closure(tmp_path)
    counted = counting(monkeypatch)
    built = Counter[str]()
    bundle_one = cli.bundle_one

    def building(*arguments: Any, **named: Any) -> cli.Bundled:
        one = bundle_one(*arguments, **named)
        built[one.name] += 1
        return one

    monkeypatch.setattr(cli, "bundle_one", building)
    out, err = StringIO(), StringIO()
    with chdir(tmp_path):
        assert cli.main(["-d", "json", *picks, ENTRY], out, err) == status, (
            err.getvalue()
        )
    assert sum(built.values()) > STEPS
    assert any(key[1] == "shared/rules.md" for key in counted)
    assert counted and set(counted.values()) == {1}


def test_a_held_read_takes_the_route_each_caller_asks_along() -> None:
    reads = cli.Reads()
    asked: list[tuple[str, ...]] = []

    def read() -> Iterator[Reference]:
        asked.append(("read",))
        yield Reference("rules.md", "rules.md", chain=("guide.md", "rules.md"))

    first = list(reads.region("required", "key", ("guide.md",), DECLARING, read))
    again = list(reads.region("required", "key", ("guide.md",), DECLARING, read))
    moved = list(
        reads.region("required", "key", ("entry.md", "step.md"), DECLARING, read)
    )
    assert len(asked) == 1
    assert [one.chain for one in first] == [one.chain for one in again]
    assert [one.chain for one in moved] == [("entry.md", "step.md", "rules.md")]


def test_a_held_read_serves_only_declarations_giving_its_answers() -> None:
    reads = cli.Reads()
    target = Reference("rules.md", "rules.md")
    answers = {"declaring": Probed.DECLARING, "absent": Probed.ABSENT}
    probed: list[str] = []
    read_by: list[str] = []

    def bundle(name: str) -> Declarations:
        def probe(found: Reference) -> Probed:
            probed.append(name)
            return answers[name]

        return Declarations(probe)

    def reading(declarations: Declarations, name: str) -> list[Reference]:
        def read() -> Iterator[Reference]:
            read_by.append(name)
            if declarations.declares(target):
                yield target

        return list(reads.region("required", "key", (), declarations, read))

    assert reading(bundle("declaring"), "first") == [target]
    assert reading(bundle("declaring"), "second") == [target]
    assert reading(bundle("absent"), "third") == []
    assert read_by == ["first", "third"]
    assert probed == ["declaring", "declaring", "absent"]


def test_a_read_that_raises_holds_nothing_and_raises_along_each_route() -> None:
    reads = cli.Reads()
    routes: list[tuple[str, ...]] = []

    def failing(route: tuple[str, ...]) -> Callable[[], Iterator[Reference]]:
        def read() -> Iterator[Reference]:
            routes.append(route)
            raise cli.input_failure("refused", "E_TEST", chain=route)
            yield

        return read

    for route in (("one.md",), ("two.md",)):
        with pytest.raises(cli.Failure) as caught:
            list(reads.region("required", "key", route, DECLARING, failing(route)))
        assert caught.value.diagnostic.chain == route
    assert routes == [("one.md",), ("two.md",)]


def test_a_failing_check_is_rerun_and_a_passing_one_is_not() -> None:
    reads = cli.Reads()
    ran: list[bool] = []

    def check(passes: bool) -> Callable[[], None]:
        def run() -> None:
            ran.append(passes)
            if not passes:
                raise cli.input_failure("refused", "E_TEST")

        return run

    with pytest.raises(cli.Failure):
        reads.checked("refusals", "key", DECLARING, check(False))
    reads.checked("refusals", "key", DECLARING, check(True))
    reads.checked("refusals", "key", DECLARING, check(False))
    assert ran == [False, True]
