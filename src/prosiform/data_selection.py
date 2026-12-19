"""Resolve mapping pointers against captured YAML and JSON values."""

import re
from dataclasses import dataclass, replace
from posixpath import normpath
from urllib.parse import unquote

from prosiform.closure import (
    FRAGMENT_PART,
    Malformed,
    Redirect,
    Reference,
    Substitution,
    Unresolvable,
    components,
    decoded,
    inside,
    structured_path,
)
from prosiform.limits import FILE_BYTES, FILES, NESTING, Limits
from prosiform.source import Capture, Changed, SourceReads
from prosiform.structured import Value, read

_POINTER_STARTS = ("/", "%2F", "%2f")
_INVALID_ESCAPE = re.compile(r"~(?![01])")

type Pointer = tuple[str, ...]


@dataclass(frozen=True)
class Target:
    """A source reference and its exact mapping path."""

    reference: Reference
    pointer: Pointer


class NonData(Unresolvable):
    """The winning reference resolves outside structured data."""

    def __init__(self, found: Reference) -> None:
        super().__init__(f"the substitute {found.path!r} names no structured data file")
        self.found = found


def pointer(fragment: str) -> Pointer:
    """Parse a decoded slash-led fragment as exact mapping keys."""
    if not fragment.startswith("/"):
        raise Malformed("a data pointer must begin with '/'")
    keys = fragment[1:].split("/")
    for key in keys:
        invalid = _INVALID_ESCAPE.search(key)
        if invalid is not None:
            escape = key[invalid.start() : invalid.start() + 2]
            raise Malformed(f"invalid data pointer escape {escape!r}; use '~0' or '~1'")
    return tuple(key.replace("~1", "/").replace("~0", "~") for key in keys)


def _structured_name(path: str) -> bool:
    """Identify data suffixes in rejected paths without resolving those paths."""
    return structured_path(normpath(unquote(path)))


def target(document: str, destination: str) -> Target | None:
    """Classify a data link from its authored URI, before eligibility or access.

    `closure.inside` owns the file path and lexical walk. The fragment
    passes through `closure.decoded` once before `pointer` reads its keys.
    """
    parts = components(destination)
    if (
        not parts.path
        or not parts.fragment
        or not parts.fragment.startswith(_POINTER_STARTS)
    ):
        return None
    try:
        found = inside(document, parts.path)
    except Unresolvable:
        if _structured_name(parts.path):
            raise
        return None
    if found.external or not structured_path(found.path):
        return None
    if parts.query is not None:
        raise Malformed("a local data reference cannot carry a query")
    fragment = decoded(parts.fragment, FRAGMENT_PART)
    return Target(
        replace(found, original=destination, fragment=fragment), pointer(fragment)
    )


def effective(
    requested: Target, substitution: Substitution
) -> tuple[Target, Redirect | None]:
    """Apply the winning pair once, refusing a substitute outside structured data."""
    reference = requested.reference
    found, receipt = substitution.apply(reference, reference.origin, for_data=True)
    if receipt is None:
        return requested, None
    found = replace(found, chain=(*reference.chain, receipt.resolved))
    if not structured_path(found.path):
        raise NonData(found)
    assert found.fragment is not None
    return Target(found, pointer(found.fragment)), receipt


def lookup(value: Value, keys: Pointer) -> Value:
    """Follow exact string keys and return the selected subtree."""
    for key in keys:
        if not isinstance(value, dict):
            raise Unresolvable(f"data pointer key {key!r} requires a mapping")
        if key not in value:
            raise Unresolvable(f"data pointer names no key {key!r}")
        value = value[key]
    return value


@dataclass(frozen=True)
class Selection:
    """A selected value and its source capture."""

    value: Value
    capture: Capture


class Selections:
    """Resolve structured targets using one invocation's parsed captures."""

    def __init__(self, sources: SourceReads) -> None:
        self.sources = sources
        self._values: dict[tuple[str, int], Value] = {}

    def __call__(
        self, target: Target, limits: Limits, captures: dict[str, Capture]
    ) -> Selection:
        """Select an effective target and account for its source in `captures`.

        `captures` holds this consumer's source allocations, including
        its Markdown and settings sources. `SourceReads` owns physical
        access and retains bytes across consumers. `lookup` owns selection.
        """
        found = target.reference
        path = found.path
        held = captures.get(path)
        before = (
            None if held is not None else sum(one.size for one in captures.values())
        )
        limits.hold(FILES, len(captures) + (held is None))
        captured = self.sources.read(
            path,
            walk=found.walk or path,
            chain=found.chain or (path,),
            limits=limits,
            before=before,
        )
        capture = captured.capture
        if held is not None and (held.file_identity, held.digest) != (
            capture.file_identity,
            capture.digest,
        ):
            raise Changed(f"the source {path!r} differs from its capture")
        depth = limits.of(NESTING)
        key = (path, depth)
        if key not in self._values:
            self._values[key] = read(
                captured.raw,
                file=path,
                max_bytes=limits.of(FILE_BYTES),
                max_depth=depth,
            )
        captures[path] = capture
        return Selection(lookup(self._values[key], target.pointer), capture)
