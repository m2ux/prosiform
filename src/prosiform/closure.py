"""Resolve references, classify their targets, and select link operations.

Operator recognition uses `marks.opened`. The module also supplies
substitution mappings and preset-selection helpers.
"""

import posixpath
import re
from collections.abc import Callable, Hashable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from enum import Enum
from functools import lru_cache
from types import MappingProxyType
from unicodedata import category, name
from urllib.parse import quote

from prosiform.choice_groups import Resolution
from prosiform.marks import (
    BLANKS,
    DEFERRAL_MARK,
    DISPATCH_MARK,
    FOLLOW_MARK,
    INLINE_MARK,
    OPERATORS,
    PARALLEL_MARK,
    SPACE,
    Opened,
    opened,
)
from prosiform.metadata import DEFAULT, Conversion, Origin, Preset, Subst, coalesced
from prosiform.profile import is_markdown
from prosiform.source import ANCHOR, ENCODING, external
from prosiform.tags import names as tag_names
from prosiform.tags import picks

MARKS = (DISPATCH_MARK, INLINE_MARK)

ARROW_BLOCKS = (
    (0x2190, 0x21FF),
    (0x27F0, 0x27FF),
    (0x2900, 0x297F),
    (0x1F800, 0x1F8FF),
)

NAMED_ARROW_BLOCKS = ((0x2700, 0x27BF), (0x2B00, 0x2BFF))
ARROW_WORD = re.compile(r"\bARROWS?\b")
UNASSIGNED = "Cn"

FRAGMENT = "#"
QUERY = "?"
SEPARATOR = "/"
BACKSLASH = "\\"
CURRENT = "."
PARENT = ".."

ESCAPE = "%"
DIGITS = 2
HEXADECIMAL = "0123456789abcdefABCDEF"
BASE = 16

DRIVE = re.compile(r"^[A-Za-z]:")
CONTROL = re.compile(r"[\x00-\x1f\x7f]")

PATH_PART = "path segment"
FRAGMENT_PART = "fragment"
DATA_SUFFIXES = (".yaml", ".json")

ADMITTED = (
    (DEFERRAL_MARK,),
    (DISPATCH_MARK,),
    (FOLLOW_MARK,),
    (INLINE_MARK,),
    (DEFERRAL_MARK, INLINE_MARK),
)


class Unresolvable(Exception):
    """A reference `resolve` cannot interpret as a document the run can open.

    The message is a clause about the reference rather than a sentence
    about it, so a caller naming the reference it read states the
    refusal in one line.
    """


class Malformed(Unresolvable):
    """A reference whose form the profile's reference grammar does not admit."""


class OutsideRoot(Unresolvable):
    """A drive-qualified or absolute reference path refused by `resolve`."""


@dataclass(frozen=True)
class Reference:
    """One resolved reference and its occurrence context.

    `original` holds the authored destination, `path` its canonical path,
    `fragment` its section, and `external` its external-reference flag.
    `origin` holds the source position, `chain` the inclusion chain, and
    `walk` the authored access path. `redirected` records substitution,
    `title` the containing section's title, `tags` the requested preset
    names, and `composes` and `defers` the occurrence's operation flags.
    `entry_picks` holds unvalidated command-line occurrences and `choices`
    an entry's validated local selection facts. A declared substitute
    carries its pair's `substitution_origins`.
    """

    original: str
    path: str
    fragment: str | None = None
    external: bool = False
    origin: str | None = None
    chain: tuple[str, ...] = ()
    walk: str | None = None
    redirected: bool = False
    title: str | None = None
    composes: bool = False
    tags: frozenset[str] = frozenset()
    defers: bool = False
    entry_picks: tuple[str, ...] = ()
    choices: Resolution | None = None
    substitution_origins: tuple[Origin, ...] = field(
        default=(), compare=False, repr=False
    )


def matching_presets(
    conversion: Conversion, tags: frozenset[str]
) -> tuple[Preset, ...]:
    """The destination's matching named presets, in declaration order.

    Tags hold normalized complete names. An unmatched name adds nothing,
    and the reserved default token supplies no named selection. A stub
    the original entry context's run names select also matches there;
    `Conversion.run_entry` identifies that owning context.
    """
    return tuple(
        preset
        for preset in conversion.presets
        if preset.name.casefold() != DEFAULT
        and (
            preset.selector in tags
            or (
                conversion.run_entry
                and preset.stub is not None
                and preset.name.casefold() in conversion.run
            )
        )
    )


@dataclass(frozen=True)
class BundleSelection:
    """One destination's canonical path, optional fragment and selected preset names."""

    path: str
    fragment: str | None = None
    presets: frozenset[str] = frozenset()


def bundle_selection(reference: Reference, conversion: Conversion) -> BundleSelection:
    """The effective bundle identity of a resolved reference at its destination."""
    return BundleSelection(
        reference.path,
        reference.fragment or None,
        frozenset(
            preset.name for preset in matching_presets(conversion, reference.tags)
        ),
    )


