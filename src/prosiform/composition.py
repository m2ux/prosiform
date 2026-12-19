"""Compose selected sections into built groups and record their placements.

`Composing` emits contributions and dispatch briefs; `contributions`
and `owned` bind their recorded headings to bundle destinations.
Directive classification uses `closure.directive`, resolution uses
`closure.resolvable`, and diagram links use `source.Click`.
"""

from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass, replace
from html import escape

from markdown_it.token import Token

from prosiform.bundle import (
    ATX,
    HEADING_OPEN,
    MAX_LEVEL,
    Group,
    ancestry,
    carried_headings,
    emitted_text,
    escaped,
    region,
    rewrite,
    shown_text,
    single_line,
    source_fragments,
)
from prosiform.closure import (
    DECLARING,
    UNSUBSTITUTED,
    WORKING_FOLDER,
    BundleFolder,
    Declarations,
    Reference,
    Substitution,
    Unresolvable,
    carried_names,
    deferred,
    deferred_title,
    directive,
    rebased,
    resolvable,
)
from prosiform.data_links import (
    INLINE_CONTRIBUTION,
    Contribution,
    label,
    literal,
    parent,
)
from prosiform.data_selection import NonData
from prosiform.data_selection import Target as DataTarget
from prosiform.data_selection import effective as effective_data
from prosiform.data_selection import target as data_target
from prosiform.dispatch import Link, region_of
from prosiform.limits import OUTPUT_BYTES, Limits
from prosiform.marks import INLINE_MARK
from prosiform.provenance import (
    CONTRIBUTION_HEADING,
    DESTINATION_SECTION,
    Ancestor,
    Carried,
    Contributing,
    Deferral,
    Dispatching,
    Emitted,
    Generated,
    Instruction,
    Located,
    Origin,
    Part,
    Placing,
    Preamble,
    Range,
    Target,
    click_at,
    link_at,
)
from prosiform.rewrite import Definition
from prosiform.source import (
    ENCODING,
    FENCE,
    HREF,
    INLINE,
    LINK_OPEN,
    Source,
    SourceTokens,
    clicks,
    events,
    level,
    lines,
    opening_text,
    section,
    within,
)
from prosiform.tags import read as read_tags

Composed = dict[Placing, Generated]
"""Each contribution's heading, by the placing of the composition it heads."""

Held = dict[Placing, dict[Target, Carried]]
"""Each heading a copy of a composed section carries, by that copy's placing
and the source target it stands for."""

Within = Mapping[Placing, Mapping[Target, str]]
"""The destination each copy of a composed section gives its own headings,
by that copy's placing and the source target each stands for."""


class Parentless(Exception):
    """A directive whose target has no heading above it to name a parent by."""

    def __init__(self, path: str, line: int | None, destination: str) -> None:
        super().__init__(
            f"the directive {destination!r} in {path!r} names a section no "
            f"heading stands above"
        )
        self.path = path
        self.line = line
        self.destination = destination


class Overflowing(Exception):
    """A link whose composed heading would stand beyond the sixth level.

    The link is a directive, or a dispatch whose brief holds the heading,
    which `kind` names.
    """

    def __init__(
        self,
        path: str,
        line: int | None,
        destination: str,
        heading: str,
        depth: int,
        kind: str = "directive",
    ) -> None:
        super().__init__(
            f"the {kind} {destination!r} in {path!r} composes the heading "
            f"{heading!r} at level {depth}"
        )
        self.kind = kind
        self.path = path
        self.line = line
        self.destination = destination
        self.heading = heading
        self.level = depth


class Colliding(Exception):
    """A directive whose destination section an authored child of its scope names.

    The authored heading is named by its source and the line of the file
    it stands on.
    """

    def __init__(
        self,
        path: str,
        line: int | None,
        destination: str,
        title: str,
        authored: str,
    ) -> None:
        super().__init__(
            f"the directive {destination!r} in {path!r} places the section "
            f"{title!r}, which an authored heading of its scope names"
        )
        self.path = path
        self.line = line
        self.destination = destination
        self.title = title
        self.authored = authored


