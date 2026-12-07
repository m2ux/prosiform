"""Resolve one document's local choices before its selected presets are unioned.

Callers supply decoded presets and relevance for one carried selection or
composed copy. `resolve` returns selection facts without loading sources,
combining preset settings, or publishing dispatches.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING, Literal

from prosiform.diagnostics import (
    CHOICE_REQUIRED,
    ERROR,
    INFO,
    PICKS_REQUIRED,
    Diagnostic,
    Location,
    PresetListing,
)
from prosiform.marks import OPERATORS
from prosiform.tags import single_line

if TYPE_CHECKING:
    from prosiform.metadata import Preset

type Mode = Literal["entry", "defer", "dispatch"]
type SelectorReason = Literal[
    "malformed", "unknown", "irrelevant", "fixed", "exhausted"
]


@dataclass(frozen=True)
class Group:
    """A normalized local `name`, or None, and declaration-ordered alternatives."""

    name: str | None
    alternatives: tuple[Preset, ...]


@dataclass(frozen=True)
class Selection:
    """One group's selected member and its local resolution facts.

    `group` holds the declaration, `selected` its member or None, `origin`
    identifies a title selection or entry pick, and `relevant` and `requested`
    record the supplied content relevance and resolved selector request.
    """

    group: Group
    selected: Preset | None
    origin: Literal["title", "pick"] | None
    relevant: bool
    requested: bool


@dataclass(frozen=True)
class Resolution:
    """Declaration-ordered effective `presets` and per-group `groups` facts."""

    presets: tuple[Preset, ...]
    groups: tuple[Selection, ...]


class Unresolved(Exception):
    """A resolution refusal carrying its `diagnostic` and process `status`."""

    def __init__(self, diagnostic: Diagnostic, status: int) -> None:
        super().__init__(diagnostic.message)
        self.diagnostic = diagnostic
        self.status = status


class SelectorRefusal(Unresolved):
    """A selector's normalized raw `token` and classified `reason` for refusal."""

    def __init__(
        self,
        diagnostic: Diagnostic,
        status: int,
        token: str,
        reason: SelectorReason,
    ) -> None:
        super().__init__(diagnostic, status)
        self.token = token
        self.reason = reason


def group_identity(name: str) -> str:
    """Normalize a complete printable group identifier or raise ValueError.

    `tags.single_line` owns printable single-line name validation.
    Surrounding whitespace is trimmed and Unicode case is folded. Internal
    whitespace and punctuation retain their meaning. Commas, question marks
    and operator marks are forbidden in the written name.
    """
    if not single_line(name) or any(char in name for char in (",", "?", *OPERATORS)):
        raise ValueError(f"invalid choice group identifier {name!r}")
    return name.strip().casefold()


def collect(declarations: Iterable[tuple[Preset, str | None]]) -> tuple[Group, ...]:
    """Collect choices under `group_identity` in first-alternative order.

    Ordinary presets and stubs supply no group. The caller supplies declarations
    validated by `metadata.decode`, which owns alternative-name validity and
    uniqueness at their physical locations.
    """
    found: dict[str | None, list[Preset]] = {}
    for preset, name in declarations:
        if preset.choice is None:
            continue
        normalized = None if name is None else group_identity(name)
        found.setdefault(normalized, []).append(preset)
    return tuple(Group(name, tuple(members)) for name, members in found.items())


def available(
    declarations: Sequence[tuple[Preset, str | None]],
) -> PresetListing:
    """The names and authored descriptions in each populated preset category."""
    listing: PresetListing = {}
    if groups := collect(declarations):
        listing["groups"] = [
            {
                "name": group.name,
                "alternatives": [
                    {"name": one.name, "choice": one.choice}
                    for one in group.alternatives
                ],
            }
            for group in groups
        ]
    presets = [
        one.name
        for one, _ in declarations
        if one.name != "default" and one.choice is None and one.stub is None
    ]
    if presets:
        listing["presets"] = presets
    stubs = [
        {"name": one.name, "stub": one.stub}
        for one, _ in declarations
        if one.stub is not None
    ]
    if stubs:
        listing["stubs"] = stubs
    return listing


