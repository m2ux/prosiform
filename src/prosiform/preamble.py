"""Source preambles carried beside a fragment selection, grouped by parent folder."""

from collections.abc import Mapping, Sequence
from pathlib import PurePosixPath

from markdown_it.token import Token

from prosiform.bundle import (
    Group,
    absorbed,
    carried_headings,
    emitted_text,
    region,
    rewrite,
)
from prosiform.closure import (
    DECLARING,
    UNSUBSTITUTED,
    Declarations,
    Substitution,
)
from prosiform.grouping import Assembly, generated_part, origin_of, prepared
from prosiform.heading import title_cased
from prosiform.metadata import Conversion
from prosiform.provenance import (
    GROUP_HEADING,
    PREAMBLE_HEADING,
    Carried,
    Dispatching,
    Preamble,
    PreambleRecord,
)
from prosiform.rewrite import Definition
from prosiform.source import (
    HEADING_OPEN,
    Selection,
    Source,
    level,
    lines,
    regions,
)

PREAMBLE_DEPTH = 2


def selected(tokens: Sequence[Token], path: str | None = None) -> Selection | None:
    """Select the first document-level H1 and its content before the next H1/H2.

    With no later H1/H2, select to end of file. Return None where
    `source.regions` contains no H1. With a path, omit the title that
    `bundle.absorbed` supplies from the generated member heading.
    """
    spans = list(regions(tokens))
    title = next(
        (token for token in spans if token.type == HEADING_OPEN and level(token) == 1),
        None,
    )
    if title is None:
        return None
    held = []
    for token in spans:
        if token is title:
            held.append(token)
        elif held and token.type == HEADING_OPEN and level(token) <= PREAMBLE_DEPTH:
            break
        elif held:
            held.append(token)
    replaced = None if path is None else absorbed(tokens, PurePosixPath(path).stem)
    return Selection(tuple(token for token in held if token is not replaced))


def grouped(
    paths: Sequence[str],
    parsed: Mapping[str, Sequence[Token]],
    read: Mapping[str, Source],
    defined: Mapping[str, Mapping[str, Definition]],
    selections: Mapping[str, Selection | None],
    targets: dict[tuple[str, str | None], str] | None,
    declarations: Declarations = DECLARING,
    substitution: Substitution = UNSUBSTITUTED,
    *,
    conversions: Mapping[str, Conversion],
    dispatching: Dispatching | None = None,
) -> Group | None:
    """One H2 folder group holding each partial member's preamble at H3."""
    members = []
    for path in paths:
        choice = selected(parsed[path], path) if selections[path] is not None else None
        if choice is None:
            continue
        member = prepared(
            path,
            parsed[path],
            lines(read[path].text),
            defined[path],
            choice,
            None,
            PREAMBLE_DEPTH,
            declarations,
            first_line=read[path].first_line,
            substitution=substitution,
            conversions=conversions,
        )
        if targets is not None:
            member.written = rewrite(
                member.written,
                member.tokens,
                choice.regions,
                targets,
                path,
                defined[path],
                declarations,
                dispatching,
                member.first_line,
                substitution,
                contextual=True,
            )
        members.append(member)
    if not members:
        return None
    parent = str(PurePosixPath(members[0].path).parent)
    into = Assembly()
    heading, record = generated_part(
        title_cased(PurePosixPath(parent).name),
        2,
        GROUP_HEADING,
        (),
        members[0].path,
    )
    into.emitted.append(heading)
    into.heading(record)
    for member in members:
        name = title_cased(PurePosixPath(member.path).stem)
        heading, record = generated_part(
            name,
            3,
            PREAMBLE_HEADING,
            ((member.path, None),),
            member.path,
        )
        into.part(heading, record, [record])
        content = [
            item
            for item in member.items
            if not item.ancestor and item.token is not member.absorbing
        ]
        by = member.shift(2, content)
        for item in content:
            start, end = item.token.map or (0, 0)
            carried = carried_headings(member.tokens, item.token)
            into.part(
                region(
                    member.written,
                    member.tokens,
                    item.token,
                    by,
                    member.removed,
                ),
                Preamble(
                    member.path,
                    (start, end),
                    tuple(at for at in range(start, end) if at in member.removed),
                ),
                [
                    Carried(
                        emitted_text(one, member.text[id(one)], by),
                        level(one) + by,
                        (origin_of(member, one, by),),
                        ((member.path, member.named[id(one)]),),
                    )
                    for one in carried
                ],
            )
    return Group(
        tuple(into.emitted),
        PreambleRecord(parent, 2, tuple(into.headings), tuple(into.parts)),
        level=2,
    )