class Cycling(Exception):
    """A composition whose target holds a directive on the chain that reached it.

    The chain holds each directive whose composition placed the next,
    the closing one last.
    """

    def __init__(self, chain: tuple["Directive", ...]) -> None:
        closing = chain[-1]
        super().__init__(
            f"the directive {closing.written!r} in {closing.at[0]!r} composes a "
            f"section holding a directive on the chain that placed it"
        )
        self.chain = chain


@dataclass(frozen=True)
class Directive:
    """One composing link and its target reference, source text and location.

    `title` holds the target's visible heading text, `deferred` the
    deferral flag, `link_title` its authored title, and `kind` its
    diagnostic category.
    """

    target: Reference
    written: str
    line: int | None
    at: Located
    title: str
    deferred: bool = False
    link_title: str | None = None
    kind: str = "directive"
    data: DataTarget | None = None

    @property
    def pending_key(self) -> str | Located:
        """A section's grouping title or a data placement's individual occurrence."""
        return self.title if self.data is None else self.at

    def overflowing(self, heading: str, depth: int) -> Overflowing:
        """The refusal of a heading this directive would compose past H6."""
        return Overflowing(
            self.at[0], self.line, self.written, heading, depth, self.kind
        )


class Composing:
    """Emit composed groups and briefs while retaining contribution headings.

    The source, parsed tokens, definitions and destination maps come from
    the caller. `emit` owns budget accounting, `copy` owns section-body
    emission, and `flush` owns destination-section emission. `substitution`
    holds the active mapping; `carry` selects each composed copy's mapping.
    """

    def __init__(
        self,
        parsed: Mapping[str, SourceTokens],
        read: Mapping[str, Source],
        defined: Mapping[str, Mapping[str, Definition]],
        limits: Limits,
        assigned: Mapping[tuple[str, str | None], str] | None = None,
        dispatching: Dispatching | None = None,
        declarations: Declarations = DECLARING,
        substitution: Substitution = UNSUBSTITUTED,
        composing: Contributing | None = None,
        held: Held | None = None,
        within: Within | None = None,
        folder: BundleFolder = WORKING_FOLDER,
        data: Mapping[Placing, Contribution] | None = None,
        copy_titles: list[Range] | None = None,
    ) -> None:
        self.parsed = parsed
        self.read = read
        self.conversions = {path: source.conversion for path, source in read.items()}
        self.defined = defined
        self.limits = limits
        self.assigned = assigned
        self.dispatching = dispatching
        self.declarations = declarations
        self.substitution = substitution
        self.composing = {} if composing is None else composing
        self.held: Held = {} if held is None else held
        self.within: Within = {} if within is None else within
        self.folder = folder
        self.data = data
        self.copy_titles = copy_titles
        self.outer: Placing = ()
        """The placing of the copy writing the dispatch whose brief is composed."""
        self.counted = 0
        self.placed: Composed = {}
        self.emitted: list[str] = []
        self.parts: list[Part] = []
        self.headings: list[Emitted] = []
        self.pending: dict[str | Located, list[Directive]] = {}
        self.opened: dict[int, Directive] = {}
        self.level: int | None = None

    def directives(self, path: str, token: Token) -> Iterator[Directive]:
        """Collect composing links in a region through `directive`, in source order.

        Diagram links follow `source.Click`; Markdown uses follow
        `source.events` and `source.opening_text`.
        """
        tokens = self.parsed[path]
        for block in within(tokens, [token]):
            if block.type == FENCE:
                for click in clicks(block):
                    if directive(click.opening):
                        yield from self.directive(
                            path,
                            click.destination,
                            self.read[path].line(click.line),
                            click_at(path, click),
                            click.opening,
                            click.title,
                        )
                continue
            if block.type != INLINE or block.map is None:
                continue
            line = self.read[path].line(block.map[0] + 1)
            position = 0
            for children, at, child in events(block.children or []):
                if child.type != LINK_OPEN:
                    continue
                here = position
                position += 1
                opening = opening_text(children, at)
                if not directive(opening):
                    continue
                raw_title = child.attrGet("title")
                yield from self.directive(
                    path,
                    str(child.attrGet(HREF) or ""),
                    line,
                    link_at(path, block, block.map[0], here),
                    opening,
                    None if raw_title is None else str(raw_title),
                )

    def directive(
        self,
        path: str,
        written: str,
        line: int | None,
        at: Located,
        opening: str,
        link_title: str | None,
    ) -> Iterator[Directive]:
        """Read one composing section reference as a `Directive`.

        `closure.resolvable` supplies its target, `tags.read` its preset names,
        and `source.section` its selected regions. A missing fragment or
        section yields nothing. `bundle.shown_text` supplies the target title
        under the mapping `closure.Substitution.composed` selects.
        """
        if not deferred(opening):
            try:
                selected = data_target(path, written)
            except Unresolvable:
                return
            if selected is not None:
                try:
                    selected, _ = effective_data(
                        selected, self.substitution.unrecorded().writing(path)
                    )
                except NonData:
                    pass  # Settled links report the winning pair at the authored use.
                yield Directive(
                    selected.reference,
                    written,
                    line,
                    at,
                    label(selected.pointer[-1]),
                    data=selected,
                )
                return
        found = resolvable(
            path,
            written,
            self.declarations,
            self.substitution,
            tags=read_tags(link_title),
        )
        if found is None or found.fragment is None:
            return
        named = self.parsed[found.path]
        chosen = section(named, found.fragment)
        if not chosen:
            return
        shows = shown_text(
            found.path,
            named,
            self.declarations,
            self.substitution.composed(found.path, found.tags),
            conversions=self.conversions,
        )
        yield Directive(
            found,
            written,
            line,
            at,
            single_line(shows[id(chosen[0])]),
            deferred(opening),
            link_title,
        )

    def emit(self, text: str, generated: bool = False) -> None:
        """Emit one part's text, holding the output budget against it.

        Every pass emits a generated heading alike, so it counts in each;
        any other text counts once its links carry their destinations.
        """
        self.emitted.append(text)
        if generated or self.assigned is not None:
            self.counted += len(text.encode(ENCODING))
            self.limits.hold(OUTPUT_BYTES, self.counted)

    def heading(self, one: Generated) -> None:
        """Emit one generated heading of a composition."""
        self.emit(f"{ATX * one.level} {escaped(one.text)}", generated=True)
        self.parts.append(one)
        self.headings.append(one)

    def activation(self, one: Directive) -> None:
        """Emit a deferred contribution's generated activation link.

        The target's title labels it with the composition mark.
        `closure.rebased` supplies its path, `closure.carried_names` its run
        names, and `closure.deferred_title` its title. Escape that title for
        a quoted Markdown attribute and record the activated selection and
        the deferral the link publishes.
        """
        names = carried_names(one.target, self.conversions)
        link_title = deferred_title(one.link_title, names)
        suffix = ""
        if link_title is not None:
            title = (
                escape(link_title, quote=True)
                .replace("\\", "&#92;")
                .replace("\n", "&#10;")
                .replace("\r", "&#13;")
                .replace("\t", "&#9;")
            )
            suffix = f' "{title}"'
        text = (
            f"[{INLINE_MARK} {escaped(one.title)}]"
            f"({rebased(one.target, one.written, self.folder)}{suffix})"
        )
        self.emit(text, generated=True)
        target = (one.target.path, one.target.fragment)
        self.parts.append(
            Instruction(
                text,
                activates=(target, one.target.tags | frozenset(names)),
                deferral=Deferral(one.at, target, names, text),
            )
        )

    def contribute(
        self, one: Directive, depth: int, chain: tuple[Directive, ...]
    ) -> None:
        """Emit a contribution headed by the target's immediate parent's text.

        The supplied depth must fit Markdown headings, and the selected
        section must have a parent. Record the new placing, then emit its
        `activation` when deferred or its `carry` result otherwise. `chain`
        holds the enclosing directives, outermost first.
        """
        path = one.target.path
        tokens = self.parsed[path]
        chosen = section(tokens, one.target.fragment or "") or ()
        placing = (*chain, one)
        opening = chosen[0]
        parents = ancestry(tokens)[id(opening)]
        if not parents:
            raise Parentless(one.at[0], one.line, one.written)
        shows = shown_text(
            path,
            tokens,
            self.declarations,
            self.substitution.composed(path, one.target.tags),
            conversions=self.conversions,
        )
        contribution = Generated(
            single_line(shows[id(parents[-1])]), depth, CONTRIBUTION_HEADING
        )
        if depth > MAX_LEVEL:
            raise one.overflowing(contribution.text, depth)
        placed = (*self.outer, *(each.at for each in placing))
        self.placed.setdefault(placed, contribution)
        self.heading(contribution)
        if one.deferred:
            self.activation(one)
            return
        self.carry(one, depth, placing)

    def brief(
        self, link: Link, target: Reference, depth: int, outer: Placing
    ) -> tuple[list[str], list[Part], list[Emitted]]:
        """Return one dispatch brief's emitted text, parts and headings.

        Build its directive under the supplied outer placing, emit it through
        `carry`, and apply `collide` to its destination sections.
        """
        one = Directive(
            target, link.written, link.location.line, link.at, "", kind="dispatch"
        )
        self.emitted, self.parts, self.headings = [], [], []
        self.opened = {}
        self.outer = outer
        try:
            self.carry(one, depth, (one,))
            self.collide()
        finally:
            self.outer = ()
        return self.emitted, self.parts, self.headings

    def carry(self, one: Directive, depth: int, placing: tuple[Directive, ...]) -> None:
        """Emit a section through `copy` under its composed substitution mapping.

        `closure.Substitution.composed` selects the mapping using the
        directive's tags. Restore the caller's mapping after emission.
        """
        outer = self.substitution
        self.substitution = outer.composed(one.target.path, one.target.tags)
        try:
            self.copy(one, depth, placing)
        finally:
            self.substitution = outer

    def inline_data(
        self, one: Directive, depth: int, chain: tuple[Directive, ...]
    ) -> None:
        """Place one data destination under its caller and emit the bound literal."""
        assert one.data is not None
        if depth + 1 > MAX_LEVEL:
            raise one.overflowing(one.title, depth + 1)
        placing = (*self.outer, *(each.at for each in chain), one.at)
        self.heading(Generated(one.title, depth, DESTINATION_SECTION))
        contribution = Generated(parent(one.data), depth + 1, INLINE_CONTRIBUTION)
        self.placed[placing] = contribution
        self.heading(contribution)
        if self.data is not None:
            text, record = literal(self.data[placing], self.limits, self.counted)
            self.emit(text)
            self.parts.append(record)

    def copy(self, one: Directive, depth: int, placing: tuple[Directive, ...]) -> None:
        """Emit a selected section's body and subsections at the supplied depth.

        The source heading's level determines each carried heading's shift;
        an overflowing heading raises the directive's refusal. `bundle.rewrite`
        owns reference rewriting when destinations are assigned; `bundle.region`
        owns region emission. Record each copied heading under its placing
        for `owned`, and retain its selection tags on each range. Each body
        heading flushes the preceding section's directives through `flush`;
        `directives` supplies those written in each emitted region.
        """
        path = one.target.path
        tokens = self.parsed[path]
        chosen = section(tokens, one.target.fragment or "") or ()
        opening = chosen[0]
        placed = (*self.outer, *(each.at for each in placing))
        if self.copy_titles is not None and opening.map is not None:
            start, end = opening.map
            self.copy_titles.append(
                Range(path, (start, end), (), placed, one.target.tags)
            )
        shows = shown_text(
            path,
            tokens,
            self.declarations,
            self.substitution,
            conversions=self.conversions,
        )
        body = list(chosen[1:])
        by = depth - level(opening)
        source = self.read[path]
        defined = self.defined[path]
        removed = {at for held in defined.values() for at in range(*held.lines)}
        physical = lines(source.text)
        written = (
            list(physical)
            if self.assigned is None
            else rewrite(
                physical,
                tokens,
                body,
                {**self.assigned, **self.within.get(placed, {})},
                path,
                defined,
                self.declarations,
                self.dispatching,
                source.first_line,
                self.substitution,
                self.composing.get(placed, {}),
                placed,
                conversions=self.conversions,
                folder=self.folder,
            )
        )
        named = source_fragments(tokens)
        pending: dict[str | Located, list[Directive]] = {}
        holding = depth
        for token in body:
            carried = carried_headings(tokens, token)
            for held in carried:
                if level(held) + by > MAX_LEVEL:
                    raise one.overflowing(shows[id(held)], level(held) + by)
            if token.type == HEADING_OPEN:
                self.flush(pending, holding, placing)
                pending = {}
                holding = level(token) + by
            for held in carried:
                heading = Carried(
                    emitted_text(held, shows[id(held)], by),
                    level(held) + by,
                    (
                        Origin(
                            path,
                            None if held.map is None else held.map[0] + 1,
                            level(held),
                            named[id(held)],
                            by,
                        ),
                    ),
                    composed=True,
                )
                self.headings.append(heading)
                self.held.setdefault(placed, {}).setdefault(
                    (path, named[id(held)]), heading
                )
            lower, upper = token.map or (0, 0)
            self.parts.append(
                Range(
                    path,
                    (lower, upper),
                    tuple(at for at in range(lower, upper) if at in removed),
                    placed,
                    one.target.tags,
                )
            )
            self.emit(region(written, tokens, token, by, removed))
            for found in self.directives(path, token):
                pending.setdefault(found.pending_key, []).append(found)
        self.flush(pending, holding, placing)

    def cycle(self, one: Directive, chain: tuple[Directive, ...]) -> None:
        """Refuse a directive whose target holds it or a directive on its chain.

        A deferred directive composes nothing in this run, so it closes
        no cycle.
        """
        if one.deferred or one.data is not None:
            return
        tokens = self.parsed[one.target.path]
        chosen = section(tokens, one.target.fragment or "") or ()
        start = (chosen[0].map or (0, 0))[0]
        end = max((token.map or (0, 0))[1] for token in chosen)
        placing = (*chain, one)
        if any(
            each.at[0] == one.target.path and start <= each.at[1] < end
            for each in placing
        ):
            raise Cycling(placing)

    def flush(
        self,
        pending: Mapping[str | Located, Sequence[Directive]],
        holding: int | None,
        chain: tuple[Directive, ...],
    ) -> None:
        """Emit the destination sections one closed section composes.

        The holding level is the level of the heading the directives
        stand beneath, and the chain is the directives whose
        compositions placed that heading, none for an authored one.
        """
        if holding is None:
            return
        for each in pending.values():
            for one in each:
                self.cycle(one, chain)
        depth = holding + 1
        for key, found in pending.items():
            if not isinstance(key, str):
                self.inline_data(found[0], depth, chain)
                continue
            if depth > MAX_LEVEL:
                raise found[0].overflowing(key, depth)
            destination = Generated(key, depth, DESTINATION_SECTION)
            self.opened[id(destination)] = found[0]
            self.heading(destination)
            for one in found:
                self.contribute(one, depth + 1, chain)

    def close(self) -> None:
        """Emit the destination sections the authored section just closed composes."""
        self.flush(self.pending, self.level, ())
        self.pending = {}

    def collide(self) -> None:
        """Refuse a destination section an authored child of its scope names.

        A destination section and the scope's child sections are siblings,
        and the children follow it until a heading above their level
        closes the scope.
        """
        for at, one in enumerate(self.headings):
            first = self.opened.get(id(one))
            if first is None:
                continue
            for later in self.headings[at + 1 :]:
                if later.level < one.level:
                    break
                if (
                    later.level == one.level
                    and isinstance(later, Carried | Ancestor)
                    and later.text == one.text
                ):
                    origin = later.origins[0]
                    authored = (
                        origin.path
                        if origin.line is None
                        else f"{origin.path}:{self.read[origin.path].line(origin.line)}"
                    )
                    raise Colliding(
                        first.at[0], first.line, first.written, one.text, authored
                    )

    def group(self, one: Group) -> Group:
        """One group with the sections its directives compose."""
        offset = 1 if one.wrapped else 0
        self.emitted = []
        for text in one.parts[:offset]:
            self.emit(text)
        self.opened = {}
        self.parts = []
        self.headings = list(one.record.headings[:offset])
        self.level = one.record.headings[0].level if one.wrapped else None
        at = offset
        for part, text in zip(one.record.parts, one.parts[offset:], strict=True):
            if isinstance(part, Ancestor | Generated):
                self.close()
                self.level = part.level
                self.headings.append(one.record.headings[at])
                at += 1
            elif isinstance(part, Range):
                tokens = self.parsed[part.path]
                token = region_of(tokens, part)
                held = len(carried_headings(tokens, token))
                if token.type == HEADING_OPEN:
                    self.close()
                    self.level = one.record.headings[at].level
                self.headings.extend(one.record.headings[at : at + held])
                at += held
                if not part.composed and not isinstance(part, Preamble):
                    for found in self.directives(part.path, token):
                        self.pending.setdefault(found.pending_key, []).append(found)
            self.emit(text)
            self.parts.append(part)
        self.close()
        self.collide()
        return Group(
            tuple(self.emitted),
            replace(one.record, headings=tuple(self.headings), parts=tuple(self.parts)),
            wrapped=one.wrapped,
            level=one.level,
        )


