"""Place and identify selected data linked from one bundle."""

import json
from collections.abc import Iterator, Sequence
from dataclasses import dataclass

from prosiform.bundle import Group, escaped
from prosiform.data_selection import Selection, Target
from prosiform.diagnostics import Location
from prosiform.limits import OUTPUT_BYTES, Limits
from prosiform.provenance import Generated, Literal, Part, Record
from prosiform.source import slug
from prosiform.structured import Number, Value

TITLE = "Structured data"


@dataclass(frozen=True)
class Contribution:
    """One authored use and the typed selection it contributes."""

    target: Target
    location: Location
    selection: Selection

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


def _label(key: str) -> str:
    """A visible heading label for any exact mapping key."""
    if not key:
        return "Empty key"
    label = json.dumps(key) if key != key.strip() or not key.isprintable() else key
    return label if slug(label) else f"Key {label}"


def reusable(contributions: Sequence[Contribution], limits: Limits) -> list[Group]:
    """Emit one literal section per effective identity, in first-use order."""
    if not contributions:
        return []
    wrapper = Generated(TITLE, 1, "structured data group")
    headings = [wrapper]
    parts = [f"# {TITLE}"]
    records: list[Part] = []
    seen: set[tuple[str, str]] = set()
    size = len(parts[0].encode()) + 2
    fence = "```"
    for one in contributions:
        key = one.key
        if key in seen:
            continue
        seen.add(key)
        label = _label(one.target.pointer[-1])
        heading = Generated(label, 2, "structured data key", (key,))
        title = f"## {escaped(label)}"
        size += len(title.encode()) + 2 + len(f"{fence}json\n\n{fence}\n\n")
        encoded = _encoded(one.selection.value, limits, size)
        size += len(encoded)
        headings.append(heading)
        records.extend((heading, Literal(encoded, key)))
        parts.extend((title, f"{fence}json\n{encoded}\n{fence}"))
    return [Group(tuple(parts), Record(TITLE, None, tuple(headings), tuple(records)))]
