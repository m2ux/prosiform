"""Decode captured YAML metadata into conversion settings.

`decode` owns payload validation; `_preset` validates each preset,
and the scalar readers own Core type resolution and equality.
"""

import posixpath
import re
from bisect import bisect_right
from collections.abc import Callable, Hashable, Iterable
from dataclasses import dataclass, field, replace
from decimal import Decimal
from typing import cast

from ruamel.yaml import YAML
from ruamel.yaml.error import MarkedYAMLError, StreamMark, YAMLError
from ruamel.yaml.events import (
    AliasEvent,
    CollectionEndEvent,
    CollectionStartEvent,
    DocumentStartEvent,
    MappingStartEvent,
    ScalarEvent,
)
from ruamel.yaml.reader import ReaderError
from ruamel.yaml.scanner import Scanner, ScannerError

from prosiform.choice_groups import Resolution, group_identity
from prosiform.diagnostics import ERROR, Diagnostic, Location, RelatedLocation
from prosiform.heading import worded
from prosiform.limits import FILE_BYTES, NESTING, SCALAR_DIGITS
from prosiform.tags import PICK, names, single_line

INVALID_FRONTMATTER = "E_INVALID_FRONTMATTER"
INVALID_CONVERSION_METADATA = "E_INVALID_CONVERSION_METADATA"
RESOURCE_LIMIT = "E_RESOURCE_LIMIT"
GROUP = "group"
SUBST = "subst"
CHOICE = "choice"
STUB = "stub"
BRIEF = "brief"
LEVEL = "level"
LEVELS = "levels"
USE = "use"
DATA = "data"
FIELDS = (GROUP, SUBST, CHOICE, STUB, BRIEF, LEVEL, LEVELS, USE, DATA)
"""Preset field names recognized by `_preset`."""
SCOPE = "scope"
SUBST_SCOPE = f"{SUBST}.{SCOPE}"
"""The name a preset's `fields` gives a `subst` stating its scope."""
DATA_FILES = f"{DATA}.files"
DATA_SCOPE = f"{DATA}.{SCOPE}"
SCALAR_FIELDS = (GROUP, CHOICE, STUB, BRIEF, LEVEL, SUBST_SCOPE)
DEFAULT = "default"
"""The name read by `Conversion.default`."""
ROOT = "root"
PREFIX = "tag:yaml.org,2002:"
PATTERNS = {
    "null": re.compile(r"(?:~|null|Null|NULL|)"),
    "bool": re.compile(r"(?:true|True|TRUE|false|False|FALSE)"),
    "int": re.compile(r"(?:[-+]?[0-9]+|0o[0-7]+|0x[0-9a-fA-F]+)"),
    "float": re.compile(
        r"(?:[-+]?(?:\.[0-9]+|[0-9]+(?:\.[0-9]*)?)(?:[eE][-+]?[0-9]+)?"
        r"|[-+]?\.(?:inf|Inf|INF)|\.(?:nan|NaN|NAN))"
    ),
}
PREFIXED = ("0o", "0x")


class _MarkedScanner(Scanner):
    """A YAML scanner retaining diagnostic coordinates for scalar escapes."""

    def scan_flow_scalar_non_spaces(
        self, double: bool, start_mark: StreamMark
    ) -> list[str]:
        """Preserve a malformed escape's mark before parser cleanup resets it."""
        try:
            return cast(
                list[str], super().scan_flow_scalar_non_spaces(double, start_mark)
            )
        except ValueError as error:
            raise ScannerError(
                "while scanning a scalar",
                start_mark,
                "invalid Unicode scalar escape",
                self.reader.get_mark(),
            ) from error


@dataclass(frozen=True)
class Membership:
    """A preset's group membership and the coordinates of its declaration.

    `preset` names the declaring preset, `group` the group and `depth`
    its heading depth. `group_location` and `depth_location` locate
    the two values.
    """

    preset: str
    group: str
    depth: int
    group_location: Location
    depth_location: Location


@dataclass(frozen=True)
class Origin:
    """One declaration of a setting: the preset stating it and the presets importing it.

    `preset` names the declaring preset and `location` locates the
    declaration in its document, `location.file`. `imports` holds each
    preset importing the declaration on a chain from the receiving
    preset, as its document and name, in the order a walk of the
    receiving preset's imports first reaches it; it is empty where the
    receiving preset states the setting itself. `setting` names the
    setting as the declaration writes it, a pair's key or a level, and
    `stated` the whole declaration, as `rules.md -> strict-rules.md`.
    """

    preset: str
    location: Location
    imports: tuple[tuple[str, str], ...] = ()
    setting: str = ""
    stated: str = ""

    @property
    def document(self) -> str:
        """The document declaring the setting."""
        return self.location.file


def coalesced(origins: Iterable[Origin]) -> tuple[Origin, ...]:
    """Declarations stating one value, each once, in path and declaration order.

    A declaration reached along several chains is one, its importing
    presets joined in the order they are first reached.
    """
    held: dict[Location, Origin] = {}
    for origin in origins:
        earlier = held.setdefault(origin.location, origin)
        if earlier is not origin:
            held[origin.location] = replace(
                earlier,
                imports=(
                    *earlier.imports,
                    *(one for one in origin.imports if one not in earlier.imports),
                ),
            )
    return tuple(
        sorted(
            held.values(),
            key=lambda one: (one.document, one.location.line, one.location.column),
        )
    )


@dataclass(frozen=True)
class Subst:
    """One substitution entry as written, with its source coordinate.

    `original` and `substitute` hold the two references; `location`
    locates their entry, and its file is the declaring document both
    resolve from. `origins` holds each declaration stating the pair, in
    path and declaration order, the first its origin; it takes no part
    in equality.
    """

    original: str
    substitute: str
    location: Location
    origins: tuple[Origin, ...] = field(default=(), compare=False)


