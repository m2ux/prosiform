"""Local resolver records, phase boundaries and diagnostic aggregation in process."""

from itertools import product

import pytest

from prosiform.choice_groups import (
    Group,
    Mode,
    SelectorRefusal,
    Unresolved,
    collect,
    group_identity,
    resolve,
)
from prosiform.diagnostics import Location
from prosiform.metadata import Membership, Preset, Subst
from prosiform.tags import read

CODEX = Preset("Codex", choice="Run Codex")
CLAUDE = Preset("Claude", choice="Run Claude")
FIXTURE = Preset("Fixture", choice="Use fixtures")
PRODUCTION = Preset("Production", choice="Use production")
ORDINARY = Preset("Small")
STUB = Preset("Offline", stub="Stand in for service")
DECLARATIONS = (
    (CODEX, "Harness"),
    (FIXTURE, "Profile"),
    (CLAUDE, " harness "),
    (PRODUCTION, "profile"),
    (ORDINARY, None),
    (STUB, None),
)
RELEVANT = frozenset({"harness", "profile"})
TARGET = "workflow.md#selected"


def test_each_complete_pair_retains_its_declared_presets_and_group_origins() -> None:
    for harness, profile in product((CODEX, CLAUDE), (FIXTURE, PRODUCTION)):
        result = resolve(
            DECLARATIONS,
            read(f"{profile.name},{harness.name}, small,offline,unknown"),
            RELEVANT,
            target=TARGET,
        )
        assert set(result.presets) == {harness, profile, ORDINARY, STUB}
        assert [one.group.name for one in result.groups] == ["harness", "profile"]
        assert [one.selected for one in result.groups] == [harness, profile]
        assert all(one.origin == "title" and one.relevant for one in result.groups)
        assert not any(one.requested for one in result.groups)


@pytest.mark.parametrize(
    ("title", "picks"),
    [
        ("?harness,?profile", ("Codex", "Fixture")),
        ("?profile,?harness", ("Fixture", "Codex")),
        ("?", ("Codex", "Fixture")),
        (" ?HARNESS , ?profile, ?harness", (" CODEX ", "fixture")),
        ("?,?profile", ("Codex", "Fixture")),
    ],
)
def test_requests_return_the_same_effective_presets_and_pick_origins(
    title: str, picks: tuple[str, ...]
) -> None:
    result = resolve(DECLARATIONS, read(title), RELEVANT, picks=picks, target=TARGET)
    assert result.presets == (CODEX, FIXTURE)
    assert [one.selected for one in result.groups] == [CODEX, FIXTURE]
    assert all(one.origin == "pick" and one.requested for one in result.groups)


@pytest.mark.parametrize("selector", ["?profile", "?"])
def test_a_bare_request_excludes_the_fixed_group(selector: str) -> None:
    result = resolve(
        DECLARATIONS,
        read("codex," + selector),
        RELEVANT,
        picks=("production",),
        target=TARGET,
    )
    harness, profile = result.groups
    assert harness.selected is CODEX and harness.origin == "title"
    assert not harness.requested
    assert profile.selected is PRODUCTION and profile.origin == "pick"
    assert profile.requested


def test_unused_groups_retain_their_facts_without_requiring_members() -> None:
    result = resolve(DECLARATIONS, read("codex"), frozenset(), target=TARGET)
    harness, profile = result.groups
    assert result.presets == (CODEX,)
    assert harness.selected is CODEX and not harness.relevant
    assert profile.selected is None and profile.origin is None
    assert not profile.relevant and not profile.requested


def test_ordinary_presets_and_stubs_are_additive_without_supplying_a_choice() -> None:
    assert collect(((ORDINARY, "harness"), (STUB, "harness"))) == ()
    with pytest.raises(Unresolved) as caught:
        resolve(DECLARATIONS, read("small, offline, fixture"), RELEVANT, target=TARGET)
    assert caught.value.diagnostic.code == "E_ALTERNATIVE_UNRESOLVED"
    assert "group 'harness'" in caught.value.diagnostic.message
    assert "group 'profile'" not in caught.value.diagnostic.message


