"""Project one build's captured records into its ledger, serialize it, and read it.

`project` reads the bundles a run built, the sources it captured and its
invocation, and returns the ledger as data; `serialize` writes that data
as the ledger's YAML text, and `digest` the checksum line published
beside it. Neither reads rendered Markdown: every value comes from the
capture and provenance records `cli.Bundled` retains. `read` takes a
published ledger's text back as data, held to the schema this build
writes.
"""

import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from importlib.metadata import version
from io import StringIO
from typing import TYPE_CHECKING, Any
from urllib.parse import quote

from markdown_it.token import Token
from ruamel.yaml import YAML
from ruamel.yaml.comments import CommentedMap, CommentedSeq
from ruamel.yaml.scalarstring import DoubleQuotedScalarString

from prosiform import PROFILE
from prosiform.bundle import document_title, source_fragments
from prosiform.closure import (
    Redirect,
    Reference,
    Served,
    Unresolvable,
    alternatives_of,
    briefing,
    components,
    identity,
    inside,
    level_of,
    level_origins,
    matching_presets,
    resolve,
    withholding,
)
from prosiform.data_links import Contribution
from prosiform.data_selection import pointer
from prosiform.data_selection import target as data_target
from prosiform.dispatch import Dispatched, links_in, region_of
from prosiform.limits import BUDGETS, NESTING, Limits
from prosiform.metadata import (
    DEFAULT,
    Conversion,
    InvalidMetadata,
    Origin,
    coalesced,
    loaded,
)
from prosiform.profile import is_markdown, parse
from prosiform.provenance import (
    FILENAME_WRAPPER,
    MEMBER_OVERVIEW,
    Deferral,
    Generated,
    Located,
    Placing,
    Preamble,
    Range,
    Record,
)
from prosiform.source import ENCODING, HEADING_OPEN, Capture, SourceTokens, hashed
from prosiform.source import regions as source_regions
from prosiform.tags import names as tag_names
from prosiform.tags import picks

if TYPE_CHECKING:
    from prosiform.cli import Bundled, Governed

SCHEMA = 1
"""The schema number for a run with only Markdown contributions."""

DATA_SCHEMA = 2
"""The schema number for a run carrying at least one structured contribution."""

TOOL = "pf"

LEDGER_FILE = "ledger.yaml"
"""The ledger's name within the run's folder."""

DIGEST_FILE = f"{LEDGER_FILE}.sha256"
"""The ledger digest's name within the run's folder."""

TITLE_HOLDERS = (FILENAME_WRAPPER, MEMBER_OVERVIEW)
"""The generated headings that absorb a document's title."""

ENTRY = "entry"
DISPATCHED = "dispatched"
LINKED = "linked"
CONTENT = "content"
METADATA = "metadata"
ROUTING = "routing"
STAND_IN = "stand-in"
DOCUMENT_SCOPE = "document"
RUN_SCOPE = "run"
INLINE = "inline"
REUSABLE = "reusable"


class Unrecorded(Exception):
    """A record names a source the run captured no bytes of."""

    def __init__(self, path: str, bundle: str) -> None:
        super().__init__(
            f"the bundle {bundle!r} carries {path!r}, which the run captured "
            f"no bytes of"
        )
        self.path = path
        self.bundle = bundle


class Undeclared(Exception):
    """A bundle served a substitution no pair in force for it declares."""

    def __init__(self, served: Redirect, bundle: str) -> None:
        super().__init__(
            f"the bundle {bundle!r} redirected {served.would!r} to "
            f"{served.resolved!r}, which no pair in force for it declares"
        )
        self.served = served
        self.bundle = bundle


@dataclass(frozen=True)
class Substituted:
    """One pair a bundle's references used, with its origins and scope.

    `key` and `substitute` are written as references. `kind` is `routing`
    for a route and `stand-in` for a trial stub's pair. `origins` holds
    each declaration stating it, the first its origin. `scope` is the
    reach it served with: `document` for the pairs a writer's own
    presets put in force, `run` for the entry's configuration and trial
    pairs. A pair serves only at the scope its receiving presets
    declare, so `scope` is its declared scope as well.
    """

    key: str
    substitute: str
    kind: str
    origins: tuple[Origin, ...]
    scope: str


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


@dataclass(frozen=True)
class Row:
    """One content entry's identity: its source, presets, group and choices."""

    source: str
    presets: tuple[str, ...]
    group: tuple[str, int] | None
    choices: tuple[tuple[str | None, str], ...]


def carried(one: "Bundled") -> list[tuple[Row, tuple[int, int]]]:
    """Each content entry of one bundle and its physical lines.

    An entry is one source carried under one set of presets and one
    group; its lines run from the first to the last physical source
    line any of its regions carries, frontmatter lines counted. Entries
    stand in the order the bundle first carries each.
    """
    found: dict[Row, tuple[int, int]] = {}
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
    return list(found.items())


def parts(record: Record) -> list[Range]:
    """The source regions one group carries, in emission order."""
    return [one for one in record.parts if isinstance(one, Range)]


