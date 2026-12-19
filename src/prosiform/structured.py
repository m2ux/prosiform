"""Read captured structured sources as exact values."""

import json
import re
from bisect import bisect_right
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from typing import cast

from prosiform.diagnostics import (
    ERROR,
    INVALID_USAGE,
    Diagnostic,
    Location,
    RelatedLocation,
)
from prosiform.limits import FILE_BYTES, NESTING, RESOURCE_LIMIT, SCALAR_DIGITS, Crossed
from prosiform.metadata import (
    InvalidMetadata,
    _decimal_integer,
    _finite_float,
    _Node,
    _tree,
    costly,
)
from prosiform.source import INVALID_ENCODING, decode, refused_constant

_JSON_SCALARS = json.JSONDecoder(
    parse_int=str, parse_float=str, parse_constant=refused_constant
)
_JSON_SPACE = re.compile(r"[ \t\r\n]*")
_LINE_BREAK = re.compile(r"\r\n?|\n")


@dataclass(frozen=True)
class Number:
    """An exact value initialized from a valid JSON number token."""

    token: str = field(compare=False)
    _exact: tuple[str, int] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "_exact", _finite_float(self.token))


type Value = dict[str, Value] | list[Value] | str | bool | None | Number
type _At = Callable[[int], Location]


class InvalidStructured(Exception):
    """A structured source refusal with its diagnostic."""

    def __init__(self, diagnostic: Diagnostic) -> None:
        super().__init__(diagnostic.message)
        self.diagnostic = diagnostic


def _refused(
    message: str,
    location: Location,
    *,
    code: str = INVALID_USAGE,
    first: Location | None = None,
) -> InvalidStructured:
    related = (
        (RelatedLocation(first.file, first.line, first.column, "first key occurrence"),)
        if first is not None
        else None
    )
    return InvalidStructured(
        Diagnostic(ERROR, message, code, location=location, related=related)
    )


def _locations(text: str, file: str) -> _At:
    """Locate a character offset in the decoded source."""
    starts = [0, *(match.end() for match in _LINE_BREAK.finditer(text))]

    def at(offset: int) -> Location:
        line = bisect_right(starts, offset)
        return Location(file, line, offset - starts[line - 1] + 1)

    return at


def read(raw: bytes, *, file: str, max_bytes: int, max_depth: int) -> Value:
    """Decode one bounded UTF-8 source in the format named by `file`."""
    start = Location(file, 1, 1)
    if len(raw) > max_bytes:
        crossed = Crossed(FILE_BYTES, max_bytes, len(raw))
        raise _refused(f"{crossed}; {crossed.remedy}", start, code=RESOURCE_LIMIT)
    try:
        text = decode(raw)
    except UnicodeDecodeError as error:
        prefix = decode(raw[: error.start])
        raise _refused(
            f"invalid UTF-8 at byte {error.start}: {error.reason}",
            _locations(prefix, file)(len(prefix)),
            code=INVALID_ENCODING,
        ) from error
    at = _locations(text, file)
    if file.endswith(".json"):
        return _json_value(text, at, max_depth)
    if file.endswith(".yaml"):
        try:
            root = _tree(text, at, max_depth, allow_literal_merge_name=True)
        except InvalidMetadata as error:
            diagnostic = error.diagnostic
            if diagnostic.code != RESOURCE_LIMIT:
                diagnostic = replace(diagnostic, code=INVALID_USAGE)
            raise InvalidStructured(diagnostic) from error
        if root is None:
            raise _refused("expected one YAML document", start)
        return _yaml_value(root)
    raise _refused("a structured source must end in .json or .yaml", start)


@dataclass
class _Collection:
    """An open JSON collection with its values and any member coordinates."""

    value: dict[str, Value] | list[Value]
    closer: str
    key: str = ""
    keys: dict[str, int] = field(default_factory=dict)

    def next(self, text: str, index: int, at: _At) -> int:
        """Read the next object member's name and colon and locate its value."""
        if self.closer == "]":
            return index
        if text[index : index + 1] != '"':
            raise _refused("expected a JSON object key", at(index))
        key, end = _json_scalar(text, index, at)
        assert isinstance(key, str)
        if key in self.keys:
            raise _refused(
                f"duplicate JSON key {key!r}", at(index), first=at(self.keys[key])
            )
        self.key = key
        self.keys[key] = index
        colon = _after_space(text, end)
        if text[colon : colon + 1] != ":":
            raise _refused("expected ':' after the JSON object key", at(colon))
        return _after_space(text, colon + 1)

    def append(self, value: Value) -> None:
        """Attach one parsed value to the current member or list entry."""
        if isinstance(self.value, list):
            self.value.append(value)
        else:
            self.value[self.key] = value