def identity(reference: Reference, base: str = "") -> str:
    """One reference as the document and the section it names, in one string.

    This is the name a chain hop is written as and the name two
    spellings of one dependency share. A fragment-only reference names
    a section of the document it is written against, which the base
    supplies, so the hop names a document wherever the reference was
    written.
    """
    path = reference.path or base
    if reference.fragment is None:
        return path
    return f"{path}{FRAGMENT}{reference.fragment}"


Served = tuple[str, tuple[str, str | None]]
"""A pair as the run's record names it: its declaring document and its key."""


@dataclass(frozen=True)
class Redirect:
    """One recorded substitution and its occurrence context.

    `resolved` holds the substituted identity, `would` the input identity,
    `source` the authored destination, and `origin` its optional source
    position. `pair` identifies the serving declaration and key;
    `declared` holds that pair's substitute identity and `layer` identifies
    document routing, entry configuration or trial use. `origins` locates
    the pair and its importing presets.
    """

    resolved: str
    would: str
    source: str
    origin: str | None
    pair: Served
    declared: str
    layer: str = "document"
    origins: tuple[Origin, ...] = ()


class Redirects:
    """Collect substitutions and served pairs through `record`.

    A run's record holds every substitution the run performed. A bundle's
    record, made by `bundled`, holds the ones that bundle performed and
    passes each on to the run's record it was made from.
    """

    def __init__(self, run: "Redirects | None" = None) -> None:
        self._run = run
        self._records: dict[tuple[Served, tuple[str, str | None], str], Redirect] = {}
        self._served: set[tuple[Served, tuple[str, str | None], str]] = set()

    def bundled(self) -> "Redirects":
        """A record for one bundle, passing each record on to the run's."""
        return Redirects(self._run or self)

    def record(
        self,
        pair: Served,
        declared: Reference,
        substitute: Reference,
        found: Reference,
        origin: str | None = None,
        layer: str = "document",
    ) -> Redirect:
        """Return this occurrence's receipt and retain the first use of its pair.

        A layer, pair and declared target identify one record. Its first
        reference supplies the original destination and resolved substitute.
        A later occurrence may supply an origin where the first had none.
        """
        named = (pair, (declared.path, declared.fragment), layer)
        self._served.add(named)
        receipt = Redirect(
            identity(substitute),
            identity(found),
            found.original,
            origin,
            pair,
            identity(declared),
            layer,
            declared.substitution_origins,
        )
        earlier = self._records.get(named)
        if earlier is None:
            self._records[named] = receipt
        elif earlier.origin is None and origin is not None:
            self._records[named] = replace(earlier, origin=origin)
        if self._run is not None:
            self._run.record(pair, declared, substitute, found, origin, layer)
        return receipt

    def served(
        self, pair: Served, declared: Reference, layer: str = "document"
    ) -> bool:
        """Whether a reference used this layer's pair and declared substitute."""
        return (pair, (declared.path, declared.fragment), layer) in self._served

    def targets(self) -> tuple[Redirect, ...]:
        """Each substitution this record holds, in the order it first reached one."""
        return tuple(self._records.values())


