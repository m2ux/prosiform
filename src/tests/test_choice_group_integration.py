"""In-process choice origins, resolution transport and group remedies."""

import argparse
import shutil
import tomllib
from dataclasses import replace
from pathlib import Path

import pytest

from prosiform import cli
from prosiform.choice_groups import Mode as ChoiceMode
from prosiform.choice_groups import SelectorRefusal
from prosiform.closure import Declarations, Reference, Substitution
from prosiform.limits import EXPANSION_DEPTH, NESTING, Crossed, in_force
from prosiform.profile import parse

FIXTURES = Path(__file__).resolve().parents[2] / "fixtures" / "choice-groups"


def invocation(identity: str) -> tuple[Path, argparse.Namespace, list[Reference]]:
    fixture = FIXTURES / identity
    manifest = tomllib.loads((fixture / "manifest.toml").read_text())
    options = cli.parser().parse_args(manifest["invocation"]["arguments"])
    references = cli.entered([cli.entry(options.entry, options.pick)])
    return fixture / manifest["invocation"]["cwd"], options, references


def built(identity: str) -> cli.Bundled:
    root, options, references = invocation(identity)
    return cli.bundle_one(
        root, references, options, Substitution(), run=cli.run_names(references[0])
    )


def test_entry_facts_preserve_pick_origins_after_tags_are_bound() -> None:
    bundle = built("an-entry-names-one-pick-for-each-open-group")
    scope = next(one for one in bundle.choices if one.path == "workflow.md")
    assert scope.grouped
    assert len(scope.references) == 1
    assert scope.references[0].entry_picks == ()
    assert not any(tag.startswith("?") for tag in scope.references[0].tags)
    assert [one.group.name for one in scope.resolution.groups] == ["harness", "profile"]
    assert all(one.origin == "pick" for one in scope.resolution.groups)
    assert all(one.requested for one in scope.resolution.groups)
    assert scope.references[0].choices is not None
    assert all(one.requested for one in scope.references[0].choices.groups)


def test_fixed_and_picked_origins_remain_distinct_in_the_returned_scope() -> None:
    bundle = built("a-fixed-harness-entry-requests-a-named-profile")
    scope = next(one for one in bundle.choices if one.path == "workflow.md")
    harness, profile = scope.resolution.groups
    assert harness.selected is not None and harness.selected.name == "Codex"
    assert harness.origin == "title"
    assert profile.selected is not None and profile.selected.name == "Production"
    assert profile.origin == "pick"


def test_composed_scope_facts_retain_each_fragment_and_authored_tag_set() -> None:
    bundle = built("two-composed-copies-have-independent-groups")
    scopes = [one for one in bundle.choices if one.path == "workflow.md"]
    assert len(scopes) == 2
    assert all(not one.grouped for one in scopes)
    assert (
        len(
            {
                (reference.fragment, reference.tags)
                for scope in scopes
                for reference in scope.references
            }
        )
        == 2
    )
    assert {
        frozenset(preset.name for preset in scope.resolution.presets)
        for scope in scopes
    } == {frozenset({"Codex", "Fixture"}), frozenset({"Claude", "Production"})}


def test_dispatch_transport_captures_the_validated_group_at_its_exact_request() -> None:
    root, _, references = invocation("a-named-dispatch-keeps-one-group-open")
    sources, _, _, _, _, hops, _ = cli.traverse(root, references, in_force({}))
    conversion = sources["workflow.md"].conversion
    assert len(conversion.choice_selections) == 1
    fragment, tags, resolution = conversion.choice_selections[0]
    assert fragment is None
    assert tags == {"fixture", "?harness"}
    assert [one.group.name for one in resolution.groups if one.requested] == ["harness"]
    assert resolution.presets[0].name == "Fixture"
    assert hops[0].target.tags == tags


def test_deferral_later_entry_context_does_not_overwrite_dispatch_transport() -> None:
    root, _, references = invocation(
        "a-deferral-keeps-later-entry-relevance-beside-a-current-stub"
    )
    sources, _, _, _, _, _, _ = cli.traverse(
        root, references, in_force({}), run=cli.run_names(references[0])
    )
    [(_, tags, resolution)] = sources["workflow.md"].conversion.choice_selections
    assert tags == frozenset()
    assert all(not one.relevant for one in resolution.groups)


def test_actual_dispatch_refusal_preserves_one_accepted_remedy_per_open_group() -> None:
    with pytest.raises(cli.Failure) as caught:
        built("a-dispatch-leaving-two-groups-open-is-refused")
    failure = caught.value
    assert failure.status == 2
    assert failure.diagnostic.code == "E_ALTERNATIVE_UNRESOLVED"
    assert failure.diagnostic.remedy is not None
    harness, profile = failure.diagnostic.remedy.splitlines()
    assert "group 'harness'" in harness and "Fix an alternative" in harness
    assert "group 'profile'" in profile and "Fix an alternative" in profile
    assert "one group left open" in harness and "one group left open" in profile


def test_cli_bridge_retains_the_typed_selector_refusal_record() -> None:
    with pytest.raises(cli.ChoiceFailure) as caught:
        built("an-unknown-selector-group-is-refused")
    failure = caught.value
    assert isinstance(failure.refused, SelectorRefusal)
    assert failure.refused.token == "?missing"
    assert failure.refused.reason == "unknown"
    assert failure.status == 2
    assert failure.diagnostic.code == "E_INVALID_USAGE"


def test_future_resource_crossing_retains_only_the_deferred_known_context() -> None:
    root, _, references = invocation(
        "a-named-entry-request-honours-raised-resource-budgets"
    )
    reference = replace(references[0], tags=frozenset(), entry_picks=())
    limits = in_force({EXPANSION_DEPTH: 2})
    opened = cli.read_document(root, reference, limits)
    tokens = parse(opened.source.text, limits.of(NESTING))
    declarations = Declarations(lambda found: cli.probe(root, found, limits))
    context = cli.choice_context(
        root,
        opened.source,
        tokens,
        opened.capture,
        reference,
        declarations,
        Substitution(),
        frozenset(),
        limits,
        "defer",
    )
    assert context.references[0] == reference and context.pending is None
    with pytest.raises(cli.ChoiceFailure):
        cli.local_choices(
            reference.path,
            opened.source.conversion,
            tokens,
            context.references,
            [reference],
            mode="defer",
        )
    modes: tuple[ChoiceMode, ...] = ("entry", "dispatch")
    for mode in modes:
        with pytest.raises(Crossed):
            cli.choice_context(
                root,
                opened.source,
                tokens,
                opened.capture,
                reference,
                declarations,
                Substitution(),
                frozenset(),
                limits,
                mode,
            )


def test_deferred_discovery_preserves_captured_target_integrity(tmp_path: Path) -> None:
    original, _, references = invocation(
        "a-named-entry-request-honours-raised-resource-budgets"
    )
    root = tmp_path / "source"
    shutil.copytree(original, root)
    reference = replace(references[0], tags=frozenset(), entry_picks=())
    limits = in_force({})
    opened = cli.read_document(root, reference, limits)
    tokens = parse(opened.source.text, limits.of(NESTING))
    path = root / reference.path
    replacement = root / "changed.md"
    replacement.write_bytes(path.read_bytes())
    replacement.replace(path)
    with pytest.raises(cli.CaptureFailure) as caught:
        cli.choice_context(
            root,
            opened.source,
            tokens,
            opened.capture,
            reference,
            Declarations(lambda found: cli.probe(root, found, limits)),
            Substitution(),
            frozenset(),
            limits,
            "defer",
        )
    assert caught.value.diagnostic.code == "E_SOURCE_CHANGED"
