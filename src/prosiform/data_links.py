"""Place and identify selected data linked from one bundle."""

import json
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from pathlib import PurePosixPath

from prosiform.bundle import Group, escaped
from prosiform.closure import Redirect
from prosiform.data_selection import Selection, Target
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
    """One authored use and the typed selection it contributes."""

    target: Target
    requested: Target
    location: Location
    selection: Selection
    redirect: Redirect | None = None
    placing: Placing = ()

    @property
    def key(self) -> tuple[str, str]:
        """The effective source and its canonical pointer spelling."""
        escaped = (
            key.replace("~", "~0").replace("/", "~1") for key in self.target.pointer
        )
        return self.target.reference.path, "/" + "/".join(escaped)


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
