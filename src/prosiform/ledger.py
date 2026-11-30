"""Project one build's captured records into its ledger, and serialize it.

`project` reads the bundles a run built, the sources it captured and its
invocation, and returns the ledger as data; `serialize` writes that data
as the ledger's YAML text. Neither reads rendered Markdown: every value
comes from the capture and provenance records `cli.Bundled` retains.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from importlib.metadata import version
from io import StringIO
from typing import TYPE_CHECKING, Any

from ruamel.yaml import YAML
from ruamel.yaml.comments import CommentedMap, CommentedSeq
from ruamel.yaml.scalarstring import DoubleQuotedScalarString

from prosiform import PROFILE
from prosiform.closure import Reference, level_of, level_origins, matching_presets
from prosiform.limits import BUDGETS, Limits
from prosiform.metadata import DEFAULT, Conversion
from prosiform.provenance import Range, Record
from prosiform.source import ENCODING, Capture, hashed

if TYPE_CHECKING:
    from prosiform.cli import Bundled

SCHEMA = 1
"""The schema number this build writes."""

TOOL = "pf"

ENTRY = "entry"
DISPATCHED = "dispatched"
CONTENT = "content"
METADATA = "metadata"


class Unrecorded(Exception):
    """A record names a source the run captured no bytes of."""

    def __init__(self, path: str, bundle: str) -> None:
        super().__init__(
            f"the bundle {bundle!r} carries {path!r}, which the run captured "
            f"no bytes of"
        )
        self.path = path
        self.bundle = bundle


@dataclass(frozen=True)
class Invocation:
    """The command line's `entry` as written, its `picks` in order and the
    `limits` in force."""

    entry: str
    picks: tuple[str, ...]
    limits: Limits


def reference(path: str, fragment: str | None = None) -> str:
    """A path and fragment written so the reference grammar reads them back.

    The reference grammar splits the fragment off before it decodes the
    path, so `%` and `#` in the path are percent-encoded.
    """
    written = path.replace("%", "%25").replace("#", "%23")
    return written if fragment is None else f"{written}#{fragment}"


def in_force(conversion: Conversion, tags: frozenset[str]) -> list[str]:
    """The presets in force under `tags`, in layering order.

    `default` stands first beneath every selection, then each named
    preset `closure.matching_presets` selects, in declaration order.
    """
    return [DEFAULT, *(one.name for one in matching_presets(conversion, tags))]


def group_tags(placed: Sequence[Reference]) -> frozenset[str]:
    """The tags a document's group is selected by: those of every placing reference.

    `cli.governing` holds the placing references to one selection, so
    their union is the selection each states.
    """
    return frozenset().union(*(one.tags for one in placed))


def placing(one: "Bundled", part: Range) -> Reference | None:
    """The reference that placed one region in the bundle.

    A region of a document's own group is placed by the first reference
    `included` places; a composed copy by the first composing reference
    carrying its tags.
    """
    if part.selecting is None:
        held = one.placed.get(part.path, ())
        return held[0] if held else None
    return next(
        (
            each
            for each in one.references.get(part.path, ())
            if each.composes and each.tags == part.selecting
        ),
        None,
    )


@dataclass(frozen=True)
class Row:
    """One content entry's identity: its source, presets, group and choices."""

    source: str
    presets: tuple[str, ...]
    group: tuple[str, int] | None
    choices: tuple[tuple[str | None, str], ...]


