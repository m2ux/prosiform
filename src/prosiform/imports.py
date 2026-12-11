"""Capture the presets imports name and flatten them into the presets receiving them.

`Resolver` reads the YAML settings file an import names and flattens
each receiving preset's levels and substitution pairs with the settings
it imports. Equal values coalesce and unequal ones are refused. A
refusal is `Refused`: `refusal` locates it at the import entry,
`conflict` at the first declaration, and `declared` and the resolver's
`check` at the value in the target, naming the import's target as its
reference. A budget a target crosses is `Crossing`, naming the target
and the chain reaching it, as a crossing names any source.
"""

import os
import posixpath
from collections.abc import Callable, Collection, Hashable, Iterable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from itertools import pairwise
from pathlib import Path

from prosiform.access import Absent, Symlinked, opened, read_source
from prosiform.closure import (
    OutsideRoot,
    Reference,
    Unresolvable,
    components,
    identity,
    inside,
    subst_identity,
    subst_reference,
)
from prosiform.diagnostics import (
    ERROR,
    INVALID_USAGE,
    Diagnostic,
    Location,
    RelatedLocation,
)
from prosiform.limits import (
    FILE_BYTES,
    FILES,
    INPUT_BYTES,
    NESTING,
    Crossed,
    Limits,
)
from prosiform.metadata import (
    BRIEF,
    CHOICE,
    DEFAULT,
    GROUP,
    INVALID_CONVERSION_METADATA,
    LEVEL,
    LEVELS,
    STUB,
    SUBST,
    SUBST_SCOPE,
    Conversion,
    Import,
    InvalidMetadata,
    Origin,
    Preset,
    Subst,
    settings,
)
from prosiform.source import (
    INVALID_ENCODING,
    SOURCE_ACCESS,
    SOURCE_OUTSIDE_ROOT,
    SOURCE_SYMLINK,
    TARGET_NOT_FOUND,
    Capture,
    capture_of,
    decode,
)

IMPORT_CYCLE = "E_IMPORT_CYCLE"
CODES = (IMPORT_CYCLE,)
"""The codes an import alone reports."""

IMPURE = (GROUP, CHOICE, STUB, BRIEF, LEVEL, SUBST_SCOPE)
"""The fields a target's named preset may not state: the receiving preset's roles."""

FOLDERS = ("", ".", "..")
"""The final path segments naming a folder rather than a document."""


class Refused(Exception):
    """An import the run cannot capture, as the diagnostic reporting it."""

    def __init__(self, diagnostic: Diagnostic) -> None:
        super().__init__(diagnostic.message)
        self.diagnostic = diagnostic


class Crossing(Exception):
    """A budget one import target crosses, as a source crossing it.

    `path` is the target's canonical path and `chain` the chain reaching
    it, the target last.
    """

    def __init__(self, crossed: Crossed, path: str, chain: tuple[str, ...]) -> None:
        super().__init__(str(crossed))
        self.crossed = crossed
        self.path = path
        self.chain = chain


@dataclass(frozen=True)
class Target:
    """One settings file an import reads: its `presets`, `capture` and byte `size`."""

    presets: tuple[Preset, ...]
    capture: Capture
    size: int


def refusal(
    code: str,
    message: str,
    entry: Import,
    remedy: str,
    related: tuple[RelatedLocation, ...] = (),
    location: Location | None = None,
) -> Refused:
    """One import refusal naming its path, located at `location`.

    A refusal about the settings file passes the entry's location; one
    passing none is located at the preset's name.
    """
    return Refused(
        Diagnostic(
            ERROR,
            message,
            code=code,
            reference=entry.path,
            remedy=remedy,
            location=location or entry.location,
            related=related or None,
        )
    )


def written(entry: Import) -> str:
    """An import entry as a refusal names it."""
    return f"the import of {entry.preset!r} from {entry.path!r}"


