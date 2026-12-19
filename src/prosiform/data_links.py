"""Place and identify selected data linked from one bundle."""

import json
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from pathlib import PurePosixPath

from prosiform.bundle import Group, escaped
from prosiform.closure import Redirect, Unresolvable
from prosiform.data_selection import Selection, Target, lookup
from prosiform.diagnostics import Location
from prosiform.limits import OUTPUT_BYTES, Limits
from prosiform.provenance import Generated, Literal, Part, Placing, Record
from prosiform.source import slug
from prosiform.structured import Number, Value

TITLE = "Structured data"
INLINE_CONTRIBUTION = "inline structured contribution"
FENCE = "```"


@dataclass(frozen=True)
class Contribution:
    """One authored use and the typed selection it contributes.

    `placing` binds an inline literal. `callers` holds the enclosing
    compositions and briefs for any use carried in a copy.
    """

    target: Target
    requested: Target
    location: Location
    selection: Selection
    redirect: Redirect | None = None
    placing: Placing = ()
    callers: Placing = ()

    @property
    def key(self) -> tuple[str, str]:
        """The effective source and its canonical pointer spelling."""
        escaped = (
            key.replace("~", "~0").replace("/", "~1") for key in self.target.pointer
        )
        return self.target.reference.path, "/" + "/".join(escaped)


class Overlap(Exception):
    """Two selections disagree at the same requested value."""

    def __init__(
        self, other: Contribution, selected: Contribution, reason: str
    ) -> None:
        super().__init__(reason)
        self.other = other
        self.selected = selected


def check_overlaps(contributions: Sequence[Contribution]) -> None:
    """Require agreement at each requested path within one bundle.

    Ordering the requested files and decoded tokens visits each selected
    ancestor before its descendants. The nearest selected ancestor covers
    earlier enclosing selections by transitivity. Equal requested paths
    compare against their first occurrence and share its place in the index.
    The requested suffix traverses the ancestor's effective value through
    `data_selection.lookup`; the effective values themselves stay intact.
    """
    ordered = sorted(
        contributions,
        key=lambda one: (one.requested.reference.path, one.requested.pointer),
    )
    enclosing: list[Contribution] = []
    compared: set[tuple[int, int]] = set()
    for selected in ordered:
        requested = selected.requested
        while enclosing:
            previous = enclosing[-1].requested
            if (
                previous.reference.path == requested.reference.path
                and requested.pointer[: len(previous.pointer)] == previous.pointer
            ):
                break
            enclosing.pop()
        if not enclosing:
            enclosing.append(selected)
            continue
        other = enclosing[-1]
        suffix = requested.pointer[len(other.requested.pointer) :]
        try:
            inherited = lookup(other.selection.value, suffix)
        except Unresolvable as error:
            raise Overlap(
                other, selected, f"the enclosing value cannot supply the path ({error})"
            ) from error
        different = _difference(inherited, selected.selection.value, compared)
        if different is not None:
            raise Overlap(other, selected, different)
        if suffix:
            enclosing.append(selected)


def _difference(
    inherited: Value, selected: Value, compared: set[tuple[int, int]]
) -> str | None:
    """Compare exact typed values without recursing through Python containers.

    Mapping keys determine correspondence, and sequences retain order.
    `structured.Number` compares exact numeric values; all types are
    distinguished before comparing leaves. Previously visited container pairs
    are equal when an earlier comparison in this bundle succeeded.
    """
    pending: list[Iterator[tuple[Value, Value]]] = [iter(((inherited, selected),))]
    while pending:
        try:
            left, right = next(pending[-1])
        except StopIteration:
            pending.pop()
            continue
        if left is right:
            continue
        if type(left) is not type(right):
            return "the values have different types"
        if isinstance(left, (dict, list)):
            pair = (id(left), id(right))
            if pair in compared:
                continue
            compared.add(pair)
        if isinstance(left, dict):
            assert isinstance(right, dict)
            if left.keys() != right.keys():
                return "the mappings have different keys"
            pending.append(
                zip(left.values(), map(right.__getitem__, left), strict=True)
            )
        elif isinstance(left, list):
            assert isinstance(right, list)
            if len(left) != len(right):
                return "the sequences have different lengths"
            pending.append(zip(left, right, strict=True))
        elif left != right:
            return "the values differ"
    return None


class _Syntax(str):
    """A serialized JSON token, distinct from a selected string value."""


def _elements(value: dict[str, Value] | list[Value]) -> Iterator[Value | _Syntax]:
    """One container's syntax and nested values, in source order."""
    if isinstance(value, dict):
        yield _Syntax("{")
        for index, (key, part) in enumerate(value.items()):
            if index:
                yield _Syntax(",")
            yield _Syntax(json.dumps(key) + ":")
            yield part
        yield _Syntax("}")
    else:
        yield _Syntax("[")
        for index, part in enumerate(value):
            if index:
                yield _Syntax(",")
            yield part
        yield _Syntax("]")


def _encoded(value: Value, limits: Limits, before: int) -> str:
    """Write compact JSON using each exact number token within the output budget."""
    stack = [iter((value,))]
    parts: list[str] = []
    count = before
    while stack:
        try:
            part = next(stack[-1])
        except StopIteration:
            stack.pop()
            continue
        if isinstance(part, (dict, list)):
            stack.append(_elements(part))
            continue
        text: str
        if isinstance(part, _Syntax):
            text = part
        elif isinstance(part, Number):
            text = part.token
        else:
            text = json.dumps(part)
        count += len(text)
        limits.hold(OUTPUT_BYTES, count)
        parts.append(text)
    return "".join(parts)


def label(key: str) -> str:
    """A visible heading label for any exact mapping key."""
    if not key:
        return "Empty key"
    label = json.dumps(key) if key != key.strip() or not key.isprintable() else key
    return label if slug(label) else f"Key {label}"


def parent(target: Target) -> str:
    """Name the mapping holding an inline value or the source of a top-level key."""
    return (
        "/".join(label(each) for each in target.pointer[:-1])
        if len(target.pointer) > 1
        else label(PurePosixPath(target.reference.path).name)
    )


def literal(
    contribution: Contribution, limits: Limits, before: int
) -> tuple[str, Literal]:
    """The fenced JSON and exact value record emitted for a selection."""
    encoded = _encoded(contribution.selection.value, limits, before)
    return (
        f"{FENCE}json\n{encoded}\n{FENCE}",
        Literal(encoded, contribution.key, contribution.placing),
    )


def reusable(contributions: Sequence[Contribution], limits: Limits) -> list[Group]:
    """Emit one literal section per effective identity, in first-use order."""
    plain = [one for one in contributions if not one.placing]
    if not plain:
        return []
    wrapper = Generated(TITLE, 1, "structured data group")
    headings = [wrapper]
    parts = [f"# {TITLE}"]
    records: list[Part] = []
    seen: set[tuple[str, str]] = set()
    size = len(parts[0].encode()) + 2
    for one in plain:
        key = one.key
        if key in seen:
            continue
        seen.add(key)
        name = label(one.target.pointer[-1])
        heading = Generated(name, 2, "structured data key", (key,))
        title = f"## {escaped(name)}"
        size += len(title.encode()) + 2 + len(f"{FENCE}json\n\n{FENCE}\n\n")
        text, record = literal(one, limits, size)
        size += len(record.text)
        headings.append(heading)
        records.extend((heading, record))
        parts.extend((title, text))
    return [Group(tuple(parts), Record(TITLE, None, tuple(headings), tuple(records)))]
