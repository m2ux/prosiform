"""Hold the ledger projection and its serialization to real builds.

Each build runs the command in process over a source tree written here,
observing the bundles it builds, and projects their records. A value is
held to the file it records: a hash to the bytes on disk, a line span to
the source lines the published bundle carries, an origin to the preset
declaring it.
"""

import hashlib
import json
from collections.abc import Iterator, Mapping
from contextlib import chdir
from dataclasses import dataclass, replace
from io import StringIO
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator
from ruamel.yaml import YAML
from ruamel.yaml.comments import CommentedMap, CommentedSeq
from ruamel.yaml.scalarstring import DoubleQuotedScalarString

from prosiform import cli
from prosiform import imports as resolution
from prosiform.ledger import (
    Invocation,
    Undeclared,
    Unrecorded,
    project,
    reference,
    serialize,
    substitutions,
)
from prosiform.limits import BUDGETS
from prosiform.source import Capture

SCHEMA = Path(__file__).resolve().parents[2] / "fixtures" / "ledger.schema.json"

BUILD = cli.bundle_one

RUN = {
    "entry.md": (
        "---\nprosiform:\n  default:\n    levels:\n      judgement: gpt-6.1-sol\n"
        "  recorded:\n    stub: Reads the recorded review.\n    subst:\n"
        "      scope: run\n      pairs:\n        - review.md: recorded-review.md\n"
        "---\n# Run Check\n\n"
        'Run [⇉ Check Component](worker.md "?, small"), then hand on '
        "[¬ Review](review.md).\n"
    ),
    "worker.md": (
        "---\nprosiform:\n  default:\n    level: judgement\n"
        "  alpha:\n    choice: The requested component is alpha.\n"
        "    subst:\n      pairs:\n        - component.md: alpha.md\n"
        "  beta:\n    choice: The requested component is beta.\n"
        "    subst:\n      pairs:\n        - component.md: beta.md\n"
        "  small:\n    subst:\n      pairs:\n        - test.md: small.md\n"
        "  large:\n    subst:\n      pairs:\n        - test.md: large.md\n"
        "---\n# Check Component\n\n"
        "Read the [component](component.md) and apply the [test](test.md), "
        "then answer with their names.\n"
    ),
    "alpha.md": "---\nprosiform: {}\n---\n# Alpha Component\n\nThe alpha component.\n",
    "beta.md": "---\nprosiform: {}\n---\n# Beta Component\n\nThe beta component.\n",
    "small.md": "---\nprosiform: {}\n---\n# Small Test\n\nThe small test.\n",
    "large.md": "---\nprosiform: {}\n---\n# Large Test\n\nThe large test.\n",
    "component.md": "# Component\n\nThe component the run names.\n",
    "test.md": "# Test\n\nThe test the run names.\n",
    "review.md": "# Review\n\nReview the work.\n",
    "recorded-review.md": (
        "---\nprosiform: {}\n---\n# Recorded Review\n\nRead the recorded review.\n"
    ),
}
RUN_ENTRY = '[Run](entry.md "recorded")'

RUN_BUNDLES = {
    "entry-recorded.bundle.md": (
        "32ec7e79e4a17e1dcdf68e55138a79aab6ecaa110b18df09f364566c5a67d219"
    ),
    "worker-alpha+small.bundle.md": (
        "4f85965d135b921a9f7a0001677ac282168d07430359479eca524939ed0b1cc4"
    ),
    "worker-beta+small.bundle.md": (
        "74409df5b60c4d2793e6fe6e810c94eb7fcc846a3645482a1123f4cf2c571ac2"
    ),
}
"""The bundle hashes the W00 frozen run control records for these sources."""

GROUPED = {
    "entry.md": (
        "---\nprosiform:\n  default:\n    levels:\n      judgement: model-a\n"
        "  fast:\n    levels:\n      judgement: model-a\n      quick: model-b\n"
        "  off:\n    levels:\n      quick: model-b\n"
        "---\n# Entry\n\n"
        "Read [the first rule](rules.md#first-rule) and [the notes](notes.md).\n"
    ),
    "rules.md": (
        "---\nprosiform:\n  default:\n    group: {checks: 2}\n---\n# Rules\n\n"
        "## First Rule\n\nHold the first rule.\n\n"
        "## Second Rule\n\nHold the second rule.\n"
    ),
    "notes.md": (
        "---\nprosiform:\n  default:\n    group: {checks: 2}\n---\n# Notes\n\n"
        "Keep notes.\n"
    ),
}
GROUPED_ENTRY = '[Run](entry.md "fast, off")'

PICKED = {
    "entry.md": (
        "---\nprosiform:\n"
        "  alpha:\n    choice: {group: Harness, states: Alpha holds.}\n"
        "    subst: {pairs: [{tool.md: alpha.md}]}\n"
        "  beta:\n    choice: {group: Harness, states: Beta holds.}\n"
        "    subst: {pairs: [{tool.md: beta.md}]}\n"
        "---\n# Pick\n\nUse [the tool](tool.md).\n"
    ),
    "tool.md": "# Tool\n\nAny tool.\n",
    "alpha.md": "---\nprosiform: {}\n---\n# Alpha\n\nThe alpha tool.\n",
    "beta.md": "---\nprosiform: {}\n---\n# Beta\n\nThe beta tool.\n",
}
PICKED_ARGUMENTS = ('[Pick](entry.md "?")', "--pick", "beta")