@dataclass(frozen=True)
class Substitution:
    """An immutable substitution mapping with a shared `Redirects` record.

    `documents` holds each document's pairs, and `contributions` each
    composed copy's pairs. `writer` names the current document and
    `selection` its optional composed-copy selection. `entry` names the
    run's entry, `stubs` its trial pairs and `configuration` its configuration
    pairs. `composed` selects a copy;
    `redirect` owns lookup and occurrence preservation.
    """

    documents: Mapping[str, Mapping[tuple[str, str | None], Reference]] = (
        MappingProxyType({})
    )
    redirects: Redirects = field(default_factory=Redirects, compare=False, repr=False)
    writer: str | None = None
    contributions: Mapping[
        tuple[str, frozenset[str]], Mapping[tuple[str, str | None], Reference]
    ] = MappingProxyType({})
    selection: tuple[str, frozenset[str]] | None = None
    entry: str | None = None
    stubs: Mapping[tuple[str, str | None], Reference] = MappingProxyType({})
    configuration: Mapping[tuple[str, str | None], Reference] = MappingProxyType({})

    def __post_init__(self) -> None:
        """Copy each pair mapping into read-only views."""
        object.__setattr__(
            self,
            "documents",
            MappingProxyType(
                {
                    path: MappingProxyType(dict(pairs))
                    for path, pairs in self.documents.items()
                }
            ),
        )
        object.__setattr__(
            self,
            "contributions",
            MappingProxyType(
                {
                    copy: MappingProxyType(dict(pairs))
                    for copy, pairs in self.contributions.items()
                }
            ),
        )
        object.__setattr__(self, "stubs", MappingProxyType(dict(self.stubs)))
        object.__setattr__(
            self, "configuration", MappingProxyType(dict(self.configuration))
        )

    def pairs(self, writer: str) -> Mapping[tuple[str, str | None], Reference]:
        """The pairs `writer`'s links resolve by: its composed copy's, else its own."""
        if self.selection is not None and self.selection[0] == writer:
            return self.contributions.get(self.selection, {})
        return self.documents.get(writer, {})

    def value_of(self, writer: str) -> Hashable:
        """Everything `redirect` reads for `writer`'s links, as one hashable value.

        Two mappings with equal values for a writer redirect its links alike.
        """
        return (
            frozenset(self.pairs(writer).items()),
            self.entry,
            frozenset(self.stubs.items()),
            frozenset(self.configuration.items()),
        )

    def stubbed(
        self,
        entry: str,
        stubs: Mapping[tuple[str, str | None], Reference],
        configuration: Mapping[tuple[str, str | None], Reference] = MappingProxyType(
            {}
        ),
    ) -> "Substitution":
        """Bind the entry's trial and configuration pairs, sharing its record."""
        return replace(self, entry=entry, stubs=stubs, configuration=configuration)

    def governed(
        self,
        documents: Mapping[str, Mapping[tuple[str, str | None], Reference]],
        contributions: Mapping[
            tuple[str, frozenset[str]], Mapping[tuple[str, str | None], Reference]
        ] = MappingProxyType({}),
    ) -> "Substitution":
        """This mapping with each group's and each copy's pairs, sharing its record."""
        return replace(self, documents=documents, contributions=contributions)

    def composed(self, document: str, tags: frozenset[str] | None) -> "Substitution":
        """The mapping in force for the links a composed copy of `document` writes.

        `tags` select the presets of the directive or dispatch placing the
        copy, and `None` names the document's own group.
        """
        return replace(self, selection=None if tags is None else (document, tags))

    def unrecorded(self) -> "Substitution":
        """This mapping, recording what it serves apart from the run's record.

        A caller reading what a link shows rather than bundling it asks
        through this, so what it resolves serves no key and states no
        substitution the run performed.
        """
        return replace(self, redirects=Redirects())

    def bundled(self) -> "Substitution":
        """This mapping, recording one bundle's substitutions apart.

        `Redirects.bundled` makes the bundle's record, which passes what it
        records on to the run's.
        """
        return replace(self, redirects=self.redirects.bundled())

    def writing(self, document: str) -> "Substitution":
        """The mapping in force for the links one document writes."""
        return replace(self, writer=document)

    def redirect(self, found: Reference, origin: str | None = None) -> Reference:
        """Redirect a Markdown reference through `apply`."""
        return self.apply(found, origin)[0]

    def apply(
        self,
        found: Reference,
        origin: str | None = None,
        *,
        for_data: bool = False,
    ) -> tuple[Reference, Redirect | None]:
        """Apply the one winning pair and return its occurrence receipt.

        `pairs` supplies the writer's pairs. External references and a mapping
        without a writer return their input. Data pointer selection uses
        `for_data`; only it considers structured substitutes. Lookup asks
        for the exact section or pointer before the document alone, asking
        the entry's trial stubs, configuration and writer's pairs for each
        key. A stub naming the writer as a stand-in is excluded unless its
        key names the writer.

        The substitute supplies its path and access walk. Its fragment holds
        when present; otherwise the input fragment stays. Requested tags,
        authored destination and diagnostic context stay with the occurrence.
        `Redirects.record` owns the shared record's first-occurrence rule.
        """
        pointer = structured_path(found.path) and (found.fragment or "").startswith(
            SEPARATOR
        )
        if found.external or self.writer is None or for_data != pointer:
            return found, None
        pairs = self.pairs(self.writer)
        stubs = {
            key: one
            for key, one in self.stubs.items()
            if one.path != self.writer or key[0] == self.writer
        }
        served = next(
            (
                (serving, key, held[key], layer)
                for key in ((found.path, found.fragment), (found.path, None))
                for serving, held, layer in (
                    (self.entry, stubs, "trial"),
                    (self.entry, self.configuration, "configuration"),
                    (self.writer, pairs, "document"),
                )
                if serving is not None
                and key in held
                and (for_data or not structured_path(held[key].path))
            ),
            None,
        )
        if served is None:
            return found, None
        serving, key, named, layer = served
        substituted = replace(
            found,
            path=named.path,
            fragment=found.fragment if named.fragment is None else named.fragment,
            walk=named.walk,
            redirected=True,
        )
        return substituted, self.redirects.record(
            (serving, key), named, substituted, found, origin, layer
        )


UNSUBSTITUTED = Substitution()
"""The mapping that redirects nothing: no document states a pair."""


@dataclass(frozen=True)
class Components:
    """One reference's parts, split in the authored text before any decoding."""

    path: str
    query: str | None
    fragment: str | None


def components(text: str) -> Components:
    """One reference split into its path, its query and its fragment.

    A delimiter is the first one written, and an escape is still an
    escape here, so an encoded number sign and an encoded question mark
    are characters of the path rather than the delimiters they spell.
    """
    head, marked, fragment = text.partition(FRAGMENT)
    path, asked, query = head.partition(QUERY)
    return Components(path, query if asked else None, fragment if marked else None)