def located(declaring: str, entry: Import) -> Reference:
    """The YAML settings file an import names, resolved from the declaring source.

    `declaring` is the canonical path of the source writing the entry,
    whose directory the path resolves from; no substitution redirects it.
    """
    try:
        found = inside(declaring, entry.path)
    except OutsideRoot as outside:
        raise refusal(
            SOURCE_OUTSIDE_ROOT,
            f"{written(entry)} {outside}",
            entry,
            "name the target by a path relative to the declaring source",
            location=entry.entry,
        ) from outside
    except Unresolvable as malformed:
        raise refusal(
            INVALID_CONVERSION_METADATA,
            f"{written(entry)} {malformed}",
            entry,
            "name a local .yaml settings file",
            location=entry.entry,
        ) from malformed
    if (
        found.external
        or components(entry.path).fragment is not None
        or posixpath.basename(found.walk or "") in FOLDERS
        or not found.path.endswith(".yaml")
    ):
        raise refusal(
            INVALID_CONVERSION_METADATA,
            f"{written(entry)} names no local .yaml settings file: an import path "
            "carries no scheme, authority, query or fragment and ends in .yaml",
            entry,
            "name a local .yaml settings file by its relative path",
            location=entry.entry,
        )
    if entry.preset.strip().casefold() == DEFAULT:
        raise refusal(
            INVALID_CONVERSION_METADATA,
            f"{written(entry)} names default, which is reserved for documents",
            entry,
            "name a preset other than default",
        )
    return found


def distinct(document: str, preset: Preset) -> None:
    """Refuse two import entries of `preset` naming one settings file.

    Entries are compared by the file `located` resolves each to from
    `document`, so one file has one entry listing each preset imported
    from it; the earlier entry is `related`.
    """
    entries: dict[str, Import] = {}
    for one in preset.imports:
        held = entries.setdefault(located(document, one).path, one)
        if held.entry == one.entry:
            continue
        raise refusal(
            INVALID_CONVERSION_METADATA,
            f"prosiform.{preset.name}.imports names {one.path!r} in two entries; "
            "one entry lists every preset imported from a settings file",
            one,
            f"list the presets of {one.path!r} in one entry's presets",
            (
                RelatedLocation(
                    held.entry.file,
                    held.entry.line,
                    held.entry.column,
                    f"the earlier entry names {held.path!r}",
                ),
            ),
            location=one.entry,
        )


def read(
    root: Path,
    found: Reference,
    entry: Import,
    limits: Limits,
    total: int | None,
    chain: tuple[str, ...],
) -> Target:
    """Read the whole settings file within the byte budgets.

    Its bytes count toward `input-bytes` when `total` supplies the bytes
    read before it. `chain` reaches the importing source. `declared` owns
    decoding.
    """
    observed: list[tuple[str, int, int]] = []
    walk = found.walk or found.path
    limit = limits.of(FILE_BYTES)
    if total is not None:
        limit = min(limit, limits.of(INPUT_BYTES) - total)
    with reaching(entry):
        data = read_source(root, walk, limit=limit, observed=observed)
    try:
        limits.hold(FILE_BYTES, len(data))
        if total is not None:
            limits.hold(INPUT_BYTES, total + len(data))
    except Crossed as crossed:
        raise Crossing(crossed, found.path, (*chain, found.path)) from crossed
    return Target(
        declared(found, entry, data, limits),
        capture_of(data, observed, chain, walk),
        len(data),
    )


def declared(
    found: Reference, entry: Import, data: bytes, limits: Limits
) -> tuple[Preset, ...]:
    """Decode the target's settings, keeping YAML declaration and import locations."""
    try:
        text = decode(data)
    except UnicodeDecodeError as undecodable:
        raise refusal(
            INVALID_ENCODING,
            f"{written(entry)} names a settings file that is not valid UTF-8: byte "
            f"{undecodable.start}, {undecodable.reason}",
            entry,
            "save the settings file as UTF-8",
            location=entry.entry,
        ) from undecodable
    try:
        return settings(
            text,
            file=found.path,
            max_depth=limits.of(NESTING),
            importing=entry.entry,
        )
    except InvalidMetadata as invalid:
        diagnostic = invalid.diagnostic
        related = diagnostic.related or ()
        if diagnostic.location != entry.entry:
            related += (
                RelatedLocation(
                    entry.entry.file,
                    entry.entry.line,
                    entry.entry.column,
                    written(entry),
                ),
            )
        raise Refused(
            replace(diagnostic, reference=entry.path, related=related or None)
        ) from invalid


@contextmanager
def reaching(entry: Import) -> Iterator[None]:
    """One walk to an import's target, its access refusals located at the entry."""
    try:
        yield
    except Symlinked as linked:
        raise refusal(
            SOURCE_SYMLINK,
            f"{written(entry)} reaches its target through {linked}, a symbolic link",
            entry,
            "name the settings file the symbolic link points at",
            location=entry.entry,
        ) from linked
    except Absent as absent:
        raise refusal(
            TARGET_NOT_FOUND,
            f"{written(entry)} names no settings file",
            entry,
            "name a settings file that exists",
            location=entry.entry,
        ) from absent
    except OSError as error:
        raise refusal(
            SOURCE_ACCESS,
            f"{written(entry)}: {error}",
            entry,
            "check source permissions",
            location=entry.entry,
        ) from error