def _label(group: Group) -> str:
    """Name a group and list its alternatives with their choice lines."""
    title = "choice group" if group.name is None else f"group {group.name!r}"
    members = "; ".join(f"{one.name}: {one.choice}" for one in group.alternatives)
    return f"{title} ({members})"


def _refused(
    target: str,
    location: Location | None,
    code: str,
    message: str,
    remedy: str,
) -> Unresolved:
    """Attach the target and writing coordinate to one local refusal."""
    return Unresolved(
        Diagnostic(
            ERROR,
            message,
            code,
            resolved=target,
            source=target if code == "E_ALTERNATIVE_UNRESOLVED" else None,
            remedy=remedy,
            location=location,
        ),
        1 if code == "E_UNSUPPORTED_CONSTRUCT" else 2,
    )


def _requests(
    groups: tuple[Group, ...],
    tags: frozenset[str],
    relevant: frozenset[str | None],
    fixed: dict[str | None, tuple[Preset, ...]],
    mode: Mode,
    target: str,
    location: Location | None,
) -> frozenset[str | None]:
    """Validate selectors in lexical normalized raw-token order.

    A named selector names one declared, relevant, unfixed group without
    whitespace after its question mark. Bare ? requests all remaining relevant
    groups and fails when there are none. Equivalent requests union by group.
    """
    available = {group.name: group for group in groups}
    unresolved = relevant - {name for name, members in fixed.items() if members}
    requested: set[str | None] = set()
    code = "E_INVALID_USAGE" if mode == "entry" else "E_UNSUPPORTED_CONSTRUCT"
    for token in sorted(tag for tag in tags if tag.startswith("?")):
        problem = ""
        reason: SelectorReason = "malformed"
        remedy = "Name a declared relevant unfixed group with ? followed by its name."
        if token == "?":
            if unresolved:
                requested.update(unresolved)
                continue
            problem = "bare ? has no unresolved relevant choice group"
            reason = "exhausted"
            remedy = "Remove the exhausted bare request."
        else:
            try:
                name = group_identity(token[1:])
                if token[1:] != token[1:].lstrip():
                    raise ValueError("whitespace after selector")
            except ValueError:
                problem = f"malformed selector {token!r}"
            else:
                group = available.get(name)
                if group is None:
                    reason = "unknown"
                    problem = f"unknown choice group {name!r} in selector {token!r}"
                    if groups:
                        remedy += " Available: " + "; ".join(map(_label, groups))
                elif name not in relevant:
                    reason = "irrelevant"
                    problem = f"selector {token!r} names irrelevant {_label(group)}"
                    remedy = "Remove this request or select content this group affects."
                elif fixed[name]:
                    reason = "fixed"
                    members = ", ".join(one.name for one in fixed[name])
                    problem = (
                        f"selector {token!r} names {_label(group)} fixed by {members}"
                    )
                    remedy = "Remove the request or its fixed alternative."
                else:
                    requested.add(name)
                    continue
        refusal = _refused(target, location, code, problem, remedy)
        raise SelectorRefusal(refusal.diagnostic, refusal.status, token, reason)
    return frozenset(requested)


def _picks(
    groups: tuple[Group, ...],
    requested: frozenset[str | None],
    values: Sequence[str],
    mode: Mode,
    target: str,
    location: Location | None,
) -> dict[str | None, Preset]:
    """Validate entry picks in command-line order before counting groups.

    Each value is one complete alternative name of a requested group. One
    occurrence answers each group; repeated values are duplicate answers too.
    """
    alternatives = {
        one.name.strip().casefold(): (group, one)
        for group in groups
        for one in group.alternatives
    }
    chosen: dict[str | None, Preset] = {}
    for value in values:
        member = alternatives.get(value.strip().casefold())
        if mode != "entry" or member is None:
            problem = (
                f"invalid pick {value!r}: name one alternative of a requested group"
            )
        else:
            group, one = member
            if group.name not in requested:
                problem = f"invalid pick {value!r}: {_label(group)} is not requested"
            elif group.name in chosen:
                problem = f"duplicate pick {value!r} for {_label(group)}"
            else:
                chosen[group.name] = one
                continue
        remedy = "Give one --pick naming an alternative for each requested group only."
        if requested:
            remedy += " Requested: " + "; ".join(
                _label(group) for group in groups if group.name in requested
            )
        raise _refused(target, location, "E_INVALID_USAGE", problem, remedy)
    return chosen