def decoded(text: str, part: str) -> str:
    """One reference part decoded exactly once, as UTF-8 and no further.

    Every escape is a percent and two hexadecimal digits, and the bytes
    those escapes and the literal characters make up are decoded
    together, so a multi-byte character spelled across two escapes
    arrives as the one character it is. A sequence that is not UTF-8,
    an over-long form among them, is refused rather than replaced.
    """
    written = bytearray()
    index = 0
    while index < len(text):
        character = text[index]
        if character != ESCAPE:
            written.extend(character.encode(ENCODING))
            index += 1
            continue
        escape = text[index + 1 : index + 1 + DIGITS]
        if len(escape) < DIGITS or any(digit not in HEXADECIMAL for digit in escape):
            raise Malformed(
                f"carries the escape {text[index : index + 1 + DIGITS]!r} in its "
                f"{part}, which is no percent and two hexadecimal digits"
            )
        written.append(int(escape, BASE))
        index += 1 + DIGITS
    try:
        return written.decode(ENCODING)
    except UnicodeDecodeError as undecodable:
        raise Malformed(
            f"carries an escape sequence in its {part} that is not valid "
            f"{ENCODING.upper()}: byte {undecodable.start}, {undecodable.reason}"
        ) from undecodable


def admissible(text: str, part: str) -> str:
    """One decoded part, held to the characters a local path identity carries."""
    found = CONTROL.search(text)
    if found is not None:
        raise Malformed(
            f"carries the control character {found.group()!r} in its {part}, which "
            f"no document name the bundle opens holds"
        )
    return text


def structured_path(path: str) -> bool:
    """Whether a local path can supply a structured data pointer."""
    return path.endswith(DATA_SUFFIXES)


def segment(written: str) -> str:
    """One authored path segment as the filename character it names.

    A separator the decoding produced is a character of a name rather
    than a separator, and no root holds a name carrying one, so the
    escape that spelled it is refused here rather than widening the
    path by one level.
    """
    decoding = admissible(decoded(written, PATH_PART), PATH_PART)
    if SEPARATOR in decoding or BACKSLASH in decoding:
        raise Malformed(
            f"carries the escape {written!r}, which decodes to a path separator "
            f"inside one segment of its path"
        )
    return decoding


def normalized(base: str, segments: Sequence[str]) -> str:
    """Normalize segments, keeping the leading parents of a path above the root."""
    walked = [part for part in base.split(SEPARATOR) if part]
    for part in segments:
        if part in ("", CURRENT):
            continue
        if part != PARENT:
            walked.append(part)
        elif not walked or walked[-1] == PARENT:
            walked.append(PARENT)
        else:
            walked.pop()
    return SEPARATOR.join(walked)


def arrow(scalar: str) -> bool:
    """Whether one scalar is a Unicode arrow.

    Every assigned scalar in Arrows or Supplemental Arrows-A, -B and -C
    is an arrow. In Dingbats and Miscellaneous Symbols and Arrows, its
    Unicode name must contain the word ARROW or ARROWS.
    """
    at = ord(scalar)
    if any(low <= at <= high for low, high in ARROW_BLOCKS):
        return category(scalar) != UNASSIGNED
    return (
        any(low <= at <= high for low, high in NAMED_ARROW_BLOCKS)
        and ARROW_WORD.search(name(scalar, "")) is not None
    )


def operators(opening: str) -> tuple[str, ...]:
    """Return the marks `marks.opened` recognizes, in written order."""
    found = opened(opening)
    return () if found is None else tuple(found.marks)


def gapped_marks(opening: str) -> str:
    """An operator's marks and the run of marks separated from them by blanks."""
    found = opened(opening)
    if found is None:
        return ""
    rest = opening[found.after :]
    if rest[:1] not in OPERATORS or rest == FOLLOW_MARK:
        return ""
    tail = rest.lstrip("".join(OPERATORS))
    return found.marks + rest[: len(rest) - len(tail)]


def arrowed(label: str) -> bool:
    """Whether a link's plain-text label is one arrow beside its marks.

    Leading operator marks and their blanks are excluded. The dispatch
    and composition marks alone are exempt; `arrow` classifies the
    remaining scalar.
    """
    prefix = BLANKS + "".join(mark for mark in OPERATORS if mark != FOLLOW_MARK)
    rest = label.lstrip(prefix) if label.startswith(OPERATORS) else label
    return len(rest) == 1 and rest not in MARKS and arrow(rest)


def retired(opening: str) -> bool:
    """Whether the opening marks hold the parallel dispatch mark, which opens none.

    The opening marks are the recognized operators and any run of marks
    `gapped_marks` reads beside them.
    """
    return PARALLEL_MARK in "".join(operators(opening)) + gapped_marks(opening)


def deferring_dispatch(opening: str) -> bool:
    """Whether recognized operators combine deferral with the dispatch mark."""
    found = operators(opening)
    return DEFERRAL_MARK in found and DISPATCH_MARK in found