def walked(root: Path, found: Reference, entry: Import) -> None:
    """Hold another walk to a target already read to the access every source takes.

    The walk is opened without reading, under the same no-follow refusals;
    the target's bytes stay the ones its first read captured, which the
    run rechecks before publication.
    """
    with reaching(entry):
        os.close(opened(root, found.walk or found.path))


def chosen(document: str, target: Target, entry: Import) -> Preset:
    """The pure preset `entry` names among the target's declarations."""
    named = selected(document, target.presets, entry, written(entry))
    pure(document, named, entry, written(entry))
    return named


def selected(
    document: str, presets: tuple[Preset, ...], entry: Import, written: str
) -> Preset:
    """The one declaration whose complete name the entry's trimmed, folded name is.

    A name that matches two declarations is ambiguous, with each
    declaration `related`.
    """
    name = entry.preset.strip().casefold()
    matched = [preset for preset in presets if preset.name.strip().casefold() == name]
    if not matched:
        declared = ", ".join(repr(preset.name) for preset in presets) or "none"
        raise refusal(
            TARGET_NOT_FOUND,
            f"{written} names a preset {document!r} does not declare; it "
            f"declares {declared}",
            entry,
            "name a preset the target declares",
        )
    if len(matched) > 1:
        raise refusal(
            INVALID_CONVERSION_METADATA,
            f"{written} matches {len(matched)} declarations of {document!r}, "
            "and an import names exactly one",
            entry,
            "rename the target's presets so one complete name matches",
            tuple(
                RelatedLocation(
                    at.file, at.line, at.column, f"declares {preset.name!r}"
                )
                for preset in matched
                if (at := preset.location) is not None
            ),
        )
    return matched[0]


def pure(document: str, preset: Preset, entry: Import, written: str) -> None:
    """Refuse a named preset stating a role: `IMPURE`, the first one as `related`."""
    for name, at in preset.fields:
        if name in IMPURE:
            raise refusal(
                INVALID_CONVERSION_METADATA,
                f"{written} names a preset stating {preset.name}.{name}, "
                "and an imported preset holds levels, imports and subst pairs "
                "alone; that role belongs to the receiving preset",
                entry,
                f"remove {name} from the preset of {document!r}, or import "
                "another preset",
                (
                    RelatedLocation(
                        at.file,
                        at.line,
                        at.column,
                        f"{preset.name}.{name}",
                    ),
                ),
            )


@dataclass(frozen=True)
class Step:
    """One import on a chain: the importing preset, its document and its entry."""

    document: str
    preset: Preset
    entry: Import

    @property
    def identity(self) -> tuple[str, str]:
        """The importing document and the normalized preset name."""
        return (self.document, self.preset.selector)

    def __str__(self) -> str:
        return f"{self.document} {self.preset.name}"


@dataclass(frozen=True)
class Stated:
    """One declaration giving a setting a value: what it states and where.

    `value` holds the setting and the value it gives it, each as what it
    resolves to; `shown` is how it is written, `origin` where it is
    declared, and `pair` the substitution entry it is, where it is one.
    """

    value: tuple[Hashable, Hashable]
    shown: str
    origin: Origin
    pair: Subst | None = None

    @property
    def order(self) -> tuple[str, int, int]:
        """The declaration's place in path and declaration order."""
        at = self.origin.location
        return (at.file, at.line, at.column)