def _after_space(text: str, index: int) -> int:
    match = _JSON_SPACE.match(text, index)
    assert match is not None
    return match.end()


def _json_scalar(text: str, index: int, at: _At) -> tuple[Value, int]:
    """Decode one JSON scalar at `index` and locate the first unread character."""
    try:
        value, end = _JSON_SCALARS.raw_decode(text, index)
    except json.JSONDecodeError as error:
        raise _refused(error.msg, at(error.pos)) from error
    except ValueError as error:
        raise _refused(f"non-finite JSON number {error}", at(index)) from error
    if isinstance(value, str):
        if text[index] == '"':
            try:
                value.encode("utf-8")
            except UnicodeEncodeError as error:
                raise _refused("invalid Unicode scalar value", at(index)) from error
        else:
            if len(value) > SCALAR_DIGITS and costly("float", value):
                raise _refused(
                    f"JSON exponent notation exceeds {SCALAR_DIGITS} characters",
                    at(index),
                    code=RESOURCE_LIMIT,
                )
            return Number(value), end
    return cast(Value, value), end


def _json_value(text: str, at: _At, max_depth: int) -> Value:
    """Parse JSON collections with the configured depth budget on an explicit stack."""
    stack: list[_Collection] = []
    index = _after_space(text, 0)
    while True:
        char = text[index : index + 1]
        if char in {"[", "{"}:
            depth = len(stack) + 1
            if depth > max_depth:
                crossed = Crossed(NESTING, max_depth, depth)
                raise _refused(
                    f"{crossed}; {crossed.remedy}", at(index), code=RESOURCE_LIMIT
                )
            frame = _Collection([], "]") if char == "[" else _Collection({}, "}")
            index = _after_space(text, index + 1)
            if text[index : index + 1] != frame.closer:
                stack.append(frame)
                index = frame.next(text, index, at)
                continue
            value: Value = frame.value
            index += 1
        else:
            value, index = _json_scalar(text, index, at)

        while stack:
            frame = stack[-1]
            frame.append(value)
            index = _after_space(text, index)
            char = text[index : index + 1]
            if char == ",":
                index = frame.next(text, _after_space(text, index + 1), at)
                break
            if char != frame.closer:
                raise _refused(f"expected ',' or {frame.closer!r}", at(index))
            value = stack.pop().value
            index += 1
        else:
            index = _after_space(text, index)
            if index != len(text):
                raise _refused("expected one JSON value", at(index))
            return value


def _yaml_scalar(node: _Node) -> Value:
    """Represent a Core YAML scalar as a JSON value."""
    if node.kind == "null":
        return None
    if node.kind == "bool":
        return node.value.lower() == "true"
    if node.kind == "int":
        return Number(str(_decimal_integer(node.value)))
    if node.kind == "float":
        literal = node.value.lower()
        if "inf" in literal or "nan" in literal:
            raise _refused("non-finite YAML number", node.location)
        coefficient, marker, exponent = literal.partition("e")
        sign = "-" if coefficient.startswith("-") else ""
        whole, dot, fraction = coefficient.lstrip("+-").partition(".")
        decimal = dot + (fraction or "0") if dot else ""
        return Number(sign + (whole.lstrip("0") or "0") + decimal + marker + exponent)
    return node.value


def _yaml_value(root: _Node) -> Value:
    """Convert the validated YAML tree without recursive container traversal."""
    pending = [(root, False)]
    values: dict[int, Value] = {}
    while pending:
        node, assembled = pending.pop()
        if node.children and not assembled:
            pending.append((node, True))
            pending.extend((child, False) for child in reversed(node.children))
            continue
        if node.kind == "seq":
            value: Value = [values.pop(id(child)) for child in node.children]
        elif node.kind == "map":
            mapping: dict[str, Value] = {}
            for key, child in zip(node.children[::2], node.children[1::2], strict=True):
                name = values.pop(id(key))
                if not isinstance(name, str):
                    raise _refused("a YAML data key must be a string", key.location)
                mapping[name] = values.pop(id(child))
            value = mapping
        else:
            value = _yaml_scalar(node)
        values[id(node)] = value
    return values[id(root)]