@dataclass(frozen=True)
class DataFile:
    """A canonical source path and the origins stating its authored spellings."""

    path: str
    origins: tuple[Origin, ...]


@dataclass(frozen=True)
class DataDeclaration:
    """Allowed files in declaration order, with their scope and its origins."""

    files: tuple[DataFile, ...]
    scope: str
    scope_origins: tuple[Origin, ...]


@dataclass(frozen=True)
class Preset:
    """One named preset's values.

    `name` identifies the preset. `membership` holds its group pair,
    and `substs` its substitution entries in declaration order. `subst_scope`
    holds their declared scope and `subst_location` locates that setting.
    `choice` holds an alternative's choice line and `choice_group` its local
    group identity or None. `stub` holds a stand-in's
    line and `brief` a section fragment. `level` holds a capability
    level and `levels` the declared level-to-model pairs in order.
    `stub_location` locates a trial declaration independently of its pairs.
    `imports` holds each preset its import entries name, in declaration order. Imports
    flatten into the preset beside its own settings. `level_origins` and
    `field_origins` hold the declarations behind the effective values.
    `location` locates the preset's key, and `fields` each field it states
    in declaration order, `SUBST_SCOPE` among them where its `subst`
    states a scope. `stub_subst` records a declaration holding its own stub
    and substitution mapping, even where the mapping is empty.
    `data` holds the permitted structured sources and their scope when declared.
    """

    name: str
    membership: Membership | None = None
    substs: tuple[Subst, ...] = ()
    choice: str | None = None
    stub: str | None = None
    brief: str | None = None
    level: str | None = None
    levels: tuple[tuple[str, str], ...] = ()
    choice_group: str | None = None
    subst_scope: str = "document"
    subst_location: Location | None = None
    stub_location: Location | None = None
    imports: tuple["Import", ...] = ()
    location: Location | None = field(default=None, compare=False)
    fields: tuple[tuple[str, Location], ...] = field(default=(), compare=False)
    level_origins: tuple[tuple[Origin, ...], ...] = field(default=(), compare=False)
    field_origins: tuple[tuple[str, tuple[Origin, ...]], ...] = field(
        default=(), compare=False
    )
    stub_subst: bool = field(default=False, compare=False)
    data: DataDeclaration | None = None

    def origins(self, field_name: str) -> tuple[Origin, ...]:
        """The physical declarations of one scalar field."""
        return next(
            (origins for name, origins in self.field_origins if name == field_name),
            (),
        )

    @property
    def selector(self) -> str:
        """The complete name a normalized title token selects this preset by.

        An alternative's name is trimmed and case-folded, as its title
        token is; any other preset's is case-folded.
        """
        return (
            self.name.strip().casefold()
            if self.choice is not None
            else self.name.casefold()
        )


@dataclass(frozen=True)
class Import:
    """One selector in an import entry and the path the entry names.

    `location` locates the selector, and `entry` locates its mapping.
    """

    path: str
    preset: str
    location: Location
    entry: Location


@dataclass(frozen=True)
class Conversion:
    """One source's immutable settings and the run context attached to them.

    `declared` records the presence of a prosiform mapping. `presets`
    holds the presets in declaration order. `run` holds the run's names
    and `models` its level-to-model pairs. `choice_selections` holds the
    validated dispatch resolutions `cli.dispatch_choices` records, each
    indexed by fragment and authored title tags. `run_entry` marks the run's
    entry in the current build context.
    """

    declared: bool = False
    presets: tuple[Preset, ...] = ()
    run: frozenset[str] = frozenset()
    models: tuple[tuple[str, str], ...] = ()
    choice_selections: tuple[tuple[str | None, frozenset[str], Resolution], ...] = ()
    run_entry: bool = False

    @property
    def default(self) -> Preset:
        """The declared `default` preset, or an empty preset where it is absent."""
        return next(
            (preset for preset in self.presets if preset.name == DEFAULT),
            Preset(DEFAULT),
        )

    @property
    def alternatives(self) -> tuple[Preset, ...]:
        """Each preset holding a choice line, in declaration order."""
        return tuple(preset for preset in self.presets if preset.choice is not None)

    def carried(self) -> frozenset[str]:
        """The run names eligible for a deferral's title.

        A name matching a non-stub preset of this document is excluded,
        because publishing it would select a preset the current reference
        did not select. `cli.entry_pairs` owns run-layer selection.
        """
        declared = {preset.selector for preset in self.presets if preset.stub is None}
        return frozenset(name for name in names(self.run) if name not in declared)


class InvalidMetadata(Exception):
    """A failure ready for either diagnostic renderer."""

    def __init__(self, diagnostic: Diagnostic) -> None:
        super().__init__(diagnostic.message)
        self.diagnostic = diagnostic