@dataclass
class Resolver:
    """One traversal's imports: each target read once, each identity flattened once.

    `check` validates the `subst` pairs of each preset an import selects,
    as the run validates a document's own; its first argument is the
    settings file the import entry names.
    """

    root: Path
    limits: Limits
    check: Callable[[Reference, Preset], None]
    targets: dict[str, Target] = field(default_factory=dict)
    flattened: dict[tuple[str, str, Location | None], Preset] = field(
        default_factory=dict
    )
    checked: set[tuple[str, str]] = field(default_factory=set)
    walks: set[str] = field(default_factory=set)

    @property
    def size(self) -> int:
        """The bytes read for presets alone, counted toward `input-bytes`."""
        return sum(target.size for target in self.targets.values())

    def flatten(
        self,
        document: str,
        conversion: Conversion,
        known: Collection[str],
        total: int | None,
        chain: tuple[str, ...],
        resolving: Callable[[Preset], bool] = lambda _preset: True,
    ) -> Conversion:
        """`conversion` with each preset `resolving` admits flattened.

        `known` names the documents the traversal holds and `total` the
        bytes it has read, so a target counts toward `files` and
        `input-bytes` when `total` is supplied; `chain` reaches the document.
        """
        return replace(
            conversion,
            presets=tuple(
                self.preset(document, one, known, total, chain)
                if one.imports and resolving(one)
                else one
                for one in conversion.presets
            ),
        )

    def target(
        self,
        document: str,
        entry: Import,
        known: Collection[str],
        total: int | None,
        chain: tuple[str, ...],
    ) -> tuple[str, Preset]:
        """The settings file and pure preset one entry names, its file read once.

        `chain` reaches `document`, the importing document.
        """
        found = located(document, entry)
        held = self.targets.get(found.path)
        if held is None:
            try:
                self.limits.hold(FILES, len({*known, *self.targets, found.path}))
            except Crossed as crossed:
                raise Crossing(crossed, found.path, (*chain, found.path)) from crossed
            before = None if total is None else total + self.size
            held = read(self.root, found, entry, self.limits, before, chain)
            self.targets[found.path] = held
        elif (found.walk or found.path) not in self.walks:
            walked(self.root, found, entry)
        self.walks.add(found.walk or found.path)
        named = chosen(found.path, held, entry)
        if (found.path, named.selector) not in self.checked:
            self.check(found, named)
            self.checked.add((found.path, named.selector))
        return found.path, named

    def preset(
        self,
        document: str,
        preset: Preset,
        known: Collection[str],
        total: int | None,
        chain: tuple[str, ...],
    ) -> Preset:
        """One preset flattened: its own settings and those of each preset it imports.

        The import graph is walked depth first on an explicit stack, so a
        chain's length is bounded by the budgets alone. A chain returning
        to an identity on it is refused with `E_IMPORT_CYCLE`, starting at
        the identity it returns to. Each preset the walk reaches is held
        to `distinct` before its imports are read.
        """
        distinct(document, preset)
        frames = [Frame(document, preset, ())]
        while frames:
            frame = frames[-1]
            if frame.declared in self.flattened:
                frames.pop()
                continue
            if len(frame.resolved) == len(frame.preset.imports):
                self.flattened[frame.declared] = combined(frame)
                frames.pop()
                continue
            entry = frame.preset.imports[len(frame.resolved)]
            path, named = self.target(
                frame.document, entry, known, total, frame.route(chain)
            )
            walked = (*frame.steps, Step(frame.document, frame.preset, entry))
            for at, step in enumerate(walked):
                if step.identity == (path, named.selector):
                    raise cycle(walked[at:], path, named)
            child = Frame(path, named, walked)
            flat = self.flattened.get(child.declared)
            if flat is None:
                distinct(path, named)
                frames.append(child)
                continue
            frame.resolved.append(flat)
        return self.flattened[(document, preset.selector, preset.location)]


@dataclass
class Frame:
    """One preset on the walk: its document, the chain reaching it, and each
    import it holds that the walk has resolved, as a flattened preset."""

    document: str
    preset: Preset
    steps: tuple[Step, ...]
    resolved: list[Preset] = field(default_factory=list)

    @property
    def declared(self) -> tuple[str, str, Location | None]:
        """The preset's document, normalized name and declaration."""
        return (self.document, self.preset.selector, self.preset.location)

    def route(self, chain: tuple[str, ...]) -> tuple[str, ...]:
        """The chain reaching the preset's document.

        `chain` reaches the receiving document; each target the walk passed
        follows it, a document importing from itself named once.
        """
        documents = (*(step.document for step in self.steps), self.document)
        return (
            *chain,
            *(one for before, one in pairwise(documents) if one != before),
        )