def replaced_headings(
    one: "Bundled", writer: str, tokens: SourceTokens, held: Sequence[Range]
) -> list[tuple[Token, frozenset[str] | None]]:
    """Each selected heading of the writer the bundle emits generated structure for.

    Such a heading carries no range, and its links are read under the
    selection it belongs to. The writer's `bundle.document_title` is one
    where a heading `TITLE_HOLDERS` names answers its fragment, as
    `bundle.file_group` and `grouping.overview` record an absorbed title.
    A composed copy's opening heading, which the copy replaces, is the
    heading region standing before that copy's first carried range and
    carried by no range of that copy.
    """
    found: list[tuple[Token, frozenset[str] | None]] = []
    copies: dict[tuple[Placing, frozenset[str] | None], list[list[int]]] = {}
    for part in held:
        copies.setdefault((part.placing, part.selecting), []).append(list(part.lines))
    title = document_title(tokens)
    own = [
        lines
        for (placing, _tags), held_lines in copies.items()
        if not placing
        for lines in held_lines
    ]
    if title is not None and title.map not in own:
        fragment = (writer, source_fragments(tokens)[id(title)])
        if any(
            isinstance(heading, Generated)
            and heading.kind in TITLE_HOLDERS
            and fragment in heading.answers
            for record in one.records
            for heading in (*record.headings, *record.parts)
        ):
            found.append((title, None))
    for (placing, selecting), carried_lines in copies.items():
        if not placing:
            continue
        start = min(lines[0] for lines in carried_lines)
        before = [
            region
            for region in source_regions(tokens)
            if region.map is not None and region.map[0] < start
        ]
        if (
            before
            and before[-1].type == HEADING_OPEN
            and before[-1].map not in carried_lines
        ):
            found.append((before[-1], selecting))
    return found


def written_links(
    one: "Bundled", writer: str, parsed: Callable[[str], SourceTokens]
) -> list[tuple[Located, tuple[str, ...]]]:
    """Each link one writer's carried regions write, with the documents it includes.

    Each region the bundle carries of the writer, a `provenance.Preamble`
    aside since a preamble is context its links reach nothing from, is
    read by `dispatch.links_in` over the tokens `parsed` gives the
    writer's text.
    A link `closure.withholding` recognizes includes nothing; any other
    is resolved by `closure.inside` under the mapping its region's
    selection takes, as the bundle resolved it, and a link no document
    answers includes none. A heading the bundle replaces with generated
    structure is read too, as `replaced_headings` finds it. A link two
    copies carry is one link, including what each
    copy resolves to, in the order the bundle carries them. Links stand
    in source order. A writer the bundle carries no region of writes
    none here.
    """
    held_parts = [
        part
        for record in one.records
        for part in parts(record)
        if part.path == writer and not isinstance(part, Preamble)
    ]
    if not held_parts:
        return []
    source = one.read[writer]
    tokens = parsed(source.text)
    reading = [
        *((region_of(tokens, part), part.selecting) for part in held_parts),
        *replaced_headings(one, writer, tokens, held_parts),
    ]
    found: dict[Located, list[str]] = {}
    for region, selecting in reading:
        mapping = one.mapping().composed(writer, selecting).unrecorded()
        for written in links_in(writer, source, tokens, region):
            held = found.setdefault(written.at, [])
            if withholding(written.opening):
                continue
            try:
                named = inside(writer, written.destination, mapping)
            except Unresolvable:
                continue
            if not named.external and named.path not in held:
                held.append(named.path)
    return sorted((at, tuple(held)) for at, held in found.items())


@dataclass(frozen=True)
class Reached:
    """What one bundle's written links reach: `carries` the sources it
    carries lines of, and `sent` the targets each prebuilt link reaches."""

    carries: frozenset[str]
    sent: Mapping[Located, tuple[str, ...]]


def reached(one: "Bundled") -> Reached:
    """The sources one bundle carries and the targets its prebuilt links reach."""
    sent: dict[Located, list[str]] = {}
    for each in (*one.dispatches, *one.follows):
        held = sent.setdefault(each.link.at, [])
        if each.link.reference.path not in held:
            held.append(each.link.reference.path)
    return Reached(
        frozenset(row.source for row, _lines in carried(one)),
        {at: tuple(held) for at, held in sent.items()},
    )