def contradicting(opening: str) -> bool:
    """Whether recognized operators combine composition with the dispatch mark."""
    found = operators(opening)
    return INLINE_MARK in found and DISPATCH_MARK in found


def conflicting(opening: str) -> bool:
    """Whether the recognized marks form a combination outside `ADMITTED`."""
    found = operators(opening)
    if not found:
        return False
    return found not in ADMITTED


def deferred(opening: str) -> bool:
    """Whether a link states that a later run bundles its material."""
    return DEFERRAL_MARK in operators(opening)


def bundled_pick(opening: str, tags: frozenset[str]) -> bool:
    """Whether `tags.picks` applies outside `deferred` and `picking` links."""
    return picks(tags) and not deferred(opening) and not picking(opening, tags)


def picking(opening: str, tags: frozenset[str]) -> bool:
    """Whether a link is a `⇉` dispatch leaving its pick to the dispatching agent."""
    return picks(tags) and dispatched(opening)


def alternatives_of(
    reference: Reference, conversion: Conversion
) -> tuple[tuple[Reference, Preset], ...]:
    """Expand the captured open group of one validated dispatch in declaration order.

    `cli.dispatch_choices` owns the exact dispatch-context records held in
    `conversion.choice_selections`. Each child keeps `tags.names` and adds
    its member's normalized complete name. A missing record violates the
    caller's validation invariant.
    """
    resolution = next(
        result
        for fragment, tags, result in conversion.choice_selections
        if fragment == reference.fragment and tags == reference.tags
    )
    group = next(one.group for one in resolution.groups if one.requested)
    fixed = tag_names(reference.tags)
    return tuple(
        (replace(reference, tags=fixed | {one.name.strip().casefold()}), one)
        for one in group.alternatives
    )


class Briefs(Exception):
    """Two presets one dispatch selects, each naming a different brief."""

    def __init__(self, first: Preset, later: Preset) -> None:
        super().__init__(
            f"prosiform.{first.name}.brief and prosiform.{later.name}.brief name "
            f"{first.brief!r} and {later.brief!r}"
        )
        self.first = first
        self.later = later


def brief_of(tags: frozenset[str], conversion: Conversion) -> str | None:
    """The fragment naming the section a dispatch selecting `tags` carries as its brief.

    A named preset the tags select layers over `default`, so its brief
    holds over `default`'s. Two selected presets naming different briefs
    leave nothing saying which is carried, so they raise `Briefs`. A
    dispatch whose presets in force name none carries no brief.
    """
    found: Preset | None = None
    for preset in matching_presets(conversion, tags):
        if preset.brief is None:
            continue
        if found is not None and found.brief != preset.brief:
            raise Briefs(found, preset)
        found = found or preset
    if found is not None:
        return found.brief
    return conversion.default.brief


class Levels(Exception):
    """Two presets one reference selects, each stating a different level or model.

    `level` names the level two `levels` maps give different models, and
    is absent where the two presets state different `level`s.
    """

    def __init__(self, first: Preset, later: Preset, level: str | None) -> None:
        field = "level" if level is None else f"levels.{level}"
        stated = (
            (first.level, later.level)
            if level is None
            else (dict(first.levels)[level], dict(later.levels)[level])
        )
        super().__init__(
            f"prosiform.{first.name}.{field} and prosiform.{later.name}.{field} "
            f"state {stated[0]!r} and {stated[1]!r}"
        )
        self.first = first
        self.later = later


class Unmapped(Exception):
    """A level the run's level map names no model for."""

    def __init__(self, level: str) -> None:
        super().__init__(level)
        self.level = level


def level_of(tags: frozenset[str], conversion: Conversion) -> str | None:
    """The capability level a reference selecting `tags` puts in force.

    A named preset the tags select layers over `default`, so its level
    holds over `default`'s. Two selected presets stating different
    levels raise `Levels`. A document whose presets in force state none
    has no level.
    """
    found: Preset | None = None
    for preset in matching_presets(conversion, tags):
        if preset.level is None:
            continue
        if found is not None and found.level != preset.level:
            raise Levels(found, preset, None)
        found = found or preset
    if found is not None:
        return found.level
    return conversion.default.level


@dataclass(frozen=True)
class Mapped:
    """One level of a level map: its `name`, its `model`, and `origins`, the
    declarations holding it, the first its origin."""

    name: str
    model: str
    origins: tuple[Origin, ...]