def receiving_preset(preset: Preset) -> None:
    """Check role restrictions of the effective preset in the receiving Markdown."""
    default_choice = preset.name.strip().casefold() == DEFAULT
    default = preset.name.casefold() == DEFAULT
    name = f"prosiform.{preset.name}"
    field_name: str
    if default_choice and preset.choice is not None:
        field_name = CHOICE
        reason = (
            f"{DEFAULT} is in force wherever its document is bundled, so it is "
            "no alternative a reference picks; write the choice within a named preset"
        )
    elif default and preset.stub is not None:
        field_name = STUB
        reason = (
            f"{DEFAULT} is in force wherever its document is bundled, so it is "
            "no stub a run selects; write the stub within a named preset"
        )
    elif (default and preset.subst_scope == "run") or (
        preset.stub is not None
        and preset.subst_scope != "run"
        and (preset.stub_subst or preset.substs)
    ):
        field_name = SUBST_SCOPE
        reason = "requires document scope in default and explicit run scope in a stub"
    elif default and preset.data is not None and preset.data.scope == "run":
        field_name = DATA_SCOPE
        reason = "run scope requires a selected named entry preset"
    else:
        return
    origin = preset.origins(field_name)
    if field_name == SUBST_SCOPE:
        if not origin:
            origin = (
                *preset.origins(STUB),
                *(one for pair in preset.substs for one in pair.origins),
            )
        label = f"{name}.{SUBST} {reason}"
        location = dict(preset.fields).get(SUBST)
        if location is not None and preset.subst_location is not None:
            location = preset.subst_location
    elif field_name == DATA_SCOPE:
        assert preset.data is not None
        origin = preset.data.scope_origins
        label = f"{name}.{field_name} is refused: {reason}"
        location = next((one.location for one in origin if not one.imports), None)
    else:
        label = f"{name}.{field_name} is refused: {reason}"
        location = dict(preset.fields).get(field_name)
    at = location or preset.location
    assert at is not None
    raise InvalidMetadata(
        Diagnostic(
            ERROR,
            label,
            INVALID_CONVERSION_METADATA,
            location=at,
            related=tuple(
                RelatedLocation(
                    one.location.file,
                    one.location.line,
                    one.location.column,
                    f"{one.preset}.{one.setting} is declared here",
                )
                for one in origin
                if one.location.file != at.file
            )
            or None,
        )
    )


def receiving_alternatives(presets: Iterable[Preset]) -> None:
    """Check local names of choices whose effective roles are known."""
    alternatives: dict[str, Preset] = {}
    for preset in presets:
        if preset.choice is None:
            continue
        at = preset.location
        assert at is not None
        name = f"prosiform.{preset.name}"
        identity = preset.selector
        earlier = alternatives.get(identity)
        if not identity or "," in preset.name:
            reason = "must name one nonblank complete title token without a comma"
        elif earlier is not None:
            reason = (
                "repeats an alternative's trimmed case-folded name; "
                "rename it to a distinct complete name"
            )
        else:
            alternatives[identity] = preset
            continue
        failure = _fail(
            INVALID_CONVERSION_METADATA,
            f"{name} {reason}",
            at,
            None if earlier is None else earlier.location,
        )
        related = tuple(
            RelatedLocation(
                one.location.file,
                one.location.line,
                one.location.column,
                f"{one.preset}.{one.setting} is declared here",
            )
            for choice in (preset, earlier)
            if choice is not None
            for one in choice.origins(CHOICE)
            if one.location.file != at.file
        )
        raise InvalidMetadata(
            replace(
                failure.diagnostic,
                related=(*(failure.diagnostic.related or ()), *related) or None,
            )
        )


@dataclass
class _Node:
    kind: str
    location: Location
    value: str = ""
    children: list["_Node"] = field(default_factory=list)
    identity: int = 0
    merge_key: bool = False


def _fail(
    code: str, message: str, location: Location, first: Location | None = None
) -> InvalidMetadata:
    related = (
        None
        if first is None
        else (
            RelatedLocation(
                first.file, first.line, first.column, "first key occurrence"
            ),
        )
    )
    return InvalidMetadata(
        Diagnostic(ERROR, message, code, location=location, related=related)
    )


def _scalar(
    value: str, tag: str | None, plain: bool, location: Location
) -> tuple[str, Hashable]:
    """A scalar's Core type and equality value, within the work bound.

    Surrogate code points are invalid frontmatter. A notation `costly`
    identifies is limited to `limits.SCALAR_DIGITS` before `_canonical`
    constructs its value, because conversion costs quadratic time in
    its digits.
    """
    if any(0xD800 <= ord(char) <= 0xDFFF for char in value):
        raise _fail(INVALID_FRONTMATTER, "invalid Unicode scalar value", location)
    kind = _kind(value, tag, plain, location)
    if costly(kind, value) and len(value) > SCALAR_DIGITS:
        raise _fail(
            RESOURCE_LIMIT,
            f"one {kind} scalar carries {len(value)} characters, more than the "
            f"{SCALAR_DIGITS} a scalar of this notation may carry, because its "
            f"canonical form costs time quadratic in its digits; write the same "
            f"value in decimal or as a string, or keep it within "
            f"{SCALAR_DIGITS} characters",
            location,
        )
    return kind, _canonical(value, kind)


def costly(kind: str, value: str) -> bool:
    """Whether one scalar's canonical form costs more than a pass over its literal."""
    if kind == "int":
        return value.startswith(PREFIXED)
    return kind == "float" and ("e" in value.lower() and "inf" not in value.lower())


def _kind(value: str, tag: str | None, plain: bool, location: Location) -> str:
    """The YAML 1.2 Core type of a scalar, without constructing its value.

    An explicit Core tag determines the type and validates its literal.
    An untagged plain scalar uses `PATTERNS`; other scalars and the
    non-specific ! tag are strings. Other tags are invalid frontmatter.
    """
    if tag in (None, "!"):
        return next(
            (
                name
                for name, pattern in PATTERNS.items()
                if plain and tag != "!" and pattern.fullmatch(value)
            ),
            "str",
        )
    kind = tag.removeprefix(PREFIX)
    if tag != PREFIX + kind or kind not in (*PATTERNS, "str"):
        raise _fail(INVALID_FRONTMATTER, "custom or non-Core scalar tag", location)
    if kind != "str" and not PATTERNS[kind].fullmatch(value):
        raise _fail(INVALID_FRONTMATTER, f"invalid {kind} scalar", location)
    return kind