def ordered_sources(
    bundles: Sequence["Bundled"], captured: Mapping[str, Capture], budget: int
) -> list[tuple[str, str]]:
    """Each captured source with its use, in the ledger's order.

    Each source a bundle carries stands first, in placement order across
    the run: the entry, then each source at the first reference naming
    it, a dispatch's among them, reading the content every bundle
    carries of each placed source in the order the sources were placed,
    each in source order. A written link places, in each bundle reading
    it in ledger bundle order, the targets it dispatches to there or
    the sources it includes that the bundle carries, so one reference naming
    different sources in different bundles, as an alternative's pair
    does, holds them together. Only a source some bundle carries lines
    of stands here; one no link reading places follows in the order the
    bundles carry it. Each captured source no bundle carries follows, in
    path order. `budget` is the run's nesting budget, and each distinct
    text the bundles carry is parsed once under it.
    """
    parses: dict[str, SourceTokens] = {}

    def parsed(text: str) -> SourceTokens:
        """The one parse of `text` every bundle carrying it reads."""
        if text not in parses:
            parses[text] = parse(text, budget)
        return parses[text]

    held = [reached(one) for one in bundles]
    placed = {bundles[0].selection.path}
    order = list(placed)
    for writer in order:
        links: dict[Located, list[tuple[int, tuple[str, ...]]]] = {}
        for index, one in enumerate(bundles):
            for at, named in written_links(one, writer, parsed):
                links.setdefault(at, []).append((index, named))
        for at in sorted(links):
            for index, named in links[at]:
                sent = held[index].sent.get(at)
                if sent is None:
                    sent = tuple(path for path in named if path in held[index].carries)
                for path in sent:
                    if path not in placed:
                        placed.add(path)
                        order.append(path)
    carrying: dict[str, str] = {}
    for one in bundles:
        for row, _lines in carried(one):
            carrying.setdefault(row.source, one.name)
    for one in bundles:
        for selection in one.data:
            writer = selection.location.file
            if writer not in captured:
                raise Unrecorded(writer, one.name)
            carrying.setdefault(selection.target.reference.path, one.name)
    content = [path for path in order if path in carrying]
    content += [path for path in carrying if path not in content]
    for path in content:
        if path not in captured:
            raise Unrecorded(path, carrying[path])
    rest = sorted(path for path in captured if path not in content)
    return [(path, CONTENT) for path in content] + [(path, METADATA) for path in rest]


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


def declared(origin: Origin) -> list[tuple[str, Any]]:
    """One declaration's document and preset."""
    return [("declared", text(origin.document)), ("preset", text(origin.preset))]


def importing(origin: Origin) -> list[tuple[str, Any]]:
    """The presets importing one declaration, absent where its receiver states it."""
    if not origin.imports:
        return []
    return [
        (
            "imports",
            CommentedSeq(
                mapping(("document", text(document)), ("preset", text(preset)))
                for document, preset in origin.imports
            ),
        )
    ]


def originated(row: CommentedMap, origins: Sequence[Origin]) -> CommentedMap:
    """A row closed by its origin's importing presets and each further declaration.

    Each further declaration stating the value stands under `also`, with
    its document, preset and importing presets.
    """
    first, *further = origins
    for key, value in importing(first):
        row[key] = value
    if further:
        row["also"] = CommentedSeq(
            mapping(*declared(origin), *importing(origin)) for origin in further
        )
    return row