def level_origins(tags: frozenset[str], conversion: Conversion) -> tuple[Mapped, ...]:
    """The level map a run entering a document with `tags` resolves every dispatch by.

    Each named preset the tags select layers its `levels` over
    `default`'s, level by level, and two selected presets giving one
    level different models raise `Levels`. A level a selected preset
    states is held by each selected preset stating it, and `default`'s
    declaration holds none of it; a level no selected preset states is
    held by `default`.
    """
    default = conversion.default
    held = {
        level: (model, origins)
        for (level, model), origins in zip(
            default.levels, default.level_origins, strict=True
        )
    }
    stated: dict[str, Preset] = {}
    for preset in matching_presets(conversion, tags):
        for (level, model), origins in zip(
            preset.levels, preset.level_origins, strict=True
        ):
            earlier = stated.get(level)
            if earlier is not None and dict(earlier.levels)[level] != model:
                raise Levels(earlier, preset, level)
            stated.setdefault(level, preset)
            holding = held[level][1] if earlier is not None else ()
            held[level] = (model, coalesced((*holding, *origins)))
    return tuple(
        Mapped(level, model, origins) for level, (model, origins) in held.items()
    )


def level_map(
    tags: frozenset[str], conversion: Conversion
) -> tuple[tuple[str, str], ...]:
    """Each level and model of the map `level_origins` resolves."""
    return tuple((one.name, one.model) for one in level_origins(tags, conversion))


def model_of(target: Reference, conversion: Conversion) -> str | None:
    """Look up the model for the target's `level_of` selection.

    A target with no selected level yields none. A selected level absent
    from the conversion's model map raises `Unmapped`.
    """
    level = level_of(tag_names(target.tags), conversion)
    if level is None:
        return None
    model = dict(conversion.models).get(level)
    if model is None:
        raise Unmapped(level)
    return model


def briefing(target: Reference, conversion: Conversion) -> Reference | None:
    """Build the composing reference for the section `brief_of` selects.

    The reference keeps the target's context and `tags.names`, names the
    decoded brief fragment, and sets the composition
    flag. A target with no brief yields none.
    """
    brief = brief_of(target.tags, conversion)
    if brief is None:
        return None
    return replace(
        target,
        original=f"{target.walk or target.path}{brief}",
        fragment=admissible(decoded(brief[1:], FRAGMENT_PART), FRAGMENT_PART),
        tags=tag_names(target.tags),
        composes=True,
        defers=False,
    )


def dispatched(opening: str) -> bool:
    """Whether recognized operators include the dispatch mark."""
    return DISPATCH_MARK in operators(opening)


def followed(opening: str) -> bool:
    """Whether a link names a bundle for the current agent to read."""
    return FOLLOW_MARK in operators(opening)


def prebuilds(opening: str) -> bool:
    """Whether a link produces a separate bundle in this run."""
    return dispatched(opening) or followed(opening)


def withholding(opening: str) -> bool:
    """Whether a link keeps its target outside the current bundle."""
    return deferred(opening) or prebuilds(opening)


def unmarked(text: str) -> str:
    """Return link text after the operator recognized by `marks.opened`.

    Text with no recognized operator is returned as written.
    `published_text` owns publication of a dispatch mark.
    """
    found = opened(text)
    return text if found is None else text[found.after :]


def filed(destination: str) -> bool:
    """Whether a destination the bundle gave a dispatch names a file beside it."""
    return not destination.startswith(ANCHOR)


def published_mark(marks: str, file: bool) -> str:
    """The prefix that `marks` takes on at its published destination."""
    return f"{DISPATCH_MARK}{SPACE}" if file and marks == DISPATCH_MARK else ""


def published_text(text: str, file: bool, lead: Opened | None = None) -> str:
    """Return the link label for its published destination.

    A recognized dispatch mark keeps itself and one space when `file`
    is true. Other recognized marks and their
    spacing are removed. Text without an operator stays as written.
    `marks.opened` owns recognition when no parsed `lead` is supplied.
    """
    found = opened(text) if lead is None else lead
    if found is None:
        return text
    return published_mark(found.marks, file) + text[found.after :]


def directive(opening: str) -> bool:
    """Whether recognized operators include the composition mark."""
    return INLINE_MARK in operators(opening)


@lru_cache(maxsize=4096)
def resolve(
    text: str,
    base: str = "",
    *,
    tags: frozenset[str] = frozenset(),
    fragment_file: str = "",
) -> Reference:
    """Resolve a destination against `base`, retaining its authored access walk.

    `components` splits the URI before `segment` decodes local path parts;
    `normalized` supplies the path identity. Drive-qualified and absolute
    paths raise `OutsideRoot`; a local query or backslash raises `Malformed`.
    `source.external` owns external-path classification. A nonempty
    fragment passes through `decoded`. `admissible` holds for headings;
    a structured pointer preserves exact key characters. `fragment_file`
    supplies the format of the file a fragment-only reference names.
    """
    written = components(text)
    if DRIVE.match(written.path) is not None:
        raise OutsideRoot(
            f"names the drive path {written.path!r}, which no path under the "
            f"invocation working directory spells"
        )
    if external(written.path):
        return Reference(text, "", None, external=True)
    if written.query is not None:
        raise Malformed(
            f"carries the query {written.query!r}, which a local Markdown "
            f"document reference does not admit"
        )
    if written.path.startswith(SEPARATOR):
        raise OutsideRoot(
            f"names the root-relative path {written.path!r}, which no path under "
            f"the invocation working directory spells"
        )
    if BACKSLASH in written.path:
        raise Malformed(
            f"spells {written.path!r} with a backslash, which separates no local "
            f"path the profile reads"
        )
    parts = [segment(part) for part in written.path.split(SEPARATOR)]
    path = normalized(base, parts)
    walk = "/".join(parts) if written.path else None
    if written.fragment is None or not written.fragment:
        return Reference(text, path, walk=walk, tags=tags)
    fragment = decoded(written.fragment, FRAGMENT_PART)
    file = path if written.path else fragment_file
    if not (structured_path(file) and fragment.startswith(SEPARATOR)):
        fragment = admissible(fragment, FRAGMENT_PART)
    return Reference(
        text,
        path,
        fragment,
        walk=walk,
        tags=tags,
    )