def carried(one: "Bundled") -> list[tuple[Row, tuple[int, int], tuple[str, ...]]]:
    """Each content entry of one bundle, its physical lines and its placement slot.

    An entry is one source carried under one set of presets and one
    group; its lines run from the first to the last physical source
    line any of its regions carries, frontmatter lines counted. Entries
    stand in the order the bundle first carries each. The slot names
    the written reference that placed the entry, for `ordered_sources`.
    """
    found: dict[Row, tuple[int, int]] = {}
    slots: dict[Row, tuple[str, ...]] = {}
    for record in one.records:
        group = None if record.merged is None else (record.path, record.merged)
        for part in parts(record):
            source = one.read[part.path]
            tags = (
                group_tags(one.placed.get(part.path, ()))
                if part.selecting is None
                else part.selecting
            )
            presets = in_force(source.conversion, tags)
            alternatives = tuple(
                (each.choice_group, each.name)
                for each in matching_presets(source.conversion, tags)
                if each.choice is not None
            )
            row = Row(part.path, tuple(presets), group, alternatives)
            removed = set(part.removed)
            lines = [
                source.first_line + at for at in range(*part.lines) if at not in removed
            ]
            if not lines:
                continue
            low, high = found.get(row, (lines[0], lines[-1]))
            found[row] = (min(low, lines[0]), max(high, lines[-1]))
            if row not in slots:
                by = placing(one, part)
                slots[row] = (
                    ("", one.name, part.path)
                    if by is None or by.origin is None
                    else (by.origin, by.original)
                )
    return [(row, lines, slots[row]) for row, lines in found.items()]


def parts(record: Record) -> list[Range]:
    """The source regions one group carries, in emission order."""
    return [one for one in record.parts if isinstance(one, Range)]


def ordered_sources(
    bundles: Sequence["Bundled"], captured: Mapping[str, Capture]
) -> list[tuple[str, str]]:
    """Each captured source with its use, in the ledger's order.

    Each source a bundle carries stands first, in placement order across
    the run: bundles in ledger order, each bundle's entries in the order
    it carries them, a source standing at the first written reference
    placing it. One written reference placing different sources in
    different bundles, as an alternative's pair does, holds them together
    in bundle order. Each captured source no bundle carries follows, in
    path order.
    """
    slots: dict[tuple[str, ...], list[str]] = {}
    for one in bundles:
        for row, _lines, slot in carried(one):
            held = slots.setdefault(slot, [])
            if row.source not in held:
                held.append(row.source)
    placed: list[str] = []
    for held in slots.values():
        placed.extend(path for path in held if path not in placed)
    for path in placed:
        if path not in captured:
            owner = next(
                one.name
                for one in bundles
                if any(row.source == path for row, _l, _s in carried(one))
            )
            raise Unrecorded(path, owner)
    rest = sorted(path for path in captured if path not in placed)
    return [(path, CONTENT) for path in placed] + [(path, METADATA) for path in rest]


def text(value: str) -> DoubleQuotedScalarString:
    """One string, written double-quoted."""
    quoted: DoubleQuotedScalarString = DoubleQuotedScalarString(value)
    return quoted


def flow(values: Sequence[Any]) -> CommentedSeq:
    """A list of scalars, written on one line."""
    written = CommentedSeq(values)
    written.fa.set_flow_style()
    return written


def mapping(*pairs: tuple[str, Any]) -> CommentedMap:
    """A mapping whose keys stand in the order given, the schema's order."""
    return CommentedMap(pairs)


def levels(entry: "Bundled") -> CommentedSeq:
    """The run's level map, by name in code-point order, with each origin.

    `closure.level_origins` names the presets holding each level; the
    first is its origin and each further one stands under `also`. Every
    declaration is the entry document's.
    """
    assert entry.entry is not None
    document = entry.entry.path
    held = level_origins(entry.entry.tags, entry.read[document].conversion)
    rows = CommentedSeq()
    for one in sorted(held, key=lambda each: each.name):
        first, *further = one.presets
        row = mapping(
            ("name", text(one.name)),
            ("model", text(one.model)),
            ("declared", text(document)),
            ("preset", text(first)),
        )
        if further:
            row["also"] = CommentedSeq(
                mapping(("declared", text(document)), ("preset", text(preset)))
                for preset in further
            )
        rows.append(row)
    return rows


def stubs(entry: "Bundled") -> CommentedSeq:
    """Each stub the entry puts in force, in the entry's declaration order."""
    assert entry.entry is not None
    document = entry.entry.path
    conversion = entry.read[document].conversion
    return CommentedSeq(
        mapping(
            ("name", text(one.name)),
            ("states", text(one.stub)),
            ("declared", text(document)),
        )
        for one in matching_presets(conversion, entry.entry.tags)
        if one.stub is not None
    )