def compositions(
    groups: Sequence[Group],
    parsed: Mapping[str, SourceTokens],
    read: Mapping[str, Source],
    defined: Mapping[str, Mapping[str, Definition]],
    limits: Limits,
    assigned: Mapping[tuple[str, str | None], str] | None = None,
    dispatching: Dispatching | None = None,
    declarations: Declarations = DECLARING,
    substitution: Substitution = UNSUBSTITUTED,
    composing: Contributing | None = None,
    held: Held | None = None,
    within: Within | None = None,
    folder: BundleFolder = WORKING_FOLDER,
    data: Mapping[Placing, Contribution] | None = None,
    copy_titles: list[Range] | None = None,
) -> tuple[list[Group], Composed]:
    """Rebuild groups through `Composing.group` and return the contribution headings."""
    composer = Composing(
        parsed,
        read,
        defined,
        limits,
        assigned,
        dispatching,
        declarations,
        substitution,
        composing,
        held,
        within,
        folder,
        data,
        copy_titles,
    )
    return [composer.group(one) for one in groups], composer.placed


def contributions(
    placed: Composed, headed: Sequence[Group], assigned: Sequence[str]
) -> Contributing:
    """The destination each composing link takes: its contribution heading's.

    The links are held by the placing of the region writing them, so a
    region's links are read together, each by its own position.
    """
    position = {
        id(heading): at
        for at, heading in enumerate(
            heading for one in headed for heading in one.record.headings
        )
    }
    found: Contributing = {}
    for placing, heading in placed.items():
        found.setdefault(placing[:-1], {})[placing[-1]] = assigned[
            position[id(heading)]
        ]
    return found


def owned(held: Held, headed: Sequence[Group], assigned: Sequence[str]) -> Within:
    """The destination each copy of a composed section gives its own headings."""
    position = {
        id(heading): at
        for at, heading in enumerate(
            heading for one in headed for heading in one.record.headings
        )
    }
    return {
        placing: {
            target: assigned[position[id(heading)]]
            for target, heading in headings.items()
            if id(heading) in position
        }
        for placing, headings in held.items()
    }