class Probed(Enum):
    """What a probe found at the path one reference names.

    A document that declares and one that declares nothing both exist;
    a path naming no document is a third answer, because a link to
    nothing and a link to a silent document are text for one reason and
    refused for different ones.
    """

    DECLARING = "declaring"
    SILENT = "silent"
    ABSENT = "absent"


class Declarations:
    """Cache the answers supplied by a caller's declaration probe."""

    def __init__(self, probe: Callable[[Reference], Probed]) -> None:
        self._probe = probe
        self._answers: dict[tuple[str, str], Probed] = {}
        self._log: list[tuple[Reference, Probed]] | None = None
        self.data: dict[tuple[str, frozenset[str] | None, str], tuple[str, str]] = {}

    def data_destination(
        self, document: str, destination: str, substitution: Substitution
    ) -> tuple[str, str] | None:
        """The selected data identity for a use written in this copy or group."""
        scope = substitution.selection
        tags = scope[1] if scope is not None and scope[0] == document else None
        return self.data.get((document, tags, destination))

    def answer(self, found: Reference) -> Probed:
        """Probe each lexical walk where its declaration state is unknown.

        An absent provisional target is not a cached declaration. Inside
        `logged`, each answer is appended with the reference asking.
        """
        key = found.path, found.walk or found.path
        answer = self._answers.get(key)
        if answer is None:
            answer = self._probe(found)
            if answer is not Probed.ABSENT:
                self._answers[key] = answer
        if self._log is not None:
            self._log.append((found, answer))
        return answer

    @contextmanager
    def logged(self, log: list[tuple[Reference, Probed]]) -> Iterator[None]:
        """Append each answer given inside the block to `log`."""
        outer, self._log = self._log, log
        try:
            yield
        finally:
            self._log = outer

    def declares(self, found: Reference) -> bool:
        """Whether the document one reference names exists and declares."""
        return self.answer(found) is Probed.DECLARING


DECLARING = Declarations(lambda _found: Probed.DECLARING)
"""The record a caller holding no probe reads, answering every target as declaring."""


def inside(
    document: str,
    text: str,
    substitution: Substitution = UNSUBSTITUTED,
    origin: str | None = None,
    *,
    tags: frozenset[str] = frozenset(),
) -> Reference:
    """Resolve a link against its writing document, then apply substitution.

    `resolve` owns path grammar and normalization. A fragment-only link
    uses `document` as its path and access walk; other local links retain
    the writing directory in their access walk. External references return
    directly. The writer's `Substitution.redirect` receives `origin`.
    """
    base = posixpath.dirname(document)
    found = resolve(text, base, tags=tags, fragment_file=document)
    if found.external:
        return found
    substitution = substitution.writing(document)
    if not components(text).path:
        return substitution.redirect(
            replace(found, path=document, walk=document), origin
        )
    return substitution.redirect(
        replace(found, walk=posixpath.join(base, found.walk or found.path)), origin
    )


def bundled(
    document: str,
    text: str,
    opening: str,
    declarations: Declarations = DECLARING,
    substitution: Substitution = UNSUBSTITUTED,
    origin: str | None = None,
    reached: Sequence[str] = (),
    *,
    tags: frozenset[str] = frozenset(),
) -> Reference | None:
    """Return the `resolvable` target unless `withholding` excludes this run."""
    if withholding(opening):
        return None
    return resolvable(
        document, text, declarations, substitution, origin, reached, tags=tags
    )


def withholding_target(
    document: str,
    text: str,
    opening: str,
    declarations: Declarations = DECLARING,
    substitution: Substitution = UNSUBSTITUTED,
    origin: str | None = None,
    reached: Sequence[str] = (),
    *,
    tags: frozenset[str] = frozenset(),
) -> Reference | None:
    """Return the `resolvable` target when `withholding` excludes this run."""
    if not withholding(opening):
        return None
    return resolvable(
        document, text, declarations, substitution, origin, reached, tags=tags
    )