def test_returned_presets_retain_ordinary_and_stub_key_matching() -> None:
    ordinary = Preset(" ordinary ")
    stub = Preset(" stub ", stub="Stand in")
    alternative = Preset(" Codex ", choice="Run Codex")
    result = resolve(
        ((ordinary, None), (stub, None), (alternative, "harness")),
        read("ordinary, stub, codex"),
        frozenset({"harness"}),
        target=TARGET,
    )
    assert result.presets == (alternative,)
    assert result.groups[0].selected is alternative


def test_unnamed_group_has_no_textual_alias_and_can_coexist_with_named_unnamed() -> (
    None
):
    declarations = ((CODEX, None), (CLAUDE, None), (FIXTURE, "unnamed"))
    result = resolve(
        declarations,
        read("?"),
        frozenset({None, "unnamed"}),
        picks=("Codex", "Fixture"),
        target=TARGET,
    )
    assert [one.group.name for one in result.groups] == [None, "unnamed"]
    assert [one.selected for one in result.groups] == [CODEX, FIXTURE]
    with pytest.raises(Unresolved) as caught:
        resolve(
            declarations,
            read("?unnamed"),
            frozenset({None, "unnamed"}),
            picks=("Fixture",),
            target=TARGET,
        )
    assert "missing alternative for choice group" in caught.value.diagnostic.message
    assert "group 'unnamed'" not in caught.value.diagnostic.message


@pytest.mark.parametrize(
    "name",
    [
        "harness/profile",
        "harness#x",
        "harness:profile",
        r"harness\profile",
        "test profile",
        "test-profile",
        "Straße",
    ],
)
def test_complete_group_names_retain_literal_punctuation_and_unicode_identity(
    name: str,
) -> None:
    result = resolve(
        ((CODEX, name),),
        read("?" + name.upper()),
        frozenset({name.casefold()}),
        picks=("Codex",),
        target=TARGET,
    )
    assert result.groups[0].group == Group(name.casefold(), (CODEX,))


def test_group_identity_trims_unicode_spaces_and_preserves_internal_spacing() -> None:
    assert group_identity("\u2003Harness\u00a0") == "harness"
    assert group_identity("test\u00a0profile") == "test\u00a0profile"
    assert group_identity("test  profile") == "test  profile"


def test_distinct_complete_names_and_local_documents_do_not_share_membership() -> None:
    result = resolve(
        ((CODEX, "test profile"), (FIXTURE, "test-profile")),
        read("codex,?test-profile"),
        frozenset({"test profile", "test-profile"}),
        picks=("fixture",),
        target=TARGET,
    )
    assert [one.requested for one in result.groups] == [False, True]
    with pytest.raises(Unresolved) as caught:
        resolve(
            ((CLAUDE, "harness"),),
            read("codex"),
            frozenset({"harness"}),
            target="other.md",
        )
    assert "Claude" in caught.value.diagnostic.message
    assert caught.value.diagnostic.resolved == "other.md"


@pytest.mark.parametrize(
    "name",
    [
        "",
        " ",
        "line\nbreak",
        "line\tbreak",
        "a\x00b",
        "a\x7fb",
        "a\u2028b",
        "a,b",
        "a?b",
        "a↳b",
        "a⇉b",
        "a⫽b",
        "a¬b",
    ],
)
def test_invalid_group_identities_are_returned_to_the_metadata_boundary(
    name: str,
) -> None:
    with pytest.raises(ValueError, match="invalid choice group identifier"):
        group_identity(name)


@pytest.mark.parametrize(
    ("title", "relevant", "reason"),
    [
        ("?missing", RELEVANT, "unknown choice group 'missing'"),
        ("?har", RELEVANT, "unknown choice group 'har'"),
        ("?harness/profile", RELEVANT, "unknown choice group 'harness/profile'"),
        ("?profile", frozenset({"harness"}), "irrelevant group 'profile'"),
        ("codex,?harness", RELEVANT, "fixed by Codex"),
        ("codex,fixture,?", RELEVANT, "no unresolved relevant"),
        ("?", frozenset(), "no unresolved relevant"),
        ("? harness", RELEVANT, "malformed selector"),
        ("??harness", RELEVANT, "malformed selector"),
        ("?harness⇉", RELEVANT, "malformed selector"),
    ],
)
def test_selector_failures_name_the_target_and_writing_location(
    title: str, relevant: frozenset[str | None], reason: str
) -> None:
    location = Location("entry.md", 7, 3)
    modes: tuple[Mode, ...] = ("entry", "defer", "dispatch")
    for mode in modes:
        with pytest.raises(Unresolved) as caught:
            resolve(
                DECLARATIONS,
                read(title),
                relevant,
                mode=mode,
                target=TARGET,
                location=location,
            )
        failure = caught.value
        assert reason in failure.diagnostic.message
        assert failure.diagnostic.resolved == TARGET
        assert failure.diagnostic.location == location
        assert failure.status == (2 if mode == "entry" else 1)
        assert failure.diagnostic.code == (
            "E_INVALID_USAGE" if mode == "entry" else "E_UNSUPPORTED_CONSTRUCT"
        )