def levels(entry: "Bundled") -> CommentedSeq:
    """The run's level map, by name in code-point order, with each origin.

    `closure.level_origins` names the declarations holding each level;
    the first is its origin and each further one stands under `also`.
    """
    assert entry.entry is not None
    document = entry.entry.path
    held = level_origins(entry.entry.tags, entry.read[document].conversion)
    rows = CommentedSeq()
    for one in sorted(held, key=lambda each: each.name):
        row = originated(
            mapping(
                ("name", text(one.name)),
                ("model", text(one.model)),
                *declared(one.origins[0]),
            ),
            one.origins,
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


def serving(
    one: "Bundled", entry: "Bundled", served: Redirect, *, occurrence: bool = False
) -> "Governed":
    """The pair in force that served one substitution a bundle performed.

    A writer's own pair is in force for its group or one of its composed
    copies in this bundle; the entry's configuration and trial pairs are
    the run's, held by the entry's bundle. A served substitution no pair
    declares raises `Undeclared`. Occurrence evidence identifies the
    declaration through the origins of its selected pair.
    """
    document, key = served.pair
    if served.layer == DOCUMENT_SCOPE:
        held = [
            one.pairs.get(document, {}).get(key),
            *(
                pairs.get(key)
                for (path, _tags), pairs in one.copied.items()
                if path == document
            ),
        ]
    else:
        trial = served.layer == "trial"
        held = [
            pair
            for named, pair in entry.run_pairs
            if named == key and pair.routing != trial
        ]
    for pair in held:
        if (
            pair is not None
            and identity(pair.substitute) == served.declared
            and (
                not occurrence or pair.substitute.substitution_origins == served.origins
            )
        ):
            return pair
    raise Undeclared(served, one.name)


def substitutions(one: "Bundled", entry: "Bundled") -> list[Substituted]:
    """Each pair one bundle's references used, in the order it first used each.

    The bundle's own record, `cli.Bundled.substitution`, holds what it
    served, so a pair two bundles use is a row of each, and a pair two
    references of one bundle use is one row. Structured uses supply the
    origins of their actual receipts across all participating selections.
    Each further origin stands in path and declaration order.
    """
    data_uses: dict[tuple[Served, str, str], list[Redirect]] = {}
    for selection in one.data:
        receipt = selection.redirect
        if receipt is not None:
            data_uses.setdefault(
                (receipt.pair, receipt.declared, receipt.layer), []
            ).append(receipt)
    rows: list[Substituted] = []
    for served in one.substitution.redirects.targets():
        _document, key = served.pair
        receipts = data_uses.get((served.pair, served.declared, served.layer))
        if receipts is None:
            pair = serving(one, entry, served)
            origins = coalesced(
                origin
                for _preset, held in pair.declarations or ((pair.preset, pair.pair),)
                for origin in held.origins
            )
        else:
            pair = serving(one, entry, receipts[0], occurrence=True)
            origins = coalesced(
                origin for receipt in receipts for origin in receipt.origins
            )
        rows.append(
            Substituted(
                reference(*key),
                reference(pair.substitute.path, pair.substitute.fragment),
                ROUTING if pair.routing else STAND_IN,
                origins,
                DOCUMENT_SCOPE if served.layer == DOCUMENT_SCOPE else RUN_SCOPE,
            )
        )
    return rows


def substitution(row: Substituted) -> CommentedMap:
    """One substitution row; each further declaration stating it stands under `also`."""
    return originated(
        mapping(
            ("key", text(row.key)),
            ("substitute", text(row.substitute)),
            ("kind", text(row.kind)),
            *declared(row.origins[0]),
            ("scope", text(row.scope)),
        ),
        row.origins,
    )


def data_path(path: str, keys: Sequence[str] | None = None) -> CommentedMap:
    """A structured file and, where present, its exact decoded key tokens."""
    row = mapping(("path", text(path)))
    if keys is not None:
        row["pointer"] = flow([text(key) for key in keys])
    return row


def data_substitution(
    one: "Bundled", first: "Bundled", receipt: Redirect
) -> CommentedMap:
    """The exact declared pair, layer and origin that supplied one use."""
    owner, (path, fragment) = receipt.pair
    held = serving(one, first, receipt, occurrence=True)
    replacement = held.substitute
    written = components(held.pair.substitute)
    return mapping(
        ("owner", text(owner)),
        ("layer", text(receipt.layer)),
        ("scope", text(held.scope)),
        ("key", data_path(path, None if fragment is None else pointer(fragment))),
        (
            "substitute",
            data_path(
                replacement.path,
                None
                if not written.fragment or replacement.fragment is None
                else pointer(replacement.fragment),
            ),
        ),
        (
            "declarations",
            CommentedSeq(
                mapping(
                    *declared(origin),
                    ("line", origin.location.line),
                    ("column", origin.location.column),
                    *importing(origin),
                )
                for origin in receipt.origins
            ),
        ),
    )


def data_row(one: "Bundled", first: "Bundled", selection: Contribution) -> CommentedMap:
    """Project a structured use and its caller positions in emission order."""
    at = selection.location
    requested, effective = selection.requested, selection.target
    callers = selection.placing or selection.callers
    row = mapping(
        ("writer", text(at.file)),
        ("line", at.line),
        ("column", at.column),
        ("reference", text(requested.reference.original)),
        ("requested", data_path(requested.reference.path, requested.pointer)),
        ("effective", data_path(effective.reference.path, effective.pointer)),
        (
            "placement",
            mapping(
                ("kind", text(INLINE if selection.placing else REUSABLE)),
                (
                    "callers",
                    CommentedSeq(
                        mapping(
                            ("source", text(path)),
                            ("line", line + one.read[path].first_line),
                            ("cell", cell),
                            ("position", position),
                        )
                        for path, line, cell, position in callers
                    ),
                ),
            ),
        ),
    )
    if selection.redirect is not None:
        row["substitution"] = data_substitution(one, first, selection.redirect)
    return row


def dispatching(one: "Bundled", sent: Dispatched) -> Conversion:
    """The conversion a dispatch reads its target's presets from.

    A dispatched bundle is entered afresh, so the target's own run
    configuration is not in force for it.
    """
    return replace(one.read[sent.link.reference.path].conversion, run_entry=False)


def briefs(one: "Bundled") -> CommentedSeq:
    """The brief each of one bundle's dispatches carries, in dispatch order.

    `closure.briefing` names the section a dispatch's target gives it as
    its brief; a dispatch whose target names none carries none. A row
    names the brief a dispatch carries, so two dispatches sharing one
    lifted copy are two rows; each copy the bundle carries is a content
    row of its own.
    """
    rows = CommentedSeq()
    for sent in one.dispatches:
        target = sent.link.reference
        brief = briefing(target, dispatching(one, sent))
        if brief is not None and brief.fragment is not None:
            rows.append(
                mapping(
                    ("target", text(reference(target.path, target.fragment))),
                    ("section", text(brief.fragment)),
                )
            )
    return rows


def shared_level(one: "Bundled", sent: Dispatched) -> str | None:
    """The level every bundle one dispatch reaches is published at, if one.

    A picking dispatch reaches one bundle for each alternative, each
    entered under that alternative's selection; any other reaches one
    bundle under its own. Bundles at different levels, or a bundle at
    none, share none.
    """
    conversion = dispatching(one, sent)
    reached = (
        [
            each
            for each, _alternative in alternatives_of(sent.link.reference, conversion)
        ]
        if picks(sent.link.reference.tags)
        else [sent.link.reference]
    )
    found = {level_of(tag_names(each.tags), conversion) for each in reached}
    return found.pop() if len(found) == 1 else None


def dispatch(one: "Bundled", sent: Dispatched) -> CommentedMap:
    """One dispatching link: its target, writer, title, level and bundles.

    A link with no title writes an empty one. The level and model are
    those `shared_level` finds, absent where it finds none. A picking
    dispatch names each alternative and the bundle it reaches under
    `choices`; any other names its one bundle.
    """
    link = sent.link
    conversion = dispatching(one, sent)
    written = mapping(
        ("target", text(reference(link.reference.path, link.reference.fragment))),
        ("source", text(link.at[0])),
        ("title", text(link.title or "")),
    )
    level = shared_level(one, sent)
    if level is not None:
        written["level"] = text(level)
        written["model"] = text(dict(one.models)[level])
    if not picks(link.reference.tags):
        (file,) = sent.files
        written["bundle"] = text(file)
        return written
    written["choices"] = CommentedSeq(
        mapping(
            *(
                (("group", text(alternative.choice_group)),)
                if alternative.choice_group is not None
                else ()
            ),
            ("alternative", text(alternative.name)),
            ("states", text(alternative.choice or "")),
            ("bundle", text(file)),
        )
        for (_target, alternative), file in zip(
            alternatives_of(link.reference, conversion), sent.files, strict=True
        )
    )
    return written


def deferral(row: Deferral) -> CommentedMap:
    """One deferring link: its target, writer, carried names and published link."""
    return mapping(
        ("target", text(reference(*row.target))),
        ("source", text(row.at[0])),
        ("carries", flow([text(name) for name in row.carries])),
        ("published", text(row.published)),
    )


def follow(sent: Dispatched) -> CommentedMap:
    """One same-agent bundle link and the file it reaches."""
    link = sent.link
    (file,) = sent.files
    return mapping(
        ("target", text(reference(*link.target))),
        ("source", text(link.at[0])),
        ("title", text(link.title or "")),
        ("bundle", text(file)),
    )


def bundle(one: "Bundled", role: str, first: "Bundled") -> CommentedMap:
    """One bundle's file, hash, role, selection, level and rows.

    A dispatched bundle whose document has a level records it and the
    model the run's level map names for it. Its content entries follow,
    then the substitutions it performed, the briefs it carries, the
    dispatches it writes and the deferrals it publishes, each list absent
    where it has none. `first` is the run's entry bundle, which holds the
    run's configuration and trial pairs.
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
    written["content"] = CommentedSeq(entry(row, lines) for row, lines in carried(one))
    if one.data:
        written["data"] = CommentedSeq(data_row(one, first, each) for each in one.data)
    used = substitutions(one, first)
    if used:
        written["substitutions"] = CommentedSeq(substitution(row) for row in used)
    carrying = briefs(one)
    if carrying:
        written["briefs"] = carrying
    if one.dispatches:
        written["dispatches"] = CommentedSeq(
            dispatch(one, sent) for sent in one.dispatches
        )
    if one.follows:
        written["follows"] = CommentedSeq(follow(sent) for sent in one.follows)
    if one.deferrals:
        written["deferrals"] = CommentedSeq(deferral(row) for row in one.deferrals)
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
        ("schema", DATA_SCHEMA if any(one.data for one in bundles) else SCHEMA),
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
        for path, use in ordered_sources(
            bundles, captured, invocation.limits.of(NESTING)
        )
    )
    dispatched = {
        file for one in bundles for sent in one.dispatches for file in sent.files
    }
    ledger["bundles"] = CommentedSeq(
        [bundle(first, ENTRY, first)]
        + [
            bundle(one, DISPATCHED if one.name in dispatched else LINKED, first)
            for one in bundles[1:]
        ]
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


def digest(ledger: bytes) -> str:
    """The digest line of the ledger's bytes, in the format `sha256sum` writes.

    The ledger's SHA-256 in lowercase hexadecimal, two spaces, the
    ledger's file name and a line feed.
    """
    return f"{hashed(ledger)}  {LEDGER_FILE}\n"


class Illegible(Exception):
    """A ledger this build does not read; the message states why."""


class Shape:
    """What one value of a ledger must be, as the ledger schema states it."""

    def fault(self, value: Any, at: str) -> str | None:
        """Where and how `value`, standing at `at`, departs from the shape."""
        raise NotImplementedError


def kind_fault(value: Any, at: str, wanted: type, noun: str) -> str | None:
    """A value that is not of the wanted type; a boolean is never an integer."""
    if isinstance(value, wanted) and not (wanted is int and isinstance(value, bool)):
        return None
    return f"{at} is not {noun}"


def numeric(value: Any) -> bool:
    """Whether a value is a number, which a boolean never is."""
    return isinstance(value, int | float) and not isinstance(value, bool)


def integral(value: Any) -> bool:
    """Whether a value is an integer as JSON Schema counts one: any number
    with no fractional part, `1.0` among them."""
    return numeric(value) and (not isinstance(value, float) or value.is_integer())


@dataclass(frozen=True)
class Text(Shape):
    """A string, at least `least` characters long, matching `pattern` where given.

    The pattern is searched for, as a JSON Schema `pattern` is.
    """

    least: int = 1
    pattern: str | None = None

    def fault(self, value: Any, at: str) -> str | None:
        wrong = kind_fault(value, at, str, "a string")
        if wrong is not None:
            return wrong
        if len(value) < self.least:
            return f"{at} is empty"
        if self.pattern is not None and re.search(self.pattern, value) is None:
            return f"{at} does not match {self.pattern}"
        return None


@dataclass(frozen=True)
class Whole(Shape):
    """An integer, as `integral` counts one, no less than `least`."""

    least: int

    def fault(self, value: Any, at: str) -> str | None:
        if not integral(value):
            return f"{at} is not an integer"
        return f"{at} is less than {self.least}" if value < self.least else None


@dataclass(frozen=True)
class Exactly(Shape):
    """One value and no other: a number of equal value, or a string equal to it.

    A number equals another of equal value whatever its notation, as
    JSON Schema's `const` decides, and a boolean is never a number.
    """

    value: Any

    def fault(self, value: Any, at: str) -> str | None:
        alike = (
            numeric(value) if numeric(self.value) else type(value) is type(self.value)
        )
        if alike and value == self.value:
            return None
        return f"{at} is not {self.value!r}"


@dataclass(frozen=True)
class OneOf(Shape):
    """One of the named strings."""

    values: tuple[str, ...]

    def fault(self, value: Any, at: str) -> str | None:
        if isinstance(value, str) and value in self.values:
            return None
        return f"{at} is none of {', '.join(self.values)}"


@dataclass(frozen=True)
class Items(Shape):
    """A list of values of one shape, holding `least` to `most` of them."""

    of: Shape
    least: int = 0
    most: int | None = None

    def fault(self, value: Any, at: str) -> str | None:
        wrong = kind_fault(value, at, list, "a list")
        if wrong is not None:
            return wrong
        if len(value) < self.least or (
            self.most is not None and len(value) > self.most
        ):
            return f"{at} holds {len(value)} items"
        return next(
            (
                found
                for index, item in enumerate(value)
                if (found := self.of.fault(item, f"{at}[{index}]")) is not None
            ),
            None,
        )


@dataclass(frozen=True)
class Each(Shape):
    """A mapping whose every value is of one shape, under any key."""

    of: Shape

    def fault(self, value: Any, at: str) -> str | None:
        wrong = kind_fault(value, at, dict, "a mapping")
        if wrong is not None:
            return wrong
        return next(
            (
                found
                for key, item in value.items()
                if (found := self.of.fault(item, f"{at}.{key}")) is not None
            ),
            None,
        )


@dataclass(frozen=True)
class Fields(Shape):
    """A mapping holding each `required` key, any `optional` one, and no other."""

    required: Mapping[str, Shape]
    optional: Mapping[str, Shape] | None = None

    def fault(self, value: Any, at: str) -> str | None:
        wrong = kind_fault(value, at, dict, "a mapping")
        if wrong is not None:
            return wrong
        allowed = {**self.required, **(self.optional or {})}
        for key in self.required:
            if key not in value:
                return f"{at} has no {key}"
        for key, item in value.items():
            shape = allowed.get(key) if isinstance(key, str) else None
            if shape is None:
                return f"{at} holds {key!r}, which the schema does not state"
            found = shape.fault(item, f"{at}.{key}")
            if found is not None:
                return found
        return None


NAME = Text()
HASH = Text(pattern="^[0-9a-f]{64}$")
BUNDLE_FILE = Text(pattern=r"^(?:(?!\.{1,2}/)[^/]+/)*[^/]+\.bundle\.md$")
NAMES = Items(NAME)
IMPORTS = Items(Fields({"document": NAME, "preset": NAME}))
ALSO = Items(Fields({"declared": NAME, "preset": NAME}, {"imports": IMPORTS}))
POINTER = Items(Text(least=0), least=1)
DATA_FILE = Text(pattern=r"\.(?:yaml|json)$")
DATA_TARGET = Fields({"path": DATA_FILE, "pointer": POINTER})
DATA_PAIR_SIDE = Fields({"path": DATA_FILE}, {"pointer": POINTER})
DATA_COORDINATE = {"line": Whole(1), "column": Whole(1)}
SELECTION = Fields(
    {
        "writer": NAME,
        **DATA_COORDINATE,
        "reference": NAME,
        "requested": DATA_TARGET,
        "effective": DATA_TARGET,
        "placement": Fields(
            {
                "kind": OneOf((REUSABLE, INLINE)),
                "callers": Items(
                    Fields(
                        {
                            "source": NAME,
                            "line": Whole(1),
                            "cell": Whole(0),
                            "position": Whole(0),
                        }
                    )
                ),
            }
        ),
    },
    {
        "substitution": Fields(
            {
                "owner": NAME,
                "layer": OneOf((DOCUMENT_SCOPE, "configuration", "trial")),
                "scope": OneOf((DOCUMENT_SCOPE, RUN_SCOPE)),
                "key": DATA_PAIR_SIDE,
                "substitute": DATA_PAIR_SIDE,
                "declarations": Items(
                    Fields(
                        {"declared": NAME, "preset": NAME, **DATA_COORDINATE},
                        {"imports": IMPORTS},
                    ),
                    least=1,
                ),
            }
        ),
    },
)

SHAPE = Fields(
    {
        "schema": Whole(SCHEMA),
        "build": Fields({"tool": Exactly(TOOL), "version": NAME, "profile": NAME}),
        "invocation": Fields(
            {"entry": NAME, "picks": NAMES, "budgets": Each(Whole(1))}
        ),
        "sources": Items(
            Fields({"path": NAME, "sha256": HASH, "use": OneOf((CONTENT, METADATA))}),
            least=1,
        ),
        "bundles": Items(
            Fields(
                {
                    "file": BUNDLE_FILE,
                    "sha256": HASH,
                    "role": OneOf((ENTRY, DISPATCHED, LINKED)),
                    "document": NAME,
                    "selected": NAMES,
                    "content": Items(
                        Fields(
                            {
                                "source": NAME,
                                "lines": Items(Whole(1), least=2, most=2),
                                "presets": Items(NAME, least=1),
                            },
                            {
                                "group": Fields({"name": NAME, "depth": Whole(1)}),
                                "choices": Items(
                                    Fields({"alternative": NAME}, {"group": NAME})
                                ),
                            },
                        )
                    ),
                },
                {
                    "level": NAME,
                    "model": NAME,
                    "data": Items(SELECTION, least=1),
                    "substitutions": Items(
                        Fields(
                            {
                                "key": NAME,
                                "substitute": NAME,
                                "kind": OneOf((ROUTING, STAND_IN)),
                                "declared": NAME,
                                "preset": NAME,
                                "scope": OneOf((DOCUMENT_SCOPE, RUN_SCOPE)),
                            },
                            {"imports": IMPORTS, "also": ALSO},
                        )
                    ),
                    "briefs": Items(Fields({"target": NAME, "section": NAME})),
                    "dispatches": Items(
                        Fields(
                            {"target": NAME, "source": NAME, "title": Text(least=0)},
                            {
                                "level": NAME,
                                "model": NAME,
                                "bundle": BUNDLE_FILE,
                                "choices": Items(
                                    Fields(
                                        {
                                            "alternative": NAME,
                                            "states": NAME,
                                            "bundle": BUNDLE_FILE,
                                        },
                                        {"group": NAME},
                                    )
                                ),
                            },
                        )
                    ),
                    "follows": Items(
                        Fields(
                            {
                                "target": NAME,
                                "source": NAME,
                                "title": Text(least=0),
                                "bundle": BUNDLE_FILE,
                            }
                        )
                    ),
                    "deferrals": Items(
                        Fields(
                            {
                                "target": NAME,
                                "source": NAME,
                                "carries": NAMES,
                                "published": NAME,
                            }
                        )
                    ),
                },
            ),
            least=1,
        ),
    },
    {
        "levels": Items(
            Fields(
                {"name": NAME, "model": NAME, "declared": NAME, "preset": NAME},
                {"imports": IMPORTS, "also": ALSO},
            )
        ),
        "stubs": Items(Fields({"name": NAME, "states": NAME, "declared": NAME})),
    },
)
"""The common structure of both ledger versions, as this build reads it."""


def twice(rows: Sequence[Mapping[str, Any]], key: str) -> str | None:
    """The first value of `key` two rows hold, if any does."""
    seen: set[str] = set()
    for row in rows:
        if row[key] in seen:
            return str(row[key])
        seen.add(row[key])
    return None


def canonical_source(path: str) -> bool:
    """Whether this decoded identity is a canonical local source path."""
    try:
        found = resolve(quote(path))
    except (Unresolvable, UnicodeError):
        return False
    return not found.external and found.path == path


def captured_markdown(path: str, sources: Mapping[str, str]) -> bool:
    """Whether the source table holds this canonical Markdown document."""
    return path in sources and is_markdown(path) and canonical_source(path)


def placement_fault(
    selection: Mapping[str, Any], at: str, sources: Mapping[str, str]
) -> str | None:
    """Check captured callers and the final position of an inline directive."""
    placement = selection["placement"]
    callers = placement["callers"]
    for index, caller in enumerate(callers):
        path = caller["source"]
        if not captured_markdown(path, sources):
            field = f"{at}.placement.callers[{index}].source"
            return f"{field} names no captured Markdown source"
    if placement["kind"] != INLINE:
        return None
    if not callers:
        return f"{at}.placement.callers names no inline placement"
    last = callers[-1]
    if last["source"] != selection["writer"] or last["line"] > selection["line"]:
        return f"{at}.placement.callers does not end at the inline directive's block"
    return None


def declaration_fault(
    substitute: Mapping[str, Any], at: str, sources: Mapping[str, str]
) -> str | None:
    """Check that each declaration and its receiving path belong to the capture."""
    owner = substitute["owner"]
    for index, origin in enumerate(substitute["declarations"]):
        here = f"{at}.substitution.declarations[{index}]"
        document = origin["declared"]
        if document not in sources or not canonical_source(document):
            return f"{here}.declared names no captured source"
        imports = origin.get("imports", [])
        for step, importer in enumerate(imports):
            path = importer["document"]
            if path not in sources or not canonical_source(path):
                return f"{here}.imports[{step}].document names no captured source"
        receiver = imports[0]["document"] if imports else document
        if receiver != owner:
            return f"{here} does not reach the owner of the serving pair"
    return None


def substitution_fault(
    selection: Mapping[str, Any],
    at: str,
    sources: Mapping[str, str],
    entry_path: str,
) -> str | None:
    """Check the pair serving a data selection against both ends and its owner."""
    requested, effective = selection["requested"], selection["effective"]
    substitute = selection.get("substitution")
    if substitute is None:
        if requested != effective:
            return f"{at} changes the requested target without a substitution"
        return None
    layer = substitute["layer"]
    scope = DOCUMENT_SCOPE if layer == DOCUMENT_SCOPE else RUN_SCOPE
    if substitute["scope"] != scope:
        return f"{at}.substitution.scope disagrees with the serving layer"
    owner = substitute["owner"]
    if not captured_markdown(owner, sources):
        return f"{at}.substitution.owner names no captured Markdown source"
    owns = (
        owner == selection["writer"]
        if scope == DOCUMENT_SCOPE
        else reference(owner) == entry_path
    )
    if not owns:
        return f"{at}.substitution.owner disagrees with the serving layer"
    key, replacement = substitute["key"], substitute["substitute"]
    if "pointer" not in key and "pointer" in replacement:
        return f"{at}.substitution maps a whole file to one pointer"
    keys = requested["pointer"]
    if key["path"] != requested["path"] or key.get("pointer", keys) != keys:
        return f"{at}.substitution.key does not name the requested target"
    if (
        replacement["path"] != effective["path"]
        or replacement.get("pointer", keys) != effective["pointer"]
    ):
        return f"{at}.substitution.substitute does not name the effective target"
    return declaration_fault(substitute, at, sources)


def data_fault(data: Mapping[str, Any]) -> str | None:
    """Validate version-specific presence and the evidence each data row connects."""
    bundles = data["bundles"]
    used = [index for index, bundle in enumerate(bundles) if "data" in bundle]
    if data["schema"] == SCHEMA:
        if used:
            return f"the ledger.bundles[{used[0]}].data belongs to schema {DATA_SCHEMA}"
        return None
    if not used:
        return "the ledger has no structured data contributions"
    sources = {row["path"]: row["use"] for row in data["sources"]}
    entry_path = bundles[0]["document"].partition("#")[0]
    for bundle_index in used:
        for index, selection in enumerate(bundles[bundle_index]["data"]):
            at = f"the ledger.bundles[{bundle_index}].data[{index}]"
            requested, effective = selection["requested"], selection["effective"]
            writer = selection["writer"]
            if not captured_markdown(writer, sources):
                return f"{at}.writer names no captured Markdown source"
            try:
                authored = data_target(writer, selection["reference"])
            except (Unresolvable, UnicodeError):
                authored = None
            if authored is None:
                return f"{at}.reference is not a valid local data pointer"
            requested_identity = (requested["path"], tuple(requested["pointer"]))
            if (authored.reference.path, authored.pointer) != requested_identity:
                return f"{at}.reference does not name the requested target"
            if sources.get(effective["path"]) != CONTENT:
                return f"{at}.effective.path names no content source"
            if not canonical_source(effective["path"]):
                return f"{at}.effective.path is not a canonical local source path"
            try:
                for token in effective["pointer"]:
                    token.encode(ENCODING)
            except UnicodeError:
                return f"{at}.effective.pointer holds a key that is not valid Unicode"
            fault = placement_fault(selection, at, sources)
            if fault is not None:
                return fault
            fault = substitution_fault(selection, at, sources, entry_path)
            if fault is not None:
                return fault
    return None


def read(text: str) -> dict[str, Any]:
    """One ledger's text as data, held to its declared schema.

    The text is read under the rules a source's frontmatter is read by,
    as `metadata.loaded` applies them, within the default nesting budget.
    An unknown schema or a ledger departing from its shape or evidence rules
    raises `Illegible`, as does a repeated bundle file or source path.
    """
    try:
        data = loaded(text, file=LEDGER_FILE, max_depth=NESTING.default)
    except InvalidMetadata as invalid:
        raise Illegible(
            f"is not YAML the frontmatter's rules admit: {invalid}"
        ) from invalid
    schema = data.get("schema", SCHEMA) if isinstance(data, dict) else SCHEMA
    if not numeric(schema) or schema not in (SCHEMA, DATA_SCHEMA):
        raise Illegible(
            f"states schema {schema!r}, and this build reads schemas "
            f"{SCHEMA} and {DATA_SCHEMA}"
        )
    found = SHAPE.fault(data, "the ledger")
    if found is not None:
        raise Illegible(f"departs from schema {schema}: {found}")
    assert isinstance(data, dict)
    bundle_named = twice(data["bundles"], "file")
    if bundle_named is not None:
        raise Illegible(f"names the bundle {bundle_named!r} twice")
    source_named = twice(data["sources"], "path")
    if source_named is not None:
        raise Illegible(f"names the source {source_named!r} twice")
    found = data_fault(data)
    if found is not None:
        raise Illegible(f"departs from schema {schema}: {found}")
    return data