def _canonical(value: str, kind: str) -> Hashable:
    """One scalar's value as equality is decided, from a scalar already bounded."""
    if kind == "null":
        return "null"
    if kind == "bool":
        return value.lower()
    if kind == "int":
        return _decimal_integer(value)
    if kind == "float":
        if "inf" in value.lower() or "nan" in value.lower():
            return value.lower().replace("+", "")
        return _finite_float(value)
    return value


def _decimal_integer(value: str) -> Decimal:
    """The exact decimal value of a bounded Core integer literal.

    Decimal text is normalized directly; base-prefixed text is converted
    through its integer value. `_scalar` owns the work bound.
    """
    if not value.startswith(("0o", "0x")):
        return Decimal(value)
    return Decimal(int(value, 8 if value.startswith("0o") else 16))


def _finite_float(value: str) -> tuple[str, int]:
    """Exact decimal equality without floating-point or decimal exponent limits."""
    coefficient, _, exponent = value.lower().partition("e")
    power = 0
    digits = exponent.lstrip("+-")
    for offset in range(0, len(digits), 9):
        chunk = digits[offset : offset + 9]
        power = power * 10 ** len(chunk) + int(chunk)
    if exponent.startswith("-"):
        power = -power
    negative = coefficient.startswith("-")
    coefficient = coefficient.lstrip("+-")
    whole, _, fraction = coefficient.partition(".")
    digits = (whole + fraction).lstrip("0")
    if not digits:
        return ("0", 0)
    significant = digits.rstrip("0")
    power += len(digits) - len(significant) - len(fraction)
    return (("-" if negative else "") + significant, power)


def _tree(
    text: str,
    at: Callable[[int], Location],
    max_depth: int,
    *,
    allow_literal_merge_name: bool = False,
) -> _Node | None:
    """One YAML text parsed under the frontmatter's rules, or None where it is empty.

    Parse one YAML 1.2 document with an iterative collection stack bounded
    by max_depth. Aliases, custom tags and merge keys are refused. Interned
    tag-aware identities detect duplicate keys, including collection keys.
    Where `allow_literal_merge_name` holds, quoted or explicitly typed
    strings can carry the merge spelling as a literal key. `_scalar`
    owns scalar validation and canonical equality. `at` locates an offset
    into `text`.
    """
    stack: list[_Node] = []
    root: _Node | None = None
    identities: dict[tuple[str, Hashable], int] = {}
    documents = 0

    def finish(node: _Node, canonical: Hashable) -> None:
        nonlocal root
        identity = (node.kind, canonical)
        node.identity = identities.setdefault(identity, len(identities) + 1)
        if stack:
            stack[-1].children.append(node)
        else:
            root = node

    parser = YAML(typ="safe", pure=True)
    parser.Scanner = _MarkedScanner
    parser.version = (1, 2)
    try:
        for event in parser.parse(text):
            location = at(event.start_mark.index)
            if isinstance(event, DocumentStartEvent):
                documents += 1
                if documents > 1 or event.version not in (None, (1, 2)):
                    raise _fail(
                        INVALID_FRONTMATTER, "expected one YAML 1.2 document", location
                    )
            elif isinstance(event, AliasEvent):
                raise _fail(
                    INVALID_FRONTMATTER, "YAML aliases are not allowed", location
                )
            elif isinstance(event, CollectionStartEvent):
                kind = "map" if isinstance(event, MappingStartEvent) else "seq"
                if event.tag not in (None, "!", PREFIX + kind):
                    raise _fail(
                        INVALID_FRONTMATTER,
                        "custom or mismatched collection tag",
                        location,
                    )
                if len(stack) >= max_depth:
                    raise _fail(
                        RESOURCE_LIMIT,
                        f"{NESTING.name} YAML collection depth {len(stack) + 1} "
                        f"exceeds limit {max_depth}; reduce nesting or raise "
                        f"--budget {NESTING.name}",
                        location,
                    )
                stack.append(_Node(kind, location))
            elif isinstance(event, CollectionEndEvent):
                node = stack.pop()
                canonical: Hashable
                if node.kind == "map":
                    seen: dict[int, Location] = {}
                    pairs = list(
                        zip(node.children[::2], node.children[1::2], strict=True)
                    )
                    for key, _ in pairs:
                        if key.merge_key or (
                            not allow_literal_merge_name
                            and key.kind == "str"
                            and key.value == "<<"
                        ):
                            raise _fail(
                                INVALID_FRONTMATTER,
                                "YAML merge keys are not allowed",
                                key.location,
                            )
                        if key.identity in seen:
                            raise _fail(
                                INVALID_FRONTMATTER,
                                f"duplicate YAML key {key.value!r}",
                                key.location,
                                seen[key.identity],
                            )
                        seen[key.identity] = key.location
                    canonical = frozenset(
                        (key.identity, value.identity) for key, value in pairs
                    )
                else:
                    canonical = tuple(child.identity for child in node.children)
                finish(node, canonical)
            elif isinstance(event, ScalarEvent):
                kind, canonical = _scalar(
                    event.value, event.tag, event.implicit[0], location
                )
                merge_key = (
                    event.value == "<<" and event.tag is None and event.implicit[0]
                )
                finish(
                    _Node(kind, location, event.value, merge_key=merge_key), canonical
                )
    except MarkedYAMLError as error:
        mark = error.problem_mark or error.context_mark
        raise _fail(
            INVALID_FRONTMATTER,
            error.problem or "invalid YAML",
            at(mark.index if mark else 0),
        ) from error
    except ReaderError as error:
        raise _fail(
            INVALID_FRONTMATTER, "invalid YAML character", at(error.position)
        ) from error
    except YAMLError as error:
        raise _fail(INVALID_FRONTMATTER, "invalid YAML", at(0)) from error
    return root