@pytest.mark.parametrize(
    ("title", "picks", "reason"),
    [
        ("?", ("missing",), "invalid pick 'missing'"),
        ("?", ("Small",), "invalid pick 'Small'"),
        ("?", ("Offline",), "invalid pick 'Offline'"),
        ("?", ("Codex, Fixture",), "invalid pick 'Codex, Fixture'"),
        ("?", ("Codex", "Claude"), "duplicate pick 'Claude'"),
        ("?", ("Codex", "Codex"), "duplicate pick 'Codex'"),
        ("codex,?profile", ("Claude",), "is not requested"),
        ("codex,fixture", ("Codex",), "is not requested"),
        ("?harness", ("Fixture",), "is not requested"),
    ],
)
def test_wrong_picks_preempt_missing_group_reports(
    title: str, picks: tuple[str, ...], reason: str
) -> None:
    with pytest.raises(Unresolved) as caught:
        resolve(DECLARATIONS, read(title), RELEVANT, picks=picks, target=TARGET)
    assert caught.value.diagnostic.code == "E_INVALID_USAGE"
    assert reason in caught.value.diagnostic.message
    assert "missing alternative" not in caught.value.diagnostic.message


def test_selector_phase_sorts_raw_tokens_and_suppresses_pick_phase() -> None:
    with pytest.raises(Unresolved) as caught:
        resolve(
            DECLARATIONS,
            read("codex,?harness,??z,? missing"),
            RELEVANT,
            picks=("bad",),
            target=TARGET,
        )
    assert "malformed selector '? missing'" == caught.value.diagnostic.message
    with pytest.raises(Unresolved) as caught:
        resolve(
            DECLARATIONS,
            read("?"),
            RELEVANT,
            picks=("z-invalid", "a-invalid"),
            target=TARGET,
        )
    assert "'z-invalid'" in caught.value.diagnostic.message


@pytest.mark.parametrize(
    ("title", "relevant", "token", "reason"),
    [
        ("? harness", RELEVANT, "? harness", "malformed"),
        ("?missing", RELEVANT, "?missing", "unknown"),
        ("?profile", frozenset({"harness"}), "?profile", "irrelevant"),
        ("codex,?harness", RELEVANT, "?harness", "fixed"),
        ("codex,fixture,?", RELEVANT, "?", "exhausted"),
    ],
)
def test_selector_refusal_returns_its_token_and_reason(
    title: str, relevant: frozenset[str | None], token: str, reason: str
) -> None:
    with pytest.raises(SelectorRefusal) as caught:
        resolve(DECLARATIONS, read(title), relevant, target=TARGET)
    assert caught.value.token == token
    assert caught.value.reason == reason
    assert caught.value.diagnostic.code == "E_INVALID_USAGE"


def test_missing_groups_follow_declaration_order_with_own_remedies() -> None:
    with pytest.raises(Unresolved) as caught:
        resolve(DECLARATIONS, read("?harness"), RELEVANT, target=TARGET)
    diagnostic = caught.value.diagnostic
    assert diagnostic.code == "E_ALTERNATIVE_UNRESOLVED"
    assert diagnostic.source == TARGET
    assert diagnostic.message.index("harness") < diagnostic.message.index("profile")
    assert diagnostic.remedy is not None
    harness, profile = diagnostic.remedy.splitlines()
    assert "--pick" in harness and "harness" in harness
    assert "in the title" in profile and "profile" in profile
    assert "Codex: Run Codex; Claude: Run Claude" in diagnostic.message
    assert "Fixture: Use fixtures; Production: Use production" in diagnostic.message


