"""Capture the presets imports name and flatten them into the presets receiving them.

`Resolver` reads the YAML settings file an import names and flattens
each receiving preset's settings with those it imports. An import fails
with `Refused`, which carries its diagnostic.
A budget a target crosses is `Crossing`, naming the target and the chain
reaching it, as a crossing names any source.
"""

import os
import posixpath
from collections.abc import Callable, Collection, Hashable, Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from functools import partial
from itertools import pairwise
from pathlib import Path
from typing import cast

from prosiform.access import Absent, Symlinked, opened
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
    SOURCE_CHANGED,
    Diagnostic,
    Location,
    RelatedLocation,
)
from prosiform.limits import (
    FILES,
    IMPORT_STEPS,
    NESTING,
    RESOURCE_LIMIT,
    Crossed,
    Limits,
)
from prosiform.metadata import (
    BRIEF,
    CHOICE,
    DATA_FILES,
    DATA_SCOPE,
    DEFAULT,
    GROUP,
    INVALID_CONVERSION_METADATA,
    LEVEL,
    LEVELS,
    STUB,
    SUBST,
    SUBST_SCOPE,
    Conversion,
    DataDeclaration,
    DataFile,
    Import,
    InvalidMetadata,
    Membership,
    Origin,
    Preset,
    Subst,
    receiving_alternatives,
    receiving_preset,
    settings,
)
from prosiform.source import (
    INVALID_ENCODING,
    SOURCE_ACCESS,
    SOURCE_OUTSIDE_ROOT,
    SOURCE_SYMLINK,
    TARGET_NOT_FOUND,
    Capture,
    Changed,
    SourceReads,
    decode,
)

IMPORT_CYCLE = "E_IMPORT_CYCLE"
CODES = (IMPORT_CYCLE,)
"""The codes an import alone reports."""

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
    """A settings file's declarations, normalized name index, capture and byte size.

    `selections` holds the completed matches of each selector in this traversal.
    """

    presets: tuple[Preset, ...]
    indexed: dict[str, list[Preset]]
    capture: Capture
    size: int
    selections: dict[str, tuple[Preset, ...]] = field(default_factory=dict)