def bundle(one: "Bundled", role: str) -> CommentedMap:
    """One bundle's file, hash, role, selection, level and content entries.

    A dispatched bundle whose document has a level records it and the
    model the run's level map names for it.
    """
    assert one.entry is not None
    conversion = one.read[one.entry.path].conversion
    written = mapping(
        ("file", text(one.name)),
        ("sha256", text(hashed(one.text.encode(ENCODING)))),
        ("role", text(role)),
        ("document", text(reference(one.selection.path, one.selection.fragment))),
        (
            "selected",
            flow(
                [
                    text(preset.name)
                    for preset in conversion.presets
                    if preset.name in one.selection.presets
                ]
            ),
        ),
    )
    level = level_of(one.entry.tags, conversion) if role == DISPATCHED else None
    if level is not None:
        written["level"] = text(level)
        written["model"] = text(dict(one.models)[level])
    written["content"] = CommentedSeq(
        entry(row, lines) for row, lines, _ in carried(one)
    )
    return written


def entry(row: Row, lines: tuple[int, int]) -> CommentedMap:
    """One content entry, its optional group and choices absent where it has none."""
    written = mapping(
        ("source", text(row.source)),
        ("lines", flow(list(lines))),
        ("presets", flow([text(name) for name in row.presets])),
    )
    if row.group is not None:
        written["group"] = mapping(
            ("name", text(row.group[0])), ("depth", row.group[1])
        )
    if row.choices:
        written["choices"] = CommentedSeq(
            mapping(
                *((("group", text(group)),) if group is not None else ()),
                ("alternative", text(alternative)),
            )
            for group, alternative in row.choices
        )
    return written


def project(
    invocation: Invocation,
    bundles: Sequence["Bundled"],
    captured: Mapping[str, Capture],
) -> CommentedMap:
    """The ledger of one build, from its records.

    `bundles` holds the entry's bundle first, then each dispatched bundle
    in the order the run built them, which is the ledger's bundle order.
    `captured` holds each source the run read, once. A source a bundle
    carries that `captured` lacks raises `Unrecorded`. An optional field
    is absent where the build has nothing for it.
    """
    first = bundles[0]
    ledger = mapping(
        ("schema", SCHEMA),
        (
            "build",
            mapping(
                ("tool", text(TOOL)),
                ("version", text(version("prosiform"))),
                ("profile", text(PROFILE)),
            ),
        ),
        (
            "invocation",
            mapping(
                ("entry", text(invocation.entry)),
                ("picks", flow([text(one) for one in invocation.picks])),
                (
                    "budgets",
                    mapping(
                        *(
                            (budget.name, invocation.limits.of(budget))
                            for budget in BUDGETS
                        )
                    ),
                ),
            ),
        ),
    )
    held = levels(first)
    if held:
        ledger["levels"] = held
    standing = stubs(first)
    if standing:
        ledger["stubs"] = standing
    ledger["sources"] = CommentedSeq(
        mapping(
            ("path", text(path)),
            ("sha256", text(captured[path].digest)),
            ("use", text(use)),
        )
        for path, use in ordered_sources(bundles, captured)
    )
    ledger["bundles"] = CommentedSeq(
        bundle(one, ENTRY if one is first else DISPATCHED) for one in bundles
    )
    return ledger


def serialize(ledger: CommentedMap) -> str:
    """The ledger's YAML text.

    One YAML 1.2 mapping: each string double-quoted, each integer plain,
    a list of scalars on one line and a list of mappings as a block; a
    mapping indents two spaces and a block list's dash stands two spaces
    in from its key. No line is folded, so a long string stays one scalar.
    """
    writer = YAML()
    writer.indent(mapping=2, sequence=4, offset=2)
    writer.width = 2**31 - 1
    writer.allow_unicode = True
    out = StringIO()
    writer.dump(ledger, out)
    return out.getvalue()