def decode(
    raw: bytes,
    *,
    file: str,
    span: tuple[int, int] | None,
    max_bytes: int,
    max_depth: int,
    only: str | None = None,
) -> Conversion:
    """Decode a recognized payload's half-open byte span, without delimiters.

    None means absent frontmatter. The caller supplies captured bytes and budgets.
    The raw limit includes body and BOM and is checked before UTF-8 decoding.

    `_tree` parses the payload under the frontmatter's rules. A prosiform
    mapping is decoded through `_preset`. When `only` names a preset,
    check every declaration's shape but retain and validate receiving
    roles only for that exact key.
    """
    if len(raw) > max_bytes:
        raise _fail(
            RESOURCE_LIMIT,
            f"{FILE_BYTES.name} raw source bytes {len(raw)} exceed limit "
            f"{max_bytes}; reduce source bytes or raise --budget {FILE_BYTES.name}",
            Location(file, 1, 1),
        )
    if span is None:
        return Conversion()
    start, end = span
    if not 0 <= start <= end <= len(raw):
        raise ValueError("frontmatter span must be within captured source bytes")
    prefix = raw[:start].decode("utf-8")
    text = raw[start:end].decode("utf-8")
    starts = [0] + [match.end() for match in re.finditer("\n", prefix + text)]

    def at(index: int) -> Location:
        offset = len(prefix) + index
        line = bisect_right(starts, offset)
        return Location(file, line, offset - starts[line - 1] + 1)

    root = _tree(text, at, max_depth)
    if root is None:
        return Conversion()
    if root.kind != "map":
        raise _fail(
            INVALID_FRONTMATTER, "frontmatter root must be a mapping", root.location
        )
    metadata: _Node | None = None
    for key, value in zip(root.children[::2], root.children[1::2], strict=True):
        if key.kind != "str":
            raise _fail(
                INVALID_FRONTMATTER,
                "frontmatter root keys must be strings",
                key.location,
            )
        if key.value == "prosiform":
            metadata = value
    if metadata is None:
        return Conversion()
    if metadata.kind != "map":
        raise _fail(
            INVALID_CONVERSION_METADATA,
            "prosiform must be a mapping",
            metadata.location,
        )
    presets: list[Preset] = []
    for key, value in zip(metadata.children[::2], metadata.children[1::2], strict=True):
        if key.kind != "str":
            raise _fail(
                INVALID_CONVERSION_METADATA,
                "prosiform keys must be strings",
                key.location,
            )
        name = "prosiform." + key.value
        if key.value == ROOT:
            raise _refused_root(name, key.location)
        if key.value.strip().startswith(PICK):
            raise _fail(
                INVALID_CONVERSION_METADATA,
                f"{name} is refused: {PICK} is the title token leaving the pick "
                "to an agent, so no reference could select the preset; "
                "rename the preset",
                key.location,
            )
        if value.kind != "map":
            within = {CHOICE: "<alternative>", STUB: "<stub>"}.get(key.value, DEFAULT)
            remedy = (
                f"; write the field within a preset, as prosiform.{within}.{key.value}"
                if key.value in FIELDS
                else ""
            )
            raise _fail(
                INVALID_CONVERSION_METADATA,
                f"{name} must be a mapping, since every prosiform key names a "
                f"preset holding its settings{remedy}",
                value.location,
            )
        preset = _preset(key.value, value, key.location)
        if only is not None and key.value != only:
            continue
        if not preset.imports:
            receiving_preset(preset)
        presets.append(preset)
    receiving_alternatives(preset for preset in presets if not preset.imports)
    return Conversion(declared=True, presets=tuple(presets))


def _value(node: _Node) -> object:
    """One parsed node as plain data: a dict, a list, a string, an integer,
    a boolean, None or a float.

    Plain data keys a mapping by scalars alone, so a collection used as a
    key is refused as invalid frontmatter.
    """
    if node.kind == "map":
        pairs = list(zip(node.children[::2], node.children[1::2], strict=True))
        for key, _ in pairs:
            if key.kind in ("map", "seq"):
                raise _fail(
                    INVALID_FRONTMATTER, "a mapping key must be a scalar", key.location
                )
        return {_value(key): _value(value) for key, value in pairs}
    if node.kind == "seq":
        return [_value(child) for child in node.children]
    if node.kind == "null":
        return None
    if node.kind == "bool":
        return node.value.lower() == "true"
    if node.kind == "int":
        return int(_decimal_integer(node.value))
    if node.kind == "float":
        return float(node.value.lower().replace(".inf", "inf").replace(".nan", "nan"))
    return node.value


def _located_tree(text: str, file: str, max_depth: int) -> _Node | None:
    """Parse whole YAML text, locating its offsets in `file`."""
    starts = [0] + [match.end() for match in re.finditer("\n", text)]

    def at(index: int) -> Location:
        line = bisect_right(starts, index)
        return Location(file, line, index - starts[line - 1] + 1)

    return _tree(text, at, max_depth)


def loaded(text: str, *, file: str, max_depth: int) -> object:
    """One YAML text read under the frontmatter's rules, as plain data.

    `_tree` owns the rules; a refusal raises `InvalidMetadata` located in
    `file`. An empty text is None.
    """
    root = _located_tree(text, file, max_depth)
    return None if root is None else _value(root)