def test_conflicts_aggregate_even_for_irrelevant_groups() -> None:
    with pytest.raises(Unresolved) as caught:
        resolve(
            DECLARATIONS,
            read("codex,claude,fixture,production"),
            frozenset(),
            target=TARGET,
        )
    assert caught.value.diagnostic.code == "E_ALTERNATIVE_UNRESOLVED"
    assert len(caught.value.diagnostic.message.splitlines()) == 2
    assert caught.value.diagnostic.message.index(
        "harness"
    ) < caught.value.diagnostic.message.index("profile")


def test_preset_union_remains_after_cardinality_at_the_caller_boundary() -> None:
    coordinate = Location("workflow.md", 1, 1)
    first = Preset(
        "One",
        choice="First",
        membership=Membership("One", "a", 1, coordinate, coordinate),
        substs=(Subst("key.md", "one.md", coordinate),),
    )
    second = Preset(
        "Two",
        choice="Second",
        membership=Membership("Two", "b", 2, coordinate, coordinate),
        substs=(Subst("key.md", "two.md", coordinate),),
    )
    with pytest.raises(Unresolved) as caught:
        resolve(
            ((first, "axis"), (second, "axis")),
            read("one,two"),
            frozenset({"axis"}),
            target=TARGET,
        )
    assert caught.value.diagnostic.code == "E_ALTERNATIVE_UNRESOLVED"
    result = resolve(
        ((first, "a"), (second, "b")),
        read("one,two"),
        frozenset({"a", "b"}),
        target=TARGET,
    )
    assert result.presets == (first, second)


def test_deferred_groups_stay_open_and_dispatch_has_one_open_axis() -> None:
    deferred = resolve(DECLARATIONS, read("?"), RELEVANT, mode="defer", target=TARGET)
    assert deferred.presets == ()
    assert all(one.requested and one.selected is None for one in deferred.groups)
    dispatched = resolve(
        DECLARATIONS, read("codex,small,?"), RELEVANT, mode="dispatch", target=TARGET
    )
    assert dispatched.presets == (CODEX, ORDINARY)
    assert [one.requested for one in dispatched.groups] == [False, True]
    with pytest.raises(Unresolved) as caught:
        resolve(DECLARATIONS, read("?"), RELEVANT, mode="dispatch", target=TARGET)
    assert caught.value.diagnostic.code == "E_ALTERNATIVE_UNRESOLVED"
    assert len(caught.value.diagnostic.message.splitlines()) == 2
    assert caught.value.diagnostic.remedy is not None
    assert len(caught.value.diagnostic.remedy.splitlines()) == 2


def test_dispatch_open_axis_does_not_cover_an_unrequested_missing_axis() -> None:
    with pytest.raises(Unresolved) as caught:
        resolve(
            DECLARATIONS, read("?profile"), RELEVANT, mode="dispatch", target=TARGET
        )
    assert "missing alternative for group 'harness'" in caught.value.diagnostic.message
    assert "group 'profile'" not in caught.value.diagnostic.message


def test_layout_relevance_and_entry_map_context_are_supplied_by_the_caller() -> None:
    carried = resolve(
        ((CODEX, "layout"),),
        read("?"),
        frozenset({"layout"}),
        mode="defer",
        target=TARGET,
    )
    composed = resolve(((CODEX, "layout"),), read(""), frozenset(), target=TARGET)
    assert carried.groups[0].relevant and carried.groups[0].requested
    assert not composed.groups[0].relevant and composed.groups[0].selected is None


def test_title_repetitions_and_effective_preset_spelling_have_no_request_order() -> (
    None
):
    result = resolve(
        DECLARATIONS,
        read("fixture, Codex, CODEX, unknown,default"),
        RELEVANT,
        target=TARGET,
    )
    assert [one.name for one in result.presets] == ["Codex", "Fixture"]
    with pytest.raises(Unresolved) as caught:
        resolve(
            ((CODEX, "harness"),),
            read("?unnamed"),
            frozenset({"harness"}),
            target=TARGET,
        )
    assert "unknown choice group 'unnamed'" in caught.value.diagnostic.message