TWO_SOURCES = {
    "entry.md": (
        "---\nprosiform:\n  default:\n    levels:\n      judgement: model-a\n"
        "---\n# Entry\n\n"
        'Read [the steps](guide.md#steps), then [⇉ Review](task.md "now").\n'
    ),
    "guide.md": (
        "---\nprosiform:\n  default:\n    group: {checks: 2}\n---\n# Guide\n\n"
        "## Steps\n\nFollow the steps, then [⇉ Review](task.md).\n\n"
        "## Other\n\nUnrelated.\n"
    ),
    "task.md": (
        "---\nprosiform:\n  default:\n    level: judgement\n    brief: '#brief'\n"
        "---\n# Task\n\n## Brief\n\nHold the brief.\n\n## Work\n\nDo the work.\n"
    ),
}
TWO_SOURCES_ENTRY = "entry.md"

SCOPED = {
    "entry.md": (
        "---\nprosiform:\n"
        "  default:\n    subst: {pairs: [{notes.md: local.md}]}\n"
        "  shared:\n    subst: {scope: run, pairs: [{tool.md: fixture.md}]}\n"
        "---\n# Entry\n\n"
        "Use [the tool](tool.md), read [the notes](notes.md) and "
        "[the notes again](notes.md), then [⇉ Work](worker.md).\n"
    ),
    "worker.md": "---\nprosiform: {}\n---\n# Work\n\nUse [the tool](tool.md).\n",
    "tool.md": "# Tool\n\nAny tool.\n",
    "notes.md": "# Notes\n\nAny notes.\n",
    "fixture.md": "---\nprosiform: {}\n---\n# Fixture\n\nThe fixture tool.\n",
    "local.md": "---\nprosiform: {}\n---\n# Local\n\nThe local notes.\n",
}
SCOPED_ENTRY = '[Run](entry.md "shared")'

DEFERRING = {
    "entry.md": (
        "---\nprosiform: {}\n---\n# Entry\n\n"
        "Read [the guide](guide.md), then hand on [¬ Review](review.md).\n\n"
        "[¬↳ Later](later.md#steps)\n"
    ),
    "guide.md": (
        "---\nprosiform: {}\n---\n# Guide\n\n"
        'Afterwards hand on [¬ Audit](audit.md "deep").\n'
    ),
    "review.md": "---\nprosiform: {}\n---\n# Review\n\nReview the work.\n",
    "audit.md": ("---\nprosiform:\n  deep: {}\n---\n# Audit\n\nAudit the work.\n"),
    "later.md": "---\nprosiform: {}\n---\n# Later\n\n## Steps\n\nLater steps.\n",
}
DEFERRING_ENTRY = "entry.md"


def levelled(default: str, alpha: str | None, beta: str | None) -> dict[str, str]:
    """A picking dispatch's tree: the worker's default level and each alternative's."""

    def stated(level: str | None) -> str:
        return "" if level is None else f"    level: {level}\n"

    return {
        "entry.md": (
            "---\nprosiform:\n  default:\n    levels:\n"
            "      judgement: big-model\n      light: small-model\n"
            '---\n# Run\n\nRun [⇉ Check](worker.md "?").\n'
        ),
        "worker.md": (
            f"---\nprosiform:\n  default:\n    level: {default}\n"
            f"  alpha:\n    choice: The component is alpha.\n{stated(alpha)}"
            "    subst:\n      pairs:\n        - slot.md: a.md\n"
            f"  beta:\n    choice: The component is beta.\n{stated(beta)}"
            "    subst:\n      pairs:\n        - slot.md: b.md\n"
            "---\n# Check\n\nRead the [component](slot.md).\n"
        ),
        "a.md": "---\nprosiform: {}\n---\n# A\n\nAlpha.\n",
        "b.md": "---\nprosiform: {}\n---\n# B\n\nBeta.\n",
    }


UNMAPPED_DEFAULT = levelled("unmapped", "light", "light")
"""A picking dispatch whose document's default level the run maps no model
for, each alternative stating a level it does map."""

PLACED = {
    "entry.md": (
        "---\nprosiform: {}\n---\n# Run\n\n"
        "Read [first](a.md). Then run [⇉ Work](w.md). Then read [second](b.md).\n"
    ),
    "a.md": "---\nprosiform: {}\n---\n# A\n\nAlpha.\n",
    "b.md": "---\nprosiform: {}\n---\n# B\n\nBeta.\n",
    "c.md": "---\nprosiform: {}\n---\n# C\n\nGamma.\n",
    "w.md": "---\nprosiform: {}\n---\n# W\n\nUse [c](c.md).\n",
}

SECTION_BRIEF = {
    "entry.md": "---\nprosiform: {}\n---\n# Entry\n\nRun [⇉ Work](task.md#work).\n",
    "task.md": (
        '---\nprosiform:\n  default:\n    brief: "#brief"\n---\n# Task\n\n'
        "## Brief\n\nHold.\n\n## Work\n\nWork.\n"
    ),
}


@dataclass(frozen=True)
class Built:
    """One build's status, observed bundles, captures, invocation and output."""

    status: int
    stderr: str
    invocation: Invocation
    bundles: list[cli.Bundled]
    captured: dict[str, Capture]
    published: dict[str, bytes]

    def ledger(self) -> CommentedMap:
        return project(self.invocation, self.bundles, self.captured)


def written(root: Path, files: Mapping[str, str]) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (root / name).write_text(text, encoding="utf-8")
    return root