def resolve(
    declarations: Sequence[tuple[Preset, str | None]],
    tags: frozenset[str],
    relevant: frozenset[str | None],
    *,
    target: str,
    mode: Mode = "entry",
    picks: Sequence[str] = (),
    location: Location | None = None,
) -> Resolution:
    """Resolve local choices for one selection using `collect` declarations.

    The caller supplies metadata-valid presets, normalized relevant identities,
    and title tokens normalized by `tags.read`. It owns operator admission,
    selected-content relevance under the appropriate entry map, and subsequent
    preset-union checks. Each carried document uses its references' union;
    each composed copy or dispatch child has its own call.

    `_requests` runs before `_picks`, then cardinality and dispatch limits run
    together. Every relevant group needs one member, or an open request in
    defer/dispatch mode. Multiple members fail even for irrelevant groups.
    Dispatch permits one open group. An entry whose only choice issue is
    unanswered requests supplies its available presets and the groups needing
    a pick. Group failures aggregate in first-alternative order. Returned
    presets retain declaration spelling and order.
    """
    groups = collect(declarations)
    fixed = {
        group.name: tuple(
            one for one in group.alternatives if one.name.strip().casefold() in tags
        )
        for group in groups
    }
    requested = _requests(groups, tags, relevant, fixed, mode, target, location)
    chosen = _picks(groups, requested, picks, mode, target, location)
    problems: list[str] = []
    remedies: list[str] = []
    missing: list[str | None] = []
    selections: list[Selection] = []
    for group in groups:
        members = fixed[group.name]
        picked = chosen.get(group.name)
        selected = picked if picked is not None else members[0] if members else None
        open_group = group.name in requested and picked is None
        label = _label(group)
        if len(members) > 1:
            problems.append(f"several alternatives selected in {label}")
            remedies.append(f"Select exactly one alternative in {label} in the title.")
        elif selected is None and group.name in relevant:
            if not open_group or mode == "entry":
                if open_group:
                    missing.append(group.name)
                problems.append(f"missing alternative for {label}")
                where = "with one --pick" if open_group else "in the title"
                remedies.append(f"Select one alternative for {label} {where}.")
            elif mode == "dispatch" and len(requested) > 1:
                problems.append(f"dispatch leaves {label} open")
                remedies.append(
                    f"Fix an alternative of {label} beside the selector, "
                    "except for the one group left open."
                )
        selections.append(
            Selection(
                group,
                selected,
                "pick" if picked is not None else "title" if members else None,
                group.name in relevant,
                group.name in requested,
            )
        )
    if missing and len(missing) == len(problems):
        raise Unresolved(
            Diagnostic(
                INFO,
                "Give one --pick per required group.",
                CHOICE_REQUIRED,
                source=target,
                presets=available(declarations),
                required_groups=missing,
            ),
            PICKS_REQUIRED,
        )
    if problems:
        raise _refused(
            target,
            location,
            "E_ALTERNATIVE_UNRESOLVED",
            "\n".join(problems),
            "\n".join(remedies),
        )
    names = tags | frozenset(one.name.strip().casefold() for one in chosen.values())
    return Resolution(
        tuple(
            preset
            for preset, _ in declarations
            if preset.name.strip().casefold() != "default"
            and (
                preset.name.strip().casefold()
                if preset.choice is not None
                else preset.name.casefold()
            )
            in names
        ),
        tuple(selections),
    )
