"""Capture the one preset an import names, from its target's frontmatter alone.

`capture` resolves an import entry from its declaring document's
directory, reads the target through `access.read_source` within the byte
budgets, and returns the named declaration with the document declaring it
and the capture the run rechecks before publication. A refusal is
`Refused`, located at the import entry.
"""

import posixpath
from dataclasses import dataclass
from pathlib import Path

from prosiform.access import Absent, Symlinked, read_source
from prosiform.closure import OutsideRoot, Unresolvable, components, inside
from prosiform.diagnostics import ERROR, Diagnostic, RelatedLocation
from prosiform.limits import (
    FILE_BYTES,
    INPUT_BYTES,
    NESTING,
    RESOURCE_LIMIT,
    Crossed,
    Limits,
)
from prosiform.metadata import (
    BRIEF,
    CHOICE,
    GROUP,
    INVALID_CONVERSION_METADATA,
    LEVEL,
    STUB,
    SUBST_SCOPE,
    Import,
    InvalidMetadata,
    Preset,
)
from prosiform.profile import is_markdown
from prosiform.source import (
    CLOSERS,
    INVALID_ENCODING,
    SOURCE_ACCESS,
    SOURCE_OUTSIDE_ROOT,
    SOURCE_SYMLINK,
    TARGET_NOT_FOUND,
    UNTERMINATED_FRONTMATTER,
    Capture,
    Unterminated,
    capture_of,
    declaration,
    decode,
)

IMPURE = (GROUP, CHOICE, STUB, BRIEF, LEVEL, SUBST_SCOPE)
"""The fields a target's named preset may not state: the receiving preset's roles."""

FOLDERS = ("", ".", "..")
"""The final path segments naming a folder rather than a document."""


class Refused(Exception):
    """An import the run cannot capture, as the diagnostic reporting it."""

    def __init__(self, diagnostic: Diagnostic) -> None:
        super().__init__(diagnostic.message)
        self.diagnostic = diagnostic


@dataclass(frozen=True)
class Imported:
    """One captured import.

    `preset` is the named declaration as its document states it, settings
    alone. `document` is that document's canonical path, the lexical
    origin of every setting the preset holds. `capture` records the read
    the run rechecks before publication.
    """

    preset: Preset
    document: str
    capture: Capture

    @property
    def identity(self) -> tuple[str, str]:
        """The captured canonical source and the normalized preset name."""
        return (self.capture.identity, self.preset.selector)


def refusal(
    code: str,
    message: str,
    entry: Import,
    remedy: str,
    related: tuple[RelatedLocation, ...] = (),
) -> Refused:
    """One import refusal, located at its entry and naming its path."""
    return Refused(
        Diagnostic(
            ERROR,
            message,
            code=code,
            reference=entry.path,
            remedy=remedy,
            location=entry.location,
            related=related or None,
        )
    )


def capture(
    root: Path,
    declaring: str,
    entry: Import,
    limits: Limits,
    *,
    total: int = 0,
    chain: tuple[str, ...] = (),
) -> Imported:
    """Capture the preset `entry` names, from its target's frontmatter alone.

    `declaring` is the canonical path of the document writing the entry,
    whose directory the path resolves from; no substitution redirects it.
    The whole target is read and hashed, within `file-bytes` and, with the
    `total` bytes the caller has already read, `input-bytes`. `selected`
    owns the name match and `pure` the field check. Every refusal raises
    `Refused`.
    """
    written = f"the import of {entry.preset!r} from {entry.path!r}"
    try:
        found = inside(declaring, entry.path)
    except OutsideRoot as outside:
        raise refusal(
            SOURCE_OUTSIDE_ROOT,
            f"{written} {outside}",
            entry,
            "name the target by a path relative to the declaring document",
        ) from outside
    except Unresolvable as malformed:
        raise refusal(
            INVALID_CONVERSION_METADATA,
            f"{written} {malformed}",
            entry,
            "name a local Markdown document",
        ) from malformed
    if (
        found.external
        or components(entry.path).fragment is not None
        or posixpath.basename(found.walk or "") in FOLDERS
        or not is_markdown(found.path)
    ):
        raise refusal(
            INVALID_CONVERSION_METADATA,
            f"{written} names no local Markdown document: an import path "
            "carries no scheme, authority or fragment and ends in a "
            "document's name",
            entry,
            "name a local Markdown document by its relative path",
        )
    observed: list[tuple[str, int, int]] = []
    walk = found.walk or found.path
    try:
        data = read_source(
            root,
            walk,
            limit=min(limits.of(FILE_BYTES), limits.of(INPUT_BYTES) - total),
            observed=observed,
        )
    except Symlinked as linked:
        raise refusal(
            SOURCE_SYMLINK,
            f"{written} reaches its target through {linked}, a symbolic link",
            entry,
            "name the document the symbolic link points at",
        ) from linked
    except Absent as absent:
        raise refusal(
            TARGET_NOT_FOUND,
            f"{written} names no document",
            entry,
            "name a document that exists",
        ) from absent
    except OSError as error:
        raise refusal(
            SOURCE_ACCESS, f"{written}: {error}", entry, "check source permissions"
        ) from error
    try:
        limits.hold(FILE_BYTES, len(data))
        limits.hold(INPUT_BYTES, total + len(data))
    except Crossed as crossed:
        raise refusal(
            RESOURCE_LIMIT, f"{written}: {crossed}", entry, crossed.remedy
        ) from crossed
    try:
        text = decode(data)
    except UnicodeDecodeError as undecodable:
        raise refusal(
            INVALID_ENCODING,
            f"{written} names a document that is not valid UTF-8: byte "
            f"{undecodable.start}, {undecodable.reason}",
            entry,
            "save the document as UTF-8",
        ) from undecodable
    try:
        settings = declaration(
            text,
            file=found.path,
            max_bytes=limits.of(FILE_BYTES),
            max_depth=limits.of(NESTING),
        )
    except InvalidMetadata as invalid:
        raise Refused(invalid.diagnostic) from invalid
    except Unterminated as unclosed:
        raise refusal(
            UNTERMINATED_FRONTMATTER,
            f"{written} names a document whose frontmatter opener is closed by "
            f"no later line of exactly {' or '.join(CLOSERS)}",
            entry,
            f"close the block with a line of exactly {' or '.join(CLOSERS)}",
        ) from unclosed
    if not settings.declared:
        raise refusal(
            TARGET_NOT_FOUND,
            f"{written} names a document declaring no prosiform, so it has no "
            "preset to import",
            entry,
            "declare the preset in the target's prosiform mapping",
        )
    named = selected(found.path, settings.presets, entry, written)
    pure(found.path, named, entry, written)
    return Imported(named, found.path, capture_of(data, observed, chain, walk))


def selected(
    document: str, presets: tuple[Preset, ...], entry: Import, written: str
) -> Preset:
    """The one declaration whose complete name the entry's trimmed, folded name is.

    No preset is synthesized, `default` among them, and no other preset
    is read. A name two declarations match is ambiguous, each declaration
    `related`.
    """
    name = entry.preset.strip().casefold()
    matched = [preset for preset in presets if preset.selector == name]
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
                f"{written} names a preset stating prosiform.{preset.name}.{name}, "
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
                        f"prosiform.{preset.name}.{name}",
                    ),
                ),
            )