def build(root: Path, monkeypatch: pytest.MonkeyPatch, *arguments: str) -> Built:
    """Run the command over `root`, observing each bundle it builds."""
    observed: list[cli.Bundled] = []

    def observing(*held: Any, **named: Any) -> cli.Bundled:
        one = BUILD(*held, **named)
        observed.append(one)
        return one

    monkeypatch.setattr(cli, "bundle_one", observing)
    command = ["-o", "bundles", *arguments]
    stderr = StringIO()
    with chdir(root):
        status = cli.main(command, StringIO(), stderr)
    options = cli.parser().parse_args(command)
    published = {
        path.name: path.read_bytes()
        for path in sorted((root / "bundles").glob("*.bundles/*.bundle.md"))
    }
    return Built(
        status,
        stderr.getvalue(),
        Invocation(options.entry, tuple(options.pick or ()), cli.budgets(options)),
        observed,
        cli.captured_once(one.captured for one in observed),
        published,
    )


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def plain(value: Any) -> Any:
    """The ledger as plain data, for comparison and schema validation."""
    return json.loads(json.dumps(value))


def test_a_run_projects_each_source_and_bundle_from_its_records(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = written(tmp_path, RUN)
    built = build(root, monkeypatch, RUN_ENTRY)
    assert built.status == cli.SUCCESS, built.stderr
    ledger = plain(built.ledger())

    assert ledger["schema"] == 1
    assert ledger["build"]["tool"] == "pf"
    assert ledger["invocation"] == {
        "entry": RUN_ENTRY,
        "picks": [],
        "budgets": {budget.name: budget.default for budget in BUDGETS},
    }
    assert ledger["levels"] == [
        {
            "name": "judgement",
            "model": "gpt-6.1-sol",
            "declared": "entry.md",
            "preset": "default",
        }
    ]
    assert ledger["stubs"] == [
        {
            "name": "recorded",
            "states": "Reads the recorded review.",
            "declared": "entry.md",
        }
    ]
    assert [(one["path"], one["use"]) for one in ledger["sources"]] == [
        ("entry.md", "content"),
        ("worker.md", "content"),
        ("alpha.md", "content"),
        ("beta.md", "content"),
        ("small.md", "content"),
        ("recorded-review.md", "metadata"),
    ]
    for one in ledger["sources"]:
        assert one["sha256"] == sha256((root / one["path"]).read_bytes())

    assert {one["file"]: one["sha256"] for one in ledger["bundles"]} == RUN_BUNDLES
    assert [one["file"] for one in ledger["bundles"]] == list(RUN_BUNDLES)
    for one in ledger["bundles"]:
        assert one["sha256"] == sha256(built.published[one["file"]])
    entry, alpha, beta = ledger["bundles"]
    assert (entry["role"], entry["document"], entry["selected"]) == (
        "entry",
        "entry.md",
        ["recorded"],
    )
    assert "level" not in entry
    assert entry["content"] == [
        {"source": "entry.md", "lines": [13, 15], "presets": ["default", "recorded"]}
    ]
    for one, picked, component in (
        (alpha, "alpha", "alpha.md"),
        (beta, "beta", "beta.md"),
    ):
        assert one["role"] == "dispatched"
        assert one["document"] == "worker.md"
        assert one["selected"] == [picked, "small"]
        assert (one["level"], one["model"]) == ("judgement", "gpt-6.1-sol")
        assert one["content"] == [
            {
                "source": "worker.md",
                "lines": [24, 26],
                "presets": ["default", picked, "small"],
                "choices": [{"alternative": picked}],
            },
            {"source": component, "lines": [6, 6], "presets": ["default"]},
            {"source": "small.md", "lines": [6, 6], "presets": ["default"]},
        ]


def carried_lines(root: Path, row: Mapping[str, Any]) -> Iterator[str]:
    first, last = row["lines"]
    held = (root / row["source"]).read_text(encoding="utf-8").splitlines()
    yield from (held[first - 1], held[last - 1])


@pytest.mark.parametrize(
    ("files", "arguments"),
    [(RUN, (RUN_ENTRY,)), (GROUPED, (GROUPED_ENTRY,)), (PICKED, PICKED_ARGUMENTS)],
)
def test_each_content_span_names_lines_its_bundle_carries(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    files: Mapping[str, str],
    arguments: tuple[str, ...],
) -> None:
    root = written(tmp_path, files)
    built = build(root, monkeypatch, *arguments)
    assert built.status == cli.SUCCESS, built.stderr
    for one in plain(built.ledger())["bundles"]:
        text = built.published[one["file"]].decode("utf-8")
        for row in one["content"]:
            for line in carried_lines(root, row):
                # A bundle rewrites links, so the prose before a line's
                # first link is what it carries verbatim.
                prose = line.lstrip("#").split("[")[0].strip()
                assert prose
                assert prose in text


def test_a_grouped_fragment_records_its_span_group_budget_and_level_origins(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = written(tmp_path, GROUPED)
    built = build(root, monkeypatch, GROUPED_ENTRY, "--budget", "depth=4")
    assert built.status == cli.SUCCESS, built.stderr
    ledger = plain(built.ledger())

    assert ledger["invocation"]["budgets"]["depth"] == 4
    assert list(ledger["invocation"]["budgets"]) == [one.name for one in BUDGETS]
    assert ledger["levels"] == [
        {
            "name": "judgement",
            "model": "model-a",
            "declared": "entry.md",
            "preset": "fast",
        },
        {
            "name": "quick",
            "model": "model-b",
            "declared": "entry.md",
            "preset": "fast",
            "also": [{"declared": "entry.md", "preset": "off"}],
        },
    ]
    (entry,) = ledger["bundles"]
    assert entry["selected"] == ["fast", "off"]
    checks = {"name": "checks", "depth": 2}
    assert entry["content"] == [
        {
            "source": "entry.md",
            "lines": [14, 16],
            "presets": ["default", "fast", "off"],
        },
        {
            "source": "notes.md",
            "lines": [8, 8],
            "presets": ["default"],
            "group": checks,
        },
        {
            "source": "rules.md",
            "lines": [8, 10],
            "presets": ["default"],
            "group": checks,
        },
    ]
    assert "stubs" not in ledger


def test_a_picked_entry_records_its_pick_and_the_alternative_in_force(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = written(tmp_path, PICKED)
    built = build(root, monkeypatch, *PICKED_ARGUMENTS)
    assert built.status == cli.SUCCESS, built.stderr
    ledger = plain(built.ledger())
    assert ledger["invocation"]["picks"] == ["beta"]
    assert ledger["invocation"]["entry"] == PICKED_ARGUMENTS[0]
    (entry,) = ledger["bundles"]
    assert entry["selected"] == ["beta"]
    assert entry["content"][0]["choices"] == [
        {"group": "harness", "alternative": "beta"}
    ]
    assert [one["path"] for one in ledger["sources"]] == ["entry.md", "beta.md"]
    assert "levels" not in ledger


def test_links_from_two_sources_to_one_bundle_are_two_rows(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = written(tmp_path, TWO_SOURCES)
    built = build(root, monkeypatch, TWO_SOURCES_ENTRY)
    assert built.status == cli.SUCCESS, built.stderr
    entry, task = plain(built.ledger())["bundles"]
    assert task["file"] in built.published
    assert entry["dispatches"] == [
        {
            "target": "task.md",
            "source": source,
            "title": title,
            "level": "judgement",
            "model": "model-a",
            "bundle": task["file"],
        }
        for source, title in (("entry.md", "now"), ("guide.md", ""))
    ]
    assert entry["briefs"] == [{"target": "task.md", "section": "brief"}] * 2
    brief = (root / "task.md").read_text(encoding="utf-8").splitlines()
    regions = [row for row in entry["content"] if row["source"] == "task.md"]
    assert len(regions) == 2
    for row in regions:
        first, last = row["lines"]
        assert brief[first - 1 : last] == ["Hold the brief."]
    assert "substitutions" not in entry
    assert "deferrals" not in entry


def test_brief_and_deferral_rows_are_held_to_their_sources(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = written(tmp_path / "briefs", TWO_SOURCES)
    built = build(root, monkeypatch, TWO_SOURCES_ENTRY)
    entry = plain(built.ledger())["bundles"][0]
    for row, sent in zip(entry["briefs"], entry["dispatches"], strict=True):
        assert row["target"] == sent["target"]
        held = (root / row["target"]).read_text(encoding="utf-8")
        assert f"brief: '#{row['section']}'" in held
        assert f"\n## {row['section'].title()}\n" in held

    root = written(tmp_path / "deferrals", DEFERRING)
    built = build(root, monkeypatch, DEFERRING_ENTRY)
    assert built.status == cli.SUCCESS, built.stderr
    (entry,) = plain(built.ledger())["bundles"]
    assert entry["deferrals"] == [
        {
            "target": "review.md",
            "source": "entry.md",
            "carries": [],
            "published": "[Review](../../review.md)",
        },
        {
            "target": "later.md#steps",
            "source": "entry.md",
            "carries": [],
            "published": "[↳ Steps](../../later.md#steps)",
        },
        {
            "target": "audit.md",
            "source": "guide.md",
            "carries": [],
            "published": '[Audit](../../audit.md "deep")',
        },
    ]
    text = built.published[entry["file"]].decode("utf-8")
    for row in entry["deferrals"]:
        assert row["published"] in text
        written_link = (root / row["source"]).read_text(encoding="utf-8")
        assert f"({row['target']}" in written_link
    assert "dispatches" not in entry

    root = written(tmp_path / "run", RUN)
    built = build(root, monkeypatch, RUN_ENTRY)
    entry = plain(built.ledger())["bundles"][0]
    assert entry["deferrals"] == [
        {
            "target": "recorded-review.md",
            "source": "entry.md",
            "carries": ["recorded"],
            "published": '[Review](../../recorded-review.md "recorded")',
        }
    ]
    assert entry["deferrals"][0]["published"] in built.published[entry["file"]].decode(
        "utf-8"
    )
    assert entry["dispatches"] == [
        {
            "target": "worker.md",
            "source": "entry.md",
            "title": "?, small",
            "level": "judgement",
            "model": "gpt-6.1-sol",
            "choices": [
                {
                    "alternative": picked,
                    "states": f"The requested component is {picked}.",
                    "bundle": f"worker-{picked}+small.bundle.md",
                }
                for picked in ("alpha", "beta")
            ],
        }
    ]


def used(one: cli.Bundled, first: cli.Bundled) -> list[tuple[Any, ...]]:
    """Each substitution row of a bundle, its origins as their documents and presets."""
    return [
        (
            row.key,
            row.substitute,
            row.kind,
            tuple((origin.document, origin.preset) for origin in row.origins),
            row.scope,
        )
        for row in substitutions(one, first)
    ]


def test_each_bundle_records_the_substitutions_it_used_with_their_scope(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = written(tmp_path, SCOPED)
    built = build(root, monkeypatch, SCOPED_ENTRY)
    assert built.status == cli.SUCCESS, built.stderr
    first, worker = built.bundles
    tool = ("tool.md", "fixture.md", "routing", (("entry.md", "shared"),), "run")
    notes = (
        "notes.md",
        "local.md",
        "routing",
        (("entry.md", "default"),),
        "document",
    )
    assert used(first, first) == [tool, notes]
    assert used(worker, first) == [tool]
    entry, dispatched = plain(built.ledger())["bundles"]
    assert entry["substitutions"] == [
        {
            "key": key,
            "substitute": substitute,
            "kind": kind,
            "declared": origins[0][0],
            "preset": origins[0][1],
            "scope": scope,
        }
        for key, substitute, kind, origins, scope in (tool, notes)
    ]
    assert dispatched["substitutions"] == entry["substitutions"][:1]

    root = written(tmp_path / "run", RUN)
    built = build(root, monkeypatch, RUN_ENTRY)
    first, alpha, beta = built.bundles
    assert used(first, first) == [
        (
            "review.md",
            "recorded-review.md",
            "stand-in",
            (("entry.md", "recorded"),),
            "run",
        )
    ]
    small = ("test.md", "small.md", "routing", (("worker.md", "small"),), "document")
    for one, picked in ((alpha, "alpha"), (beta, "beta")):
        assert used(one, first) == [
            (
                "component.md",
                f"{picked}.md",
                "routing",
                (("worker.md", picked),),
                "document",
            ),
            small,
        ]


def test_a_pair_two_references_use_is_one_row_and_an_unheld_pair_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = written(tmp_path, SCOPED)
    built = build(root, monkeypatch, SCOPED_ENTRY)
    assert built.status == cli.SUCCESS, built.stderr
    first, worker = built.bundles
    used = [one.key for one in substitutions(first, first)]
    assert used.count("notes.md") == 1
    assert "notes.md" not in [one.key for one in substitutions(worker, first)]
    unheld = replace(first, pairs={})
    with pytest.raises(Undeclared) as refused:
        substitutions(unheld, first)
    assert refused.value.bundle == first.name
    assert refused.value.served.pair == ("entry.md", ("notes.md", None))


IMPORTED = {
    "entry.md": "---\nprosiform:\n  default:\n    imports:\n"
    "      - {from: settings.yaml, presets: [models]}\n---\n"
    "# Run Review\n\nRun [⇉ Review Subject](worker.md).\n",
    "worker.md": "---\nprosiform:\n  default:\n    level: judgement\n    imports:\n"
    "      - {from: settings.yaml, presets: [strict]}\n---\n"
    "# Review Subject\n\nReview the [subject](subject.md) under the "
    "[rules](rules.md).\n",
    "settings.yaml": "models:\n  levels: {judgement: gpt-6.1-sol}\n"
    "strict:\n  subst: {pairs: [{rules.md: strict-rules.md}]}\n",
    "subject.md": "---\nprosiform: {}\n---\n# Subject\n\nThe subject under review.\n",
    "rules.md": "---\nprosiform: {}\n---\n# Rules\n\nThe ordinary rules.\n",
    "strict-rules.md": "---\nprosiform: {}\n---\n# Strict Rules\n\nThe strict rules.\n",
}
"""The frozen import control, flat: the entry imports levels, its worker a pair."""

TREES = [
    (IMPORTED, ("entry.md",)),
    (RUN, (RUN_ENTRY,)),
    (GROUPED, (GROUPED_ENTRY,)),
    (PICKED, PICKED_ARGUMENTS),
    (TWO_SOURCES, (TWO_SOURCES_ENTRY,)),
    (SCOPED, (SCOPED_ENTRY,)),
    (DEFERRING, (DEFERRING_ENTRY,)),
    (UNMAPPED_DEFAULT, ("entry.md",)),
    (PLACED, ("entry.md",)),
    (SECTION_BRIEF, ("entry.md",)),
]
"""Every tree this module builds, with the command line building it."""


@pytest.mark.parametrize(("files", "arguments"), TREES)
def test_each_ledger_reads_back_and_validates_against_the_schema(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    files: Mapping[str, str],
    arguments: tuple[str, ...],
) -> None:
    root = written(tmp_path, files)
    built = build(root, monkeypatch, *arguments)
    assert built.status == cli.SUCCESS, built.stderr
    ledger = built.ledger()
    read = YAML(typ="safe", pure=True).load(serialize(ledger))
    assert read == plain(ledger)
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator(schema).validate(read)
    held_in_order(ledger, schema, [])


@pytest.mark.parametrize(("files", "arguments"), TREES)
def test_one_build_writes_the_same_ledger_bytes_twice(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    files: Mapping[str, str],
    arguments: tuple[str, ...],
) -> None:
    root = written(tmp_path, files)
    first = build(root, monkeypatch, *arguments)
    second = build(root, monkeypatch, *arguments)
    assert first.status == second.status == cli.SUCCESS
    written_once = serialize(first.ledger())
    assert serialize(second.ledger()) == written_once
    reordered = dict(reversed(list(first.captured.items())))
    assert serialize(project(first.invocation, first.bundles, reordered)) == (
        written_once
    )


def schema_keys(schema: Mapping[str, Any]) -> list[str]:
    return list(schema.get("properties", {}))


def held_in_order(
    value: Any, schema: Mapping[str, Any], seen: list[str], where: str = ""
) -> None:
    """Each mapping's keys in the schema's order, and each string double-quoted."""
    if isinstance(value, CommentedMap):
        order = schema_keys(schema)
        if order:
            keys = list(value)
            assert keys == [key for key in order if key in value], where
        for key, held in value.items():
            inner = schema.get("properties", {}).get(key) or schema.get(
                "additionalProperties", {}
            )
            held_in_order(held, inner if isinstance(inner, dict) else {}, seen, key)
    elif isinstance(value, CommentedSeq):
        for held in value:
            held_in_order(held, schema.get("items", {}), seen, where)
    elif isinstance(value, str):
        assert isinstance(value, DoubleQuotedScalarString), where
        seen.append(value)
    else:
        assert isinstance(value, int), where


def test_keys_follow_the_schema_and_every_string_is_double_quoted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = written(tmp_path, GROUPED)
    built = build(root, monkeypatch, GROUPED_ENTRY)
    assert built.status == cli.SUCCESS, built.stderr
    ledger = built.ledger()
    seen: list[str] = []
    held_in_order(ledger, json.loads(SCHEMA.read_text(encoding="utf-8")), seen)
    assert "off" in seen
    text = serialize(ledger)
    assert 'selected: ["fast", "off"]' in text
    assert '\n  - name: "judgement"\n' in text
    read = YAML(typ="safe", pure=True).load(text)
    assert read["bundles"][0]["selected"] == ["fast", "off"]


def test_a_carried_source_the_run_never_captured_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = written(tmp_path, RUN)
    built = build(root, monkeypatch, RUN_ENTRY)
    assert built.status == cli.SUCCESS, built.stderr
    missing = {path: one for path, one in built.captured.items() if path != "beta.md"}
    with pytest.raises(Unrecorded) as refused:
        project(built.invocation, built.bundles, missing)
    assert (refused.value.path, refused.value.bundle) == (
        "beta.md",
        "worker-beta+small.bundle.md",
    )
    alone = [replace(built.bundles[0], captured={})]
    with pytest.raises(Unrecorded):
        project(built.invocation, alone, {})


def test_a_reference_percent_encodes_what_its_grammar_splits_on() -> None:
    assert reference("odd#name%.md") == "odd%23name%25.md"
    assert reference("odd#name.md", "first-rule") == "odd%23name.md#first-rule"


def invoked(root: Path, *arguments: str) -> tuple[int, str, str]:
    """One command line over `root`: its status, standard output and stderr."""
    stdout, stderr = StringIO(), StringIO()
    with chdir(root):
        status = cli.main(list(arguments), stdout, stderr)
    return status, stdout.getvalue(), stderr.getvalue()


def published_in(folder: Path) -> dict[str, bytes]:
    """Each file a run folder holds, by name."""
    return {path.name: path.read_bytes() for path in sorted(folder.iterdir())}


@pytest.mark.parametrize(
    ("levels", "shared"),
    [
        (("unmapped", "light", "light"), ("light", "small-model")),
        (("judgement", "light", None), None),
        (("judgement", "light", "light"), ("light", "small-model")),
        (("judgement", None, None), ("judgement", "big-model")),
    ],
    ids=["unmapped-default", "differing", "shared", "default"],
)
def test_a_picking_dispatch_writes_the_level_its_alternatives_share(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    levels: tuple[str, str | None, str | None],
    shared: tuple[str, str] | None,
) -> None:
    root = written(tmp_path, levelled(*levels))
    built = build(root, monkeypatch, "entry.md")
    assert built.status == cli.SUCCESS, built.stderr
    entry, *alternatives = plain(built.ledger())["bundles"]
    (row,) = entry["dispatches"]
    written_level = (row["level"], row["model"]) if "level" in row else None
    assert written_level == shared
    assert ("model" in row) == ("level" in row)
    text = built.published[entry["file"]].decode("utf-8")
    for one in alternatives:
        assert f"]({one['file']}) on {one['model']} " in text
    if shared is not None:
        assert all((one["level"], one["model"]) == shared for one in alternatives)


def test_a_ledger_leaves_a_run_over_an_unmapped_default_level_unchanged(
    tmp_path: Path,
) -> None:
    root = written(tmp_path, UNMAPPED_DEFAULT)
    without = invoked(root, "-o", "plain", "entry.md")
    ledgered = invoked(root, "--ledger", "-o", "ledgered", "entry.md")
    assert without[0] == cli.SUCCESS, without[2]
    assert ledgered == without
    held = published_in(root / "ledgered" / "entry.bundles")
    ledger = held.pop("ledger.yaml")
    held.pop("ledger.yaml.sha256")
    assert held == published_in(root / "plain" / "entry.bundles")

    checked = invoked(root, "-c", "entry.md")
    checked_ledger = invoked(root, "-c", "--ledger", "entry.md")
    assert checked[0] == checked_ledger[0] == cli.SUCCESS
    assert checked_ledger[2] == checked[2]
    assert checked_ledger[1].encode("utf-8") == ledger


def test_sources_stand_where_the_references_naming_them_are_written(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = written(tmp_path, PLACED)
    built = build(root, monkeypatch, "entry.md")
    assert built.status == cli.SUCCESS, built.stderr
    assert [one["path"] for one in plain(built.ledger())["sources"]] == [
        "entry.md",
        "a.md",
        "w.md",
        "b.md",
        "c.md",
    ]


ROUTED_COPIES = {
    "entry.md": (
        "---\nprosiform: {}\n---\n# Entry\n\n"
        '[↳ Steps](lib.md#steps "a")\n\n[↳ Steps](lib.md#steps "b")\n'
    ),
    "lib.md": (
        "---\nprosiform:\n  a:\n    subst:\n      pairs:\n        - w.md: x.md\n"
        "  b:\n    subst:\n      pairs:\n        - w.md: y.md\n"
        "---\n# Lib\n\n## Steps\n\nRun [⇉ Work](w.md).\n"
    ),
    "w.md": "# W\n\nAny.\n",
    "x.md": "---\nprosiform: {}\n---\n# X\n\nDo x.\n",
    "y.md": "---\nprosiform: {}\n---\n# Y\n\nDo y.\n",
}


def test_copies_of_one_dispatch_routed_apart_keep_their_targets_in_order(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = written(tmp_path, ROUTED_COPIES)
    built = build(root, monkeypatch, "entry.md")
    assert built.status == cli.SUCCESS, built.stderr
    ledger = plain(built.ledger())
    assert [one["path"] for one in ledger["sources"]] == [
        "entry.md",
        "lib.md",
        "x.md",
        "y.md",
    ]
    assert [one["target"] for one in ledger["bundles"][0]["dispatches"]] == [
        "x.md",
        "y.md",
    ]


def test_a_brief_row_names_the_dispatched_section(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = written(tmp_path, SECTION_BRIEF)
    built = build(root, monkeypatch, "entry.md")
    assert built.status == cli.SUCCESS, built.stderr
    entry, _work = plain(built.ledger())["bundles"]
    assert entry["briefs"] == [{"target": "task.md#work", "section": "brief"}]
    assert entry["briefs"][0]["target"] == entry["dispatches"][0]["target"]


# Imported settings and the declarations contributing them


def imported_ledger(
    root: Path, monkeypatch: pytest.MonkeyPatch, files: Mapping[str, str]
) -> dict[str, Any]:
    """The ledger of one import tree's run, held to the shipped schema."""
    built = build(written(root, files), monkeypatch, "entry.md")
    assert built.status == cli.SUCCESS, built.stderr
    ledger: dict[str, Any] = plain(built.ledger())
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator(schema).validate(ledger)
    held_in_order(built.ledger(), schema, [])
    return ledger


def test_an_imported_level_is_traced_to_the_declaration_contributing_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ledger = imported_ledger(tmp_path, monkeypatch, IMPORTED)
    assert ledger["levels"] == [
        {
            "name": "judgement",
            "model": "gpt-6.1-sol",
            "declared": "settings.yaml",
            "preset": "models",
            "imports": [{"document": "entry.md", "preset": "default"}],
        }
    ]


def test_an_imported_pair_is_traced_to_the_declaration_contributing_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ledger = imported_ledger(tmp_path, monkeypatch, IMPORTED)
    _entry, worker = ledger["bundles"]
    assert worker["substitutions"] == [
        {
            "key": "rules.md",
            "substitute": "strict-rules.md",
            "kind": "routing",
            "declared": "settings.yaml",
            "preset": "strict",
            "scope": "document",
            "imports": [{"document": "worker.md", "preset": "default"}],
        }
    ]


def test_a_target_read_for_its_presets_alone_is_a_metadata_source(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ledger = imported_ledger(tmp_path, monkeypatch, IMPORTED)
    uses = {row["path"]: row["use"] for row in ledger["sources"]}
    assert uses["settings.yaml"] == "metadata"
    assert uses["worker.md"] == uses["entry.md"] == "content"
    assert ledger["sources"][-1]["path"] == "settings.yaml"


def deferred_roles(root: Path) -> Path:
    """A later entry discovers an authored pick through a withheld page."""
    return written(
        root,
        {
            "entry.md": (
                "---\nprosiform: {}\n---\n# Entry\n\n"
                '[¬ Later](worker.md#start "?phase").\n'
            ),
            "worker.md": (
                "---\nprosiform:\n"
                "  Review: {imports: [{from: role.yaml, presets: [review]}]}\n"
                "  Audit: {imports: [{from: role.yaml, presets: [audit]}]}\n"
                "---\n# Worker\n\n## Start\n\n"
                "Read [the page](page.md), [phase](phase.md) and [detail](detail.md).\n"
                "\n## Notes\n\nNotes.\n"
            ),
            "page.md": (
                "---\nprosiform:\n"
                "  default:\n"
                "    imports: [{from: discovery.yaml, presets: [participates]}]\n"
                '---\n# Page\n\nFollow [the notes](worker.md#notes "Audit").\n'
            ),
            "role.yaml": (
                "review:\n  choice: {group: Phase, states: Review it.}\n"
                "  subst: {pairs: [{phase.md: picked.md}]}\n"
                "audit:\n  choice: {group: Detail, states: Audit it.}\n"
                "  subst: {pairs: [{detail.md: picked.md}]}\n"
            ),
            "discovery.yaml": "participates: {}\n",
            "phase.md": "---\nprosiform: {}\n---\n# Phase\n",
            "detail.md": "---\nprosiform: {}\n---\n# Detail\n",
            "picked.md": "---\nprosiform: {}\n---\n# Picked\n",
        },
    )


def test_discovery_only_yaml_is_captured_once_and_verified(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = deferred_roles(tmp_path)
    read = resolution.read
    reached = []

    def counting(*args: Any, **kwargs: Any) -> resolution.Target:
        target = read(*args, **kwargs)
        reached.append(target.capture.walk)
        return target

    monkeypatch.setattr(resolution, "read", counting)
    status, _, errors = invoked(root, "-o", "out", "--ledger", "entry.md")
    assert status == 0, errors
    assert reached == ["role.yaml", "discovery.yaml"]
    ledger = YAML(typ="safe").load((root / "out/entry.bundles/ledger.yaml").read_text())
    uses = {row["path"]: row["use"] for row in ledger["sources"]}
    assert uses["role.yaml"] == uses["discovery.yaml"] == "metadata"
    assert "page.md" not in uses
    status, _, errors = invoked(root, "--verify", "out/entry.bundles")
    assert status == 0, errors


def test_yaml_mutation_at_the_discovery_handoff_preserves_published_bundles(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = deferred_roles(tmp_path)
    command = ("-d", "json", "-o", "out", "--ledger", "entry.md")
    status, _, errors = invoked(root, *command)
    assert status == 0, errors
    folder = root / "out/entry.bundles"
    existing = published_in(folder)
    traverse = cli.traverse

    def editing(*args: Any, **kwargs: Any) -> Any:
        if kwargs.get("captured_entry") is not None:
            role = root / "role.yaml"
            role.write_text(role.read_text().replace("Review it.", "Inspect it."))
        return traverse(*args, **kwargs)

    monkeypatch.setattr(cli, "traverse", editing)
    status, _, errors = invoked(root, *command)
    assert status == 1, errors
    diagnostic = json.loads(errors)
    assert (diagnostic["code"], diagnostic["source"]) == (
        "E_SOURCE_CHANGED",
        "role.yaml",
    )
    assert diagnostic["chain"][-1] == "role.yaml"
    assert published_in(folder) == existing


def test_an_equal_local_and_imported_pair_is_one_row_ordered_by_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    files = {
        **IMPORTED,
        "worker.md": IMPORTED["worker.md"].replace(
            "    level: judgement\n",
            "    level: judgement\n    subst: {pairs: [{rules.md: strict-rules.md}]}\n",
        ),
    }
    ledger = imported_ledger(tmp_path, monkeypatch, files)
    _entry, worker = ledger["bundles"]
    assert worker["substitutions"] == [
        {
            "key": "rules.md",
            "substitute": "strict-rules.md",
            "kind": "routing",
            "declared": "settings.yaml",
            "preset": "strict",
            "scope": "document",
            "imports": [{"document": "worker.md", "preset": "default"}],
            "also": [{"declared": "worker.md", "preset": "default"}],
        }
    ]


def test_a_declaration_reached_along_two_chains_is_one_ledger_origin(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    files = {
        **IMPORTED,
        "worker.md": IMPORTED["worker.md"].replace(
            "      - {from: settings.yaml, presets: [strict]}\n",
            "      - {from: left.yaml, presets: [left]}\n"
            "      - {from: right.yaml, presets: [right]}\n",
        ),
        "left.yaml": "left:\n  imports: [{from: settings.yaml, presets: [strict]}]\n",
        "right.yaml": "right:\n  imports: [{from: settings.yaml, presets: [strict]}]\n",
    }
    ledger = imported_ledger(tmp_path, monkeypatch, files)
    _entry, worker = ledger["bundles"]
    [row] = worker["substitutions"]
    assert "also" not in row
    assert (row["declared"], row["preset"]) == ("settings.yaml", "strict")
    assert row["imports"] == [
        {"document": "worker.md", "preset": "default"},
        {"document": "left.yaml", "preset": "left"},
        {"document": "right.yaml", "preset": "right"},
    ]


def test_two_selected_receivers_importing_one_declaration_join_their_importers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    files = {
        **IMPORTED,
        "entry.md": IMPORTED["entry.md"].replace(
            "(worker.md)", '(worker.md "tight, loose")'
        ),
        "worker.md": "---\nprosiform:\n  default:\n    level: judgement\n"
        "  tight:\n    imports: [{from: settings.yaml, presets: [strict]}]\n"
        "  loose:\n    imports: [{from: settings.yaml, presets: [strict]}]\n---\n"
        "# Review Subject\n\nReview under the [rules](rules.md).\n",
    }
    ledger = imported_ledger(tmp_path, monkeypatch, files)
    _entry, worker = ledger["bundles"]
    [row] = worker["substitutions"]
    assert "also" not in row
    assert row["imports"] == [
        {"document": "worker.md", "preset": "tight"},
        {"document": "worker.md", "preset": "loose"},
    ]


def test_two_imports_stating_one_value_are_one_row_with_both_origins(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    files = {
        **IMPORTED,
        "worker.md": IMPORTED["worker.md"].replace(
            "      - {from: settings.yaml, presets: [strict]}\n",
            "      - {from: settings.yaml, presets: [strict]}\n"
            "      - {from: other.yaml, presets: [strict]}\n",
        ),
        "other.yaml": "strict:\n  subst: {pairs: [{./rules.md: ./strict-rules.md}]}\n",
    }
    ledger = imported_ledger(tmp_path, monkeypatch, files)
    _entry, worker = ledger["bundles"]
    [row] = worker["substitutions"]
    assert (row["declared"], row["preset"]) == ("other.yaml", "strict")
    assert row["also"] == [
        {
            "declared": "settings.yaml",
            "preset": "strict",
            "imports": [{"document": "worker.md", "preset": "default"}],
        }
    ]