def settings(
    text: str, *, file: str, max_depth: int, importing: Location
) -> tuple[Preset, ...]:
    """Decode a settings file whose top-level keys name each preset.

    `importing` locates the import of a file declaring the reserved
    `default` name or a name containing the selector wildcard `*`.
    `_preset` decodes each named declaration.
    """
    root = _located_tree(text, file, max_depth)
    if root is None or root.kind != "map":
        raise _fail(
            INVALID_CONVERSION_METADATA,
            "a settings file must be a mapping from preset names to settings",
            Location(file, 1, 1) if root is None else root.location,
        )
    pairs = tuple(zip(root.children[::2], root.children[1::2], strict=True))
    for key, _ in pairs:
        if key.kind != "str":
            continue
        if key.value.strip().casefold() == DEFAULT:
            reserved = "default, which is reserved for documents"
        elif "*" in key.value:
            reserved = f"{key.value!r}, and '*' is reserved for selectors"
        else:
            continue
        related = RelatedLocation(
            file, key.location.line, key.location.column, f"declares {key.value}"
        )
        raise InvalidMetadata(
            Diagnostic(
                ERROR,
                f"the settings file {file!r} declares {reserved}",
                code=INVALID_CONVERSION_METADATA,
                location=importing,
                related=(related,),
            )
        )
    presets: list[Preset] = []
    for key, value in pairs:
        if key.kind != "str":
            raise _fail(
                INVALID_CONVERSION_METADATA,
                "settings file preset names must be strings",
                key.location,
            )
        if value.kind != "map":
            raise _fail(
                INVALID_CONVERSION_METADATA,
                f"{key.value!r} must be a mapping of preset settings",
                value.location,
            )
        presets.append(_preset(key.value, value, key.location, namespace=""))
    return tuple(presets)


def _refused_root(name: str, location: Location) -> InvalidMetadata:
    return _fail(
        INVALID_CONVERSION_METADATA,
        f"{name} is refused: a document declares its inclusion and "
        "states no boundary; remove the field",
        location,
    )


def _preset(
    preset: str, mapping: _Node, location: Location, *, namespace: str = "prosiform."
) -> Preset:
    """One preset's settings, each field checked where it is written.

    `location` locates the preset's key. `namespace` qualifies its field names.
    """
    fields: dict[str, _Node] = {}
    stated: list[tuple[str, Location]] = []
    for key, value in zip(mapping.children[::2], mapping.children[1::2], strict=True):
        if key.kind != "str":
            raise _fail(
                INVALID_CONVERSION_METADATA,
                f"{namespace}{preset} keys must be strings",
                key.location,
            )
        name = f"{namespace}{preset}.{key.value}"
        if key.value == ROOT:
            raise _refused_root(name, key.location)
        if key.value not in FIELDS:
            raise _fail(
                INVALID_CONVERSION_METADATA, f"unknown field {name}", key.location
            )
        if key.value == CHOICE:
            _choice(name, value)
        if key.value == STUB and not _one_line(value):
            raise _fail(
                INVALID_CONVERSION_METADATA,
                f"{name} must be a non-empty string holding no line break, "
                "since it states in one line what the stub stands in for",
                value.location,
            )
        if key.value == BRIEF and not _fragment(value):
            raise _fail(
                INVALID_CONVERSION_METADATA,
                f"{name} must be a fragment naming a heading of its own "
                "document, as '#given', since a brief is a section of the "
                "document a dispatch names",
                value.location,
            )
        if key.value == LEVEL and not _one_line(value):
            raise _fail(
                INVALID_CONVERSION_METADATA,
                f"{name} must be a non-empty string holding no line break, "
                "since it names one capability level",
                value.location,
            )
        if key.value == USE:
            _imports(name, value)
        if key.value == LEVELS and not _models(value):
            raise _fail(
                INVALID_CONVERSION_METADATA,
                f"{name} must be a mapping of each level to a model, each a "
                "non-empty string holding no line break, as {judgement: opus}",
                value.location,
            )
        if {key.value, *fields} >= {CHOICE, STUB}:
            raise _fail(
                INVALID_CONVERSION_METADATA,
                f"{name} is refused: {namespace}{preset} holds both {CHOICE} and "
                f"{STUB}, and a preset is an alternative a reference picks or a "
                "stub a run selects, never both; keep one of the two",
                key.location,
            )
        fields[key.value] = value
        stated.append((key.value, key.location))
    named = f"{namespace}{preset}."
    choice = (
        _choice(named + CHOICE, fields[CHOICE]) if CHOICE in fields else (None, None)
    )
    scope, held, scoped = (
        _substitution(named + SUBST, fields[SUBST])
        if SUBST in fields
        else ("document", [], None)
    )
    if scoped is not None:
        if STUB in fields and scope == "document":
            raise _fail(
                INVALID_CONVERSION_METADATA,
                f"{named}{SUBST} requires document scope in default and "
                "explicit run scope in a stub",
                fields[SUBST].location,
            )
        stated.append((SUBST_SCOPE, scoped))
    return Preset(
        preset,
        _membership(preset, named + GROUP, fields[GROUP]) if GROUP in fields else None,
        tuple(
            _subst(f"{named}{SUBST}.pairs[{at}]", entry, preset)
            for at, entry in enumerate(held)
        ),
        choice[1],
        fields[STUB].value if STUB in fields else None,
        fields[BRIEF].value if BRIEF in fields else None,
        fields[LEVEL].value if LEVEL in fields else None,
        tuple(
            (level.value, model.value)
            for level, model in zip(
                fields[LEVELS].children[::2],
                fields[LEVELS].children[1::2],
                strict=True,
            )
        )
        if LEVELS in fields
        else (),
        choice[0],
        scope,
        fields[SUBST].location if SUBST in fields else None,
        fields[STUB].location if STUB in fields else None,
        _imports(named + USE, fields[USE]) if USE in fields else (),
        location,
        tuple(stated),
        tuple(
            (
                Origin(
                    preset,
                    level.location,
                    (),
                    level.value,
                    f"{level.value} -> {model.value}",
                ),
            )
            for level, model in zip(
                fields[LEVELS].children[::2],
                fields[LEVELS].children[1::2],
                strict=True,
            )
        )
        if LEVELS in fields
        else (),
        tuple(
            (field_name, (Origin(preset, at, setting=field_name),))
            for field_name, at in stated
            if field_name in SCALAR_FIELDS
        ),
        stub_subst=STUB in fields and SUBST in fields,
        data=_data(named + DATA, fields[DATA], preset) if DATA in fields else None,
    )