def resolvable(
    document: str,
    text: str,
    declarations: Declarations = DECLARING,
    substitution: Substitution = UNSUBSTITUTED,
    origin: str | None = None,
    reached: Sequence[str] = (),
    *,
    tags: frozenset[str] = frozenset(),
) -> Reference | None:
    """Return a `named` reference whose target `Declarations.declares` accepts.

    The probe receives the reference's occurrence context. The returned
    target carries no origin or inclusion chain.
    """
    found = named(document, text, substitution, origin, reached, tags=tags)
    if found is None or not declarations.declares(found):
        return None
    return replace(found, origin=None, chain=())


def named(
    document: str,
    text: str,
    substitution: Substitution = UNSUBSTITUTED,
    origin: str | None = None,
    reached: Sequence[str] = (),
    *,
    tags: frozenset[str] = frozenset(),
) -> Reference | None:
    """Return a local Markdown reference with its origin and extended chain.

    `inside` resolves and substitutes the destination, `source.external`
    classifies external paths, and `profile.is_markdown` decides suffixes.
    An unresolvable reference or one failing classification yields none.
    """
    try:
        found = inside(document, text, substitution, origin, tags=tags)
    except Unresolvable:
        return None
    if found.external or not is_markdown(found.path):
        return None
    return replace(found, origin=origin, chain=(*reached, identity(found)))


@dataclass(frozen=True)
class BundleFolder:
    """The absolute POSIX paths of the working directory and bundle folder.

    `root` holds the working directory and `folder` the bundle's folder,
    for the relative paths `published` and `rooted` calculate.
    """

    root: str
    folder: str

    def published(self, path: str) -> str:
        """One canonical source path as the path from the bundle's folder to it."""
        return posixpath.relpath(posixpath.join(self.root, path), self.folder)

    def rooted(self, path: str) -> str:
        """One path from the bundle's folder as the canonical source path it names."""
        return posixpath.relpath(
            posixpath.normpath(posixpath.join(self.folder, path)), self.root
        )


WORKING_FOLDER = BundleFolder(SEPARATOR, SEPARATOR)
"""A bundle folder that is the invocation working directory itself."""


def rebased(found: Reference, text: str, folder: BundleFolder = WORKING_FOLDER) -> str:
    """URI-escape a deferred target's path from its bundle folder.

    `BundleFolder.published` supplies the relative path, whose segments
    are escaped independently. A resolved fragment is retained; when it
    is absent, `components` supplies the authored fragment, including an
    empty one.
    """
    relative = folder.published(found.path)
    path = SEPARATOR.join(quote(part, safe="") for part in relative.split(SEPARATOR))
    if found.fragment is not None:
        return f"{path}{FRAGMENT}{found.fragment}"
    fragment = components(text).fragment
    if fragment is None:
        return path
    return f"{path}{FRAGMENT}{fragment}"


def carried_names(
    found: Reference, conversions: Mapping[str, Conversion] | None
) -> tuple[str, ...]:
    """The run's names a deferral publishes beside its own title tags.

    `metadata.Conversion.carried` supplies the target's names. Exclude
    those the reference's tags name, and return the remainder in code
    point order. A target with no captured conversion supplies none.
    """
    conversion = None if conversions is None else conversions.get(found.path)
    if conversion is None:
        return ()
    return tuple(sorted(conversion.carried() - found.tags))


def deferred_title(title: str | None, names: Sequence[str]) -> str | None:
    """The title a deferral publishes: its author's, then the run's names it carries.

    The names join the authored tags as further comma-separated names,
    so the run bundling the deferral reads both from one title.
    """
    if not names:
        return title
    joined = ", ".join(names)
    return f"{title}, {joined}" if title else joined


def subst_identity(pair: Subst) -> tuple[str, str | None]:
    """The document and section one `subst` key names, read from its declaring document.

    A key resolves from the directory of the document declaring the
    pair, `pair.location.file`, as every reference that document writes
    does, so one declaration reads the same wherever the run starts and
    whichever preset imports it.
    """
    found = subst_key(pair)
    return found.path, found.fragment


def subst_key(pair: Subst) -> Reference:
    """The key's authored route from the physical declaration of the pair."""
    return inside(pair.location.file, pair.original)


def subst_reference(pair: Subst) -> Reference:
    """One `subst` substitute as the reference the run reads.

    It resolves as a link written in its key's document resolves: from
    that document's directory, a section alone naming a section of that
    document, and opened through the walk from that directory. The key
    resolves from the declaring document, as `subst_identity` states,
    and its walk is the one the declaring document's link to it takes.
    """
    key = subst_key(pair)
    walk = key.walk or key.path
    found = resolve(
        pair.substitute, posixpath.dirname(key.path), fragment_file=key.path
    )
    found = replace(found, substitution_origins=pair.origins)
    if not components(pair.substitute).path:
        return replace(found, path=key.path, walk=walk)
    if (
        found.fragment is None
        and structured_path(found.path)
        and structured_path(key.path)
        and (key.fragment or "").startswith(SEPARATOR)
    ):
        found = replace(found, fragment=key.fragment)
    return replace(
        found, walk=posixpath.join(posixpath.dirname(walk), found.walk or found.path)
    )