def refusal(
    code: str,
    message: str,
    entry: Import,
    remedy: str,
    related: tuple[RelatedLocation, ...] = (),
    location: Location | None = None,
    chain: tuple[str, ...] | None = None,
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
            chain=chain,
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
    return found


def distinct(document: str, preset: Preset) -> dict[Location, Reference]:
    """The references of a preset's distinct grouped entries.

    Entries are compared by the file `located` resolves each to from
    `document`, so one file has one entry listing each preset imported
    from it; the earlier entry is `related`. No selector names `default`.
    """
    entries: dict[str, Import] = {}
    references: dict[Location, Reference] = {}
    for one in preset.imports:
        found = references.get(one.entry)
        if found is None:
            found = references[one.entry] = located(document, one)
        if one.preset.strip().casefold() == DEFAULT:
            raise refusal(
                INVALID_CONVERSION_METADATA,
                f"{written(one)} names default, which is reserved for documents",
                one,
                "name a preset other than default",
            )
        held = entries.setdefault(found.path, one)
        if held.entry == one.entry:
            continue
        raise refusal(
            INVALID_CONVERSION_METADATA,
            f"prosiform.{preset.name}.use names {one.path!r} in two entries; "
            "one entry lists every preset imported from a settings file",
            one,
            f"list all selectors for {one.path!r} under one entry",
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
    return references


def read(
    found: Reference,
    entry: Import,
    limits: Limits,
    total: int | None,
    chain: tuple[str, ...],
    sources: SourceReads,
) -> Target:
    """Read the whole settings file within the byte budgets.

    Its bytes count toward `input-bytes` when `total` supplies the bytes
    read before it. `chain` reaches the importing source. `declared` owns
    decoding.
    """
    try:
        with reaching(entry):
            held = sources.read(
                found.path,
                walk=found.walk or found.path,
                chain=(*chain, found.path),
                limits=limits,
                before=total,
            )
    except Crossed as crossed:
        raise Crossing(crossed, found.path, (*chain, found.path)) from crossed
    except Changed as changed:
        raise refusal(
            SOURCE_CHANGED,
            str(changed),
            entry,
            "bundle again, over sources nothing is writing",
            location=entry.entry,
            chain=(*chain, found.path),
        ) from changed
    presets = declared(found, entry, held.raw, limits)
    indexed: dict[str, list[Preset]] = {}
    for preset in presets:
        indexed.setdefault(preset.name.strip().casefold(), []).append(preset)
    return Target(
        presets,
        indexed,
        held.capture,
        held.capture.size,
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


def matches(name: str, prefix: str, parts: tuple[str, ...], suffix: str) -> bool:
    """Match the literals separated by `*` against the complete normalized name.

    Each interior literal takes its first match between the anchored ends,
    leaving the most room for each literal after it.
    """
    start, end = len(prefix), len(name) - len(suffix)
    if start > end or not name.startswith(prefix) or not name.endswith(suffix):
        return False
    for part in parts:
        at = name.find(part, start, end)
        if at < 0:
            return False
        start = at + len(part)
    return True


def selected(
    document: str, target: Target, entry: Import, count: Callable[[int], None]
) -> tuple[Preset, ...]:
    """A trimmed, folded selector's matches, in the file's declaration order.

    Exact names use the index and patterns compare each name through `matches`.
    A selected normalized name shared by declarations is ambiguous.
    """
    name = entry.preset.strip().casefold()
    if name in target.selections:
        return target.selections[name]
    matched: list[Preset] = []
    if "*" in name:
        prefix, *middle, suffix = name.split("*")
        parts = tuple(filter(None, middle))
        for key, declarations in target.indexed.items():
            count(len(declarations))
            if matches(key, prefix, parts, suffix):
                matched.append(unambiguous(document, declarations, entry))
    else:
        count(1)
        if exact := target.indexed.get(name):
            matched.append(unambiguous(document, exact, entry))
    if not matched:
        declared = ", ".join(repr(preset.name) for preset in target.presets) or "none"
        raise refusal(
            TARGET_NOT_FOUND,
            f"{written(entry)} names a preset {document!r} does not declare; it "
            f"declares {declared}",
            entry,
            "write a selector matching a preset the target declares",
        )
    target.selections[name] = tuple(matched)
    return target.selections[name]


def unambiguous(document: str, declarations: list[Preset], entry: Import) -> Preset:
    """The single declaration of a selected name, or its related locations."""
    if len(declarations) > 1:
        raise refusal(
            INVALID_CONVERSION_METADATA,
            f"{written(entry)} matches {len(declarations)} declarations of "
            f"{document!r} for the name {declarations[0].name!r}, and each selected "
            "name identifies exactly one",
            entry,
            "rename the target's presets so one complete name matches",
            tuple(
                RelatedLocation(
                    at.file, at.line, at.column, f"declares {preset.name!r}"
                )
                for preset in declarations
                if (at := preset.location) is not None
            ),
        )
    return declarations[0]


@dataclass(frozen=True)
class Step:
    """One import on a chain: the importing preset, its document and its entry."""

    document: str
    preset: Preset
    entry: Import

    def __str__(self) -> str:
        return f"{self.document} {self.preset.name}"


@dataclass(frozen=True)
class Stated:
    """One declaration giving a setting a value: what it states and where.

    `value` holds the setting and the value it gives it, each as what it
    resolves to; `shown` is how it is written, `origin` where it is
    declared, and `pair` or `membership` the source setting it carries.
    """

    value: tuple[Hashable, Hashable]
    shown: str
    origin: Origin
    pair: Subst | None = None
    membership: Membership | None = None

    @property
    def order(self) -> tuple[str, int, int]:
        """The declaration's place in path and declaration order."""
        at = self.origin.location
        return (at.file, at.line, at.column)


type Declaration = tuple[str, Location | str]
type Edge = tuple[Import, str, Preset]


@dataclass(frozen=True)
class Match:
    """One importer, selector and target with its ordered concrete declarations."""

    document: str
    preset: str
    selector: Import
    target: str
    presets: tuple[Preset, ...]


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
    snapshot: dict[str, Target] = field(default_factory=dict)
    verify: Callable[[Reference, Capture], None] | None = None
    targets: dict[str, Target] = field(default_factory=dict)
    flattened: dict[Declaration, Preset] = field(default_factory=dict)
    checked: set[Declaration] = field(default_factory=set)
    walks: set[str] = field(default_factory=set)
    matches: list[Match] | None = None
    size: int = field(default=0, init=False)
    steps: int = field(default=0, init=False)
    sources: SourceReads | None = None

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
        presets: list[Preset] = []
        for one in conversion.presets:
            if one.imports and resolving(one):
                one = self.preset(document, one, known, total, chain)
                receiving_preset(one)
            presets.append(one)
        receiving_alternatives(one for one in presets if not one.imports)
        return replace(conversion, presets=tuple(presets))

    def target(
        self,
        found: Reference,
        entry: Import,
        known: Collection[str],
        total: int | None,
        chain: tuple[str, ...],
        frames: Sequence["Frame"],
    ) -> Target:
        """The settings file an entry names, read on first canonical access.

        `route` extends the receiving document's chain by the active import frames.
        """
        held = self.targets.get(found.path)
        if held is None:
            chain = route(chain, frames)
            try:
                self.limits.hold(FILES, len({*known, *self.targets, found.path}))
            except Crossed as crossed:
                raise Crossing(crossed, found.path, (*chain, found.path)) from crossed
            before = None if total is None else total + self.size
            raw = self.snapshot.get(found.path)
            if raw is None:
                if self.sources is None:
                    self.sources = SourceReads(self.root)
                raw = read(found, entry, self.limits, before, chain, self.sources)
                self.snapshot[found.path] = raw
            else:
                if (found.walk or found.path) != raw.capture.walk:
                    walked(self.root, found, entry)
                if self.verify is not None:
                    self.verify(found, replace(raw.capture, chain=(*chain, found.path)))
                try:
                    self.limits.hold_source(raw.size, before)
                except Crossed as crossed:
                    raise Crossing(
                        crossed, found.path, (*chain, found.path)
                    ) from crossed
            held = replace(raw, selections={})
            self.targets[found.path] = held
            self.size += held.size
        elif (found.walk or found.path) not in self.walks:
            walked(self.root, found, entry)
            if self.verify is not None:
                self.verify(
                    found,
                    replace(held.capture, chain=(*route(chain, frames), found.path)),
                )
        self.walks.add(found.walk or found.path)
        return held

    def count(
        self,
        entry: Import,
        path: str,
        chain: tuple[str, ...],
        frames: Sequence["Frame"],
        steps: int = 1,
    ) -> None:
        """Charge work before accumulation and locate the first step over budget."""
        self.steps = min(self.steps + steps, self.limits.of(IMPORT_STEPS) + 1)
        try:
            self.limits.hold(IMPORT_STEPS, self.steps)
        except Crossed as crossed:
            reached = route(chain, frames)
            raise refusal(
                RESOURCE_LIMIT,
                str(crossed),
                entry,
                crossed.remedy,
                chain=reached if reached[-1:] == (path,) else (*reached, path),
            ) from crossed

    def edges(
        self,
        document: str,
        preset: Preset,
        known: Collection[str],
        total: int | None,
        chain: tuple[str, ...],
        frames: Sequence["Frame"],
    ) -> Iterator["Edge"]:
        """Yield the preset's distinct concrete edges in selector and match order.

        Overlapping selectors are located at the later selector, with the first
        selection of the concrete declaration as a related location.
        """
        references = distinct(document, preset)
        reached: dict[Declaration, Import] = {}
        for entry in preset.imports:
            found = references[entry.entry]
            target = self.target(found, entry, known, total, chain, frames)
            count = partial(self.count, entry, found.path, chain, frames)
            names = selected(found.path, target, entry, count)
            if self.matches is not None:
                self.matches.append(
                    Match(document, preset.name, entry, found.path, names)
                )
            for named in names:
                count()
                declared = declaration(found.path, named)
                if earlier := reached.get(declared):
                    first = earlier.location
                    raise refusal(
                        INVALID_CONVERSION_METADATA,
                        f"{written(entry)} selects {named.name!r} again, also "
                        f"selected by {earlier.preset!r}",
                        entry,
                        "list selectors with disjoint matches in the entry",
                        (
                            RelatedLocation(
                                first.file,
                                first.line,
                                first.column,
                                f"first selects {named.name!r} with {earlier.preset!r}",
                            ),
                        ),
                    )
                reached[declared] = entry
                if declared not in self.checked:
                    self.check(found, named)
                    self.checked.add(declared)
                yield entry, found.path, named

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
        key = declaration(document, preset)
        if key in self.flattened:
            return self.flattened[key]
        frames: list[Frame] = []
        active: dict[Declaration, int] = {}

        def push(path: str, named: Preset, incoming: Step | None = None) -> None:
            active[declaration(path, named)] = len(frames)
            edges = self.edges(path, named, known, total, chain, frames)
            frames.append(Frame(path, named, incoming, edges))

        push(document, preset)
        while frames:
            frame = frames[-1]
            edge = next(frame.edges, None)
            if edge is None:
                current = declaration(frame.document, frame.preset)
                completed = self.flattened[current] = combined(
                    frame, lambda entry, path: self.count(entry, path, chain, frames)
                )
                del active[current]
                frames.pop()
                if frame.incoming is not None:
                    frames[-1].resolved.append(
                        (frame.incoming.entry, frame.document, completed)
                    )
                continue
            entry, path, named = edge
            target = declaration(path, named)
            step = Step(frame.document, frame.preset, entry)
            if target in active:
                walked = tuple(
                    one.incoming
                    for one in frames[active[target] + 1 :]
                    if one.incoming is not None
                )
                raise cycle((*walked, step), path, named)
            flat = self.flattened.get(target)
            if flat is None:
                push(path, named, step)
            else:
                frame.resolved.append((entry, path, flat))
        return self.flattened[key]


def declaration(document: str, preset: Preset) -> Declaration:
    """A preset's document and declaration, or name when it has no source location."""
    return (document, preset.location or preset.selector)


@dataclass
class Frame:
    """One active preset, the step reaching it, and the edges it resolves."""

    document: str
    preset: Preset
    incoming: Step | None
    edges: Iterator[Edge]
    resolved: list[Edge] = field(default_factory=list)


def route(chain: tuple[str, ...], frames: Sequence[Frame]) -> tuple[str, ...]:
    """Extend the receiving document's chain, naming successive files once."""
    return (
        *chain,
        *(
            one.document
            for before, one in pairwise(frames)
            if one.document != before.document
        ),
    )


def combined(frame: Frame, count: Callable[[Import, str], None]) -> Preset:
    """A preset whose imports are resolved, flattened with each of them.

    Each imported setting's origins gain the receiving preset as their first
    importer. Distinct role contributions must agree before receiver checks.
    """
    preset = frame.preset
    receiving = (frame.document, preset.name)
    pairs: Groups = {}
    levels: Groups = {}
    fields: Groups = {}
    files: Groups = {}
    for groups, statements in contributions(preset, pairs, levels, fields):
        for one in statements:
            accumulate(groups, one)
    local_files = tuple(stated_files(preset))
    for entry, path, flat in frame.resolved:
        at = entry.entry
        if local_files and local_files[0].order < (at.file, at.line, at.column):
            for one in local_files:
                accumulate(files, one)
            local_files = ()
        charge = partial(count, entry, path)
        for groups, statements in contributions(flat, pairs, levels, fields):
            for one in statements:
                accumulate(groups, one, receiving, charge)
        for one in stated_files(flat):
            accumulate(files, one, receiving, charge)
    for one in local_files:
        accumulate(files, one)
    label = preset.name if frame.incoming is not None else f"prosiform.{preset.name}"
    merged_pairs = merged(pairs, f"{label}.{SUBST}")
    merged_levels = merged(levels, f"{label}.{LEVELS}")
    roles = {
        str(group[0].value[0]): group for group in merged(fields, label, scalar=True)
    }
    compatible(label, roles)
    values = {name: group[0].value[1] for name, group in roles.items()}
    choice_group, choice = cast(
        tuple[str | None, str | None], values.get(CHOICE, (None, None))
    )
    membership = roles[GROUP][0].membership if GROUP in roles else None
    return replace(
        preset,
        imports=(),
        membership=None
        if membership is None
        else replace(membership, preset=preset.name),
        choice_group=choice_group,
        choice=choice,
        stub=cast(str | None, values.get(STUB)),
        stub_location=(roles[STUB][0].origin.location if STUB in roles else None),
        stub_subst=preset.stub_subst
        or any(flat.stub_subst for _, _, flat in frame.resolved),
        brief=cast(str | None, values.get(BRIEF)),
        level=cast(str | None, values.get(LEVEL)),
        subst_scope=cast(str, values.get(SUBST_SCOPE, "document")),
        subst_location=preset.subst_location
        or (roles[SUBST_SCOPE][0].origin.location if SUBST_SCOPE in roles else None),
        field_origins=tuple(
            (name, tuple(one.origin for one in group))
            for name, group in roles.items()
            if name != DATA_SCOPE
        ),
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
        data=DataDeclaration(
            tuple(
                DataFile(str(group[0].value[0]), tuple(one.origin for one in group))
                for group in merged(files, f"{label}.{DATA_FILES}")
            ),
            str(values[DATA_SCOPE]),
            tuple(one.origin for one in roles[DATA_SCOPE]),
        )
        if DATA_SCOPE in roles
        else None,
    )


def contributions(
    preset: Preset, pairs: "Groups", levels: "Groups", fields: "Groups"
) -> tuple[tuple["Groups", Iterator[Stated]], ...]:
    """Pair each kind of statement with its own accumulation."""
    return (
        (pairs, stated_pairs(preset)),
        (levels, stated_levels(preset)),
        (fields, stated_fields(preset)),
    )


def stated_fields(preset: Preset) -> Iterator[Stated]:
    """Each physical declaration of a scalar value, using the field's equality."""
    membership = preset.membership
    values = {
        GROUP: None if membership is None else (membership.group, membership.depth),
        CHOICE: (preset.choice_group, preset.choice),
        STUB: preset.stub,
        BRIEF: preset.brief,
        LEVEL: preset.level,
        SUBST_SCOPE: preset.subst_scope,
    }
    for name, origins in preset.field_origins:
        value = values[name]
        for origin in origins:
            yield Stated(
                (name, value),
                f"{name}: {value!r}",
                origin,
                membership=membership if name == GROUP else None,
            )
    if preset.data is not None:
        scope = preset.data.scope
        for origin in preset.data.scope_origins:
            yield Stated((DATA_SCOPE, scope), f"{DATA_SCOPE}: {scope!r}", origin)


def stated_files(preset: Preset) -> Iterator[Stated]:
    """Each physical file declaration, grouped by canonical path on import."""
    if preset.data is not None:
        for item in preset.data.files:
            for origin in item.origins:
                yield Stated((item.path, item.path), origin.stated, origin)


def compatible(label: str, roles: dict[str, list[Stated]]) -> None:
    """Refuse incompatible roles supplied by distinct declarations."""
    stub = roles.get(STUB)
    if stub is None:
        return
    choice = roles.get(CHOICE)
    scope = roles.get(SUBST_SCOPE)
    if choice is not None:
        first, later = sorted((stub[0], choice[0]), key=lambda one: one.order)
    elif scope is not None and scope[0].value[1] == "document":
        first, later = sorted((stub[0], scope[0]), key=lambda one: one.order)
    else:
        return
    raise conflict(label, first, later)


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


@dataclass
class Contribution:
    """One setting declaration and its importing presets in first-reached order."""

    stated: Stated
    importers: dict[tuple[str, str], None] = field(default_factory=dict)


type Groups = dict[Hashable, dict[Location, Contribution]]


def accumulate(
    groups: Groups,
    one: Stated,
    receiving: tuple[str, str] | None = None,
    count: Callable[[], None] = lambda: None,
) -> None:
    """Merge a field origin by location, charging its contribution and import links.

    A local declaration supplies no receiving preset or charge. An imported
    declaration records the receiver followed by the child's known importers.
    Each importer is retained once, where the walk first reached it.
    """
    count()
    group = groups.setdefault(one.value[0], {})
    where = one.origin.location
    held = group.get(where)
    if held is None:
        held = group[where] = Contribution(one)
    if receiving is not None:
        count()
        held.importers[receiving] = None
    for step in one.origin.imports:
        count()
        held.importers[step] = None


def merged(
    groups: Groups, field_name: str, *, scalar: bool = False
) -> list[list[Stated]]:
    """Each setting's declarations, in the order its first one is stated.

    Equal values coalesce, ordered by path and declaration. A different value
    is refused with the first declaration as location and the other related.
    """
    result: list[list[Stated]] = []
    for group in groups.values():
        ordered = [
            replace(
                held.stated,
                origin=replace(held.stated.origin, imports=tuple(held.importers)),
            )
            for held in sorted(group.values(), key=lambda held: held.stated.order)
        ]
        first = ordered[0]
        for later in ordered[1:]:
            if later.value != first.value:
                label = f"{field_name}.{first.value[0]}" if scalar else field_name
                raise conflict(label, first, later)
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