def _data(name: str, node: _Node, preset: str) -> DataDeclaration:
    """Read the allowed files and optional scope without opening any source.

    A declaration lists one or more relative YAML or JSON paths, each canonical
    path once. Scope defaults to document for each declaration.
    """
    if node.kind != "map":
        raise _fail(
            INVALID_CONVERSION_METADATA, f"{name} must be a mapping", node.location
        )
    fields: dict[str, _Node] = {}
    for key, value in zip(node.children[::2], node.children[1::2], strict=True):
        if key.kind != "str" or key.value not in {"files", SCOPE}:
            raise _fail(
                INVALID_CONVERSION_METADATA,
                f"{name} holds only files and scope",
                key.location,
            )
        fields[key.value] = value
    files = fields.get("files", node)
    if files.kind != "seq" or not files.children:
        raise _fail(
            INVALID_CONVERSION_METADATA,
            f"{name}.files must be a non-empty list",
            files.location,
        )
    scope = fields.get(SCOPE)
    if scope is not None and (
        scope.kind != "str" or scope.value not in {"document", "run"}
    ):
        raise _fail(
            INVALID_CONVERSION_METADATA,
            f"{name}.scope must be document or run",
            scope.location,
        )
    selected = "document" if scope is None else scope.value
    origin = Origin(
        preset, (scope or node).location, setting=DATA_SCOPE, stated=selected
    )
    allowed: dict[str, DataFile] = {}
    for index, item in enumerate(files.children):
        label = f"{name}.files[{index}]"
        path = _data_path(label, item)
        if path in allowed:
            first = allowed[path].origins[0]
            raise InvalidMetadata(
                Diagnostic(
                    ERROR,
                    f"{label} names {item.value!r}, also listed as {first.stated!r}",
                    INVALID_CONVERSION_METADATA,
                    location=item.location,
                    related=(
                        RelatedLocation(
                            first.document,
                            first.location.line,
                            first.location.column,
                            f"first lists {first.stated!r}",
                        ),
                    ),
                )
            )
        allowed[path] = DataFile(
            path,
            (Origin(preset, item.location, setting=DATA_FILES, stated=item.value),),
        )
    return DataDeclaration(tuple(allowed.values()), selected, (origin,))


def _data_path(name: str, node: _Node) -> str:
    """A file's canonical path from its declaration using `closure.resolve`."""
    from prosiform.closure import Unresolvable, components, resolve

    message = f"{name} must name a relative .yaml or .json file"
    written = components(node.value)
    if not _one_line(node) or written.query is not None or written.fragment is not None:
        raise _fail(INVALID_CONVERSION_METADATA, message, node.location)
    try:
        found = resolve(node.value, posixpath.dirname(node.location.file))
    except Unresolvable as error:
        raise _fail(INVALID_CONVERSION_METADATA, message, node.location) from error
    if found.external or not (found.walk or "").endswith((".yaml", ".json")):
        raise _fail(INVALID_CONVERSION_METADATA, message, node.location)
    return found.path


def _substitution(name: str, node: _Node) -> tuple[str, list[_Node], Location | None]:
    """Read required ordered pairs and optional document or run scope.

    The value is a mapping containing only pairs and scope. Pairs is a list;
    scope defaults to document. The third value locates a stated scope's
    key, and is None where none is stated. `_subst` validates each pair
    and the YAML reader rejects duplicate keys.
    """
    if node.kind != "map":
        raise _fail(
            INVALID_CONVERSION_METADATA, f"{name} must be a mapping", node.location
        )
    fields: dict[str, _Node] = {}
    keys: dict[str, Location] = {}
    for key, value in zip(node.children[::2], node.children[1::2], strict=True):
        if key.kind != "str" or key.value not in {"pairs", SCOPE}:
            raise _fail(
                INVALID_CONVERSION_METADATA,
                f"{name} holds only pairs and scope",
                key.location,
            )
        fields[key.value] = value
        keys[key.value] = key.location
    if "pairs" not in fields or fields["pairs"].kind != "seq":
        raise _fail(
            INVALID_CONVERSION_METADATA,
            f"{name}.pairs must be a list",
            fields.get("pairs", node).location,
        )
    scope = fields.get(SCOPE)
    if scope is not None and (
        scope.kind != "str" or scope.value not in {"document", "run"}
    ):
        raise _fail(
            INVALID_CONVERSION_METADATA,
            f"{name}.scope must be document or run",
            scope.location,
        )
    return (
        "document" if scope is None else scope.value,
        fields["pairs"].children,
        keys.get(SCOPE),
    )


def _choice(name: str, node: _Node) -> tuple[str | None, str]:
    """Read a plain choice line or the exact group/states choice mapping.

    `_one_line` owns line validation and `choice_groups.group_identity` owns
    local group names. Declaration errors retain their physical value location.
    """
    if _one_line(node):
        return None, node.value
    if node.kind == "map":
        fields = {
            key.value: value
            for key, value in zip(node.children[::2], node.children[1::2], strict=True)
            if key.kind == "str"
        }
        if len(node.children) == 4 and set(fields) == {"group", "states"}:
            group, states = fields["group"], fields["states"]
            if group.kind == "str" and _one_line(states):
                try:
                    return group_identity(group.value), states.value
                except ValueError as invalid:
                    raise _fail(
                        INVALID_CONVERSION_METADATA,
                        f"{name}.group: {invalid}",
                        group.location,
                    ) from invalid
    raise _fail(
        INVALID_CONVERSION_METADATA,
        f"{name} must be a non-empty string holding no line break, or a mapping "
        "holding exactly group and states, each a valid string",
        node.location,
    )