def combined(frame: Frame) -> Preset:
    """A preset whose imports are resolved, flattened with each of them.

    Each imported setting's origins gain the receiving preset as their
    first importer; a stub receiving imported pairs states run scope.
    """
    preset = frame.preset
    receiving = (frame.document, preset.name)
    pairs = list(stated_pairs(preset))
    levels = list(stated_levels(preset))
    through = False
    for flat in frame.resolved:
        for one in (*stated_pairs(flat), *stated_levels(flat)):
            one = replace(
                one,
                origin=replace(one.origin, imports=(receiving, *one.origin.imports)),
            )
            if one.pair is not None:
                pairs.append(one)
                through = True
            else:
                levels.append(one)
    if preset.stub is not None and preset.subst_scope != "run" and through:
        raise refusal(
            INVALID_CONVERSION_METADATA,
            f"prosiform.{preset.name} is a stub receiving imported subst pairs "
            "without run scope, and a stub's substitution settings state "
            "scope: run",
            preset.imports[0],
            f"state subst: {{scope: run, pairs: []}} in prosiform.{preset.name}",
            location=preset.imports[0].entry,
        )
    label = preset.name if frame.steps else f"prosiform.{preset.name}"
    merged_pairs = merged(pairs, f"{label}.{SUBST}")
    merged_levels = merged(levels, f"{label}.{LEVELS}")
    return replace(
        preset,
        substs=tuple(
            replace(group[0].pair, origins=tuple(one.origin for one in group))
            for group in merged_pairs
            if group[0].pair is not None
        ),
        levels=tuple(
            (str(group[0].value[0]), str(group[0].value[1])) for group in merged_levels
        ),
        level_origins=tuple(
            tuple(one.origin for one in group) for group in merged_levels
        ),
    )


def stated_pairs(preset: Preset) -> Iterator[Stated]:
    """Each declaration of each pair, compared by the identities it resolves to.

    Equal declarations a pair coalesced share the pair whose text resolves
    them.
    """
    for pair in preset.substs:
        value = (subst_identity(pair), identity(subst_reference(pair)))
        for origin in pair.origins:
            yield Stated(value, origin.stated, origin, pair)


def stated_levels(preset: Preset) -> Iterator[Stated]:
    """Each declaration of each level, compared by the model it names."""
    for (level, model), origins in zip(
        preset.levels, preset.level_origins, strict=True
    ):
        for origin in origins:
            yield Stated((level, model), origin.stated, origin)


def merged(stated: Iterable[Stated], field_name: str) -> list[list[Stated]]:
    """Each setting's declarations, in the order its first one is stated.

    A declaration reached along two chains is one, its importing presets
    joined in first-reached order. Equal values coalesce, ordered by path
    and declaration; a different value for one setting is refused, the
    first declaration in that order as location and the other related.
    """
    groups: dict[Hashable, list[Stated]] = {}
    for one in stated:
        group = groups.setdefault(one.value[0], [])
        same = next(
            (
                at
                for at, held in enumerate(group)
                if held.origin.location == one.origin.location
            ),
            None,
        )
        if same is None:
            group.append(one)
            continue
        held = group[same]
        joined = (
            *held.origin.imports,
            *(step for step in one.origin.imports if step not in held.origin.imports),
        )
        group[same] = replace(held, origin=replace(held.origin, imports=joined))
    result: list[list[Stated]] = []
    for group in groups.values():
        ordered = sorted(group, key=lambda one: one.order)
        first = ordered[0]
        for later in ordered[1:]:
            if later.value != first.value:
                raise conflict(field_name, first, later)
        result.append(ordered)
    return result


def named_origin(origin: Origin) -> str:
    """A declaration as a refusal names it: its preset and source file."""
    return f"preset {origin.preset!r} in {origin.document!r}"


def conflict(field_name: str, first: Stated, later: Stated) -> Refused:
    """Two declarations of one flattened preset giving one setting two values."""
    at = later.origin.location
    return Refused(
        Diagnostic(
            ERROR,
            f"{field_name} flattens {named_origin(first.origin)}, stating "
            f"{first.shown}, and {named_origin(later.origin)}, stating "
            f"{later.shown}; a receiving preset does not override what it "
            "imports, so nothing says which holds",
            code=INVALID_USAGE,
            remedy="state one value for the setting across the preset and its imports",
            location=first.origin.location,
            related=(
                RelatedLocation(
                    at.file,
                    at.line,
                    at.column,
                    f"{named_origin(later.origin)} states {later.shown}",
                ),
            ),
        )
    )


def cycle(steps: tuple[Step, ...], document: str, preset: Preset) -> Refused:
    """An import chain returning to the identity `steps` starts at."""
    first, *later = steps
    chain = " -> ".join([*(str(step) for step in steps), f"{document} {preset.name}"])
    return Refused(
        Diagnostic(
            ERROR,
            f"the import chain {chain} returns to an identity already on it",
            code=IMPORT_CYCLE,
            reference=first.entry.path,
            chain=tuple(str(step) for step in steps) + (f"{document} {preset.name}",),
            remedy="remove one import of the chain",
            location=first.entry.location,
            related=tuple(
                RelatedLocation(
                    step.entry.location.file,
                    step.entry.location.line,
                    step.entry.location.column,
                    f"{step} imports {step.entry.preset!r} from {step.entry.path!r}",
                )
                for step in later
            )
            or None,
        )
    )