def _fragment(node: _Node) -> bool:
    """Whether one value is a string naming a section of its own document alone."""
    return (
        _one_line(node)
        and node.value.startswith("#")
        and len(node.value) > 1
        and "#" not in node.value[1:]
    )


def _models(node: _Node) -> bool:
    """Whether a mapping has string keys and values accepted by `_one_line`."""
    return node.kind == "map" and all(_one_line(one) for one in node.children)


def _one_line(node: _Node) -> bool:
    """Whether one value is a non-empty string holding no line break."""
    return node.kind == "str" and node.value.splitlines() == [node.value]


def _level(node: _Node) -> int | None:
    """A heading level from 1 through 6 one integer scalar states, or None."""
    level = (
        _scalar(node.value, PREFIX + "int", True, node.location)[1]
        if node.kind == "int"
        else None
    )
    if not isinstance(level, Decimal) or not 1 <= level <= 6:
        return None
    return int(level)


def _pair(name: str, entry: _Node, shape: str, noun: str) -> tuple[_Node, _Node]:
    """One single-entry mapping's string key and its value, or the entry's refusal.

    `shape` completes the sentence stating what the entry must be, and
    `noun` names what its key names.
    """
    if entry.kind != "map" or len(entry.children) != 2:
        raise _fail(
            INVALID_CONVERSION_METADATA, f"{name} must be {shape}", entry.location
        )
    key, value = entry.children
    if key.kind != "str":
        raise _fail(
            INVALID_CONVERSION_METADATA,
            f"{name} must name its {noun} with a string key",
            entry.location,
        )
    return key, value


def _membership(preset: str, name: str, entry: _Node) -> Membership:
    """A named group membership validated from one preset entry.

    `_pair` owns entry shape, `tags.single_line` owns printable names,
    `heading.worded` identifies a word and `_level` validates depth.
    A group name carrying a colon or slash is invalid metadata.
    """
    group, depth = _pair(
        name,
        entry,
        "a mapping holding one group and its depth, as {<group>: <depth>}",
        "group",
    )
    if not single_line(group.value) or any(char in ":/" for char in group.value):
        raise _fail(
            INVALID_CONVERSION_METADATA,
            f"{name} must name a group printable, single-line and nonblank, "
            "without ':' or '/'",
            group.location,
        )
    if not worded(group.value):
        raise _fail(
            INVALID_CONVERSION_METADATA,
            f"{name} must name a group carrying a word, since its title case "
            "is the group's heading; name the group with a character other "
            "than a hyphen, an underscore or whitespace",
            group.location,
        )
    level = _level(depth)
    if level is None:
        raise _fail(
            INVALID_CONVERSION_METADATA,
            f"{name} for group {group.value!r} must be an integer from 1 through 6",
            depth.location,
        )
    return Membership(preset, group.value, level, group.location, depth.location)


def _imports(name: str, node: _Node) -> tuple[Import, ...]:
    """Each preset each entry of an import list names, in declaration order.

    Each entry maps one file path to a non-empty list of selectors. The
    path and selectors are non-empty single-line strings. An entry lists
    a selector once, compared after trimming and case folding, the first
    listing as a related location. `imports.Resolver` owns path
    resolution and selection.
    """
    if node.kind != "seq":
        raise _fail(
            INVALID_CONVERSION_METADATA,
            f"{name} must be a list of imports, each as "
            "{shared/settings.yaml: [strict]}",
            node.location,
        )
    imported: list[Import] = []
    shape = "a mapping of one file to its selectors, as {settings.yaml: [strict]}"
    for at, entry in enumerate(node.children):
        label = f"{name}[{at}]"
        path, selectors = _pair(label, entry, shape, "settings file")
        if (
            not _one_line(path)
            or selectors.kind != "seq"
            or not selectors.children
            or not all(_one_line(one) for one in selectors.children)
        ):
            raise _fail(
                INVALID_CONVERSION_METADATA,
                f"{label} must map a non-empty one-line file path to a non-empty "
                "list of non-empty one-line selectors",
                entry.location,
            )
        listed: dict[str, _Node] = {}
        for item in selectors.children:
            first = listed.setdefault(item.value.strip().casefold(), item)
            if first is not item:
                raise InvalidMetadata(
                    Diagnostic(
                        ERROR,
                        f"{label} lists {item.value!r}, which it "
                        f"already lists as {first.value!r}; an entry names each "
                        "preset once",
                        INVALID_CONVERSION_METADATA,
                        location=item.location,
                        related=(
                            RelatedLocation(
                                first.location.file,
                                first.location.line,
                                first.location.column,
                                f"first lists {first.value!r}",
                            ),
                        ),
                    )
                )
            imported.append(
                Import(path.value, item.value, item.location, entry.location)
            )
    return tuple(imported)


def _subst(name: str, entry: _Node, preset: str) -> Subst:
    """One nonempty string-to-string substitution from an entry, `preset` declaring it.

    `_pair` owns the entry shape; `cli.substs` owns reference validation.
    """
    shape = (
        "a mapping holding one original reference and its substitute, "
        "as {rules.md: stub.md}"
    )
    original, substitute = _pair(name, entry, shape, "original reference")
    if substitute.kind != "str" or not original.value or not substitute.value:
        raise _fail(
            INVALID_CONVERSION_METADATA,
            f"{name} must map a nonempty original reference to a nonempty "
            "substitute written as a string",
            entry.location,
        )
    return Subst(
        original.value,
        substitute.value,
        entry.location,
        (
            Origin(
                preset,
                entry.location,
                (),
                original.value,
                f"{original.value} -> {substitute.value}",
            ),
        ),
    )
