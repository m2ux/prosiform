"""Coordinate an invocation from argument parsing through bundle publication.

`traverse` discovers the selected sources, `compose` constructs a
validated bundle, and `publication` publishes the run. Their supporting
units own reference, source, layout and diagnostic rules.
"""

import argparse
import errno
import json
import os
import posixpath
import re
import shutil
import sys
import uuid
from collections.abc import (
    Callable,
    Collection,
    Hashable,
    Iterable,
    Iterator,
    Mapping,
    Sequence,
)
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from functools import lru_cache, partial
from importlib.metadata import version
from itertools import chain, product
from math import prod
from pathlib import Path, PurePosixPath
from typing import IO, Any, NoReturn, cast
from urllib.parse import quote

from markdown_it.token import Token

from prosiform import PROFILE
from prosiform.access import (
    Absent,
    Outside,
    Symlinked,
    Unreadable,
    directory,
    read_head,
    read_source,
)
from prosiform.access import (
    opened as open_source,
)
from prosiform.bundle import (
    CODES as BUNDLE_CODES,
)
from prosiform.bundle import (
    HEADING_DEPTH_OVERFLOW,
    MAX_LEVEL,
    Group,
    Overflow,
    Unplaced,
    absorbed,
    assemble,
    carries_title,
    document_title,
    file_heading,
    group,
    opened,
)
from prosiform.candidate import (
    CODES as CANDIDATE_CODES,
)
from prosiform.candidate import (
    UNSAFE_BUNDLE_BOUNDARY,
    Unsafe,
    validate,
)
from prosiform.candidate import positions as reference_positions
from prosiform.choice_groups import Mode as ChoiceMode
from prosiform.choice_groups import Resolution as ChoiceResolution
from prosiform.choice_groups import SelectorRefusal
from prosiform.choice_groups import Unresolved as UnresolvedChoice
from prosiform.choice_groups import available as available_choices
from prosiform.choice_groups import collect as choice_groups
from prosiform.choice_groups import resolve as resolve_choices
from prosiform.closure import (
    DECLARING,
    DRIVE,
    SEPARATOR,
    UNSUBSTITUTED,
    WORKING_FOLDER,
    Briefs,
    BundleFolder,
    BundleSelection,
    Declarations,
    Levels,
    Malformed,
    OutsideRoot,
    Probed,
    Reference,
    Substitution,
    Unmapped,
    Unresolvable,
    alternatives_of,
    arrowed,
    briefing,
    bundle_selection,
    bundled_pick,
    carried_names,
    components,
    conflicting,
    contradicting,
    deferred,
    deferred_title,
    deferring_dispatch,
    directive,
    followed,
    gapped_marks,
    identity,
    inside,
    level_map,
    level_of,
    matching_presets,
    model_of,
    named,
    operators,
    rebased,
    resolve,
    retired,
    structured_path,
    subst_identity,
    subst_key,
    subst_reference,
    withholding,
    withholding_target,
)
from prosiform.composition import (
    Colliding,
    Composed,
    Composing,
    Cycling,
    Held,
    Overflowing,
    Parentless,
    Within,
    compositions,
    contributions,
    owned,
)
from prosiform.data_links import Contribution as DataContribution
from prosiform.data_links import Overlap as DataOverlap
from prosiform.data_links import check_overlaps as check_data_overlaps
from prosiform.data_links import reusable as data_groups
from prosiform.data_selection import NonData
from prosiform.data_selection import Selections as DataSelections
from prosiform.data_selection import Target as DataTarget
from prosiform.data_selection import effective as effective_data
from prosiform.data_selection import pointer as data_pointer
from prosiform.data_selection import target as data_target
from prosiform.diagnostics import (
    CHOICE_REQUIRED,
    ERROR,
    FORMATS,
    INVALID_USAGE,
    TEXT,
    WARNING,
    Diagnostic,
    Location,
    RelatedLocation,
    Reporter,
)
from prosiform.diagnostics import SOURCE_CHANGED as SOURCE_CHANGED
from prosiform.dispatch import CODES as DISPATCH_CODES
from prosiform.dispatch import (
    DISPATCH_CYCLE,
    HEADING_COLLISION,
    Anchors,
    Dispatched,
    Hop,
    Link,
    Refused,
    Written,
    analysed,
    anchors,
    cycle,
    links_in,
    region_of,
    selfward,
    subsections,
    written_in,
)
from prosiform.entry import NotOneLink, published
from prosiform.grouping import member_headings, merged, prepared
from prosiform.imports import CODES as IMPORT_CODES
from prosiform.imports import Crossing as ImportCrossing
from prosiform.imports import Refused as ImportRefused
from prosiform.imports import Resolver
from prosiform.imports import Target as ImportTarget
from prosiform.ledger import (
    DIGEST_FILE,
    LEDGER_FILE,
    Illegible,
    Invocation,
    Undeclared,
    Unrecorded,
    digest,
    project,
    serialize,
)
from prosiform.ledger import read as read_ledger
from prosiform.limits import (
    BUDGETS,
    EXPANSION_DEPTH,
    FILE_BYTES,
    FILES,
    INPUT_BYTES,
    LINKS,
    NAMED,
    NESTING,
    OUTPUT_BYTES,
    RESOURCE_LIMIT,
    TARGETS,
    Budget,
    Crossed,
    Limits,
    in_force,
)
from prosiform.limits import (
    CODES as LIMITS_CODES,
)
from prosiform.listing import explain as preset_explanation
from prosiform.listing import render as preset_listing
from prosiform.marks import (
    DEFERRAL_MARK,
    DISPATCH_MARK,
    FOLLOW_MARK,
    INLINE_MARK,
    PARALLEL_MARK,
)
from prosiform.metadata import (
    DATA_SCOPE,
    DEFAULT,
    GROUP,
    INVALID_CONVERSION_METADATA,
    STUB,
    SUBST,
    Conversion,
    InvalidMetadata,
    Membership,
    Origin,
    Preset,
    Subst,
)
from prosiform.preamble import grouped as preamble_group
from prosiform.preamble import selected as preamble_selection
from prosiform.profile import (
    CODES as PROFILE_CODES,
)
from prosiform.profile import (
    PARSER_REFERENCE_LIMIT,
    REFERENCES,
    SUFFIXES,
    UNSUPPORTED_CONSTRUCT,
    Refusal,
    Suppressed,
    is_markdown,
    marked_tag,
    parse,
    refusals,
)
from prosiform.provenance import (
    PREAMBLE_HEADING,
    Contributing,
    Deferral,
    Generated,
    Instruction,
    Located,
    Placing,
    Preamble,
    Range,
    Record,
    Served,
    Target,
)
from prosiform.pruning import prune
from prosiform.rewrite import Definition, authored_positions, definitions
from prosiform.source import (
    AMBIGUOUS_SOURCE_HEADING,
    CLOSERS,
    ENCODING,
    HEADING_OPEN,
    INVALID_ENCODING,
    NESTED_SECTION_TARGET,
    SOURCE_ACCESS,
    SOURCE_OUTSIDE_ROOT,
    SOURCE_SYMLINK,
    TARGET_NOT_FOUND,
    UNTERMINATED_FRONTMATTER,
    Ambiguous,
    Capture,
    Changed,
    Nested,
    Selection,
    Source,
    SourceReads,
    SourceTokens,
    Unterminated,
    Use,
    capture_of,
    closes_head,
    content,
    declaration,
    decode,
    external,
    fragments,
    hashed,
    index,
    lines,
    nesting,
    occurrences,
    regions,
    section,
    uses,
    within,
)
from prosiform.source import (
    CODES as SOURCE_CODES,
)
from prosiform.structured import InvalidStructured
from prosiform.tags import PICK, picks
from prosiform.tags import names as tag_names
from prosiform.tags import read as read_tags

NAME = "pf"

SUCCESS = 0
INPUT_FAILURE = 1
USAGE_FAILURE = 2
PUBLICATION_FAILURE = 3
INTERNAL_ERROR = 4

STANDARD_OUTPUT = "-"
BUNDLE_SUFFIX = ".bundle.md"
RUN_FOLDER_SUFFIX = ".bundles"
CURRENT_FOLDER = "."

ALTERNATIVE_UNRESOLVED = "E_ALTERNATIVE_UNRESOLVED"
GROUP_CONFLICT = "E_GROUP_CONFLICT"
LEDGER_MISMATCH = "E_LEDGER_MISMATCH"
LEDGER_NOT_FOUND = "E_LEDGER_NOT_FOUND"
LEVEL_ON_ENTRY = "E_LEVEL_ON_ENTRY"
LEVEL_UNMAPPED = "E_LEVEL_UNMAPPED"
PUBLICATION_FAILED = "E_PUBLICATION_FAILED"
STUB_OFF_ENTRY = "E_STUB_OFF_ENTRY"
UNEXPECTED_INTERNAL_ERROR = "E_UNEXPECTED_INTERNAL_ERROR"
UNSUPPORTED_ENTRY_SUFFIX = "E_UNSUPPORTED_ENTRY_SUFFIX"

RESOURCE_PORTABILITY = "W_RESOURCE_PORTABILITY"
COINCIDENT_HEADING = "W_COINCIDENT_HEADING"
EARLIER_SET_RETAINED = "W_EARLIER_SET_RETAINED"
SUBST_USED = "W_SUBST_USED"
SUBST_UNUSED = "W_SUBST_UNUSED"
PRESET_UNUSED = "W_PRESET_UNUSED"
COMPOSE_SELF = "W_COMPOSE_SELF"

OPERATOR_NAMES = {
    DEFERRAL_MARK: "the deferral mark",
    DISPATCH_MARK: "the dispatch mark",
    PARALLEL_MARK: "the parallel dispatch mark",
    INLINE_MARK: "the composition mark",
    FOLLOW_MARK: "the same-agent bundle mark",
}

CODES = tuple(
    sorted(
        {
            ALTERNATIVE_UNRESOLVED,
            CHOICE_REQUIRED,
            INVALID_ENCODING,
            GROUP_CONFLICT,
            INVALID_USAGE,
            LEDGER_MISMATCH,
            LEDGER_NOT_FOUND,
            LEVEL_ON_ENTRY,
            LEVEL_UNMAPPED,
            PUBLICATION_FAILED,
            SOURCE_CHANGED,
            SOURCE_ACCESS,
            SOURCE_OUTSIDE_ROOT,
            SOURCE_SYMLINK,
            STUB_OFF_ENTRY,
            TARGET_NOT_FOUND,
            UNEXPECTED_INTERNAL_ERROR,
            UNSUPPORTED_ENTRY_SUFFIX,
            RESOURCE_PORTABILITY,
            COINCIDENT_HEADING,
            EARLIER_SET_RETAINED,
            SUBST_USED,
            SUBST_UNUSED,
            PRESET_UNUSED,
            COMPOSE_SELF,
            *BUNDLE_CODES,
            *CANDIDATE_CODES,
            *DISPATCH_CODES,
            *IMPORT_CODES,
            *LIMITS_CODES,
            *PROFILE_CODES,
            *SOURCE_CODES,
        }
    )
)

SOURCE_CHANGED_FAULT = "source-changed"
INTERNAL_FAULT = "internal"
CLEANUP_FAULT = "cleanup-refused"
FAULTS = (SOURCE_CHANGED_FAULT, INTERNAL_FAULT, CLEANUP_FAULT)
FAULT_VARIABLE = "PROSIFORM_FAULT"

DECIMAL = re.compile(r"^[0-9]+$")


def budget_line(budget: Budget) -> str:
    """One budget's line of the help: its default, what it counts, and its floor."""
    floor = f"; at least {budget.least}" if budget.least > 1 else ""
    return f"default {budget.default}; {budget.counted}{floor}"


BUDGET_TABLE = "budgets:\n" + "".join(
    f"  {budget.name:<14}{budget_line(budget)}\n" for budget in BUDGETS
)

EXIT_STATUSES = """exit statuses:
  0  successful bundling, validation, or informational response
  1  input, dependency, policy, safety, or resource-limit failure
  2  invalid usage or option combination
  3  output publication or delivery failure, a broken pipe among them
  4  unexpected internal error
  5  entry choices required; rerun with one --pick per required group
"""

GUIDE = """\
Usage:

  pf bundles a Markdown document that declares prosiform into one or
  more bundles.

  pf -o <folder> '<link>' [--pick <alternative>]...
  pf -o <folder> <document>[#<section>] [--pick <alternative>]...

  -o <folder>            folder the run's bundles are written into, made if
                         absent; default: the working directory
  <link>                 a link as a bundle publishes it: a Markdown link,
                         or a Mermaid click or class diagram link line
  <document>             one document, or document#section, named from the
                         working directory
  --pick <alternative>   one member of an open choice group; repeat for each
                         required group at the entry

Following a bundle:

  Read the bundle you were given and follow every instruction in it as
  written, taking each link by the symbol grammar below. A sub-agent
  handed a bundle follows it the same way, handing on each ⇉ link it
  meets.

  An ordinary link to a generated .bundle.md file names material to read
  yourself. Open that file directly and follow its instructions at the
  step containing the link.

Symbol grammar:

  ↳  names a section to inline: bundle its destination with pf, read that
     bundle whole, keep it in context, and follow it where the link stands.
     Do not open its source yourself: read the bundle pf writes.
  ⇉  names a bundle to hand on: give a sub-agent the path of its file,
     which it reads there, with the inputs the dispatching step states as
     given, and continue with its answer. Do not open the bundle
     yourself. Do not check or redo its work: take its answer as given.
     Hand over this one line, <path> being the bundle file's path, and
     those inputs alone, adding no other instruction, framing or reply
     form:

       Follow <path>

     Where on <model> follows a ⇉ link, or a diagram's %% <node> on
     <model> comment stands beneath its node's link, start its sub-agent
     on that model; where neither does, start it as your harness does
     by default.
     Where a ⇉ link points at a sub-section rather than at a bundle
     file, the text above its ⇉ line there, and the sections beneath
     that line, are the bundle's brief: do what it asks of you before
     you hand the bundle on. What it states the bundle takes is what
     you hand over; what it states the bundle leaves or answers is the
     sub-agent's work
  ?  among a link's title tags leaves each unresolved relevant group to you;
     ?group names one local group. Give one --pick per requested group.
     On a ⇉ link it points at a sub-section listing one ⇉ line for each
     alternative beside its choice line: hand on the one bundle whose
     choice line fits your work

Bundling a link:

  Run pf on a link in a bundle as written, quoted as one argument, from
  the folder that bundle is in, never on a ⇉ link. Give one --pick
  for each required group if you know the alternatives, or when pf
  lists the groups:

    pf -o out '[¬ Review](modes/review.md#review "checks, final draft")'
    pf -o out 'click Intake "activities/intake.md" "?"' --pick Epic

  Title tags layer the target's presets above default.

Exit status:

  0  the bundles were written
  1  a failure stopped the run: report its diagnostics and go no further
  2  invalid usage or option combination
  5  choose one alternative per required group and rerun with --pick
"""


class Failure(Exception):
    """One outcome the contract names, and the status that outcome returns."""

    def __init__(self, status: int, diagnostic: Diagnostic) -> None:
        super().__init__(diagnostic.message)
        self.status = status
        self.diagnostic = diagnostic


class PresetDisagreement(Failure):
    """A selected-preset union failure checked after local group resolution."""


class CaptureFailure(Failure):
    """A captured input's bytes, access route or filesystem identity is invalid."""


class BundleOutputFailure(Failure):
    """A bundle set exceeds a limit or has incompatible derived names."""


class ChoiceFailure(Failure):
    """A located diagnostic and the typed local-service refusal it represents."""

    def __init__(self, refused: UnresolvedChoice, diagnostic: Diagnostic) -> None:
        super().__init__(refused.status, diagnostic)
        self.refused = refused


def usage_failure(
    message: str, code: str = INVALID_USAGE, reference: str | None = None
) -> Failure:
    """A command line the contract's grammar does not admit.

    Every such fault leads a caller to one remedy, so they share one code.
    """
    return Failure(
        USAGE_FAILURE,
        Diagnostic(
            ERROR,
            message,
            code=code,
            reference=reference,
            remedy=f"run {NAME} -h for usage",
        ),
    )


def input_failure(
    message: str,
    code: str,
    remedy: str = "",
    reference: str | None = None,
    resolved: str | None = None,
    source: str | None = None,
    chain: Sequence[str] = (),
) -> Failure:
    """An input refusal carrying the diagnostic evidence supplied by its caller.

    An empty chain or remedy is represented as None;
    `diagnostics.Diagnostic.fields` owns omission from rendered data.
    """
    return Failure(
        INPUT_FAILURE,
        Diagnostic(
            ERROR,
            message,
            code=code,
            reference=reference,
            resolved=resolved,
            source=source,
            chain=tuple(chain) or None,
            remedy=remedy or None,
        ),
    )


def crossing(crossed: Crossed) -> Failure:
    """A crossed budget as an input failure with the resource-limit code.

    `limits.Crossed` supplies the message and remedy.
    """
    return input_failure(str(crossed), code=RESOURCE_LIMIT, remedy=crossed.remedy)


def unindexable(crossed: Crossed, path: str, chain: Sequence[str]) -> Failure:
    """A budget crossing reported against the source being indexed.

    The source path occupies both reference and source fields; `chain`
    locates the route to it. `limits.Crossed` supplies the remedy.
    """
    return input_failure(
        f"the source {path!r} cannot be safely indexed: {crossed}",
        code=RESOURCE_LIMIT,
        remedy=crossed.remedy,
        reference=path,
        source=path,
        chain=chain,
    )


def declined(
    suppressed: Suppressed, path: str, source: Source, chain: Sequence[str]
) -> Failure:
    """A parser lookup refusal reported against its source and route.

    `profile.Suppressed` supplies the reference, position and remedy.
    An absent reference uses the source path; `source.Source.line`
    converts the parser position to the file coordinate.
    """
    return input_failure(
        f"the source {path!r} cannot be safely indexed: {suppressed}",
        code=PARSER_REFERENCE_LIMIT,
        remedy=suppressed.remedy,
        reference=suppressed.reference or path,
        source=location(path, source.line(suppressed.line)),
        chain=chain,
    )


class Parser(argparse.ArgumentParser):
    """An argument parser whose grammar failures are the command's own."""

    def error(self, message: str) -> NoReturn:
        raise usage_failure(message)


def override(value: str) -> int:
    """One budget override, which is a positive decimal integer and nothing else.

    Zero is refused rather than read as unlimited: a budget exists to
    be crossed, and a caller wanting a larger one names the number. A
    value written in any other notation is a command line the grammar
    does not admit.
    """
    if DECIMAL.match(value) is None or int(value) < 1:
        raise argparse.ArgumentTypeError(
            f"{value!r} is no positive decimal integer; zero is not unlimited"
        )
    return int(value)


def budget_entry(value: str) -> tuple[Budget, int]:
    """One budget and override from a NAME=VALUE entry.

    The first equals sign separates a declared budget name from the
    value `override` validates. A missing separator, unknown name or
    figure below the budget's `least` value is invalid argument syntax.
    """
    name, separator, figure = value.partition("=")
    if not separator:
        raise argparse.ArgumentTypeError(
            f"the budget entry {value!r} carries no '='; write NAME=VALUE"
        )
    if not name:
        raise argparse.ArgumentTypeError(
            f"the budget entry {value!r} names no budget; write NAME=VALUE"
        )
    if name not in NAMED:
        raise argparse.ArgumentTypeError(
            f"the budget name {name!r} is none of the budgets declared: "
            f"{', '.join(NAMED)}"
        )
    budget = NAMED[name]
    limit = override(figure)
    if limit < budget.least:
        raise argparse.ArgumentTypeError(
            f"the {name} budget of {limit} is below {budget.least}, the least "
            f"under which a declaring document can be read"
        )
    return budget, limit


class BudgetEntries(argparse.Action):
    """An argument action collecting budget entries in the parser namespace."""

    def __call__(
        self,
        parser: argparse.ArgumentParser,
        namespace: argparse.Namespace,
        values: Any,
        option_string: str | None = None,
    ) -> None:
        """Record one parsed budget entry, refusing a repeated budget name."""
        budget, limit = values
        entries = dict(getattr(namespace, self.dest))
        if budget in entries:
            raise argparse.ArgumentError(
                self, f"the {budget.name} budget is named twice; name it once"
            )
        entries[budget] = limit
        setattr(namespace, self.dest, entries)


def budgets(options: argparse.Namespace) -> Limits:
    """The command-line budget settings, completed by `limits.in_force`."""
    return in_force(options.budgets)


def substs(conversion: Conversion, *, namespace: str = "prosiform.") -> None:
    """Validate the reference syntax of every substitution side.

    `closure.resolve` owns reference parsing. A malformed or external
    side, or a path ending in a separator, is invalid conversion
    metadata located at its entry. The trailing separator is checked
    before normalization can discard it. `namespace` qualifies field names.
    """
    for preset in conversion.presets:
        for at, pair in enumerate(preset.substs):
            for side, resolve_side in (
                (pair.original, subst_key),
                (pair.substitute, subst_reference),
            ):
                try:
                    resolved = resolve_side(pair)
                    if structured_path(resolved.path) and (
                        resolved.fragment or ""
                    ).startswith(SEPARATOR):
                        assert resolved.fragment is not None
                        data_pointer(resolved.fragment)
                    refusal = (
                        "carries a scheme or an authority, so it names no local "
                        "document"
                        if resolved.external
                        else "ends in a path separator, so it names a folder, and a "
                        "pair names one document or one section"
                        if components(side).path.endswith(SEPARATOR)
                        else None
                    )
                except (Malformed, OutsideRoot) as unresolvable:
                    refusal = str(unresolvable)
                if refusal is not None:
                    raise InvalidMetadata(
                        Diagnostic(
                            ERROR,
                            f"{namespace}{preset.name}.{SUBST}.pairs[{at}] side "
                            f"{side!r} {refusal}",
                            INVALID_CONVERSION_METADATA,
                            location=pair.location,
                        )
                    )


def preset_refusal(
    message: str,
    remedy: str,
    reference: Reference,
    location: Location,
    related: tuple[Location, str] | None = None,
) -> Failure:
    """One preset rule stated twice or against itself, as the invalid usage it is.

    The location is the entry the refusal names, and a rule stated twice
    carries its other statement as the related location.
    """
    return Failure(
        USAGE_FAILURE,
        Diagnostic(
            ERROR,
            message,
            code=INVALID_USAGE,
            reference=reference.original,
            chain=reference.chain or None,
            remedy=remedy,
            location=location,
            related=None
            if related is None
            else (
                RelatedLocation(
                    related[0].file, related[0].line, related[0].column, related[1]
                ),
            ),
        ),
    )


def stated_once(
    conversion: Conversion, found: Reference, *, namespace: str = "prosiform."
) -> None:
    """Hold each preset a document declares to stating each of its rules once.

    A preset mapping two `subst` keys that normalise to one identity,
    mapping a key to a substitute of its own identity, or writing a key
    naming a section alone states a rule the run cannot apply as written,
    so each is invalid usage at the entry. A key names the document whose
    references it redirects, which a section alone does not. A
    Data pairs stay within structured sources and whole-file pairs
    preserve the pointer. Other substitutes name Markdown documents.
    Identities are read as `subst_identity` and `subst_reference` read
    them, from the document declaring each pair; `found` is the reference
    a refusal reports and `namespace` qualifies field names.
    """
    for preset in conversion.presets:
        keys: dict[tuple[str, str | None], int] = {}
        for at, pair in enumerate(preset.substs):
            entry = f"{namespace}{preset.name}.{SUBST}.pairs[{at}]"
            if not components(pair.original).path:
                raise preset_refusal(
                    f"{entry} key {pair.original!r} names a section alone, and a "
                    f"key names the document whose references it redirects",
                    "name the document the section belongs to, as rules.md#Checks",
                    found,
                    pair.location,
                )
            key = subst_identity(pair)
            substitute = subst_reference(pair)
            data = structured_path(key[0])
            replacement_data = structured_path(substitute.path)
            if (replacement_data and not data) or (
                data and (key[1] or "").startswith(SEPARATOR) and not replacement_data
            ):
                raise preset_refusal(
                    f"{entry} maps {pair.original!r} to {pair.substitute!r}, "
                    "which crosses between structured data and another kind of source",
                    "pair two structured data references or name a Markdown substitute",
                    found,
                    pair.location,
                )
            fragment = substitute.fragment
            if replacement_data:
                if any(
                    each is not None and not each.startswith(SEPARATOR)
                    for each in (key[1], fragment)
                ):
                    raise preset_refusal(
                        f"{entry} maps {pair.original!r} to {pair.substitute!r} "
                        "with a fragment that is not a data pointer",
                        "use a slash-led mapping pointer or name the whole file",
                        found,
                        pair.location,
                    )
                if key[1] is None and fragment is not None:
                    raise preset_refusal(
                        f"{entry} maps the whole file {pair.original!r} to one key "
                        f"{pair.substitute!r}",
                        "name a whole file as the substitute for a whole data file",
                        found,
                        pair.location,
                    )
            elif not is_markdown(substitute.path):
                raise preset_refusal(
                    f"{entry} maps {pair.original!r} to {pair.substitute!r}, which "
                    f"names no Markdown document, so the reference it redirects "
                    f"could only be published as text",
                    "name a Markdown document or section as the substitute",
                    found,
                    pair.location,
                )
            if key == (substitute.path, fragment):
                raise preset_refusal(
                    f"{entry} maps {pair.original!r} to {pair.substitute!r}, which "
                    f"name one identity, so the substitute stands in for itself",
                    "name a substitute other than the reference it replaces",
                    found,
                    pair.location,
                )
            if key in keys:
                earlier = f"{namespace}{preset.name}.{SUBST}.pairs[{keys[key]}]"
                raise preset_refusal(
                    f"{entry} key {pair.original!r} names the identity the key of "
                    f"{earlier} names, so the preset maps one reference twice",
                    "map each reference once in a preset",
                    found,
                    pair.location,
                    (
                        preset.substs[keys[key]].location,
                        f"{earlier} maps {preset.substs[keys[key]].original!r}",
                    ),
                )
            keys[key] = at


def agreed(conversion: Conversion, tags: frozenset[str], reference: Reference) -> None:
    """Hold the selected presets to agreeing about every shared setting.

    For the presets `closure.matching_presets` selects, different group
    pairs or substitutes for one key are invalid usage naming both
    declarations. `subst_identity` and `subst_reference` own identity
    resolution, each from the document declaring the pair.
    """
    stated: Membership | None = None
    substitutes: dict[tuple[str, str, tuple[str, str | None]], tuple[str, Subst]] = {}
    selected = f"selected by tags {sorted(tags)!r}"
    for preset in matching_presets(conversion, tags):
        one = preset.membership
        stated = stated or one
        if (
            one is not None
            and stated is not None
            and ((stated.group, stated.depth) != (one.group, one.depth))
        ):
            failure = preset_refusal(
                f"prosiform.{stated.preset}.{GROUP} and "
                f"prosiform.{one.preset}.{GROUP}, both {selected}, state "
                f"{{{stated.group}: {stated.depth}}} and "
                f"{{{one.group}: {one.depth}}}",
                "state one group pair in the presets one tag selection selects",
                reference,
                stated.group_location,
                (
                    one.group_location,
                    f"prosiform.{one.preset}.{GROUP} is {{{one.group}: {one.depth}}}",
                ),
            )
            raise PresetDisagreement(failure.status, failure.diagnostic)
        for pair in preset.substs:
            key = subst_identity(pair)
            named_first, first_pair = substitutes.setdefault(
                (
                    preset.subst_scope,
                    "trial" if preset.stub is not None else "route",
                    key,
                ),
                (preset.name, pair),
            )
            if identity(subst_reference(first_pair)) != identity(subst_reference(pair)):
                failure = preset_refusal(
                    f"prosiform.{named_first}.{SUBST} and "
                    f"prosiform.{preset.name}.{SUBST}, both {selected}, map "
                    f"{pair.original!r} to {first_pair.substitute!r} and "
                    f"{pair.substitute!r}",
                    "map the reference to one substitute in the selected presets",
                    reference,
                    first_pair.location,
                    (
                        pair.location,
                        f"prosiform.{preset.name}.{SUBST} maps {pair.original!r} "
                        f"to {pair.substitute!r}",
                    ),
                )
                raise PresetDisagreement(failure.status, failure.diagnostic)


@dataclass(frozen=True)
class Governed:
    """One substitution pair in force.

    `preset` names its declaration, `pair` holds the authored entry and
    `substitute` its resolved reference. `routing` distinguishes an
    authored route from a trial stand-in. `scope` identifies document or run
    reach; `declarations` retains the preset and pair of each equal contribution.
    """

    preset: str
    pair: Subst
    substitute: Reference
    routing: bool = False
    scope: str = "document"
    declarations: tuple[tuple[str, Subst], ...] = ()


def picked(
    conversion: Conversion, references: Iterable[Reference]
) -> tuple[Preset, ...]:
    """The selected alternatives in declaration order.

    `closure.matching_presets` owns tag matching, and
    `metadata.Conversion.alternatives` identifies alternatives.
    """
    names = {
        preset.name
        for reference in references
        for preset in matching_presets(conversion, reference.tags)
    }
    return tuple(one for one in conversion.alternatives if one.name in names)


def alternative_brief(target: Reference) -> Failure:
    """Locate an alternative-declared picking brief at its dispatch."""
    return Failure(
        USAGE_FAILURE,
        Diagnostic(
            ERROR,
            f"{target.path} declares a picking dispatch's brief in an alternative",
            code=ALTERNATIVE_UNRESOLVED,
            source=target.path,
            remedy="declare the brief in default or an ordinary preset, so it "
            "does not vary by alternative, since the picking dispatch "
            "carrying it leaves the pick to its agent",
            reference=target.original,
            chain=target.chain or None,
            location=None if target.origin is None else located(target.origin),
        ),
    )


def preambled(
    path: str,
    tokens: SourceTokens,
    references: Sequence[Reference],
    paired: bool,
    entries: Collection[Reference],
) -> bool:
    """Whether a document's title and introduction stand in its folder's preamble group.

    A document in a subfolder that every including reference reaches by
    a section, and that a `group` pair joins to a merged group, carries
    them there, unless it is the parent opening the bundle on its own
    title.
    """
    return (
        all(one.fragment is not None for one in references)
        and paired
        and bool(posixpath.dirname(path))
        and not (path == parent_document(entries) and carries_title(tokens))
    )


def run_scoped(preset: Preset) -> bool:
    """Whether a preset supplies substitution or data scope for the run."""
    return preset.subst_scope == "run" or (
        preset.data is not None and preset.data.scope == "run"
    )


def routed_data(
    path: str,
    conversion: Conversion,
    references: Sequence[Reference],
    alternatives: Sequence[Preset],
    substitution: Substitution,
    targets: Sequence[DataTarget],
) -> bool:
    """Whether a local alternative changes a selected structured target's route.

    Apply the same default and selected-preset layers as `governing`.
    `effective_data` resolves each candidate with the inherited run map.
    A route compares its effective source, decoded pointer and access walk.
    """
    if not targets or not alternatives:
        return False
    varying = {one.selector for one in alternatives}
    tags = frozenset(tag for reference in references for tag in reference.tags)
    standing = defaults(conversion)
    fixed: dict[tuple[str, str | None], Governed] = {}
    for preset in matching_presets(conversion, tags - varying):
        layer(fixed, preset)
    writer = substitution.writing(path).composed(path, None)

    def routes(
        named: Mapping[tuple[str, str | None], Governed],
    ) -> Iterator[tuple[str, tuple[str, ...], str] | None]:
        mapping = governed(writer.unrecorded(), {path: {**standing, **named}}, {})
        for target in targets:
            try:
                effective, _receipt = effective_data(target, mapping)
            except Unresolvable:
                yield None
                continue
            found = effective.reference
            yield found.path, effective.pointer, found.walk or found.path

    unchanged = tuple(routes(fixed))
    for preset in alternatives:
        proposed = fixed.copy()
        if layer(proposed, preset) is None and any(
            after is not None and after != before
            for before, after in zip(unchanged, routes(proposed), strict=True)
        ):
            return True
    return False


def routed(
    path: str,
    conversion: Conversion,
    tokens: SourceTokens,
    references: Sequence[Reference],
    entries: Collection[Reference],
    grouped: bool = True,
    alternatives: Sequence[Preset] | None = None,
    substitution: Substitution = UNSUBSTITUTED,
) -> bool:
    """Whether alternatives affect the selected content of one document.

    An entry group containing a run-scoped alternative supplies configuration
    independently of consumed links, including an empty no-override profile.
    Off-entry relevance considers document-scoped alternatives alone.
    A document-local group matters through layout where `grouped` is true,
    or an alternative serving a selected link. `selection` owns the selected
    regions and `preambled` decides whether to add the introduction.
    `subst_identity` owns declaration keys. The supplied
    `alternatives` narrow the query to one group; an absent value queries
    them all. Markdown candidates establish relevance through their
    document-layer contributions. `routed_data` compares structured routes.
    """
    alternatives = conversion.alternatives if alternatives is None else alternatives
    entry_scope = conversion.run_entry and grouped
    if entry_scope and any(run_scoped(one) for one in alternatives):
        return True
    if not entry_scope:
        alternatives = tuple(one for one in alternatives if not run_scoped(one))
    if grouped and any(one.membership is not None for one in alternatives):
        return True
    chosen = selection(path, tokens, references, entries)
    read_regions = tuple(regions(tokens)) if chosen is None else chosen.regions
    including = [one for one in references if not one.composes]
    introduction = preamble_selection(tokens)
    if introduction is not None and preambled(
        path,
        tokens,
        including,
        conversion.default.membership is not None
        or any(
            preset.membership is not None
            for one in including
            for preset in matching_presets(conversion, one.tags)
        ),
        entries,
    ):
        read_regions += introduction.regions
    written: list[str] = []
    structured: list[DataTarget] = []
    for use in uses(tokens, read_regions):
        if use.resource:
            continue
        try:
            target = data_target(path, use.destination)
        except Unresolvable:
            continue
        if target is None:
            written.append(use.destination)
        else:
            structured.append(target)
    for one in alternatives:
        candidate = Substitution(
            entry=substitution.entry,
            stubs=substitution.stubs,
            configuration=substitution.configuration,
            writer=path,
            documents={
                path: {
                    subst_identity(pair): subst_reference(pair) for pair in one.substs
                }
            },
        )
        for destination in written:
            named(path, destination, candidate)
        if any(record.layer == "document" for record in candidate.redirects.targets()):
            return True
    return routed_data(
        path, conversion, references, alternatives, substitution, structured
    )


def compatible_entry_options(
    conversion: Conversion,
    reference: Reference,
    diagnostic: Diagnostic,
) -> tuple[Diagnostic, PresetDisagreement | None]:
    """List alternatives `agreed` admits and retain the first direct conflict."""
    selected = reference.tags | frozenset(
        value.strip().casefold() for value in reference.entry_picks
    )
    required = diagnostic.required_groups or ()
    excluded: set[str] = set()
    conflict: PresetDisagreement | None = None
    for option in conversion.alternatives:
        if option.choice_group not in required:
            continue
        try:
            agreed(conversion, selected | {option.selector}, reference)
        except PresetDisagreement as failure:
            conflict = conflict or failure
            excluded.add(option.selector)
    if not excluded:
        return diagnostic, None
    listing = available_choices(
        [
            (preset, preset.choice_group)
            for preset in conversion.presets
            if preset.selector not in excluded
        ]
    )
    listed = {group["name"] for group in listing.get("groups", [])}
    return (
        replace(
            diagnostic,
            presets=listing,
            required_groups=[name for name in required if name in listed],
        ),
        conflict,
    )


def local_choices(
    path: str,
    conversion: Conversion,
    tokens: SourceTokens,
    references: Sequence[Reference],
    entries: Collection[Reference],
    grouped: bool = True,
    substitution: Substitution = UNSUBSTITUTED,
    mode: ChoiceMode = "include",
    picks: Sequence[str] = (),
) -> ChoiceResolution:
    """Resolve one local scope through `choice_groups.resolve` and `routed`.

    The scope's references supply their selected-preset union. Resolution
    refusals retain the writing reference's source context.
    """
    declarations = tuple((one, one.choice_group) for one in conversion.presets)
    relevant = frozenset(
        group.name
        for group in choice_groups(declarations)
        if routed(
            path,
            conversion,
            tokens,
            references,
            entries,
            grouped,
            group.alternatives,
            substitution,
        )
    )
    reference = references[0]
    try:
        return resolve_choices(
            declarations,
            frozenset(tag for one in references for tag in one.tags),
            relevant,
            target=path,
            mode=mode,
            picks=picks,
            location=None if reference.origin is None else located(reference.origin),
        )
    except UnresolvedChoice as refused:
        if refused.diagnostic.code == CHOICE_REQUIRED:
            agreed(
                conversion,
                reference.tags | frozenset(value.strip().casefold() for value in picks),
                reference,
            )
            raise ChoiceFailure(refused, refused.diagnostic) from refused
        raise ChoiceFailure(
            refused,
            replace(
                refused.diagnostic,
                reference=reference.original,
                source=refused.diagnostic.source or reference.origin,
                chain=reference.chain or None,
            ),
        ) from refused


@dataclass(frozen=True)
class ChoiceScope:
    """A local `path`, its selecting `references`, grouping flag and `resolution`.

    References retain every selected fragment and tag set. `grouped` identifies
    a carried union; an absent flag identifies one composed-copy selection.
    """

    path: str
    references: tuple[Reference, ...]
    grouped: bool
    resolution: ChoiceResolution


def resolved(
    read: Mapping[str, Source],
    parsed: Mapping[str, SourceTokens],
    selected: Mapping[str, Sequence[Reference]],
    entries: Collection[Reference],
    hops: Iterable[Hop],
    substitution: Substitution = UNSUBSTITUTED,
) -> tuple[ChoiceScope, ...]:
    """Return resolved `ChoiceScope` facts for carried unions and composed copies.

    `included` supplies each carried scope, while fragment and tag identity
    separate copy scopes. `local_choices` owns local resolution and `briefed`
    identifies picking briefs. Their dispatch origin takes precedence when
    locating a refusal, whose remedy requires an independent brief.
    """
    facts: list[ChoiceScope] = []
    carried: dict[tuple[str, str | None, frozenset[str]], Reference] = {}
    for hop in hops:
        if picks(hop.target.tags):
            brief = briefed(hop, read[hop.target.path].conversion)
            if brief is not None:
                carried.setdefault((brief.path, brief.fragment, brief.tags), brief)
    for path, references in selected.items():
        conversion = read[path].conversion
        if not conversion.alternatives:
            continue
        including = included(references, parsed, read)
        held = [
            *([(including, True)] if including else []),
            *(
                (
                    [
                        one
                        for one in references
                        if one.composes and (one.fragment, one.tags) == (fragment, tags)
                    ],
                    False,
                )
                for fragment, tags in dict.fromkeys(
                    (one.fragment, one.tags) for one in references if one.composes
                )
            ),
        ]
        for reaching, grouped in held:
            brief = next(
                (
                    carried[key]
                    for one in reaching
                    if (key := (one.path, one.fragment, one.tags)) in carried
                ),
                None,
            )
            if brief is not None:
                reaching = [brief, *(one for one in reaching if one != brief)]
            try:
                choices = local_choices(
                    path,
                    conversion,
                    parsed[path],
                    reaching,
                    entries,
                    grouped,
                    substitution,
                )
            except Failure as failure:
                if brief is not None:
                    raise Failure(
                        failure.status,
                        replace(
                            failure.diagnostic,
                            remedy="Make the brief independent of the open choice "
                            "group; declare it in default or an ordinary preset.",
                        ),
                    ) from failure
                raise
            picked_origins = {
                choice.group.name: choice.selected
                for one in reaching
                if one.choices is not None
                for choice in one.choices.groups
                if choice.origin == "pick"
            }
            choices = replace(
                choices,
                groups=tuple(
                    replace(choice, origin="pick", requested=True)
                    if choice.group.name in picked_origins
                    and choice.selected == picked_origins[choice.group.name]
                    else choice
                    for choice in choices.groups
                ),
            )
            facts.append(ChoiceScope(path, tuple(reaching), grouped, choices))
    return tuple(facts)


def governing(
    read: Mapping[str, Source],
    parsed: Mapping[str, SourceTokens],
    selected: Mapping[str, Sequence[Reference]],
    entries: Collection[Reference],
    substitution: Substitution = UNSUBSTITUTED,
) -> dict[str, dict[tuple[str, str | None], Governed]]:
    """The substitution pairs governing each carried document's group.

    `included` supplies the group's references. `defaults` supplies its
    base pairs and `layer` combines the selected presets above them;
    conflicts produce `disagreeing`. `agreed` checks each reference's
    selection, and the alternative cardinality rule `resolved` owns
    is checked before comparing those selections. Only documents with
    pairs in force appear in the result.
    """
    table: dict[str, dict[tuple[str, str | None], Governed]] = {}
    for path, references in selected.items():
        conversion = read[path].conversion
        including = included(references, parsed, read)
        members = picked(conversion, including)
        if any(
            sum(one.choice_group == group.name for one in members) > 1
            for group in choice_groups(
                (one, one.choice_group) for one in conversion.presets
            )
        ):
            local_choices(
                path,
                conversion,
                parsed[path],
                including,
                entries,
                substitution=substitution,
            )
        for reference in references:
            members = picked(conversion, [reference])
            if any(
                sum(one.choice_group == group.name for one in members) > 1
                for group in choice_groups(
                    (one, one.choice_group) for one in conversion.presets
                )
            ):
                local_choices(
                    path,
                    conversion,
                    parsed[path],
                    [reference],
                    entries,
                    not reference.composes,
                    substitution,
                )
            try:
                agreed(conversion, reference.tags, reference)
            except Failure:
                scope = (
                    [
                        one
                        for one in references
                        if one.composes
                        and one.tags == reference.tags
                        and one.fragment == reference.fragment
                    ]
                    if reference.composes
                    else including
                )
                local_choices(
                    path,
                    conversion,
                    parsed[path],
                    scope,
                    entries,
                    not reference.composes,
                    substitution,
                )
                raise
        standing = defaults(conversion)
        above: dict[tuple[str, str | None], Governed] = {}
        for reference in including:
            for preset in matching_presets(conversion, reference.tags):
                clash = layer(above, preset)
                if clash is not None:
                    local_choices(
                        path,
                        conversion,
                        parsed[path],
                        including,
                        entries,
                        substitution=substitution,
                    )
                    raise disagreeing(*clash, path, reference)
        in_force = {**standing, **above}
        if in_force:
            table[path] = in_force
    return table


def defaults(conversion: Conversion) -> dict[tuple[str, str | None], Governed]:
    """The `subst` pairs a document's `default` puts in force wherever it bundles."""
    return {
        subst_identity(pair): Governed(
            DEFAULT, pair, subst_reference(pair), routing=True
        )
        for pair in conversion.default.substs
    }


def layer(
    above: dict[tuple[str, str | None], Governed],
    preset: Preset,
    scope: str = "document",
) -> tuple[Governed, Governed] | None:
    """Layer one selected preset's substitution pairs into `above`.

    `scope` selects declarations belonging to this layer. Equal contributions
    retain each declaration origin; a trial contribution marks the result as
    a stand-in. Incompatible substitutes return both contributions. The caller
    holds trial and configuration in distinct layers. `subst_identity` and
    `subst_reference` own lexical resolution.
    """
    if preset.subst_scope != scope:
        return None
    for pair in preset.substs:
        one = Governed(
            preset.name,
            pair,
            subst_reference(pair),
            preset.stub is None,
            scope,
            ((preset.name, pair),),
        )
        key = subst_identity(pair)
        first = above.setdefault(key, one)
        if identity(first.substitute) != identity(one.substitute):
            return first, one
        declarations = first.declarations + (
            () if (preset.name, pair) in first.declarations else one.declarations
        )
        above[key] = replace(
            one if first.routing and not one.routing else first,
            declarations=declarations,
        )
    return None


def disagreeing(
    first: Governed, later: Governed, document: str, reference: Reference
) -> Failure:
    """Two presets selected for one document mapping one key to two substitutes."""
    failure = preset_refusal(
        f"prosiform.{first.preset}.{SUBST} and prosiform.{later.preset}.{SUBST}, "
        f"both selected for {document!r}, map {later.pair.original!r} to "
        f"{first.pair.substitute!r} and {later.pair.substitute!r}",
        "map the reference to one substitute in the presets selected for one document",
        reference,
        first.pair.location,
        (
            later.pair.location,
            f"prosiform.{later.preset}.{SUBST} maps {later.pair.original!r} to "
            f"{later.pair.substitute!r}",
        ),
    )
    return PresetDisagreement(failure.status, failure.diagnostic)


def copies(
    read: Mapping[str, Source],
    selected: Mapping[str, Sequence[Reference]],
) -> dict[tuple[str, frozenset[str]], dict[tuple[str, str | None], Governed]]:
    """The substitution pairs governing each composed tag selection.

    The layering rule `governing` owns is applied separately to every
    composing reference's tags, using `defaults` and `layer`. Results
    are keyed by document and tag selection; an empty result is absent.
    `governing` checks agreement before these pairs are read.
    """
    table: dict[tuple[str, frozenset[str]], dict[tuple[str, str | None], Governed]] = {}
    for path, references in selected.items():
        conversion = read[path].conversion
        for reference in references:
            copy = (path, reference.tags)
            if not reference.composes or copy in table:
                continue
            standing = defaults(conversion)
            above: dict[tuple[str, str | None], Governed] = {}
            for preset in matching_presets(conversion, reference.tags):
                layer(above, preset)
            pairs = {**standing, **above}
            if pairs:
                table[copy] = pairs
    return table


def governed(
    mapping: Substitution,
    table: Mapping[str, Mapping[tuple[str, str | None], Governed]],
    composed: Mapping[
        tuple[str, frozenset[str]], Mapping[tuple[str, str | None], Governed]
    ],
) -> Substitution:
    """The run's mapping with the pairs each group's and each copy's links take."""
    return mapping.governed(
        {
            path: {key: one.substitute for key, one in pairs.items()}
            for path, pairs in table.items()
        },
        {
            copy: {key: one.substitute for key, one in pairs.items()}
            for copy, pairs in composed.items()
        },
    )


def parser() -> Parser:
    """The command's grammar: every option the contract declares, and no other."""
    grammar = Parser(
        prog=NAME,
        add_help=False,
        allow_abbrev=False,
        usage=f"{NAME} [OPTIONS] REF [--pick ALTERNATIVE]...\n"
        f"       {NAME} --presets DOC\n"
        f"       {NAME} --explain-preset PRESET DOC\n"
        f"       {NAME} --verify FOLDER",
        description=(
            "Bundle the local Markdown closure of one entry reference, "
            "and of each target they dispatch, into validated bundles. Run with "
            "no arguments, pf prints the guide to following a bundle."
        ),
        epilog=f"{BUDGET_TABLE}\n{EXIT_STATUSES}",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    grammar.add_argument(
        "-o",
        dest="output",
        metavar="DIR",
        help="folder the run's own folder of bundles is written into, made if absent, "
        "swapped in whole; default: the working directory",
    )
    grammar.add_argument(
        "-c",
        dest="check",
        action="store_true",
        help="discover, bundle, validate; publish nothing; accepts -o",
    )
    grammar.add_argument(
        "--ledger",
        dest="ledger",
        action="count",
        default=0,
        help="write the run's ledger.yaml and its digest beside its bundles; "
        "with -c, write the ledger to stdout; never beside -C, -v or -h",
    )
    grammar.add_argument(
        "--verify",
        dest="verify",
        metavar="FOLDER",
        action="append",
        help="hold one published run folder to its ledger and report each "
        "source or bundle that differs; publish nothing",
    )
    grammar.add_argument(
        "-d",
        dest="diagnostics",
        choices=FORMATS,
        default=TEXT,
        help=f"stderr diagnostics; default {TEXT}",
    )
    grammar.add_argument(
        "--budget",
        dest="budgets",
        metavar="NAME=VALUE",
        action=BudgetEntries,
        type=budget_entry,
        default={},
        help="set the budget NAME to VALUE, a positive decimal integer, given once "
        "per budget; repeatable; the budgets, their defaults and what each "
        "counts are listed below",
    )
    grammar.add_argument(
        "-C",
        "--codes",
        dest="codes",
        action="store_true",
        help="list this build's diagnostic codes",
    )
    grammar.add_argument(
        "-v",
        "--version",
        dest="version",
        action="store_true",
        help="tool version and profile identifier",
    )
    grammar.add_argument(
        "-h",
        "--help",
        dest="help",
        action="store_true",
        help="usage, defaults and exit statuses",
    )
    grammar.add_argument(
        "--presets",
        metavar="DOC",
        action="append",
        help="list one document's selectable presets as JSON; publish nothing",
    )
    grammar.add_argument(
        "--explain-preset",
        metavar="PRESET",
        action="append",
        help="show one preset's matches, values and origins as JSON; publish nothing",
    )
    grammar.add_argument(
        "entry",
        metavar="REF",
        nargs="?",
        help="a link as a bundle publishes it, or document[#fragment]; paths from cwd",
    )
    grammar.add_argument(
        "--pick",
        metavar="ALTERNATIVE",
        action="append",
        default=[],
        help="one alternative for each open entry group; repeatable",
    )
    return grammar


def diagnostic_format(arguments: Sequence[str]) -> str:
    """The format the command line asks for, read before the grammar is checked.

    A usage failure is written in the format the run asked for, so the
    format is known before the grammar decides whether the run is valid. A
    value the contract does not declare leaves the default standing; the
    grammar then reports it as the usage failure it is.
    """
    selected = TEXT
    tokens = iter(arguments)
    for token in tokens:
        if token == "--":
            break
        if not token.startswith("-") or token.startswith("--"):
            continue
        for at, option in enumerate(token[1:], start=1):
            if option in "cCvh":
                continue
            if option in "od":
                value = token[at + 1 :].removeprefix("=") or next(tokens, "")
                if option == "d" and value in FORMATS:
                    selected = value
            break
    return selected


def entry(text: str, pick: Sequence[str] | None) -> Reference:
    """Normalize one invocation entry and retain its ordered pick occurrences.

    `entry.published` reads an authored link, `tags.read` reads its
    title and `closure.resolve` owns destination normalization. A tag
    `profile.marked_tag` rejects is invalid usage. Picks remain separate
    until `traverse` validates them against
    the entry's loaded metadata. An external entry is refused as outside the source
    root. `execute` owns selection of the invocation root.
    """
    try:
        link = published(text)
    except NotOneLink as refused:
        raise usage_failure(
            f"the entry {text!r} {refused}", reference=text
        ) from refused
    tags = frozenset() if link is None else link.tags
    stating = marked_tag(tag_names(tags))
    if stating is not None:
        raise usage_failure(
            f"the entry {text!r} carries the title tag {stating!r}, which "
            f"states operator marks, and a title names presets alone",
            reference=text,
        )
    if link is not None:
        text = link.destination
    try:
        found = resolve(text)
    except Malformed as malformed:
        raise usage_failure(
            f"the entry reference {text!r} {malformed}", reference=text
        ) from malformed
    except OutsideRoot as outside:
        raise input_failure(
            f"the entry reference {text!r} {outside}",
            code=SOURCE_OUTSIDE_ROOT,
            remedy="name a document under the invocation working directory",
            reference=text,
        ) from outside
    if found.external:
        raise input_failure(
            f"the entry reference {text!r} carries a scheme or an authority, so it "
            f"names no local document",
            code=SOURCE_OUTSIDE_ROOT,
            remedy="name a document under the invocation working directory",
            reference=text,
        )
    return replace(found, tags=tags, entry_picks=tuple(pick or ()))


def entered(requested: Sequence[Reference]) -> list[Reference]:
    """Each entry reference standing at the head of the chain it opens.

    An entry reference is reached by nothing, so the chain a
    diagnostic about it carries is the one identity it names.
    """
    return [replace(one, chain=(identity(one),)) for one in requested]


def sources(root: Path, read: Collection[str]) -> set[Path]:
    """Canonical paths of every captured source, including deferred targets."""
    return {Path(os.path.normpath(root / path)) for path in read}


def hold_output_sources(root: Path, reads: Collection[str], folder: Path) -> None:
    """Keep captured source paths outside the run's replaceable output folder."""
    for held in sources(root, reads):
        if held.is_relative_to(folder):
            raise usage_failure(
                f"the output folder {str(folder)!r} holds the input source "
                f"{str(held)!r}"
            )


def location(name: str, at: int | None) -> str:
    """One source location: the document, and the line where the parser knows one."""
    return name if at is None else f"{name}:{at}"


@dataclass(frozen=True)
class Opened:
    """One captured read: `source` content, raw byte `size` and `capture` identity."""

    source: Source
    size: int
    capture: Capture


@lru_cache(maxsize=128)
def parsed_document(
    _path: str, text: str, budget: int
) -> tuple[SourceTokens, dict[str, Definition], int]:
    """Reuse one source's parse while its contents and nesting budget agree."""
    environment: dict[str, Any] = {}
    tokens = parse(text, budget, environment)
    return (
        tokens,
        definitions(environment.get(REFERENCES, {}), lines(text)),
        nesting(tokens),
    )


class EntryChoiceRequest(ChoiceFailure):
    """A choice prompt with the captured entry and its discovery result."""

    def __init__(
        self,
        failure: ChoiceFailure,
        opened: Opened,
        source: Source,
        pending: Failure | None,
    ) -> None:
        super().__init__(failure.refused, failure.diagnostic)
        self.opened = opened
        self.conversion = source.conversion
        self.pending = pending


@contextmanager
def reading(found: Reference) -> Iterator[None]:
    """One read of the document a reference names, its refusals as diagnostics.

    A capture and a probe walk the same path, so the refusal a walk
    meets — a symbolic link, a path naming no document, an access fault
    — is reported alike whichever read met it.
    """
    reference = found.original
    written = "the entry reference" if found.origin is None else "the reference"
    try:
        yield
    except Symlinked as linked:
        raise input_failure(
            f"{written} {reference!r} reaches its source through {linked}, "
            f"a symbolic link",
            code=SOURCE_SYMLINK,
            remedy="name the document the symbolic link points at",
            reference=reference,
            source=found.origin,
            chain=found.chain,
        ) from linked
    except Absent as absent:
        raise input_failure(
            f"the reference {reference!r} names no document",
            code=TARGET_NOT_FOUND,
            remedy="name a document that exists",
            reference=reference,
            source=found.origin,
            chain=found.chain,
        ) from absent
    except Outside as outside:
        raise input_failure(
            str(outside),
            code=SOURCE_OUTSIDE_ROOT,
            remedy="name a source by a local relative path",
            reference=reference,
            source=found.origin,
            chain=found.chain,
        ) from outside
    except OSError as error:
        raise input_failure(
            str(error),
            code=SOURCE_ACCESS,
            remedy="check source permissions",
            reference=reference,
            source=found.origin,
            chain=found.chain,
        ) from error


def decoded_text(found: Reference, data: bytes) -> str:
    """The bytes a read returned as text, or the failure their encoding is."""
    written = "the entry reference" if found.origin is None else "the reference"
    try:
        return decode(data)
    except UnicodeDecodeError as undecodable:
        raise input_failure(
            f"{written} {found.original!r} names a document that is not valid "
            f"{ENCODING.upper()}: byte {undecodable.start}, "
            f"{undecodable.reason}",
            code=INVALID_ENCODING,
            remedy=f"save the document as {ENCODING.upper()}",
            reference=found.original,
            source=found.path,
            chain=found.chain,
        ) from undecodable


@contextmanager
def delimiting(found: Reference) -> Iterator[None]:
    """One frontmatter decode, its refusals reported against the reference."""
    written = "the entry reference" if found.origin is None else "the reference"
    try:
        yield
    except InvalidMetadata as invalid:
        raise Failure(
            INPUT_FAILURE,
            replace(invalid.diagnostic, reference=found.original, chain=found.chain),
        ) from invalid
    except Unterminated as unclosed:
        raise input_failure(
            f"{written} {found.original!r} names a document whose frontmatter "
            f"opener is closed by no later line of exactly "
            f"{' or '.join(CLOSERS)}",
            code=UNTERMINATED_FRONTMATTER,
            remedy=f"close the block with a line of exactly {' or '.join(CLOSERS)}",
            reference=found.original,
            source=location(found.path, unclosed.line),
            chain=found.chain,
        ) from unclosed


@contextmanager
def importing(found: Reference) -> Iterator[None]:
    """One document's import resolution, its refusals reported along its chain.

    A refusal coded `E_INVALID_USAGE`, a conflict or a rule an imported
    pair states against itself, exits 2; every other import refusal is an
    input failure. A source budget a target crosses is reported by `unindexable`.
    """
    try:
        yield
    except ImportCrossing as overrun:
        raise unindexable(overrun.crossed, overrun.path, overrun.chain) from overrun
    except ImportRefused as refused:
        diagnostic = refused.diagnostic
        raise Failure(
            USAGE_FAILURE if diagnostic.code == INVALID_USAGE else INPUT_FAILURE,
            replace(diagnostic, chain=diagnostic.chain or found.chain or None),
        ) from refused


def imported_pairs(found: Reference, preset: Preset) -> None:
    """Hold an imported preset's `subst` pairs to the rules a document's own meet.

    `substs` owns reference syntax and `stated_once` each pair's rule;
    `found` is the target the import entry names, which a refusal reports
    as its reference. Each refusal is an import refusal, so `importing`
    reports it along the chain reaching the importing document.
    """
    held = Conversion(declared=True, presets=(preset,))
    try:
        substs(held, namespace="")
        stated_once(held, found, namespace="")
    except InvalidMetadata as invalid:
        raise ImportRefused(
            replace(invalid.diagnostic, reference=found.original)
        ) from invalid
    except Failure as failure:
        raise ImportRefused(failure.diagnostic) from failure


def read_document(
    root: Path, found: Reference, limits: Limits, total: int = 0
) -> Opened:
    """Capture one source and its settings within the supplied budgets.

    `profile.is_markdown` owns suffix classification, `access.read_source`
    owns bounded access, and `source.content` owns content extraction.
    The capture records the bytes and identities from that read.
    `limits.Limits.hold` enforces file and cumulative input sizes before
    decoding; `substs` and `stated_once` validate the decoded settings.
    `reading` and `delimiting` own refusal translation.
    """
    name, chain = found.path, found.chain
    if not is_markdown(name):
        raise input_failure(
            f"the entry reference {found.original!r} names a document whose "
            f"suffix is outside the {PROFILE} profile",
            code=UNSUPPORTED_ENTRY_SUFFIX,
            remedy=f"name a document ending {' or '.join(SUFFIXES)}",
            reference=found.original,
            chain=chain,
        )
    observed: list[tuple[str, int, int]] = []
    with reading(found):
        data = read_source(
            root,
            found.walk or name,
            limit=min(limits.of(FILE_BYTES), limits.of(INPUT_BYTES) - total),
            observed=observed,
        )
    try:
        limits.hold(FILE_BYTES, len(data))
        limits.hold(INPUT_BYTES, total + len(data))
    except Crossed as crossed:
        raise unindexable(crossed, name, chain) from crossed
    text = decoded_text(found, data)
    capture = capture_of(data, observed, chain, found.walk or name)
    with delimiting(found):
        source = content(
            text,
            file=name,
            max_bytes=limits.of(FILE_BYTES),
            max_depth=limits.of(NESTING),
        )
        substs(source.conversion)
    stated_once(source.conversion, found)
    return Opened(source, len(data), capture)


def read_declaration(
    root: Path, found: Reference, limits: Limits, *, only: str | None = None
) -> Conversion:
    """Read bounded frontmatter through the declaration probe's source owners.

    `access.read_head` stops at `source.closes_head`; `source.declaration`
    owns decoding. Head bytes do not consume a bundle's cumulative input
    budget. The caller supplies `reading` for access-refusal translation;
    `delimiting` translates metadata faults.
    """
    head = read_head(
        root,
        found.walk or found.path,
        limit=limits.of(FILE_BYTES),
        ended=closes_head,
    )
    try:
        limits.hold(FILE_BYTES, len(head))
    except Crossed as crossed:
        raise unindexable(crossed, found.path, found.chain) from crossed
    with delimiting(found):
        return declaration(
            decoded_text(found, head),
            file=found.path,
            max_bytes=limits.of(FILE_BYTES),
            max_depth=limits.of(NESTING),
            only=only,
        )


def probe(root: Path, found: Reference, limits: Limits) -> Probed:
    """Answer whether a target exists and declares, without retaining a capture.

    `read_declaration` owns the head read. An absent target returns
    `closure.Probed.ABSENT`, a choice-dependent discovery result.
    """
    with reading(found):
        try:
            settings = read_declaration(root, found, limits)
        except Absent:
            return Probed.ABSENT
    return Probed.DECLARING if settings.declared else Probed.SILENT


def preset_request(options: argparse.Namespace) -> tuple[str, str | None]:
    """The document to inspect and the exact local key for an explanation."""
    if options.explain_preset is not None:
        if len(options.explain_preset) != 1 or options.entry is None:
            raise usage_failure("give --explain-preset PRESET DOC exactly once")
        if (
            options.presets is not None
            or options.verify is not None
            or options.codes
            or options.version
            or options.help
            or options.ledger
            or options.output is not None
            or options.check
            or options.pick
        ):
            raise usage_failure(
                "--explain-preset accepts only -d and --budget beside it"
            )
        return options.entry, options.explain_preset[0]
    if len(options.presets) != 1:
        raise usage_failure("--presets names exactly one document; give it once")
    if options.entry is not None or options.pick:
        raise usage_failure("--presets names one document, not an entry or --pick")
    return options.presets[0], None


def list_presets(options: argparse.Namespace, stdout: IO[str]) -> None:
    """List selectable presets or explain one before default layering.

    Both read only the declaration and the YAML settings reached through
    the inspected presets. Explanation also validates an inline preset's
    own pairs and records selector matches during resolution.
    """
    document, name = preset_request(options)
    option = "--presets" if name is None else "--explain-preset"
    try:
        link = published(document)
    except NotOneLink as refused:
        raise usage_failure(f"{document!r} {refused}", reference=document) from refused
    if "#" in document or link is not None:
        raise usage_failure(
            f"{option} requires a plain document path without a fragment or link",
            reference=document,
        )
    found = entered([entry(document, None)])[0]
    if not found.path:
        raise usage_failure(f"{option} requires a document path", reference=document)
    if not is_markdown(found.path):
        raise input_failure(
            f"the document {document!r} has a suffix outside the {PROFILE} profile",
            code=UNSUPPORTED_ENTRY_SUFFIX,
            remedy=f"name a document ending {' or '.join(SUFFIXES)}",
            reference=document,
            chain=found.chain,
        )
    limits = budgets(options)
    root = Path.cwd().resolve()
    with reading(found):
        settings = read_declaration(root, found, limits, only=name)
    if not settings.declared:
        raise input_failure(
            f"{document!r} declares no prosiform mapping, so it has no presets to list",
            code=TARGET_NOT_FOUND,
            remedy="name a document that declares prosiform",
            reference=document,
            chain=found.chain,
        )
    if name is not None and not settings.presets:
        raise input_failure(
            f"{document!r} declares no preset named {name!r}",
            code=TARGET_NOT_FOUND,
            remedy="give the exact preset name declared in this document",
            reference=document,
            chain=found.chain,
        )
    checked = settings
    if name is None:
        checked = replace(
            settings, presets=tuple(one for one in settings.presets if one.imports)
        )
    with delimiting(found):
        substs(checked)
    stated_once(checked, found)
    imports = Resolver(
        root, limits, imported_pairs, matches=[] if name is not None else None
    )
    with importing(found), delimiting(found):
        settings = imports.flatten(found.path, settings, (found.path,), 0, found.chain)
    try:
        if imports.matches is None:
            text = preset_listing(settings, limits)
        else:
            text = preset_explanation(
                found.path, settings.presets[0], imports.matches, limits
            )
    except Crossed as crossed:
        mode = "listing" if name is None else "explanation"
        raise input_failure(
            f"the preset {mode} reached {crossed.counted} bytes, which crosses "
            f"the {crossed.budget.name} budget of {crossed.limit}",
            code=RESOURCE_LIMIT,
            remedy=crossed.remedy,
            reference=document,
        ) from crossed
    recheck(root, {path: target.capture for path, target in imports.targets.items()})
    publish_encoded(text, stdout)


def declared_entries(
    requested: Sequence[Reference], declarations: Declarations
) -> None:
    """Require Markdown entry targets to declare prosiform.

    `closure.Declarations.answer` supplies the declaration state. An
    absent or silent target fails as not found; `read_document` owns
    entry suffix refusal.
    """
    for asked in requested:
        if not is_markdown(asked.path):
            continue
        answer = declarations.answer(asked)
        if answer is Probed.DECLARING:
            continue
        stated = (
            "names no document"
            if answer is Probed.ABSENT
            else "names a document whose frontmatter declares no prosiform"
        )
        raise input_failure(
            f"the entry reference {asked.original!r} {stated}, so it names no "
            f"procedure the bundle can carry",
            code=TARGET_NOT_FOUND,
            remedy=(
                "name a document that exists"
                if answer is Probed.ABSENT
                else "declare prosiform in the document's frontmatter"
            ),
            reference=asked.original,
            chain=asked.chain,
        )


def refused(
    name: str, source: Source, refusal: Refusal, chain: Sequence[str]
) -> Failure:
    """A profile refusal located in its original source with the supplied route.

    `profile.Refusal` supplies the construct and related position;
    `source.Source.line` owns coordinate conversion.
    """
    message = refusal.message
    if refusal.earlier is not None:
        earlier = location(name, source.line(refusal.earlier))
        message += f"; the earlier link is at {earlier}"
    return input_failure(
        message,
        code=refusal.code,
        remedy=refusal.remedy,
        reference=refusal.reference,
        source=location(name, source.line(refusal.line)),
        chain=chain,
    )


def refusals_of_constructs(
    path: str,
    source: Source,
    tokens: SourceTokens,
    selected: Sequence[Token],
    chain: Sequence[str],
) -> None:
    """Report the first construct `profile.refusals` refuses in the selected regions.

    `refused` locates it along `chain`.
    """
    refusal = next(refusals(within(tokens, selected)), None)
    if refusal is not None:
        raise refused(path, source, refusal, chain)


def changed(path: str, what: str, chain: Sequence[str]) -> Failure:
    """Report a captured source that differs from the read used by the run."""
    failure = input_failure(
        f"the source {path!r} {what}, so the bundle would carry bytes the run "
        f"no longer reads",
        code=SOURCE_CHANGED,
        remedy="bundle again, over sources nothing is writing",
        reference=path,
        source=path,
        chain=chain,
    )
    return CaptureFailure(failure.status, failure.diagnostic)


def unsafe(boundary: Unsafe, chain: Sequence[str]) -> Failure:
    """One bundle boundary that would place content inside an unintended container.

    The defect is in the documents the run was asked to bundle
    together rather than in the tool, so it is reported as the input
    failure it is: the boundary names the source regions either side
    of it and the container that absorbed one into the other, and the
    reference is the source whose region opens that container, which
    is the document to change.
    """
    return input_failure(
        str(boundary),
        code=UNSAFE_BUNDLE_BOUNDARY,
        remedy=boundary.remedy,
        reference=boundary.path,
        source=boundary.path,
        chain=chain,
    )


def recheck(root: Path, captured: dict[str, Capture]) -> None:
    """Verify captured bytes and filesystem identities before publication."""
    for path in sorted(captured):
        was = captured[path]
        try:
            for name, device, inode in was.directories:
                checked = directory(root, os.path.relpath(name, root))[-1]
                if checked[1:] != (device, inode):
                    raise changed(path, "bound directory identity changed", was.chain)
            observed: list[tuple[str, int, int]] = []
            data = read_source(
                root, was.walk or path, limit=was.size, observed=observed
            )
        except (Unreadable, OSError) as error:
            raise changed(path, str(error), was.chain) from error
        if observed[-1][1:] != was.file_identity:
            raise changed(path, "source identity changed", was.chain)
        if hashed(data) != was.digest:
            raise changed(path, "source bytes changed", was.chain)


class Faulted(Exception):
    """A fault the run was asked to perform on itself, and performed."""


def conformance_fault(environment: Mapping[str, str]) -> str | None:
    """The fault the run's environment asks it to perform on itself, if any.

    Some outcomes the contract declares are facts about the run rather than
    about any document it reads, so a conformance run names one in
    `PROSIFORM_FAULT` and the run performs it. An environment carrying no
    such variable asks for no fault. A value outside the three is refused
    as invalid usage, so a mistyped setting fails rather than passing as a
    run meeting no fault.
    """
    fault = environment.get(FAULT_VARIABLE)
    if fault is None or fault in FAULTS:
        return fault
    raise usage_failure(
        f"{FAULT_VARIABLE} holds {fault!r}, which names no fault; it admits "
        f"{', '.join(FAULTS)}"
    )


def rewrite_sources(root: Path, captured: dict[str, Capture]) -> None:
    """Write other bytes to each source the run read.

    A source that changes during bundling is a fact about the run
    rather than about any document it reads, so a source tree and an
    invocation state nothing about it and a run asked for the fault is
    what reaches it. The write happens where a concurrent writer's
    would: after discovery captured the bytes and before the recheck
    reads them again.
    """
    for path in sorted(captured):
        with (root / path).open("ab") as handle:
            handle.write(b"\n")


def contributing(requested: Sequence[Reference]) -> dict[str, list[Reference]]:
    """References grouped by document path, in path order.

    `closure.resolve` owns normalized identities; `placement` owns the
    order in which these groups appear in a bundle.
    """
    selected: dict[str, list[Reference]] = {}
    for one in requested:
        selected.setdefault(one.path, []).append(one)
    return dict(sorted(selected.items()))


def reaching(selected: dict[str, list[Reference]]) -> dict[str, tuple[str, ...]]:
    """The first recorded reference chain for each selected document.

    `traverse` owns discovery and chain selection.
    """
    return {
        path: selecting[0].chain for path, selecting in selected.items() if selecting
    }


def included(
    found: Sequence[Reference],
    parsed: Mapping[str, SourceTokens],
    read: Mapping[str, Source],
) -> list[Reference]:
    """Every reference that includes what it names: each one composing nothing.

    A document only composition directives reach contributes its content
    to their contributions alone: it stands in no file group, joins no
    merged group and is carried nowhere else. A document an inclusion
    also reaches keeps that inclusion, carrying what the inclusions
    select, beside its contributions.

    A link a composed section writes to one of its own subsections names
    a heading each copy of that section carries, where it points as
    `composition.Composing.copy` and `composition.owned` assign it, so it
    includes nothing, unless an inclusion
    carries the region writing it too: that group's copy of the link
    names the subsection as any link does. The same section linked from
    anywhere else is included as any is.
    """

    def spanned(path: str, chosen: Sequence[Token]) -> tuple[int, int]:
        source = read[path]
        start = (chosen[0].map or (0, 0))[0]
        end = max((token.map or (0, 0))[1] for token in chosen)
        return source.line(start + 1) or 1, source.line(end) or 1

    composed: dict[str, list[tuple[int, int, set[int]]]] = {}
    for one in found:
        if not one.composes or one.fragment is None:
            continue
        try:
            chosen = section(parsed[one.path], one.fragment) or ()
        except (Ambiguous, Nested):
            # `selection` refuses this reference with its own diagnostic.
            continue
        if not chosen:
            continue
        low, high = spanned(one.path, chosen)
        composed.setdefault(one.path, []).append(
            (low, high, {id(token) for token in chosen[1:]})
        )

    def written(one: Reference) -> tuple[str, int] | None:
        if one.origin is None:
            return None
        path, _, line = one.origin.rpartition(":")
        return (path, int(line)) if line.isdigit() else None

    def carries(one: Reference, at: tuple[str, int]) -> bool:
        if one.path != at[0]:
            return False
        if one.fragment is None:
            return True
        try:
            chosen = section(parsed[one.path], one.fragment) or ()
        except (Ambiguous, Nested):
            return False
        if not chosen:
            return False
        low, high = spanned(one.path, chosen)
        return low <= at[1] <= high

    def within(one: Reference) -> bool:
        if one.origin is None or one.fragment is None or one.path not in composed:
            return False
        path, _, line = one.origin.rpartition(":")
        if path != one.path or not line.isdigit():
            return False
        try:
            named = section(parsed[one.path], one.fragment) or ()
        except (Ambiguous, Nested):
            return False
        return bool(named) and any(
            low <= int(line) <= high and id(named[0]) in held
            for low, high, held in composed[one.path]
        )

    including = [one for one in found if not one.composes]
    dropped = {id(one) for one in including if within(one)}
    # A kept link can carry the region another dropped link is written
    # in, so the set shrinks to its fixed point.
    while True:
        kept = [one for one in including if id(one) not in dropped]
        restored = {
            id(one)
            for one in including
            if id(one) in dropped
            and (at := written(one)) is not None
            and any(carries(each, at) for each in kept)
        }
        if not restored:
            return kept
        dropped -= restored


def rooted(
    tokens: SourceTokens, one: Reference, fragment: str
) -> tuple[Token, ...] | None:
    """Resolve a fragment through `source.section`, translating its refusals.

    An ambiguous or nested heading is reported as an input failure with
    the reference's resolved document and inclusion chain. An unmatched
    fragment remains None for `selection` to refuse.
    """
    try:
        return section(tokens, fragment)
    except Ambiguous as shared:
        raise input_failure(
            f"the reference {one.original!r} names {len(shared.lines)} headings "
            f"of the document it selects from, which it cannot tell apart",
            code=AMBIGUOUS_SOURCE_HEADING,
            remedy="retitle one of the headings so each takes a slug of its own",
            reference=one.original,
            resolved=one.path,
            source=one.origin,
            chain=one.chain,
        ) from shared
    except Nested as nested:
        raise input_failure(
            f"the reference {one.original!r} names a heading a container "
            f"carries, which is no selectable section root",
            code=NESTED_SECTION_TARGET,
            remedy="name a heading the document carries at its own level",
            reference=one.original,
            resolved=one.path,
            source=one.origin,
            chain=one.chain,
        ) from nested


def provisional_section(tokens: SourceTokens, one: Reference) -> bool:
    """Whether a discovered reference can contribute before its routing settles."""
    if one.fragment is None:
        return True
    try:
        return section(tokens, one.fragment) is not None
    except (Ambiguous, Nested):
        return False


def selection(
    path: str,
    tokens: SourceTokens,
    references: Sequence[Reference],
    entries: Collection[Reference],
) -> Selection | None:
    """The union of regions the references select from one document.

    `rooted` owns fragment lookup. Every fragment is checked even when
    a whole-document reference also selects the source; an unmatched
    one fails with its reference and inclusion chain. Whole-document
    entry selection returns None. Other selections return
    `source.Selection` with regions in document order.
    """
    wanted: set[int] = set()
    whole = False
    entered = False
    for one in references:
        spelled = one.fragment
        if spelled is None:
            whole = True
            entered = entered or one in entries
            continue
        found = rooted(tokens, one, spelled)
        if found is None:
            raise input_failure(
                f"the reference {one.original!r} names no heading of the document "
                f"it selects from",
                code=TARGET_NOT_FOUND,
                remedy="name a heading the document carries",
                reference=one.original,
                resolved=path,
                source=one.origin,
                chain=one.chain,
            )
        wanted.update(id(token) for token in found)
    if whole:
        return None if entered else Selection(tuple(regions(tokens)))
    return Selection(tuple(token for token in regions(tokens) if id(token) in wanted))


def selection_routes(
    tokens: SourceTokens, references: Sequence[Reference]
) -> dict[int, tuple[str, ...]]:
    """The shortest selecting route for each authored region."""
    routes: dict[int, tuple[str, ...]] = {}
    for one in sorted(references, key=lambda reference: len(reference.chain)):
        if one.fragment is None:
            for region in regions(tokens):
                routes.setdefault(id(region), one.chain)
            break
        for region in rooted(tokens, one, one.fragment) or ():
            routes.setdefault(id(region), one.chain)
    return routes


type Asked = tuple[tuple[Reference, Probed], ...]
"""Each declaration answer a read was given, with the reference asking, in order."""


@dataclass(frozen=True)
class HeldRead:
    """A held region read: the `route` it was read on, what it `asked` and `found`."""

    route: tuple[str, ...]
    asked: Asked
    found: tuple[Reference | Hop | Diagnostic, ...]


def agreeing(declarations: Declarations, asked: Asked) -> bool:
    """Whether `declarations` give each answer `asked` holds, asked in its order.

    Each answer asked stays in `declarations`, as the read's own asks
    would. That matches a fresh read because a read's references, walks
    and redirections follow from its key alone, so every ask up to and
    including the first that disagrees is one the read itself makes, in
    its order. It holds while no caller's code between a read's results
    asks first for a path the read asks later: traverse's refusals check
    asks for every link target of a region before its withheld and
    dispatch reads are consumed, and its required read is drained before
    its consumer runs. A probe that raises answers nothing, so the caller
    reads afresh and raises along its own route.
    """
    try:
        return all(declarations.answer(found) is answer for found, answer in asked)
    except Failure:
        return False


class Reads:
    """One invocation's region reads and probes, shared by every bundle it builds.

    A region read uses its route only as the prefix of each result's chain
    and in the diagnostics it raises, so `region` holds a read's results
    apart from its route and serves each later call with that call's route.
    """

    def __init__(self) -> None:
        self._held: dict[Hashable, HeldRead] = {}
        self._passed: dict[Hashable, Asked] = {}
        self._parses: dict[int, SourceTokens] = {}
        self._probed: dict[tuple[str, str, bool], Probed] = {}
        self.yaml: dict[str, ImportTarget] = {}
        self._data: dict[Path, DataSelections] = {}

    def structured(self, root: Path) -> DataSelections:
        """The invocation's selections and its shared raw settings and data bytes."""
        if root not in self._data:
            self._data[root] = DataSelections(SourceReads(root))
        return self._data[root]

    def yaml_captures(self) -> dict[str, Capture]:
        """Every YAML capture reached by this invocation, including discovery."""
        return {path: target.capture for path, target in self.yaml.items()}

    def probe(self, root: Path, limits: Limits, found: Reference) -> Probed:
        """`probe`'s answer for `found`, asked once for each path, walk and redirection.

        A probe's answer depends on the reference's path, walk and
        redirection alone; its other fields appear only in the refusal it
        raises, and a probe that raises holds nothing.
        """
        key = (found.path, found.walk or found.path, found.redirected)
        answer = self._probed.get(key)
        if answer is None:
            answer = probe(root, found, limits)
            if answer is not Probed.ABSENT:
                self._probed[key] = answer
        return answer

    def discover(self, root: Path, limits: Limits, found: Reference) -> Probed:
        """Answer a provisional dependency without settling its input refusals."""
        try:
            return self.probe(root, limits, found)
        except Failure:
            return Probed.ABSENT

    def key(
        self,
        path: str,
        source: Source,
        tokens: SourceTokens,
        chosen: Selection | None,
        mapping: Substitution = UNSUBSTITUTED,
    ) -> Hashable:
        """What a read of one document's selected regions reads, its route aside.

        A parse and its regions are named by identity, and each keyed parse
        is kept while the reads are, so no identity a key holds names
        another parse. A read that resolves no link takes no `mapping`. A
        held read writes no substitution record, so `mapping` must be
        unrecorded: a recording mapping writes the run's record as it
        resolves.
        """
        self._parses.setdefault(id(tokens), tokens)
        selected = tuple(regions(tokens)) if chosen is None else chosen.regions
        return (
            path,
            id(tokens),
            source.first_line,
            tuple(map(id, selected)),
            mapping.value_of(path),
        )

    def region[T: (Reference, Hop, Diagnostic)](
        self,
        kind: str,
        key: Hashable,
        chain: Sequence[str],
        declarations: Declarations,
        read: Callable[[], Iterable[T]],
    ) -> Iterator[T]:
        """One read of a kind under `key` and `declarations`, each result on `chain`.

        A held read serves a call whose `declarations` give each answer the
        read was given, asked in the order it asked them, so the bundle's
        answers are filled as the read itself would fill them; otherwise
        the call reads afresh. `rerouted` moves a held result from the
        route it was read on to `chain`. A read that raises holds nothing,
        so a later call reads again and raises along its own route.
        """
        route = tuple(chain)
        held = self._held.get((kind, key))
        if held is not None and agreeing(declarations, held.asked):
            for result in held.found:
                if held.route != route:
                    result = rerouted(result, route, len(held.route))
                yield cast(T, result)
            return
        asked: list[tuple[Reference, Probed]] = []
        found: list[T] = []
        reading = iter(read())
        while True:
            with declarations.logged(asked):
                one = next(reading, None)
            if one is None:
                break
            found.append(one)
            yield one
        self._held[(kind, key)] = HeldRead(route, tuple(asked), tuple(found))

    def checked(
        self,
        kind: str,
        key: Hashable,
        declarations: Declarations,
        check: Callable[[], None],
    ) -> None:
        """Run one check of a kind under `key`, unless a run of it passed.

        A pass serves a later call as `region` serves a held read.
        """
        passed = self._passed.get((kind, key))
        if passed is not None and agreeing(declarations, passed):
            return
        asked: list[tuple[Reference, Probed]] = []
        with declarations.logged(asked):
            check()
        self._passed[(kind, key)] = tuple(asked)


def rerouted(
    one: Reference | Hop | Diagnostic, route: tuple[str, ...], cut: int
) -> Reference | Hop | Diagnostic:
    """One region read's result on `route`, keeping its chain after the first `cut`."""
    if isinstance(one, Hop):
        target = one.target
        return replace(one, target=replace(target, chain=(*route, *target.chain[cut:])))
    return replace(one, chain=(*route, *(one.chain or ())[cut:]))


def required(
    path: str,
    source: Source,
    tokens: SourceTokens,
    chosen: Selection | None,
    chain: Sequence[str],
    declarations: Declarations = DECLARING,
    substitution: Substitution = UNSUBSTITUTED,
) -> Iterator[Reference]:
    """Dependencies carried by the selected regions of one source.

    `source.uses` supplies occurrences, including diagram occurrences
    under `source.Click`. Dependency eligibility follows `closure.bundled`,
    using `closure.withholding` and `closure.Declarations.declares`.
    `closure.directive` supplies composition classification. A malformed
    Markdown destination fails with its source position and route.
    Each yielded reference extends the supplied chain by its identity.
    """
    selected = tuple(regions(tokens)) if chosen is None else chosen.regions
    for use in uses(tokens, selected):
        at = location(path, source.line(use.line))
        route = (*chain, use.destination)
        if use.resource:
            continue
        try:
            found = inside(path, use.destination, substitution, at, tags=use.tags)
        except OutsideRoot:
            continue
        except Malformed as malformed:
            if not is_markdown(components(use.destination).path):
                continue
            raise input_failure(
                f"the reference {use.destination!r} {malformed}",
                code=TARGET_NOT_FOUND,
                remedy="write the dependency as a reference the profile resolves",
                reference=use.destination,
                source=at,
                chain=route,
            ) from malformed
        if found.external or not is_markdown(found.path):
            continue
        if withholding(use.opening):
            continue
        occurrence = replace(
            found,
            origin=at,
            chain=(*chain, identity(found)),
            title=use.title,
            composes=found.fragment is not None and directive(use.opening),
        )
        if not declarations.declares(occurrence):
            continue
        yield occurrence


def refusals_of_operators(
    path: str,
    source: Source,
    links: Iterable[Use],
    chain: Sequence[str],
    declarations: Declarations = DECLARING,
    substitution: Substitution = UNSUBSTITUTED,
    *,
    provisional: bool = False,
) -> None:
    """Report operator combinations or targets that cannot be bundled.

    `closure.operators`, `closure.retired`, `closure.gapped_marks`,
    `closure.arrowed`, `closure.deferring_dispatch`, `closure.contradicting` and
    `closure.conflicting` own operator recognition and contradictions.
    `closure.Declarations.answer` supplies the target state. The refusal
    names the authored use and its route; an operated absent target
    fails as not found, and an operated nondeclaring or non-Markdown
    target fails as an unsupported construct.
    """
    for use in links:
        at = location(path, source.line(use.line))
        if retired(use.opening):
            raise input_failure(
                f"the link {use.name!r} writes {OPERATOR_NAMES[PARALLEL_MARK]} "
                f"{PARALLEL_MARK!r} among its opening marks, which states no "
                "operation",
                code=UNSUPPORTED_CONSTRUCT,
                remedy="open the link's text with the dispatch mark "
                f"{DISPATCH_MARK!r} alone, and draw parallel work as a Mermaid fork",
                reference=use.name,
                source=at,
                chain=(*chain, use.destination),
            )
        gap = gapped_marks(use.opening)
        if gap:
            if FOLLOW_MARK in gap:
                message = (
                    f"the link {use.name!r} combines the same-agent bundle mark "
                    "with another operator"
                )
                remedy = "keep one operator, followed by a space and the link's text"
            else:
                message = (
                    f"the link {use.name!r} writes a blank between "
                    + " and ".join(
                        f"{OPERATOR_NAMES[mark]} {mark!r}"
                        for mark in operators(use.opening)
                    )
                    + " and the symbol after it, which state one operation only "
                    "when written together"
                )
                remedy = (
                    "write the symbols with no space between them, and one "
                    "space between the last of them and the link's text"
                )
            raise input_failure(
                message,
                code=UNSUPPORTED_CONSTRUCT,
                remedy=remedy,
                reference=use.name,
                source=at,
                chain=(*chain, use.destination),
            )
        if use.label is not None and arrowed(use.label):
            raise input_failure(
                f"the link {use.label!r} is labelled with an arrow, which states "
                f"no operation",
                code=UNSUPPORTED_CONSTRUCT,
                remedy=f"write the composition mark {INLINE_MARK!r}, a space and "
                "the link's text to compose the section",
                reference=use.label,
                source=at,
                chain=(*chain, use.destination),
            )
        if deferring_dispatch(use.opening):
            raise input_failure(
                f"the link {use.name!r} writes the deferral mark against a "
                "dispatch mark, which states a dispatch no bundle publishes",
                code=UNSUPPORTED_CONSTRUCT,
                remedy="write the dispatch mark, a space and the link's text, "
                "which bundles the target up front",
                reference=use.name,
                source=at,
                chain=(*chain, use.destination),
            )
        if contradicting(use.opening):
            raise input_failure(
                f"the link {use.name!r} writes a dispatch mark against the "
                "composition mark, so it sends its material to a sub-agent and "
                "places it inline at once",
                code=UNSUPPORTED_CONSTRUCT,
                remedy=f"write the composition mark {INLINE_MARK!r} alone to "
                "compose the section, or the dispatch mark to dispatch it",
                reference=use.name,
                source=at,
                chain=(*chain, use.destination),
            )
        if conflicting(use.opening):
            raise input_failure(
                f"the link {use.name!r} opens with "
                + "".join(
                    f"{OPERATOR_NAMES[mark]} {mark!r}"
                    for mark in operators(use.opening)
                )
                + (
                    ", which state conflicting operations"
                    if followed(use.opening)
                    else ", which state two ways for one sub-agent to run"
                ),
                code=UNSUPPORTED_CONSTRUCT,
                remedy="open the link's text with the one operator that states how "
                "the material is bundled",
                reference=use.name,
                source=at,
                chain=(*chain, use.destination),
            )
        if not operators(use.opening):
            continue
        if not use.resource:
            try:
                data = data_target(path, use.destination)
            except Unresolvable:
                if provisional:
                    continue
                data = None
            if data is not None:
                if operators(use.opening) == (INLINE_MARK,):
                    continue
                raise refused_data_operator(use, data.reference, at, chain)
        target = (
            None
            if use.resource
            else named(path, use.destination, substitution, at, chain, tags=use.tags)
        )
        answer = None if target is None else declarations.answer(target)
        if answer is Probed.DECLARING:
            continue
        if answer is Probed.ABSENT:
            if provisional:
                continue
            assert target is not None
            raise missing_operator(use, target)
        if answer is Probed.SILENT:
            raise input_failure(
                f"the link {use.name!r} opens with an operator and names "
                f"{use.destination!r}, a document whose frontmatter declares no "
                f"prosiform, so the operator states no bundling the run can "
                f"carry out",
                code=UNSUPPORTED_CONSTRUCT,
                remedy="declare prosiform in the target's frontmatter, or remove "
                "the operator",
                reference=use.destination,
                source=at,
                chain=(*chain, use.destination),
            )
        kind = "image" if use.resource else "link"
        raise input_failure(
            f"the {kind} {use.name!r} opens with an operator and names "
            f"{use.destination!r}, which is no Markdown document or section, so "
            f"the operator states no bundling the run can carry out",
            code=UNSUPPORTED_CONSTRUCT,
            remedy="name a Markdown document or section, or remove the operator",
            reference=use.destination,
            source=at,
            chain=(*chain, use.destination),
        )


def missing_operator(use: Use, found: Reference) -> Failure:
    """Locate the operator that requires an absent Markdown target."""
    return input_failure(
        f"the link {use.name!r} opens with an operator and names "
        f"{use.destination!r}, which names no document, so the operator "
        "states a bundling no run can read",
        code=TARGET_NOT_FOUND,
        remedy="name a Markdown document that exists, or remove the operator",
        reference=use.destination,
        resolved=identity(found) if found.redirected else None,
        source=found.origin,
        chain=found.chain,
    )


def refused_data_operator(
    use: Use, found: Reference, origin: str, chain: Sequence[str]
) -> Failure:
    """A data link using an operator other than immediate placement."""
    failure = input_failure(
        f"the link {use.name!r} names structured data, which cannot be deferred "
        "or built as a separate bundle",
        UNSUPPORTED_CONSTRUCT,
        remedy="use an ordinary link or the immediate composition mark",
    )
    return located_reference(
        failure, replace(found, origin=origin, chain=(*chain, identity(found)))
    )


def refusals_of_picks(
    path: str,
    source: Source,
    links: Iterable[Use],
    chain: Sequence[str],
    declarations: Declarations = DECLARING,
    substitution: Substitution = UNSUBSTITUTED,
) -> None:
    """Report the pick placements `closure.bundled_pick` refuses.

    Only a declaring target is checked. The diagnostic locates the
    use, extends its chain and suggests a permitted placement.
    """
    for use in links:
        if use.resource or not bundled_pick(use.opening, use.tags):
            continue
        at = location(path, source.line(use.line))
        target = named(path, use.destination, substitution, at, chain, tags=use.tags)
        if target is None or not declarations.declares(target):
            continue
        raise input_failure(
            f"the link {use.name!r} carries the pick token {PICK!r} and names "
            f"{use.destination!r}, which this run bundles, so no agent is left "
            f"to pick",
            code=UNSUPPORTED_CONSTRUCT,
            remedy=f"write the deferral mark {DEFERRAL_MARK!r} to leave the pick "
            f"to a later run, the dispatch mark {DISPATCH_MARK!r} to leave it to "
            "the dispatching agent, or name the alternative in the link's title",
            reference=use.name,
            source=at,
            chain=(*chain, use.destination),
        )


def refusals_of_links(
    path: str,
    source: Source,
    tokens: SourceTokens,
    chosen: Selection | None,
    chain: Sequence[str],
    declarations: Declarations,
    substitution: Substitution,
) -> None:
    """Report the operator, then the pick, refusals of the selected regions' links.

    `refusals_of_operators` and `refusals_of_picks` own each refusal.
    """
    selected = tuple(regions(tokens)) if chosen is None else chosen.regions
    links = tuple(uses(tokens, selected))
    refusals_of_operators(
        path, source, links, chain, declarations, substitution, provisional=True
    )
    refusals_of_picks(path, source, links, chain, declarations, substitution)


def refusals_of_directives(
    path: str,
    source: Source,
    tokens: SourceTokens,
    chosen: Selection | None,
    chain: Sequence[str],
    declarations: Declarations = DECLARING,
    substitution: Substitution = UNSUBSTITUTED,
) -> None:
    """Require a composition directive to have a scope and a section target.

    `closure.directive` identifies directives and `closure.deferred`
    identifies their timing. A document-level directive or one naming
    a whole document is unsupported. In one scope, immediate and
    deferred directives naming one identity conflict, reported through
    `placed_twice`. `refusals_of_operators` owns target-kind refusals.
    """
    selected = tuple(regions(tokens)) if chosen is None else chosen.regions
    placed: dict[tuple[int | None, str, str | None, bool], tuple[str, str]] = {}
    for use in uses(tokens, selected):
        if not directive(use.opening):
            continue
        at = location(path, source.line(use.line))
        if use.title is not None:
            target = named(
                path, use.destination, substitution, at, chain, tags=use.tags
            )
            if target is None or declarations.answer(target) is not Probed.DECLARING:
                continue
            if target.fragment is None:
                raise input_failure(
                    f"the directive {use.name!r} names {use.destination!r}, a "
                    f"whole document rather than a section of it, so no section "
                    f"answers its composition",
                    code=UNSUPPORTED_CONSTRUCT,
                    remedy="name a section of the document",
                    reference=use.destination,
                    source=at,
                    chain=(*chain, use.destination),
                )
            later = deferred(use.opening)
            section = (use.heading, target.path, target.fragment)
            other = placed.get((*section, not later))
            if other is not None:
                raise placed_twice(use, at, other, later, chain)
            placed.setdefault((*section, later), (use.name, at))
            continue
        raise input_failure(
            f"the link {use.name!r} is a composition directive in the preamble, "
            f"which no section holds, so the run has no scope to place "
            f"{use.destination!r} beneath",
            code=UNSUPPORTED_CONSTRUCT,
            remedy="write the directive inside the section its target belongs "
            "beneath, or write the link without the composition mark",
            reference=use.destination,
            source=at,
            chain=(*chain, use.destination),
        )


def placed_twice(
    use: Use,
    at: str,
    other: tuple[str, str],
    later: bool,
    chain: Sequence[str],
) -> Failure:
    """One scope composing a section and deferring it, naming both directives."""
    this = (use.name, at)
    immediate, deferring = (other, this) if later else (this, other)
    return input_failure(
        f"the directive {immediate[0]!r} at {immediate[1]} composes "
        f"{use.destination!r} in its scope and the deferred directive "
        f"{deferring[0]!r} at {deferring[1]} defers it from the same scope, so "
        f"the section would be placed now and left to a later run at once",
        code=UNSUPPORTED_CONSTRUCT,
        remedy="keep one of the two directives: compose the section, or defer it",
        reference=use.destination,
        source=at,
        chain=(*chain, use.destination),
    )


def composing_itself(
    path: str,
    source: Source,
    tokens: SourceTokens,
    chosen: Selection | None,
    chain: Sequence[str],
    substitution: Substitution = UNSUBSTITUTED,
) -> Iterator[Diagnostic]:
    """Warnings for directives composing a section of their own document.

    `closure.directive` identifies composition and `closure.deferred`
    identifies deferral. Deferred directives and a directive selecting
    its own heading are excluded; `composition.Composing.cycle` owns cycle
    refusal. Each warning locates the directive and its route.
    """
    selected = tuple(regions(tokens)) if chosen is None else chosen.regions
    for use in uses(tokens, selected):
        if use.title is None or not directive(use.opening) or deferred(use.opening):
            continue
        at = location(path, source.line(use.line))
        target = named(path, use.destination, substitution, at, chain, tags=use.tags)
        if target is None or target.fragment is None or target.path != path:
            continue
        yield Diagnostic(
            WARNING,
            f"the directive {use.name!r} composes {identity(target)!r} in the "
            f"document that writes it, so it places material that document "
            f"already carries",
            code=COMPOSE_SELF,
            reference=use.destination,
            resolved=identity(target),
            chain=target.chain,
            remedy="move the section to a document of its own, or link it "
            "without the composition mark",
            location=Location(path, source.line(use.line) or 1, 1),
        )


def withheld(
    path: str,
    source: Source,
    tokens: SourceTokens,
    chosen: Selection | None,
    chain: Sequence[str],
    declarations: Declarations = DECLARING,
    substitution: Substitution = UNSUBSTITUTED,
) -> Iterator[Reference]:
    """Targets withheld by the selected regions, with occurrence context.

    `closure.withholding_target` owns target classification. Each result
    retains its tags and extends the source chain, with composition and
    deferral flags supplied by `closure.directive` and `closure.deferred`.
    These results are targets to confirm, separate from the dependencies
    `required` yields.
    """
    selected = tuple(regions(tokens)) if chosen is None else chosen.regions
    for use in uses(tokens, selected):
        if use.resource:
            continue
        at = location(path, source.line(use.line))
        found = withholding_target(
            path,
            use.destination,
            use.opening,
            declarations,
            substitution,
            at,
            chain,
            tags=use.tags,
        )
        if found is None:
            continue
        yield replace(
            found,
            origin=at,
            chain=(*chain, identity(found)),
            title=use.title,
            composes=directive(use.opening),
            defers=deferred(use.opening),
        )


def dispatches(
    path: str,
    source: Source,
    tokens: SourceTokens,
    chosen: Selection | None,
    chain: Sequence[str],
    declarations: Declarations = DECLARING,
    substitution: Substitution = UNSUBSTITUTED,
) -> Iterator[Hop]:
    """Prebuilt bundle hops in selected regions, with source locations and routes.

    `dispatched_links` supplies each occurrence and `hop_of` its hop.
    """
    for link in dispatched_links(
        path, source, tokens, chosen, chain, declarations, substitution
    ):
        yield hop_of(link, path, chain)


def dispatched_links(
    path: str,
    source: Source,
    tokens: SourceTokens,
    chosen: Selection | None,
    chain: Sequence[str],
    declarations: Declarations = DECLARING,
    substitution: Substitution = UNSUBSTITUTED,
    *,
    only_followed: bool = False,
) -> Iterator[Link]:
    """Prebuilt bundle links in selected regions, in source order.

    `dispatch.written_in` supplies occurrences. An occurrence with empty
    text is refused. A folder preamble selects same-agent links alone.
    `source.Click` owns diagram-link text and title interpretation.
    """
    selected = tuple(regions(tokens)) if chosen is None else chosen.regions
    for region in selected:
        for link in written_in(
            path, source, tokens, region, declarations, substitution
        ):
            if only_followed and not link.follow:
                continue
            if not link.text:
                action = "links to" if link.follow else "dispatches"
                raise input_failure(
                    f"the link {link.opening!r} {action} {link.written!r} with "
                    f"no text after its mark, so it names nothing for its "
                    f"reader",
                    code=UNSUPPORTED_CONSTRUCT,
                    remedy="write the link's text after its mark",
                    reference=link.opening,
                    source=location(path, link.location.line),
                    chain=(*chain, link.written),
                )
            yield link


def hop_of(link: Link, path: str, chain: Sequence[str]) -> Hop:
    """The hop one prebuilt link `path` writes takes, its chain extended."""
    return Hop(
        replace(
            link.reference,
            origin=location(path, link.location.line),
            chain=(*chain, identity(link.reference)),
        ),
        link.location,
        link.follow,
    )


def deferral(
    path: str,
    one: Written,
    declarations: Declarations,
    substitution: Substitution,
    conversions: Mapping[str, Conversion],
    folder: BundleFolder,
) -> Deferral | None:
    """The deferral one written link publishes, or none where it defers nothing.

    A link carrying the deferral mark and no composition mark defers its
    target; a deferred directive's link is the activation
    `composition.Composing.activation` records. `closure.withholding_target`
    resolves the target, `closure.carried_names` supplies the run's names
    its title gains, `closure.deferred_title` the title and
    `closure.rebased` the published path. The link is written in one
    Markdown form: the label's text with each backslash and bracket
    escaped, the rebased destination, and the title double-quoted with
    each backslash and quote escaped, so the link reads back as one link.
    """
    if not deferred(one.opening) or directive(one.opening):
        return None
    found = withholding_target(
        path,
        one.destination,
        one.opening,
        declarations,
        substitution,
        tags=read_tags(one.title),
    )
    if found is None:
        return None
    names = carried_names(found, conversions)
    title = deferred_title(one.title, names)
    suffix = "" if title is None else f' "{escaped_text(title, chr(34))}"'
    label = escaped_text(one.text, "[]")
    return Deferral(
        one.at,
        (found.path, found.fragment),
        names,
        f"[{label}]({rebased(found, one.destination, folder)}{suffix})",
    )


def escaped_text(text: str, special: str) -> str:
    """Text with each backslash and each character of `special` backslash-escaped."""
    return "".join(f"\\{one}" if one == "\\" or one in special else one for one in text)


def published_deferrals(
    groups: Sequence[Group],
    read: Mapping[str, Source],
    parsed: Mapping[str, SourceTokens],
    declarations: Declarations,
    substitution: Substitution,
    folder: BundleFolder,
) -> tuple[Deferral, ...]:
    """Each deferring link the published groups carry, once, in emission order.

    A carried region's links are read by `dispatch.links_in` under the
    mapping its selection takes, recording nothing, and classified by
    `deferral`; an activation block carries its own `Deferral`. A link
    carried twice under one target is one deferral.
    """
    conversions = {path: source.conversion for path, source in read.items()}
    found: dict[tuple[Located, Target], Deferral] = {}
    for one in groups:
        for part in one.record.parts:
            if isinstance(part, Instruction) and part.deferral is not None:
                found.setdefault(
                    (part.deferral.at, part.deferral.target), part.deferral
                )
            if not isinstance(part, Range):
                continue
            reading = substitution.composed(part.path, part.selecting).unrecorded()
            tokens = parsed[part.path]
            for written in links_in(
                part.path, read[part.path], tokens, region_of(tokens, part)
            ):
                held = deferral(
                    part.path, written, declarations, reading, conversions, folder
                )
                if held is not None:
                    found.setdefault((held.at, held.target), held)
    return tuple(found.values())


def briefed(hop: Hop, conversion: Conversion) -> Reference | None:
    """The composing brief of one dispatch, or None where it has none.

    `closure.brief_of` owns brief selection and `closure.briefing` constructs
    its reference; conflicts and malformed references become located
    invocation failures. A picking dispatch
    whose alternative declares a brief produces `alternative_brief`.
    A returned brief inherits the dispatch's
    origin and replaces its final chain hop with the brief identity.
    """
    if hop.follow:
        return None
    target = hop.target
    conversion = replace(conversion, run_entry=False)
    try:
        found = briefing(target, conversion)
    except Briefs as two:
        raise Failure(
            USAGE_FAILURE,
            Diagnostic(
                ERROR,
                f"{two}, both selected by the dispatch {target.original!r}, so "
                f"nothing says which section the dispatch carries",
                code=INVALID_USAGE,
                reference=target.original,
                chain=target.chain or None,
                remedy="select one preset naming a brief",
                location=hop.location,
            ),
        ) from two
    except Unresolvable as malformed:
        raise input_failure(
            f"the brief of {target.path!r}, carried by the dispatch "
            f"{target.original!r}, {malformed}",
            code=INVALID_CONVERSION_METADATA,
            remedy="name the brief by a fragment of a heading the document carries",
            reference=target.original,
            resolved=target.path,
            chain=target.chain,
        ) from malformed
    if picks(target.tags) and any(
        one.brief is not None for one in conversion.alternatives
    ):
        raise alternative_brief(target)
    if found is None:
        return None
    return replace(
        found,
        origin=target.origin,
        chain=(*target.chain[:-1], identity(found)),
        title=None,
    )


def verify_cached(root: Path, one: Reference, captured: Mapping[str, Capture]) -> None:
    """Check one cached target's referring route and filesystem identity.

    `access.opened` owns no-follow access. A refused route becomes an
    input failure; an identity differing from the capture becomes
    `changed`. A target without a capture needs no cache check.
    """
    if one.path not in captured:
        return
    observed: list[tuple[str, int, int]] = []
    try:
        os.close(open_source(root, one.walk or one.path, observed))
    except (Unreadable, OSError) as error:
        code = SOURCE_SYMLINK if isinstance(error, Symlinked) else SOURCE_ACCESS
        failure = input_failure(
            str(error),
            code=code,
            remedy="check the referring path",
            reference=one.original,
            resolved=one.path,
            chain=one.chain,
        )
        raise CaptureFailure(failure.status, failure.diagnostic) from error
    if observed[-1][1:] != captured[one.path].file_identity:
        raise changed(one.path, "source identity changed", one.chain)


def stubbed(source: Source, run: frozenset[str], entry: bool = True) -> Source:
    """Attach run names and whether this source owns the entry selection."""
    return replace(
        source, conversion=replace(source.conversion, run=run, run_entry=entry)
    )


def presets_disagreeing(two: Levels, reference: Reference, what: str) -> Failure:
    """Two presets one reference selects stating different levels or models."""
    return Failure(
        USAGE_FAILURE,
        Diagnostic(
            ERROR,
            f"{two}, both selected by {what} {reference.original!r}, so nothing "
            f"says which holds",
            code=INVALID_USAGE,
            reference=reference.original,
            chain=reference.chain or None,
            remedy="select one preset stating the value",
        ),
    )


def entry_models(
    entry: Reference, conversion: Conversion
) -> tuple[tuple[str, str], ...]:
    """The run's level map, read from the presets its entry puts in force.

    The operator's own session follows the entry's bundle, so no model is
    applied there, and a level in the entry's selection is refused.
    """
    try:
        level = level_of(entry.tags, conversion)
        models = level_map(entry.tags, conversion)
    except Levels as two:
        raise presets_disagreeing(two, entry, "the entry") from two
    if level is not None:
        raise input_failure(
            f"the entry {entry.original!r} puts the level {level!r} in force, "
            f"and the operator's own session follows the entry's bundle, so no "
            f"model is applied to it",
            code=LEVEL_ON_ENTRY,
            remedy="state the level in a document the entry dispatches, or "
            "select no preset stating one",
            reference=entry.original,
            resolved=entry.path,
        )
    return models


def hop_targets(hop: Hop, conversion: Conversion) -> tuple[Reference, ...]:
    """The targets a hop builds under its validated local choice selection."""
    return (
        tuple(one for one, _alternative in alternatives_of(hop.target, conversion))
        if picks(hop.target.tags)
        else (hop.target,)
    )


def checked_models(
    hops: Sequence[Hop],
    sources: Mapping[str, Source],
    models: tuple[tuple[str, str], ...],
) -> dict[str, Source]:
    """Attach the level map and check that dispatches have a model for their level.

    `closure.alternatives_of` supplies each child selection of a picking
    dispatch from its captured resolution.
    """
    read = {
        path: replace(source, conversion=replace(source.conversion, models=models))
        for path, source in sources.items()
    }
    for hop in hops:
        if hop.follow:
            continue
        conversion = replace(read[hop.target.path].conversion, run_entry=False)
        for target in hop_targets(hop, conversion):
            try:
                model_of(target, conversion)
            except Levels as two:
                raise presets_disagreeing(two, target, "the dispatch") from two
            except Unmapped as unmapped:
                raise Failure(
                    INPUT_FAILURE,
                    Diagnostic(
                        ERROR,
                        f"the dispatch {target.original!r} starts {target.path!r} "
                        f"at the level {unmapped.level!r}, which the run's level "
                        f"map names no model for",
                        code=LEVEL_UNMAPPED,
                        reference=target.original,
                        resolved=target.path,
                        chain=target.chain or None,
                        remedy=f"map {unmapped.level!r} to a model in the levels "
                        f"of the entry's presets",
                        location=hop.location,
                    ),
                ) from unmapped
    return read


def run_names(entry: Reference) -> frozenset[str]:
    """The names the entry selects its run configuration and trial presets by.

    `tags.names` excludes selector requests and `default` selects no named
    preset, so neither supplies a run name.
    """
    return tag_names(entry.tags) - {DEFAULT}


def entry_pairs(
    entry: Reference, conversion: Conversion, trial: bool
) -> dict[tuple[str, str | None], Governed]:
    """Capture one selected entry layer through `layer` and its conflict checks.

    Trial stubs and run configuration are distinct layers. `matching_presets`
    owns selectable identity; `subst_identity` and `subst_reference` own resolution.
    """
    pairs: dict[tuple[str, str | None], Governed] = {}
    for preset in matching_presets(conversion, run_names(entry)):
        if preset.subst_scope == "run" and (preset.stub is not None) == trial:
            clash = layer(pairs, preset, "run")
            if clash is not None:
                raise disagreeing(*clash, entry.path, entry)
    return pairs


def prospective_entry(entry: Reference, conversion: Conversion) -> Reference:
    """Bind syntactically valid picks within each group for entry discovery.

    `choice_groups.resolve` validates each projected pick and its requests.
    An unanswered group or a refused projection contributes no name.
    `local_choices` owns validation against the discovered selection.
    """
    if not entry.entry_picks:
        return entry
    tags = entry.tags
    for axis in choice_groups((one, one.choice_group) for one in conversion.presets):
        alternatives = frozenset(one.selector for one in axis.alternatives)
        values = tuple(
            value
            for value in entry.entry_picks
            if value.strip().casefold() in alternatives
        )
        if not values:
            continue
        selectors = frozenset(
            tag
            for tag in entry.tags
            if tag == "?" or (axis.name is not None and tag == "?" + axis.name)
        )
        try:
            resolution = resolve_choices(
                tuple((one, axis.name) for one in axis.alternatives),
                tag_names(entry.tags) | selectors,
                frozenset({axis.name}),
                target=entry.path,
                picks=values,
            )
        except UnresolvedChoice:
            continue
        tags |= frozenset(one.selector for one in resolution.presets)
    return replace(entry, tags=tags)


def staked(
    substitution: Substitution,
    entry: Reference,
    read: Mapping[str, Source],
    tokens: SourceTokens,
    *,
    mode: ChoiceMode = "entry",
) -> Substitution:
    """Bind the selected entry's trial and configuration maps once per run.

    An inherited mapping stays fixed across child builds. Entry selection
    resolves before the caller retains the captured mapping.
    `prospective_entry` supplies picked bindings for discovery.
    `local_choices` validates requests, picks and cardinality before a
    run-layer conflict is reported. `mode` supplies the caller's selection context.
    """
    if substitution.entry is not None:
        return substitution
    conversion = read[entry.path].conversion
    trial: dict[tuple[str, str | None], Governed] = {}
    configuration: dict[tuple[str, str | None], Governed] = {}
    conflict: PresetDisagreement | None = None
    try:
        candidate = prospective_entry(entry, conversion)
        trial = entry_pairs(candidate, conversion, True)
        configuration = entry_pairs(candidate, conversion, False)
    except PresetDisagreement as failure:
        conflict = failure
    selected = picked(conversion, [entry])
    if conflict is not None or any(
        sum(one.choice_group == group.name for one in selected) > 1
        for group in choice_groups(
            (one, one.choice_group) for one in conversion.presets
        )
    ):
        try:
            local_choices(
                entry.path,
                conversion,
                tokens,
                [entry],
                [entry],
                substitution=substitution,
                mode=mode,
                picks=entry.entry_picks,
            )
        except ChoiceFailure as failure:
            if conflict is not None and failure.diagnostic.code == CHOICE_REQUIRED:
                raise conflict from failure
            raise
    if conflict is not None:
        raise conflict
    return substitution.stubbed(
        entry.path,
        {key: one.substitute for key, one in trial.items()},
        {key: one.substitute for key, one in configuration.items()},
    )


def preset_off_entry(one: Reference, conversion: Conversion) -> None:
    """Refuse explicit off-entry activation of a trial or run preset.

    Inactive declarations are permitted. Selection is checked on every
    reference, including references whose source has already been captured.
    A later reference to the entry source is off-entry too. Implicit matching
    of the original entry's trial names supplies no explicit activation.
    The diagnostic locates the selecting reference and the declaration.
    """
    for preset in matching_presets(replace(conversion, run_entry=False), one.tags):
        if preset.stub is None and not run_scoped(preset):
            continue
        location = preset.subst_location or preset.stub_location
        setting = SUBST if preset.subst_location is not None else STUB
        if preset.stub is None and preset.subst_scope != "run":
            assert preset.data is not None
            location = preset.data.scope_origins[0].location
            setting = DATA_SCOPE
        diagnostic = Diagnostic(
            ERROR,
            f"{one.path!r} selects {preset.name!r} off the run's entry",
            code=STUB_OFF_ENTRY if preset.stub is not None else INVALID_USAGE,
            reference=one.original,
            resolved=one.path,
            chain=one.chain or None,
            remedy="select the preset on the run's entry",
            location=None if one.origin is None else located(one.origin),
            related=None
            if location is None
            else (
                RelatedLocation(
                    location.file,
                    location.line,
                    location.column,
                    f"prosiform.{preset.name}.{setting} is declared here",
                ),
            ),
        )
        raise Failure(
            INPUT_FAILURE if preset.stub is not None else USAGE_FAILURE, diagnostic
        )


@dataclass(frozen=True)
class ChoiceContext:
    """An entry's discovered `references` and a pending local selection failure."""

    references: tuple[Reference, ...]
    pending: Failure | None = None


def choice_discovery_entry(reference: Reference, conversion: Conversion) -> Reference:
    """The prospective entry as a source root for choice discovery."""
    selected = prospective_entry(reference, conversion)
    return replace(
        selected,
        tags=tag_names(selected.tags),
        entry_picks=(),
        choices=None,
        origin=None,
        chain=(identity(reference),),
        composes=False,
        defers=False,
    )


def next_choice_prompt(
    options: Diagnostic,
    viable: Collection[str],
    unchecked: Collection[str] = (),
) -> Diagnostic:
    """Offer one next pick when routes cross groups or verification is incomplete."""
    listing = options.presets
    assert listing is not None
    alternatives = [
        {**option, "choice": f"{option['choice']} Completion unchecked."}
        if name in unchecked
        else option
        for group in listing.get("groups", [])
        if group["name"] in (options.required_groups or ())
        for option in group["alternatives"]
        if (name := (option["name"] or "").strip().casefold()) in viable
        or name in unchecked
    ]
    assert alternatives
    filtered = listing.copy()
    filtered["groups"] = [{"name": None, "alternatives": alternatives}]
    return replace(
        options,
        message="Give one --pick to continue checking choices."
        if unchecked
        else "Give one --pick to choose the next alternative.",
        required_groups=[None],
        presets=filtered,
    )


def completed_choice_prompt(
    options: Diagnostic,
    alternatives: Mapping[str | None, frozenset[str]],
    completions: set[frozenset[str]],
    first_picks: Mapping[str, set[frozenset[str]]],
) -> Diagnostic:
    """Disclose all compatible combinations, or a next pick for every viable route."""
    names = frozenset[str]().union(*alternatives.values())
    projected = {completion & names for completion in completions}
    viable = frozenset[str]().union(*projected)
    offered = {
        name: members & viable
        for name, members in alternatives.items()
        if members & viable
    }
    if len(projected) != prod(map(len, offered.values())) or any(
        len(completion) != len(offered) for completion in projected
    ):
        for name, members in offered.items():
            routes = set[frozenset[str]]().union(
                *(first_picks[member] for member in members if member in first_picks)
            )
            if routes == completions:
                offered = {name: members & first_picks.keys()}
                break
        else:
            return next_choice_prompt(options, first_picks.keys())
    listing = options.presets
    assert listing is not None
    filtered = listing.copy()
    filtered["groups"] = [
        {
            "name": group["name"],
            "alternatives": [
                option
                for option in group["alternatives"]
                if option["name"] is not None
                and option["name"].strip().casefold() in offered[group["name"]]
            ],
        }
        if group["name"] in offered
        else group
        for group in listing.get("groups", [])
    ]
    return replace(
        options,
        required_groups=list(offered),
        presets=filtered,
    )


# A trial can inspect the full graph, so its count is bounded separately from each
# bundle's source and target budgets.
CHOICE_TRIAL_LIMIT = 128
CHOICE_BUNDLE_CACHE_LIMIT = 128


def entry_choice_outcome(
    root: Path,
    reference: Reference,
    settings: argparse.Namespace,
    prompt: EntryChoiceRequest,
    reads: Reads,
    repair: Failure | None = None,
    initially_open: Sequence[str | None] = (),
) -> Failure:
    """Check generated bundle graphs and track viable and unchecked first picks.

    Every edge adds a pick, permitting completion and cutoff states to
    propagate to the first menu. Initial groups can contribute to a repair
    even when a provisional route fixes them. Every trial graph shares `reads`.
    """
    conversion = prompt.conversion
    diagnostic = replace(
        prompt.diagnostic,
        required_groups=list(
            dict.fromkeys((*(prompt.diagnostic.required_groups or ()), *initially_open))
        ),
    )
    options, conflict = compatible_entry_options(conversion, reference, diagnostic)
    names = {option.selector: option.name for option in conversion.alternatives}

    def groups(diagnostic: Diagnostic) -> dict[str | None, frozenset[str]]:
        return {
            group["name"]: frozenset(
                name.strip().casefold()
                for option in group["alternatives"]
                if (name := option["name"]) is not None
            )
            for group in (diagnostic.presets or {}).get("groups", [])
            if group["name"] in (diagnostic.required_groups or ())
        }

    def next_picks(
        picked: frozenset[str], grouped: Mapping[str | None, frozenset[str]]
    ) -> Iterator[frozenset[str]]:
        return (
            picked | {name} for members in grouped.values() for name in sorted(members)
        )

    already_picked = {one.strip().casefold() for one in reference.entry_picks}
    picked_groups = {
        option.choice_group
        for option in conversion.alternatives
        if option.selector in already_picked
    }
    if repair is not None and len(picked_groups) != len(reference.entry_picks):
        return repair
    alternatives = {
        group: members
        for group, members in groups(options).items()
        if group not in picked_groups
    }
    if not alternatives and repair is not None:
        return repair
    options = replace(options, required_groups=list(alternatives))
    disclosed = frozenset[str]().union(*alternatives.values())
    flat_count = prod(map(len, alternatives.values()))
    imported = {
        option.name
        for option in prompt.opened.source.conversion.presets
        if option.imports
    }
    inert = bool(alternatives) and all(
        not (
            option.membership
            or option.substs
            or option.stub
            or option.brief
            or option.level
            or option.levels
            or option.name in imported
        )
        for option in conversion.alternatives
        if option.selector in disclosed
    )
    witness = frozenset(min(group) for group in alternatives.values())
    remaining = [next_picks(frozenset(), alternatives)]
    preflight: Iterator[frozenset[str]] | None = None
    if alternatives and flat_count <= CHOICE_TRIAL_LIMIT:
        combinations = product(*(sorted(members) for members in alternatives.values()))
        preflight = map(frozenset, combinations)
    elif inert:
        preflight = iter((witness,))
    if preflight is not None:
        remaining.append(preflight)
    seen: set[frozenset[str]] = set()
    completions: set[frozenset[str]] = set()
    followups: dict[frozenset[str], tuple[frozenset[str], ...]] = {}
    blocker: Failure | None = None
    exhausted = False
    limits = budgets(settings)
    output = output_folder(settings)
    output_ancestor = next(path for path in (output, *output.parents) if path.is_dir())
    longest = os.pathconf(output_ancestor, "PC_NAME_MAX")
    trial_bundles: dict[BundleSelection, TrialBundle] = {}
    captures: dict[str, Capture] = {}
    while remaining:
        key = next(remaining[-1], None)
        if key is None:
            remaining.pop()
            continue
        if key in seen:
            continue
        if len(seen) >= CHOICE_TRIAL_LIMIT:
            exhausted = True
            break
        seen.add(key)
        candidate = replace(
            reference,
            entry_picks=(
                *reference.entry_picks,
                *(names[name] for name in sorted(key)),
            ),
        )
        try:
            first, built = bundle_graph(
                root,
                [candidate],
                settings,
                Substitution(),
                reads,
                captured_entry=(candidate.path, prompt.opened),
                trial_bundles=trial_bundles,
            )
            bundles = (first, *built.values())
            selected_sources = captured_once(
                chain((reads.yaml_captures(),), (one.captured for one in bundles))
            )
            captures = captured_once(iter((captures, selected_sources)))
            folder = run_folder(output, first.selection)
            hold_output_sources(root, selected_sources, folder)
            hold_bundle_sizes((one.text for one in bundles), limits)
            outputs = tuple(
                Bundle(one.text, one.name, (), selection_text(one.selection))
                for one in bundles
            )
            named = named_bundles(outputs)
            hold_bundle_lengths(outputs, folder, longest)
            hold_bundle_parents(named)
        except CaptureFailure:
            raise
        except Failure as failure:
            children = {}
            requested_groups: set[str | None] = set()
            if remaining[-1] is preflight:
                # Preserve the first refusal from the ordinary choice order.
                seen.remove(key)
                remaining.pop()
                continue
            if isinstance(failure, EntryChoiceRequest):
                requested_groups.update(failure.diagnostic.required_groups or ())
                next_options, clash = compatible_entry_options(
                    conversion, candidate, failure.diagnostic
                )
                conflict = conflict or clash
                children = groups(next_options)
            elif (
                not isinstance(failure, ChoiceFailure)
                or failure.diagnostic.code != INVALID_USAGE
                or failure.diagnostic.resolved != reference.path
            ):
                blocker = blocker or failure
        else:
            completions.add(key)
            projected = {completion & disclosed for completion in completions}
            if (
                inert
                and key == witness
                and inert_choice_witness(first, built.values(), limits)
                and separate_choice_folders(
                    root, selected_sources, output, first.selection
                )
                and widest_choice_names(first.selection, options, key, longest)
            ) or (
                len(projected) == flat_count
                and all(
                    len(completion) == len(alternatives) for completion in projected
                )
            ):
                recheck(root, captures)
                return ChoiceFailure(prompt.refused, options)
            continue

        children.update(
            (group, members)
            for group, members in alternatives.items()
            if group not in requested_groups and not members & key
        )
        next_keys = tuple(next_picks(key, children))
        followups[key] = next_keys
        remaining.append(iter(next_keys))

    recheck(root, captured_once(iter((reads.yaml_captures(), captures))))
    if exhausted or completions:
        paths = {key: {key} for key in completions}
        incomplete: set[frozenset[str]] = set()
        for key in sorted(followups, key=len, reverse=True):
            next_keys = followups[key]
            paths[key] = set[frozenset[str]]().union(
                *(paths[child] for child in next_keys if child in paths)
            )
            if any(child not in seen or child in incomplete for child in next_keys):
                incomplete.add(key)
        verified = {
            name: paths[key]
            for name in disclosed
            if (key := frozenset({name})) in paths and paths[key]
        }
        unchecked = {
            name
            for name in disclosed - verified.keys()
            if (key := frozenset({name})) not in seen or key in incomplete
        }
        if unchecked:
            return ChoiceFailure(
                prompt.refused, next_choice_prompt(options, verified.keys(), unchecked)
            )
    if completions:
        return ChoiceFailure(
            prompt.refused,
            completed_choice_prompt(options, alternatives, completions, verified),
        )
    if repair is not None:
        return repair
    blocker = blocker or conflict
    pending = prompt.pending
    if pending is not None and (
        blocker is None
        or (
            pending.diagnostic.source is not None
            and (pending.diagnostic.source, pending.diagnostic.reference)
            == (blocker.diagnostic.source, blocker.diagnostic.reference)
        )
    ):
        return pending
    return blocker or usage_failure(
        "the entry's choices have no compatible selection", reference=reference.original
    )


def choice_context(
    root: Path,
    source: Source,
    tokens: SourceTokens,
    capture: Capture,
    reference: Reference,
    declarations: Declarations,
    substitution: Substitution,
    run: frozenset[str],
    limits: Limits,
    mode: ChoiceMode,
    reads: Reads,
    *,
    raw: Conversion,
    plain_deferral: bool = False,
) -> ChoiceContext:
    """Discover an included entry's selected union before resolving its requests.

    `local_choices` proves directly covered groups and unequivocal first
    selector refusals before discovery. Otherwise `traverse` discovers with
    selector tokens excluded and withheld request validation disabled.

    `mode` gives discovery its responsibility. Entry discovery records
    provisional failures for `entry_choice_outcome`. Dispatch validates its
    current build.
    Deferral retains known valid target references when a
    future body or resource boundary ends exploration. Its target metadata,
    captured input and initial fragment are authoritative before exploration.
    Captured-input integrity failures propagate in every mode. Local target
    group and union failures remain pending until authored requests, picks and
    cardinality are validated by the caller. `limits` supplies caller ceilings,
    and `traverse.load` owns captured-entry reuse. `prospective_entry` binds
    supplied picks during discovery. `reads` passes to `traverse`. A caller
    holding an effective conversion supplies its original declaration as `raw`.
    A `plain_deferral` replays only the target imports already resolved.
    """
    direct = replace(reference, composes=False)
    if mode != "defer":
        selection(reference.path, tokens, [direct], [direct])
    try:
        proof = local_choices(
            reference.path,
            source.conversion,
            tokens,
            [direct],
            [direct],
            substitution=substitution,
            mode="defer",
        )
    except ChoiceFailure as failure:
        if isinstance(failure.refused, SelectorRefusal) and failure.refused.reason in {
            "malformed",
            "unknown",
            "fixed",
        }:
            return ChoiceContext((direct,))
    else:
        if all(one.selected is not None or one.requested for one in proof.groups):
            return ChoiceContext((direct,))
    entry = choice_discovery_entry(reference, source.conversion)
    discovered: list[Reference] = []
    pending: Failure | None = None
    try:
        traverse(
            root,
            [entry],
            limits,
            declarations,
            substitution,
            run | run_names(entry) if mode == "entry" else run,
            validate_withheld=False,
            discovery=discovered,
            captured_entry=(
                reference.path,
                Opened(
                    replace(source, conversion=raw),
                    capture.size,
                    capture,
                ),
            ),
            entry_owned=mode == "defer"
            or (mode == "entry" and source.conversion.run_entry),
            reads=reads,
            entry_imports=(
                frozenset(
                    one.name for one in source.conversion.presets if not one.imports
                )
                if plain_deferral
                else None
            ),
        )
    except Crossed as crossed:
        if mode == "entry":
            pending = crossing(crossed)
        elif mode != "defer":
            raise
    except CaptureFailure:
        raise
    except Failure as failure:
        local_group = isinstance(failure, ChoiceFailure) and (
            failure.diagnostic.resolved == reference.path
        )
        local_union = (
            isinstance(failure, PresetDisagreement)
            and failure.diagnostic.location is not None
            and failure.diagnostic.location.file == reference.path
        )
        if (mode == "entry" or local_group or local_union) or (
            mode == "dispatch"
            and isinstance(failure, (ChoiceFailure, PresetDisagreement))
        ):
            pending = failure
        elif mode != "defer":
            raise
    references: list[Reference] = []
    for one in discovered:
        if one.path != reference.path:
            continue
        if mode == "defer":
            try:
                selection(reference.path, tokens, [one], [entry])
            except Failure:
                continue
        references.append(one)
    reaching = included(
        references,
        {reference.path: tokens},
        {reference.path: source},
    )
    return ChoiceContext(
        (
            replace(reference, composes=False),
            *(one for one in reaching if one != entry),
        ),
        pending,
    )


def traverse(
    root: Path,
    requested: Sequence[Reference],
    limits: Limits,
    declarations: Declarations = DECLARING,
    substitution: Substitution = UNSUBSTITUTED,
    run: frozenset[str] = frozenset(),
    validate_withheld: bool = True,
    discovery: list[Reference] | None = None,
    captured_entry: tuple[str, Opened] | None = None,
    entry_owned: bool = True,
    *,
    reads: Reads,
    entry_imports: frozenset[str] | None = None,
    charged_targets: set[tuple[str, str | None]] | None = None,
    charged_links: set[int] | None = None,
) -> tuple[
    dict[str, Source],
    dict[str, SourceTokens],
    dict[str, dict[str, Definition]],
    dict[str, Capture],
    list[Reference],
    list[Hop],
    list[Diagnostic],
]:
    """Captured sources and discovered occurrences at the dependency fixed point.

    Entry references start the frontier. Each round loads new source
    paths, unions selecting occurrences and rechecks every growing
    selection. A new document/fragment or selecting occurrence enters
    the next frontier; no such addition ends traversal. Captures are
    shared by source path, while occurrences retain heading, tags and
    composition context. `verify_cached` checks every referring route.

    After `load` and `staked`, `selection` resolves the carried fragments
    before `governing`, `copies` and the operator refusal functions check
    the selected content. `read_document`, `profile.parse`, `source.nesting` and
    `source.occurrences` supply the figures held by `limits.Limits.hold`.
    Expansion depth counts reference-chain links independently of
    fixed-point rounds; a shorter newly active route retains that depth.
    `charged_targets` and `charged_links` retain the identities counted
    here for the final reference checks in `settled_links`.

    Each round uses an unrecorded mapping: later selecting occurrences
    can change routing, so substitutions are recorded during `compose`.
    Withheld targets, dispatches and self-composition warnings reflect
    the final round's mapping. `briefed` supplies dispatch briefs as
    dependencies of the discovering round. `reads` holds each region read
    under that mapping for every traversal of the invocation; the
    directive refusals read under the run's mapping, which `Reads.key`
    admits no read under.

    `staked` binds the run mapping, `stubbed` attaches its names and
    `preset_off_entry` checks explicit activation. `confirm` checks withheld
    targets after closure. `choice_context` supplies selected unions for
    `local_choices`, while `dispatch_choices` retains dispatch resolution.
    Discovery-only calls disable `validate_withheld`; `discovery` then retains
    the known references after each completed round for `choice_context`.
    `entry_owned` identifies the run's entry context; its initial
    reference is retained separately from later references to the same source.
    `EntryChoiceRequest` carries the captured entry to the run's choice check.
    """
    read: dict[str, Source] = {}
    raw: dict[str, Conversion] = {}
    parsed: dict[str, SourceTokens] = {}
    defined: dict[str, dict[str, Definition]] = {}
    captured: dict[str, Capture] = {}
    found = list(requested)
    seen = set() if charged_targets is None else charged_targets
    seen.update((one.path, one.fragment) for one in found)
    titled: set[tuple[str, str | None, str | None, bool, frozenset[str]]] = set()
    limits.hold(TARGETS, len(seen))
    counted: dict[str, set[int]] = {}
    postponed: dict[
        tuple[str, str | None, str | None, bool, frozenset[str], bool], Reference
    ] = {}
    dispatching: dict[tuple[str, frozenset[str], bool], Hop] = {}
    composed_itself: dict[tuple[Location | None, str | None], Diagnostic] = {}
    total = 0
    inherited_mapping = substitution.entry is not None
    entry = substitution.entry or requested[0].path
    entry_reference = requested[0]
    entry_opened: Opened | None = None

    source_reads = reads.structured(root).sources

    def verify_import(found: Reference, capture: Capture) -> None:
        try:
            source_reads.read(
                found.path,
                walk=found.walk or found.path,
                chain=capture.chain,
                limits=limits,
                before=None,
            )
        except (Changed, Unreadable, OSError) as error:
            raise changed(found.path, str(error), capture.chain) from error

    imports = Resolver(
        root, limits, imported_pairs, reads.yaml, verify_import, sources=source_reads
    )

    def carriage_candidate(preset: Preset, names: frozenset[str]) -> bool:
        """Whether resolving a preset could change the names a deferral carries."""
        return (
            preset.stub is None
            and preset.choice is None
            and (
                preset.name.casefold() in names
                or preset.name.strip().casefold() in names
            )
        )

    def opening(one: Reference) -> int:
        """Hold `files` for one more source, returning the bytes read before it.

        YAML settings files count toward the same budgets as documents.
        A crossing is reported against the source, as
        `unindexable` reports every source crossing a budget.
        """
        try:
            limits.hold(FILES, len({*read, *imports.targets, one.path}))
        except Crossed as crossed:
            raise unindexable(crossed, one.path, one.chain) from crossed
        return total + imports.size

    def flattened(
        one: Reference,
        source: Source,
        counted: int,
        resolving: Callable[[Preset], bool] = lambda _preset: True,
    ) -> Source:
        """Flatten the imports of each preset `resolving` admits.

        `counted` is the bytes read as content, this source among them.
        Each target the imports read joins the traversal's captures, a
        target captured twice with different bytes refusing the run.
        """
        with importing(one), delimiting(one):
            conversion = imports.flatten(
                one.path,
                source.conversion,
                captured.keys(),
                counted,
                one.chain,
                resolving,
            )
        for path, target in imports.targets.items():
            capturing(replace(one, path=path), target.capture)
        return replace(source, conversion=conversion)

    def capturing(one: Reference, capture: Capture) -> None:
        """Record one read of a source, refusing a second read holding other bytes."""
        held = captured.setdefault(one.path, capture)
        if (held.digest, held.file_identity) != (capture.digest, capture.file_identity):
            raise changed(one.path, "changed between two of the run's reads", one.chain)

    def load(one: Reference) -> None:
        """Read and parse one path, or reuse its `captured_entry` snapshot.

        Snapshot reuse verifies the current access path's identity and counts
        the captured bytes under this traversal's own budgets. Discovery
        with `entry_imports` resolves just those presets of its entry.
        """
        nonlocal total, entry_opened
        verify_cached(root, one, captured)
        if one.path in read:
            if not (entry_owned and one is entry_reference):
                preset_off_entry(one, read[one.path].conversion)
            return
        before = opening(one)
        if captured_entry is not None and one.path == captured_entry[0]:
            opened = captured_entry[1]
            verify_cached(root, one, {one.path: opened.capture})
            try:
                limits.hold(FILE_BYTES, opened.size)
                limits.hold(INPUT_BYTES, before + opened.size)
            except Crossed as crossed:
                raise unindexable(crossed, one.path, one.chain) from crossed
        else:
            opened = read_document(root, one, limits, before)
        if one is entry_reference:
            entry_opened = opened
        raw[one.path] = opened.source.conversion
        capturing(one, opened.capture)
        allowed = entry_imports if one.path == entry_reference.path else None
        source = stubbed(
            flattened(
                one,
                opened.source,
                total + opened.size,
                lambda preset: allowed is None or preset.name in allowed,
            ),
            run,
            entry_owned and one.path == entry,
        )
        if not (entry_owned and one is entry_reference):
            preset_off_entry(one, source.conversion)
        try:
            tokens, references, depth = parsed_document(
                one.path, source.text, limits.of(NESTING)
            )
            limits.hold(NESTING, depth)
        except Crossed as crossed:
            raise unindexable(crossed, one.path, one.chain) from crossed
        except Suppressed as suppressed:
            raise declined(suppressed, one.path, source, one.chain) from suppressed
        total += opened.size
        read[one.path] = source
        parsed[one.path] = tokens
        defined[one.path] = references

    frontier = list(requested)
    entered_choices = False
    while frontier:
        unavailable: set[int] = set()
        for one in frontier:
            load(one)
            if one not in requested and not provisional_section(parsed[one.path], one):
                unavailable.add(id(one))
        if unavailable:
            found = [one for one in found if id(one) not in unavailable]
        substitution = staked(
            substitution, requested[0], read, parsed[requested[0].path]
        )
        if not entered_choices:
            normalized: list[Reference] = []
            for one in requested:
                if not (entry_owned and validate_withheld) or not (
                    read[one.path].conversion.alternatives
                    or picks(one.tags)
                    or one.entry_picks
                ):
                    normalized.append(one)
                    continue
                capture = captured[one.path]
                source = read[one.path]
                context = choice_context(
                    root,
                    source,
                    parsed[one.path],
                    capture,
                    one,
                    declarations,
                    substitution,
                    run,
                    limits,
                    "entry",
                    reads,
                    raw=raw[one.path],
                )
                try:
                    choices = local_choices(
                        one.path,
                        source.conversion,
                        parsed[one.path],
                        context.references,
                        [one],
                        substitution=substitution,
                        mode="entry",
                        picks=one.entry_picks,
                    )
                except ChoiceFailure as failure:
                    if failure.diagnostic.code == CHOICE_REQUIRED:
                        assert entry_opened is not None
                        raise EntryChoiceRequest(
                            failure,
                            entry_opened,
                            source,
                            context.pending,
                        ) from failure
                    raise
                tags = tag_names(one.tags) | frozenset(
                    choice.selected.name.strip().casefold()
                    for choice in choices.groups
                    if choice.origin == "pick" and choice.selected is not None
                )
                normalized.append(
                    replace(one, tags=tags, entry_picks=(), choices=choices)
                )
                run = run | tag_names(tags)
            requested = normalized
            found = list(normalized)
            if discovery is not None:
                discovery[:] = found
            for path, source in read.items():
                read[path] = stubbed(source, run, entry_owned and path == entry)
            if not inherited_mapping:
                substitution = staked(
                    replace(substitution, entry=None, stubs={}, configuration={}),
                    requested[0],
                    read,
                    parsed[requested[0].path],
                )
            entered_choices = True
        discovered: list[Reference] = []
        reselecting: list[Reference] = []
        carried = contributing(found)
        chosen_of = {
            path: selection(path, parsed[path], selecting, requested)
            for path, selecting in carried.items()
        }
        mapping = governed(
            substitution,
            governing(read, parsed, carried, requested, substitution),
            copies(read, carried),
        ).unrecorded()
        # A later preset can invalidate answers from the preceding mapping.
        postponed.clear()
        dispatching.clear()
        composed_itself.clear()
        for path, selecting in carried.items():
            chosen = chosen_of[path]
            regions_read = (
                tuple(regions(parsed[path])) if chosen is None else chosen.regions
            )
            counted[path] = occurrences(parsed[path], regions_read)
            limits.hold(LINKS, sum(map(len, counted.values())))
            reached = min((one.chain for one in selecting), key=len)
            reads.checked(
                "constructs",
                reads.key(path, read[path], parsed[path], chosen),
                declarations,
                partial(
                    refusals_of_constructs,
                    path,
                    read[path],
                    parsed[path],
                    regions_read,
                    reached,
                ),
            )
            kept = {id(one) for one in included(selecting, parsed, read)}
            readings = [
                ([one for one in selecting if id(one) in kept], mapping),
                *(
                    (
                        [one for one in selecting if one.composes and one.tags == tags],
                        mapping.composed(path, tags),
                    )
                    for tags in dict.fromkeys(
                        one.tags for one in selecting if one.composes
                    )
                ),
            ]
            for references, reading in readings:
                part = selection(path, parsed[path], references, requested)
                key = reads.key(path, read[path], parsed[path], part, reading)
                routes: dict[int | None, tuple[str, ...]] = {}
                if any(one.chain != reached for one in references):
                    regional = selection_routes(parsed[path], references)
                    routes = {
                        read[path].line(use.line): regional[id(region)]
                        for region in (regions_read if part is None else part.regions)
                        for use in uses(parsed[path], (region,))
                    }
                reads.checked(
                    "refusals",
                    key,
                    declarations,
                    partial(
                        refusals_of_links,
                        path,
                        read[path],
                        parsed[path],
                        part,
                        reached,
                        declarations,
                        reading,
                    ),
                )
                refusals_of_directives(
                    path,
                    read[path],
                    parsed[path],
                    part,
                    reached,
                    declarations,
                    substitution,
                )
                for warning in reads.region(
                    "composing itself",
                    key,
                    reached,
                    declarations,
                    partial(
                        composing_itself,
                        path,
                        read[path],
                        parsed[path],
                        part,
                        reached,
                        reading,
                    ),
                ):
                    composed_itself.setdefault(
                        (warning.location, warning.reference), warning
                    )
                for one in reads.region(
                    "withheld",
                    key,
                    reached,
                    declarations,
                    partial(
                        withheld,
                        path,
                        read[path],
                        parsed[path],
                        part,
                        reached,
                        declarations,
                        reading,
                    ),
                ):
                    verify_cached(root, one, captured)
                    postponed.setdefault(
                        (
                            one.path,
                            one.fragment,
                            one.title,
                            one.composes,
                            one.tags,
                            one.defers,
                        ),
                        one,
                    )
                briefs: list[Reference] = []
                for link in reads.region(
                    "dispatches",
                    key,
                    reached,
                    declarations,
                    partial(
                        dispatches,
                        path,
                        read[path],
                        parsed[path],
                        part,
                        reached,
                        declarations,
                        reading,
                    ),
                ):
                    route = routes.get(link.location.line, reached)
                    if route != reached:
                        link = replace(
                            link,
                            target=replace(
                                link.target,
                                chain=(*route, *link.target.chain[len(reached) :]),
                            ),
                        )
                    dispatching.setdefault(
                        (link.name, link.target.tags, link.follow), link
                    )
                    load(link.target)
                    if validate_withheld:
                        dispatch_choices(
                            root,
                            read,
                            raw,
                            parsed,
                            captured,
                            link.target,
                            substitution,
                            limits,
                            declarations,
                            reads,
                        )
                    brief = briefed(link, read[link.target.path].conversion)
                    if brief is not None:
                        briefs.append(brief)
                required_here = reads.region(
                    "required",
                    key,
                    reached,
                    declarations,
                    partial(
                        required,
                        path,
                        read[path],
                        parsed[path],
                        part,
                        reached,
                        declarations,
                        reading,
                    ),
                )
                dependencies = [
                    replace(one, chain=(*routes[at], *one.chain[len(reached) :]))
                    if routes
                    and one.origin is not None
                    and (at := located(one.origin).line) in routes
                    else one
                    for one in required_here
                ]
                for one in [*dependencies, *briefs]:
                    verify_cached(root, one, captured)
                    occurrence = (
                        one.path,
                        one.fragment,
                        one.title,
                        one.composes,
                        one.tags,
                    )
                    if occurrence in titled:
                        continue
                    titled.add(occurrence)
                    if (one.path, one.fragment) in seen:
                        reselecting.append(one)
                        continue
                    limits.hold(EXPANSION_DEPTH, len(one.chain) - 1)
                    seen.add((one.path, one.fragment))
                    limits.hold(TARGETS, len(seen))
                    discovered.append(one)
        found.extend(discovered)
        found.extend(reselecting)
        if discovery is not None:
            discovery[:] = found
        frontier = [*discovered, *reselecting]
    for path, references in contributing(included(found, parsed, read)).items():
        source = read[path]
        tokens = parsed[path]
        paired = any(
            pair(source.conversion, one.tags) is not None for one in references
        )
        if not preambled(path, tokens, references, paired, requested):
            continue
        introduction = preamble_selection(tokens, path)
        if introduction is None:
            continue
        chosen = selection(path, tokens, references, requested)
        if chosen is not None:
            seen_regions = {id(token) for token in chosen.regions}
            introduction = Selection(
                tuple(
                    token
                    for token in introduction.regions
                    if id(token) not in seen_regions
                )
            )
        links_here = tuple(
            one
            for one in uses(tokens, introduction.regions)
            if followed(one.opening)
            or FOLLOW_MARK in gapped_marks(one.opening)
            or (
                one.label is not None
                and FOLLOW_MARK in one.label
                and arrowed(one.label)
            )
        )
        if not links_here:
            continue
        reached = min((one.chain for one in references), key=len)
        counted[path].update(map(id, links_here))
        limits.hold(LINKS, sum(map(len, counted.values())))
        refusals_of_operators(path, source, links_here, reached, declarations, mapping)
        refusals_of_picks(path, source, links_here, reached, declarations, mapping)
        for written_link in dispatched_links(
            path,
            source,
            tokens,
            introduction,
            reached,
            declarations,
            mapping,
            only_followed=True,
        ):
            hop = hop_of(written_link, path, reached)
            load(hop.target)
            confirm(parsed[hop.target.path], hop.target)
            dispatching.setdefault((hop.name, hop.target.tags, hop.follow), hop)
    for one in postponed.values():
        if one.path not in read:
            opened = read_document(root, one, limits, opening(one))
            try:
                tokens, _, depth = parsed_document(
                    one.path, opened.source.text, limits.of(NESTING)
                )
                limits.hold(NESTING, depth)
            except Crossed as crossed:
                raise unindexable(crossed, one.path, one.chain) from crossed
            except Suppressed as suppressed:
                raise declined(
                    suppressed, one.path, opened.source, one.chain
                ) from suppressed
            total += opened.size
            raw[one.path] = opened.source.conversion
            read[one.path] = stubbed(
                opened.source, run, entry_owned and one.path == entry
            )
            capturing(one, opened.capture)
            parsed[one.path] = tokens
        if picks(one.tags):
            read[one.path] = flattened(one, read[one.path], total)
        elif one.defers:
            named = tag_names(read[one.path].conversion.run) - tag_names(one.tags)
            read[one.path] = flattened(
                one,
                read[one.path],
                total,
                partial(carriage_candidate, names=named),
            )
        confirm(parsed[one.path], one)
        if validate_withheld and one.defers:
            source = read[one.path]
            later_entry = replace(
                one, tags=one.tags | source.conversion.carried(), composes=False
            )
            source = replace(
                source,
                conversion=replace(
                    source.conversion, run=run_names(later_entry), run_entry=True
                ),
            )
            later_map = staked(
                Substitution(),
                later_entry,
                {one.path: source},
                parsed[one.path],
                mode="defer",
            )
            discovered_context = choice_context(
                root,
                source,
                parsed[one.path],
                captured[one.path],
                later_entry,
                declarations,
                later_map,
                run_names(later_entry),
                limits,
                "defer",
                reads,
                raw=raw[one.path],
                plain_deferral=not picks(one.tags),
            )
            local_choices(
                one.path,
                source.conversion,
                parsed[one.path],
                discovered_context.references,
                [discovered_context.references[0]],
                substitution=later_map,
                mode="defer",
            )
            if discovered_context.pending is not None:
                raise discovered_context.pending
        elif validate_withheld and picks(one.tags):
            dispatch_choices(
                root,
                read,
                raw,
                parsed,
                captured,
                one,
                substitution,
                limits,
                declarations,
                reads,
            )
    if charged_links is not None:
        charged_links.update(*counted.values())
    return (
        read,
        parsed,
        defined,
        captured,
        found,
        list(dispatching.values()),
        list(composed_itself.values()),
    )


def confirm(
    tokens: SourceTokens,
    one: Reference,
) -> None:
    """Confirm the existence of a withheld target's heading.

    `source.index` supplies all headings. An unmatched fragment is an input
    failure with the target's route; a missing fragment needs no check.
    A deferred directive also needs the selectable section `rooted`
    validates. The caller supplies the captured source's token stream.
    """
    if one.fragment is None:
        return
    if one.composes:
        if rooted(tokens, one, one.fragment) is not None:
            return
    elif any(heading.fragment == one.fragment for heading in index(tokens)):
        return
    raise input_failure(
        f"the reference {one.original!r} names no heading of the document it withholds",
        code=TARGET_NOT_FOUND,
        remedy="name a heading the document carries",
        reference=one.original,
        resolved=one.path,
        source=one.origin,
        chain=one.chain,
    )


def dispatch_choices(
    root: Path,
    read: dict[str, Source],
    raw: Mapping[str, Conversion],
    parsed: Mapping[str, SourceTokens],
    captured: Mapping[str, Capture],
    reference: Reference,
    substitution: Substitution,
    limits: Limits,
    declarations: Declarations,
    reads: Reads,
) -> None:
    """Capture one dispatch's validated resolution for `closure.alternatives_of`.

    The per-document key is its fragment and authored tags. Every record is
    an included dispatch target under this run's entry map; deferrals and
    carried/copy unions have their own resolution paths and store no record.
    A growing traversal replaces the key's result before publication.
    Target resolution uses child-entry metadata while cached source metadata
    retains its original ownership role. Validate each expanded selection
    at its authored dispatch. `reads` passes to `choice_context`.
    """
    source = read[reference.path]
    target_source = replace(
        source, conversion=replace(source.conversion, run_entry=False)
    )
    context = choice_context(
        root,
        target_source,
        parsed[reference.path],
        captured[reference.path],
        reference,
        declarations,
        substitution,
        source.conversion.run,
        limits,
        "dispatch",
        reads,
        raw=raw[reference.path],
    )
    resolution = local_choices(
        reference.path,
        target_source.conversion,
        parsed[reference.path],
        context.references,
        [context.references[0]],
        substitution=substitution,
        mode="dispatch",
    )
    if context.pending is not None:
        raise context.pending
    held = tuple(
        (fragment, tags, result)
        for fragment, tags, result in source.conversion.choice_selections
        if (fragment, tags) != (reference.fragment, reference.tags)
    )
    conversion = replace(
        source.conversion,
        choice_selections=(*held, (reference.fragment, reference.tags, resolution)),
    )
    if picks(reference.tags):
        for target, _ in alternatives_of(reference, conversion):
            preset_off_entry(target, conversion)
    read[reference.path] = replace(source, conversion=conversion)


def pair(conversion: Conversion, tags: frozenset[str]) -> Membership | None:
    """The group pair for one tag selection.

    The first membership `closure.matching_presets` selects takes
    precedence over `metadata.Conversion.default`'s membership; None
    means neither supplies one. `agreed` checks selection agreement
    before the caller reads the pair.
    """
    return next(
        (
            preset.membership
            for preset in matching_presets(conversion, tags)
            if preset.membership is not None
        ),
        conversion.default.membership,
    )


def unselected(
    read: Mapping[str, Source],
    parsed: Mapping[str, SourceTokens],
    selected: Mapping[str, Sequence[Reference]],
    entries: Collection[Reference],
) -> dict[str, tuple[str, ...]]:
    """Ordinary named presets absent from the references' selections.

    `closure.matching_presets` owns matching. Default, alternative and
    stub presets are excluded; `unused_presets` credits the presets
    imports name across the run. Names retain declaration order. Only
    documents with references appear.
    """
    left: dict[str, tuple[str, ...]] = {}
    for path, references in selected.items():
        conversion = read[path].conversion
        chosen = {
            preset.name
            for reference in references
            for preset in matching_presets(conversion, reference.tags)
        }
        left[path] = tuple(
            preset.name
            for preset in conversion.presets
            if preset.name != DEFAULT
            and preset.choice is None
            and preset.stub is None
            and preset.name not in chosen
        )
    return left


def joined(
    read: Mapping[str, Source],
    parsed: Mapping[str, SourceTokens],
    selected: Mapping[str, Sequence[Reference]],
    entries: Collection[Reference],
) -> dict[str, tuple[Membership, ...]]:
    """Distinct group memberships selected by each document's inclusion references.

    `agreed` validates each reference and `pair` reads its membership.
    Memberships retain reference order, with duplicate values omitted.
    """
    joins: dict[str, tuple[Membership, ...]] = {}
    for path, references in selected.items():
        conversion = read[path].conversion
        held: dict[Membership, None] = {}
        for reference in references:
            agreed(conversion, reference.tags, reference)
            one = pair(conversion, reference.tags)
            if one is not None:
                held[one] = None
        joins[path] = tuple(held)
    return joins


def group_depths(joins: Mapping[str, Sequence[Membership]]) -> dict[str, int]:
    """One consistent depth for every named group.

    Memberships are checked in source-path order. A group with
    different depths fails with the first declaration and the
    conflicting declaration's coordinate. `joined` supplies memberships.
    """
    members: dict[str, list[tuple[str, Membership]]] = {}
    for path in sorted(joins):
        for one in joins[path]:
            members.setdefault(one.group, []).append((path, one))
    depths: dict[str, int] = {}
    for name in sorted(members):
        _, first = members[name][0]
        depths[name] = first.depth
        for _, current in members[name][1:]:
            if current.depth != first.depth:
                location = current.depth_location
                raise Failure(
                    INPUT_FAILURE,
                    Diagnostic(
                        ERROR,
                        f"prosiform.{first.preset}.{GROUP} for group "
                        f"{name!r} is {first.depth}; "
                        f"another member declares {current.depth}",
                        code=GROUP_CONFLICT,
                        location=first.depth_location,
                        related=(
                            RelatedLocation(
                                location.file,
                                location.line,
                                location.column,
                                f"prosiform.{current.preset}.{GROUP} for group "
                                f"{name!r} is {current.depth}",
                            ),
                        ),
                        remedy="use one depth for every contributing group member",
                    ),
                )
    return depths


def membership(joins: Sequence[Membership], named: str) -> Membership | None:
    """The membership joining one document to the named group, where it joins it."""
    return next((one for one in joins if one.group == named), None)


@dataclass(frozen=True)
class Named:
    """A generated heading's `text` and its source `location`."""

    text: str
    location: Location


def file_named(
    path: str,
    source: Source,
    tokens: SourceTokens,
    wrapped: bool,
    declarations: Declarations = DECLARING,
    substitution: Substitution = UNSUBSTITUTED,
    *,
    conversions: Mapping[str, Conversion],
) -> Named | None:
    """A document's emitted file heading with its source coordinate.

    `bundle.file_heading` owns heading text and `bundle.document_title`
    owns title recognition. A title locates the heading at its source
    line; a path heading uses the document's first coordinate. A parent
    with neither a single title nor a file heading returns None.
    """
    title = document_title(tokens)
    if title is None and not wrapped:
        return None
    at = None if title is None or title.map is None else title.map[0] + 1
    line = source.line(at)
    return Named(
        file_heading(path, tokens, declarations, substitution, conversions=conversions),
        Location(path, 1 if line is None else line, 1),
    )


def coincidence(
    kind: str, named: Sequence[Named], remedy: str, within: str = ""
) -> Diagnostic:
    """One warning naming a set of generated headings that read alike.

    The first heading is the primary location and every other is a
    related one, each carrying the text it reads, so a caller finds each
    source the coinciding headings stand for. A set held within one
    merged group names that group.
    """
    first, *others = named
    return Diagnostic(
        WARNING,
        f"{len(named)} {kind}s{within} read {first.text!r}, which a reader tells apart "
        f"only by where each stands",
        code=COINCIDENT_HEADING,
        remedy=remedy,
        location=first.location,
        related=tuple(
            RelatedLocation(
                one.location.file,
                one.location.line,
                one.location.column,
                f"{kind} {one.text!r}",
            )
            for one in others
        ),
    )


def coincident(
    groups: Sequence[Group],
    selected: Mapping[str, Sequence[Reference]],
    joins: Mapping[str, Sequence[Membership]],
    read: Mapping[str, Source],
    parsed: Mapping[str, SourceTokens],
    declarations: Declarations = DECLARING,
    substitution: Substitution = UNSUBSTITUTED,
) -> list[Diagnostic]:
    """Warnings for case-insensitive collisions among generated source headings.

    `file_named` supplies file headings and `grouping.member_headings`
    supplies member text. Each file-heading set and each merged group's
    member set is compared separately; authored headings are excluded.
    Warnings and their member coordinates follow emitted order and are
    rendered by `coincidence`.
    """
    files: dict[str, tuple[int, list[Named]]] = {}
    found: list[tuple[int, Diagnostic]] = []
    conversions = {path: source.conversion for path, source in read.items()}
    for at, one in enumerate(groups):
        named = one.record.path
        if one.record.preamble:
            continue
        if one.record.merged is None:
            if named not in read:
                # Generated groups have no source coordinate to report.
                continue
            heading = file_named(
                named,
                read[named],
                parsed[named],
                one.filed,
                declarations,
                substitution,
                conversions=conversions,
            )
            if heading is not None:
                files.setdefault(heading.text.casefold(), (at, []))[1].append(heading)
            continue
        joining = {
            path: pair
            for path in selected
            if (pair := membership(joins[path], named)) is not None
        }
        names = member_headings(list(joining), named)
        members: dict[str, list[Named]] = {}
        for path, pair in joining.items():
            members.setdefault(names[path].casefold(), []).append(
                Named(names[path], pair.group_location)
            )
        found.extend(
            (
                at,
                coincidence(
                    "member heading",
                    same,
                    "rename a member so its path distinguishes it in the group",
                    f" of group {named!r}",
                ),
            )
            for same in members.values()
            if len(same) > 1
        )
    found.extend(
        (
            at,
            coincidence(
                "file heading",
                same,
                "retitle or rename a document so its file heading reads apart",
            ),
        )
        for at, same in files.values()
        if len(same) > 1
    )
    return [diagnostic for _at, diagnostic in sorted(found, key=lambda one: one[0])]


def parent_document(entries: Collection[Reference]) -> str | None:
    """The first document of a nonempty entry sequence, or None."""
    if not isinstance(entries, Sequence) or not entries:
        return None
    return entries[0].path or None


def placement(
    read: Mapping[str, Source],
    parsed: Mapping[str, SourceTokens],
    found: Sequence[Reference],
    entries: Collection[Reference],
    declarations: Declarations = DECLARING,
    substitution: Substitution = UNSUBSTITUTED,
) -> tuple[dict[str, list[Reference]], dict[tuple[str, str], str]]:
    """Included documents and their placing documents, in first-reference order.

    Entry order leads, followed by links read from placed selections.
    A document is placed on its first visit. `required` supplies
    dependencies and `included` identifies inclusions; composed
    selections are walked at their directive, under
    `closure.Substitution.composed`. `briefed` supplies dispatch briefs
    after their source's own links.

    `pair` owns membership selection. The second result records the
    placing document for each document/group pair; invocation-placed
    members have no placing document.
    """
    selected = contributing(included(found, parsed, read))
    order = list(dict.fromkeys(one.path for one in entries if one.path in selected))
    placers: dict[tuple[str, str], str] = {}
    entered: set[tuple[str, str]] = set()
    for one in entries:
        if one.path not in selected:
            continue
        held = pair(read[one.path].conversion, one.tags)
        if held is not None:
            entered.add((one.path, held.group))
    composed: set[tuple[str, str | None, frozenset[str]]] = set()

    def place(
        path: str,
        chosen: Selection | None,
        holder: str,
        reading: Substitution,
        reached: tuple[str, ...],
    ) -> None:
        briefs = (
            briefed(hop, read[hop.target.path].conversion)
            for hop in dispatches(
                path, read[path], parsed[path], chosen, reached, declarations, reading
            )
        )
        for one in [
            *required(
                path, read[path], parsed[path], chosen, reached, declarations, reading
            ),
            *(brief for brief in briefs if brief is not None),
        ]:
            if one.composes:
                if (one.path, one.fragment, one.tags) not in composed:
                    composed.add((one.path, one.fragment, one.tags))
                    section_of = selection(one.path, parsed[one.path], [one], entries)
                    place(
                        one.path,
                        section_of,
                        holder,
                        substitution.composed(one.path, one.tags),
                        one.chain,
                    )
                continue
            if one.path not in selected:
                continue
            if one.path not in order:
                order.append(one.path)
            held = pair(read[one.path].conversion, one.tags)
            if held is not None and (one.path, held.group) not in entered:
                placers.setdefault((one.path, held.group), holder)

    at = 0
    while at < len(order):
        path = order[at]
        at += 1
        place(
            path,
            selection(path, parsed[path], selected[path], entries),
            path,
            substitution,
            min((one.chain for one in selected[path]), key=len),
        )
    return {path: selected[path] for path in order}, placers


Division = tuple[str, bool]


def divisions(
    selected: Mapping[str, Sequence[Reference]],
    joins: Mapping[str, Sequence[Membership]],
) -> list[Division]:
    """File and merged divisions in first-member placement order.

    `joins` supplies the memberships `joined` owns. A document with
    none becomes a file division; a merged division is recorded once
    at its first membership. The flag distinguishes the two kinds.
    """
    found: dict[Division, None] = {}
    for path in selected:
        if not joins[path]:
            found[(path, False)] = None
        for one in joins[path]:
            found.setdefault((one.group, True), None)
    return list(found)


def holders(
    order: Sequence[Division],
    merging: Mapping[str, Sequence[str]],
    placers: Mapping[tuple[str, str], str],
    joins: Mapping[str, Sequence[Membership]],
) -> dict[Division, Division]:
    """The division each nested group stands inside.

    A merged group stands inside the division holding the document whose
    link placed its first member in that group: that document's file
    group, or the merged group it joins, the first of them the bundle
    places where it joins several. A group whose first member an entry
    placed in it is held by no division and stands at the top level, as
    every file group does.

    A document can place a group's first member while standing in that
    group, directly or through the groups holding its own: a later
    member's link placing the first member under a second pair. Such a
    group would hold itself, so it is held by no division and stands at
    the top level. Groups are weighed in placement order, so of two
    groups that would hold each other, the later one stands at the top
    level and holds the earlier.
    """
    rank = {one: at for at, one in enumerate(order)}
    held: dict[Division, Division] = {}
    for division in order:
        name, grouped = division
        if not grouped:
            continue
        placer = placers.get((merging[name][0], name))
        if placer is None:
            continue
        holder = (
            (placer, False)
            if not joins[placer]
            else min(
                (
                    one
                    for one in order
                    if one[0] in {join.group for join in joins[placer]}
                ),
                key=rank.__getitem__,
            )
        )
        enclosing: Division | None = holder
        while enclosing is not None and enclosing != division:
            enclosing = held.get(enclosing)
        if enclosing is None:
            held[division] = holder
    return held


def level(division: Division, held: Mapping[Division, Division]) -> int:
    """The heading level a division opens at: one below each division enclosing it."""
    holder = held.get(division)
    return 1 if holder is None else level(holder, held) + 1


def composed(
    division: Division,
    built: Mapping[Division, Group],
    nested: Mapping[Division, Sequence[Division]],
) -> list[Group]:
    """One division's result: its own group, then each group nested in it, composed.

    Each nested group is composed with everything it holds before the
    division holding it merges that result, so a group arrives in its
    holder's result with what it placed already inside it.
    """
    return [
        built[division],
        *(
            one
            for inner in nested.get(division, ())
            for one in composed(inner, built, nested)
        ),
    ]


def assembled(
    read: dict[str, Source],
    parsed: dict[str, SourceTokens],
    defined: dict[str, dict[str, Definition]],
    selected: dict[str, list[Reference]],
    entries: Collection[Reference],
    assigned: dict[tuple[str, str | None], str] | None,
    joins: Mapping[str, Sequence[Membership]],
    placers: Mapping[tuple[str, str], str],
    chains: Mapping[str, Sequence[str]],
    limits: Limits,
    dispatching: Anchors | None = None,
    declarations: Declarations = DECLARING,
    substitution: Substitution = UNSUBSTITUTED,
    composing: Contributing | None = None,
    copies: Held | None = None,
    within: Within | None = None,
    folder: BundleFolder = WORKING_FOLDER,
    data: Mapping[Placing, DataContribution] | None = None,
) -> tuple[list[Group], Composed]:
    """Construct placed divisions and their composition destinations.

    `divisions` owns division order, `holders` owns nesting and `level`
    owns heading depth. `composed` builds each tree from its leaves;
    `grouping.prepared` and `grouping.merged` own merged-group layout,
    and `bundle.group` owns file-group construction.

    `preambled` selects introductions for `preamble.grouped`. Once all
    groups exist, `composition.compositions` places contributions and
    returns their destinations. `folder` supplies the publication
    context used by the builders.
    """
    parent = parent_document(entries)
    inforce = group_depths(joins)
    merging: dict[str, list[str]] = {}
    for path in selected:
        for one in joins[path]:
            members = merging.setdefault(one.group, [])
            if path not in members:
                members.append(path)
    order = divisions(selected, joins)
    held = holders(order, merging, placers, joins)
    nested: dict[Division, list[Division]] = {}
    for division, holder in held.items():
        nested.setdefault(holder, []).append(division)
    built: dict[Division, Group] = {}
    authored = None if composing is None else composing.get((), {})
    conversions = {path: source.conversion for path, source in read.items()}
    with assembling(chains):
        for division in order:
            path, grouped = division
            if grouped:
                continue
            tokens = parsed[path]
            built[division] = group(
                path,
                tokens,
                lines(read[path].text),
                defined[path],
                selection(path, tokens, selected[path], entries),
                assigned,
                declarations,
                path == parent,
                dispatching,
                read[path].first_line,
                substitution,
                authored,
                conversions=conversions,
                folder=folder,
            )
        for named, paths in merging.items():
            depth = inforce[named]
            built[(named, True)] = merged(
                named,
                depth,
                [
                    prepared(
                        path,
                        parsed[path],
                        lines(read[path].text),
                        defined[path],
                        selection(path, parsed[path], selected[path], entries),
                        assigned,
                        depth,
                        declarations,
                        path == parent,
                        dispatching,
                        read[path].first_line,
                        substitution,
                        authored,
                        conversions=conversions,
                        folder=folder,
                    )
                    for path in paths
                ],
                parent,
                level((named, True), held),
            )
        folders: dict[str, list[str]] = {}
        for path in selected:
            if preambled(
                path, parsed[path], selected[path], bool(joins[path]), entries
            ):
                folders.setdefault(posixpath.dirname(path), []).append(path)
        preamble_divisions = []
        for paths in folders.values():
            built_preamble = preamble_group(
                paths,
                parsed,
                read,
                defined,
                {
                    path: selection(path, parsed[path], selected[path], entries)
                    for path in paths
                },
                assigned,
                declarations,
                substitution,
                conversions=conversions,
                dispatching=dispatching,
            )
            if built_preamble is not None:
                preamble_divisions.append(built_preamble)
        return compositions(
            [
                one
                for division in order
                if division not in held
                for one in composed(division, built, nested)
            ]
            + preamble_divisions,
            parsed,
            read,
            defined,
            limits,
            assigned,
            dispatching,
            declarations,
            substitution,
            composing,
            copies,
            within,
            folder,
            data,
        )


@contextmanager
def assembling(chains: Mapping[str, Sequence[str]]) -> Iterator[None]:
    """Translate construction refusals into located input failures.

    `bundle.Overflow` and `bundle.Unplaced` identify file-group faults;
    `composition`'s exception types identify contribution faults.
    `chains` supplies each source's inclusion route. A composition
    fault names its directive and extends that route; a cycle carries
    earlier directives as related locations. `crossing` renders output
    budget crossings.
    """
    try:
        yield
    except Overflow as beyond:
        raise input_failure(
            f"{beyond.path!r} emits the heading {beyond.heading!r} at level "
            f"{beyond.level}, which is beyond H{MAX_LEVEL}",
            code=HEADING_DEPTH_OVERFLOW,
            remedy="raise the heading in the source, or select a section of it",
            reference=beyond.path,
            source=beyond.path,
            chain=chains.get(beyond.path, ()),
        ) from beyond
    except Parentless as parentless:
        raise input_failure(
            f"the directive {parentless.destination!r} in {parentless.path!r} "
            f"names a section no heading stands above, so its contribution "
            f"has no parent to name",
            code=UNSUPPORTED_CONSTRUCT,
            remedy="name a section that stands beneath a heading of its document, "
            "or write the link without the composition mark",
            reference=parentless.destination,
            source=location(parentless.path, parentless.line),
            chain=(*chains.get(parentless.path, ()), parentless.destination),
        ) from parentless
    except Overflowing as beyond:
        raise input_failure(
            f"the {beyond.kind} {beyond.destination!r} in {beyond.path!r} "
            f"composes the heading {beyond.heading!r} at level {beyond.level}, "
            f"which is beyond H{MAX_LEVEL}",
            code=HEADING_DEPTH_OVERFLOW,
            remedy="write the dispatch in a shallower section"
            if beyond.kind == "dispatch"
            else "write the directive in a shallower section, or name a "
            "shallower section of its target",
            reference=beyond.destination,
            source=location(beyond.path, beyond.line),
            chain=(*chains.get(beyond.path, ()), beyond.destination),
        ) from beyond
    except Cycling as cycling:
        first, closing = cycling.chain[0], cycling.chain[-1]
        sections = tuple(identity(each.target) for each in cycling.chain)
        briefing = first.kind == "dispatch"
        raise Failure(
            INPUT_FAILURE,
            Diagnostic(
                ERROR,
                f"the directive {closing.written!r} in {closing.at[0]!r} composes "
                f"{sections[-1]!r}, which holds a directive on the chain of "
                f"compositions that placed it, so the composition would not end"
                if not briefing
                else f"the brief the dispatch {first.written!r} in {first.at[0]!r} "
                f"carries composes {sections[-1]!r}, which holds that dispatch, so "
                f"the brief would be lifted inside itself without end",
                code=DISPATCH_CYCLE if briefing else UNSUPPORTED_CONSTRUCT,
                reference=closing.written,
                source=location(closing.at[0], closing.line),
                chain=(*chains.get(first.at[0], ()), *sections),
                remedy="remove the directive from the brief, or dispatch its target "
                "without a brief"
                if briefing
                else "remove a directive from the chain, or write one without the "
                "composition mark",
                location=Location(closing.at[0], closing.line or 1, 1),
                related=tuple(
                    RelatedLocation(
                        each.at[0],
                        each.line or 1,
                        1,
                        f"{each.kind} carrying {identity(each.target)!r}"
                        if each.kind == "dispatch"
                        else f"composes {identity(each.target)!r}",
                    )
                    for each in cycling.chain[:-1]
                )
                or None,
            ),
        ) from cycling
    except Crossed as crossed:
        raise crossing(crossed) from crossed
    except Colliding as colliding:
        raise input_failure(
            f"the directive {colliding.destination!r} in {colliding.path!r} "
            f"places the section {colliding.title!r} beneath its scope, whose "
            f"authored heading {colliding.title!r} at {colliding.authored} names it "
            f"already",
            code=HEADING_COLLISION,
            remedy="retitle the authored heading, or write the directive in "
            "another section",
            reference=colliding.destination,
            source=location(colliding.path, colliding.line),
            chain=(*chains.get(colliding.path, ()), colliding.destination),
        ) from colliding
    except Unplaced as unplaced:
        kind = "directive" if unplaced.composing else "dispatch"
        why = (
            "is no section a destination section can stand beneath"
            if unplaced.composing
            else "is emitted as text alone, so the bundle has no link to publish"
        )
        raise input_failure(
            f"the {kind} {unplaced.opening!r} in {unplaced.path!r} names "
            f"{unplaced.destination!r}, and the heading that carries it {why}",
            code=UNSUPPORTED_CONSTRUCT,
            remedy=f"write the {kind} in the body beneath the heading",
            reference=unplaced.destination,
            source=location(unplaced.path, unplaced.line),
            chain=chains.get(unplaced.path, ()),
        ) from unplaced


def destination_map(
    groups: Sequence[Group], assigned: Sequence[str]
) -> dict[tuple[str, str | None], str]:
    """The first destination assigned to each emitted target identity.

    Each group's recorded heading targets are paired with their
    `assigned` fragments. `source.fragments` owns fragment allocation;
    the group's builders own the targets their headings answer.
    """
    found: dict[tuple[str, str | None], str] = {}
    at = 0
    for one in groups:
        for offset, targets in enumerate(one.targets):
            for target in targets:
                found.setdefault(target, assigned[at + offset])
        at += len(one.headings)
    return found


def emitted_regions(
    groups: Sequence[Group], parsed: Mapping[str, SourceTokens]
) -> Iterator[tuple[Range, Token]]:
    """Each source region the published groups carry, in first-emitted order.

    A region is yielded once for each selection its links are read under:
    a group's, and each tag selection of the composed copies carrying it.
    """
    seen: set[tuple[str, tuple[int, int], frozenset[str] | None]] = set()
    for one in groups:
        for part in one.record.ranges:
            key = (part.path, part.lines, part.selecting)
            if key not in seen:
                seen.add(key)
                yield part, region_of(parsed[part.path], part)


def located_reference(
    failure: Failure, found: Reference, *, report_target: bool = True
) -> Failure:
    """Attach the authored occurrence and effective destination to a refusal."""
    diagnostic = failure.diagnostic
    at = None if found.origin is None else located(found.origin)
    related = diagnostic.related or ()
    if at is not None and diagnostic.location not in (None, at):
        related += (RelatedLocation(at.file, at.line, at.column, "authored reference"),)
    return type(failure)(
        failure.status,
        replace(
            diagnostic,
            reference=found.original,
            resolved=diagnostic.resolved
            or (identity(found) if report_target else None),
            source=found.origin,
            location=diagnostic.location or at,
            related=related or None,
            chain=found.chain or None,
        ),
    )


def settled_markdown(
    root: Path,
    found: Reference,
    use: Use,
    parsed: dict[str, SourceTokens],
    captured: dict[str, Capture],
    limits: Limits,
) -> None:
    """Validate an effective Markdown walk and its declaring section, if any."""
    try:
        answer = probe(root, found, limits)
        if answer is Probed.ABSENT:
            if operators(use.opening):
                raise missing_operator(use, found)
            raise input_failure(
                f"the reference {found.original!r} names no document",
                code=TARGET_NOT_FOUND,
                remedy="name a document that exists",
            )
        verify_cached(root, found, captured)
        if answer is not Probed.DECLARING or found.fragment is None:
            return
        if found.path not in parsed:
            parsed[found.path] = checked_section_source(root, found, captured, limits)
        if withholding(use.opening):
            confirm(parsed[found.path], replace(found, composes=directive(use.opening)))
        else:
            selection(found.path, parsed[found.path], (found,), ())
    except Failure as failure:
        raise located_reference(
            failure, found, report_target=found.redirected or not operators(use.opening)
        ) from failure


def checked_section_source(
    root: Path, found: Reference, captured: dict[str, Capture], limits: Limits
) -> SourceTokens:
    """Index a declaring preamble target without adding it to the bundle closure."""
    try:
        limits.hold(FILES, len(captured) + 1)
        opened = read_document(
            root, found, limits, sum(one.size for one in captured.values())
        )
        tokenized, _, depth = parsed_document(
            found.path, opened.source.text, limits.of(NESTING)
        )
        limits.hold(NESTING, depth)
    except Crossed as crossed:
        raise unindexable(crossed, found.path, found.chain) from crossed
    except Suppressed as suppressed:
        raise declined(
            suppressed, found.path, opened.source, found.chain
        ) from suppressed
    captured[found.path] = opened.capture
    return tokenized


def allowed_data(
    conversion: Conversion, tags: Iterable[frozenset[str]], scope: str
) -> set[str]:
    """The structured files declared at `scope` by this preset selection."""
    presets = [conversion.default]
    for each in tags:
        presets.extend(matching_presets(conversion, each))
    return {
        file.path
        for preset in presets
        if preset.data is not None and preset.data.scope == scope
        for file in preset.data.files
    }


def read_data_link(
    selectors: DataSelections,
    requested: DataTarget,
    substitution: Substitution,
    eligible: Collection[str],
    limits: Limits,
    captured: dict[str, Capture],
) -> DataContribution:
    """Check both names and read the winning source at its authored reference."""
    found = requested.reference
    origin = found.origin
    assert origin is not None
    try:
        target, receipt = effective_data(requested, substitution)
        found = target.reference
        original = requested.reference.path
        if original not in eligible:
            raise usage_failure(
                f"the file {original!r} is outside the selected data declarations"
            )
        if found.path not in eligible:
            raise usage_failure(
                f"the substitute file {found.path!r} is outside the selected "
                "data declarations"
            )
        with reading(found):
            selected = selectors(target, limits, captured)
    except NonData as error:
        raise located_reference(usage_failure(str(error)), error.found) from error
    except InvalidStructured as invalid:
        diagnostic = invalid.diagnostic
        failure = Failure(
            USAGE_FAILURE if diagnostic.code == INVALID_USAGE else INPUT_FAILURE,
            diagnostic,
        )
        raise located_reference(failure, found) from invalid
    except Unresolvable as error:
        failure = input_failure(str(error), TARGET_NOT_FOUND)
        raise located_reference(failure, found) from error
    except Changed as error:
        raise located_reference(
            changed(found.path, str(error), found.chain), found
        ) from error
    except Crossed as crossed:
        raise located_reference(crossing(crossed), found) from crossed
    except Failure as failure:
        raise located_reference(failure, found) from failure
    return DataContribution(target, requested, located(origin), selected, receipt)


def settled_regions(
    groups: Sequence[Group],
    parsed: Mapping[str, SourceTokens],
    selected: Mapping[str, Sequence[Reference]],
    contributing_sources: Mapping[str, Sequence[Reference]],
) -> Iterator[tuple[Range, Token, bool]]:
    """Yield each carried range and each selected heading represented by other text.

    Group and file headings can stand in for an authored heading, and
    compositions and briefs carry their opening headings as text. Their
    selected links still require validation. The boolean records whether
    the authored content has a live publishing position.
    """
    carried: set[tuple[str, tuple[int, int]]] = set()
    for held in groups:
        for part in held.record.ranges:
            if part.selecting is None:
                carried.add((part.path, part.lines))
            yield part, region_of(parsed[part.path], part), True
        if held.record.preamble:
            for heading in held.record.headings:
                if (
                    not isinstance(heading, Generated)
                    or heading.kind != PREAMBLE_HEADING
                ):
                    continue
                for path, _ in heading.answers:
                    token = absorbed(parsed[path], PurePosixPath(path).stem)
                    if token is None or token.map is None:
                        continue
                    start, end = token.map
                    key = path, (start, end)
                    if key not in carried:
                        carried.add(key)
                        yield Preamble(path, (start, end), ()), token, False
    for path, references in selected.items():
        chosen = selection(path, parsed[path], references, ())
        assert chosen is not None
        for token in chosen.regions:
            if token.type != HEADING_OPEN or token.map is None:
                continue
            start, end = token.map
            if (path, (start, end)) not in carried:
                yield Range(path, (start, end), ()), token, False
    for path, references in contributing_sources.items():
        indexed: set[tuple[str, frozenset[str]]] = set()
        for one in references:
            fragment = one.fragment
            if not one.composes or one.defers or fragment is None:
                continue
            selected_copy = fragment, one.tags
            if selected_copy in indexed:
                continue
            indexed.add(selected_copy)
            copy_regions = rooted(parsed[path], one, fragment)
            if not copy_regions:
                continue
            token = copy_regions[0]
            if token.map is None:
                continue
            start, end = token.map
            yield Range(path, (start, end), (), selecting=one.tags), token, False


def settled_links(
    root: Path,
    groups: Sequence[Group],
    read: Mapping[str, Source],
    parsed: Mapping[str, SourceTokens],
    defined: Mapping[str, Mapping[str, Definition]],
    captured: dict[str, Capture],
    selected: Mapping[str, Sequence[Reference]],
    contributing_sources: Mapping[str, Sequence[Reference]],
    declarations: Declarations,
    substitution: Substitution,
    selectors: DataSelections,
    limits: Limits,
    run_files: frozenset[str],
    charged_targets: set[tuple[str, str | None]],
    charged_links: set[int],
) -> tuple[DataContribution, ...]:
    """Validate selected references and account for their remaining budget costs."""
    chosen = {
        path: tuple(one.tags for one in references)
        for path, references in selected.items()
    }
    eligible: dict[tuple[str, frozenset[str] | None], set[str]] = {}
    contributions = []
    nearest: dict[tuple[str, str | None], tuple[int, Reference]] = {}
    routes: dict[tuple[str, frozenset[str] | None], dict[int, tuple[str, ...]]] = {}
    preamble_routes: dict[str, tuple[str, ...]] = {}
    indexed = dict(parsed)
    physical: dict[str, list[str]] = {}
    sites: dict[int, tuple[tuple[int, int], ...]] = {}

    def selecting_route(part: Range, region: Token) -> tuple[str, ...]:
        path = part.path
        scope = (path, part.selecting)
        if isinstance(part, Preamble):
            if path not in preamble_routes:
                preamble_routes[path] = min(
                    (
                        one.chain
                        for one in selected[path]
                        if pair(read[path].conversion, one.tags) is not None
                    ),
                    key=len,
                )
            return preamble_routes[path]
        if scope not in routes:
            references = (
                selected[path]
                if part.selecting is None
                else [
                    one
                    for one in contributing_sources[path]
                    if one.composes and one.tags == part.selecting
                ]
            )
            routes[scope] = selection_routes(parsed[path], references)
        return routes[scope][id(region)]

    for part, region, live in settled_regions(
        groups, parsed, selected, contributing_sources
    ):
        path = part.path
        source = read[path]
        tokens = parsed[path]
        scope = (path, part.selecting)
        mapping = substitution.composed(path, part.selecting)
        markdown = mapping.unrecorded()
        positions = (
            at if live else None for at in reference_positions(path, tokens, region)
        )
        for ordinal, (use, position) in enumerate(
            zip(uses(tokens, (region,)), positions, strict=True)
        ):
            route = selecting_route(part, region)
            origin = location(path, source.line(use.line))
            if id(use) not in charged_links:
                charged_links.add(id(use))
                try:
                    limits.hold(LINKS, len(charged_links))
                except Crossed as crossed:
                    refused = Reference(
                        use.destination,
                        components(use.destination).path,
                        origin=origin,
                        chain=(*route, use.destination),
                    )
                    raise located_reference(crossing(crossed), refused) from crossed
            if use.resource:
                continue
            try:
                structured = data_target(path, use.destination)
            except Unresolvable as error:
                failure = usage_failure(str(error))
                refused = Reference(
                    use.destination,
                    components(use.destination).path,
                    origin=origin,
                    chain=(*route, use.destination),
                )
                raise located_reference(failure, refused) from error
            if structured is not None:
                found = structured.reference
                structured = replace(
                    structured,
                    reference=replace(
                        found, origin=origin, chain=(*route, identity(found))
                    ),
                )
                marks = operators(use.opening)
                if marks and marks != (INLINE_MARK,):
                    raise refused_data_operator(use, found, origin, route)
                placing: Placing = ()
                if marks:
                    if position is None or isinstance(part, Preamble):
                        failure = input_failure(
                            f"the data directive {use.name!r} has no section "
                            "in which to place its selected value",
                            UNSUPPORTED_CONSTRUCT,
                        )
                        raise located_reference(failure, structured.reference)
                    placing = (*part.placing, position)
                if scope not in eligible:
                    tags = (
                        chosen.get(path, ())
                        if part.selecting is None
                        else (part.selecting,)
                    )
                    eligible[scope] = (
                        allowed_data(source.conversion, tags, "document") | run_files
                    )
                contribution = read_data_link(
                    selectors,
                    structured,
                    mapping.writing(path),
                    eligible[scope],
                    limits,
                    captured,
                )
                key = id(region)
                if key not in sites:
                    if path not in physical:
                        physical[path] = lines(source.text)
                    sites[key] = tuple(
                        authored_positions(
                            physical[path], tokens, region, defined[path]
                        )
                    )
                line, column = sites[key][ordinal]
                contributions.append(
                    replace(
                        contribution,
                        location=Location(path, line + source.first_line, column),
                        placing=placing,
                        callers=part.placing,
                    )
                )
                if not placing:
                    declarations.data[(*scope, use.destination)] = contribution.key
                depth = len(route)
                previous = nearest.get(contribution.key)
                if previous is None or depth < previous[0]:
                    nearest[contribution.key] = (depth, contribution.target.reference)
                charged_targets.add(contribution.key)
                try:
                    limits.hold(TARGETS, len(charged_targets))
                except Crossed as crossed:
                    raise located_reference(
                        crossing(crossed), contribution.target.reference
                    ) from crossed
                continue
            try:
                found = inside(path, use.destination, markdown, origin, tags=use.tags)
            except OutsideRoot:
                continue
            except Malformed as error:
                if not is_markdown(components(use.destination).path):
                    continue
                failure = input_failure(str(error), TARGET_NOT_FOUND)
                refused = Reference(
                    use.destination,
                    components(use.destination).path,
                    origin=origin,
                    chain=(*route, use.destination),
                )
                raise located_reference(failure, refused) from error
            if found.external or not is_markdown(found.path):
                continue
            found = replace(found, origin=origin, chain=(*route, identity(found)))
            settled_markdown(root, found, use, indexed, captured, limits)
    for depth, reference in nearest.values():
        try:
            limits.hold(EXPANSION_DEPTH, depth)
        except Crossed as crossed:
            raise located_reference(crossing(crossed), reference) from crossed
    return tuple(contributions)


def data_overlap(conflict: DataOverlap) -> Failure:
    """Locate the two authored sites of a structured selection conflict."""
    other, selected = conflict.other, conflict.selected
    requested = identity(selected.requested.reference)
    effective = identity(selected.target.reference)
    enclosing = identity(other.requested.reference)
    supplied = identity(other.target.reference)
    named = (
        repr(requested)
        if requested == effective
        else f"{requested!r} via {effective!r}"
    )
    previous = (
        repr(enclosing) if enclosing == supplied else f"{enclosing!r} via {supplied!r}"
    )
    at = other.location
    where = selected.location
    found = selected.target.reference
    return Failure(
        USAGE_FAILURE,
        Diagnostic(
            ERROR,
            f"the selection {named} conflicts with the selection {previous} "
            f"because {conflict}",
            INVALID_USAGE,
            reference=found.original,
            resolved=effective,
            source=location(where.file, where.line),
            location=where,
            chain=found.chain or None,
            remedy="make overlapping selections agree in this bundle",
            related=(
                RelatedLocation(
                    at.file,
                    at.line,
                    at.column,
                    f"overlapping selection {previous}",
                ),
            ),
        ),
    )


def protected_headings(
    groups: Sequence[Group],
    read: Mapping[str, Source],
    parsed: Mapping[str, SourceTokens],
    entries: Collection[Reference],
    chains: Mapping[str, Sequence[str]],
    declarations: Declarations,
    substitution: Substitution,
) -> set[int]:
    """The first destination headings used by entries and included references.

    A source target resolves to its first recorded destination, as
    `destination_map` states. A composition addresses its own contribution
    rather than a source group's heading. Its contribution and the
    dispatch headings are retained by `pruning.prune` independently.
    """
    requested = {(entry.path, entry.fragment) for entry in entries}
    for part, region in emitted_regions(groups, parsed):
        requested.update(
            (found.path, found.fragment)
            for found in required(
                part.path,
                read[part.path],
                parsed[part.path],
                Selection((region,)),
                chains.get(part.path, ()),
                declarations,
                substitution.composed(part.path, part.selecting),
            )
            if not found.composes
        )
    owners: dict[tuple[str, str | None], int] = {}
    for grouped in groups:
        for heading in grouped.record.headings:
            for target in heading.answers:
                owners.setdefault(target, id(heading))
    return {owners[target] for target in requested if target in owners}


def compose(
    root: Path,
    read: dict[str, Source],
    parsed: dict[str, SourceTokens],
    defined: dict[str, dict[str, Definition]],
    captured: dict[str, Capture],
    entries: Collection[Reference],
    found: Sequence[Reference],
    limits: Limits,
    selectors: DataSelections,
    bundle_file: Callable[[Reference], str],
    run_files: frozenset[str],
    charged_targets: set[tuple[str, str | None]],
    charged_links: set[int],
    declarations: Declarations = DECLARING,
    substitution: Substitution = UNSUBSTITUTED,
    folder: BundleFolder = WORKING_FOLDER,
) -> tuple[
    str,
    list[Diagnostic],
    list[tuple[Link, Hop]],
    list[Diagnostic],
    tuple[Group, ...],
    tuple[Deferral, ...],
    tuple[DataContribution, ...],
]:
    """The validated bundle, warnings, published dispatches, groups and deferrals.

    `placement` orders sources and `assembled` builds their groups.
    Construction runs twice: the first pass discovers emitted headings,
    then `source.fragments` and `destination_map` provide the map used
    for the final rewrite. `dispatch.subsections` and `bundle.opened`
    run in both passes so the map includes generated headings, and
    `pruning.prune` follows `dispatch.subsections` in each pass, with
    `protected_headings` naming the headings it keeps.

    `composition.contributions` and `composition.owned` provide the
    contribution maps; `dispatch.anchors` supplies dispatch destinations.
    `candidate.validate` checks the final result, with `unsafe`
    translating boundary refusals to input failures. Dispatch placement
    and heading collisions use `dispatch`'s located refusals.

    Published dispatches and self-composition warnings are read from
    `emitted_regions`, using `dispatched_links` and `composing_itself`:
    each written link once for each target it reaches, with its hop.
    `coincident` supplies heading warnings. `folder`
    is the publication context passed to the builders. The groups are
    the ones the bundle text is assembled from, with their provenance,
    and `published_deferrals` reads the deferrals they publish.
    """
    contributing_sources = contributing(found)
    chains = reaching(contributing_sources)
    selected, placers = placement(
        read, parsed, found, entries, declarations, substitution
    )
    joins = joined(read, parsed, selected, entries)
    copies: Held = {}
    try:
        built, contributed = assembled(
            read,
            parsed,
            defined,
            selected,
            entries,
            None,
            joins,
            placers,
            chains,
            limits,
            None,
            declarations,
            substitution,
            copies=copies,
            folder=folder,
        )
        briefs = Composing(
            parsed,
            read,
            defined,
            limits,
            declarations=declarations,
            substitution=substitution,
            held=copies,
            folder=folder,
        )
        with assembling(chains):
            headed, placed = subsections(
                built,
                parsed,
                read,
                bundle_file,
                briefs.brief,
                declarations,
                substitution,
            )
        contributed.update(briefs.placed)
        protected = protected_headings(
            headed, read, parsed, entries, chains, declarations, substitution
        )
        unpruned = headed
        headed, positions = prune(headed, parsed, protected)
    except Refused as refusal:
        raise Failure(INPUT_FAILURE, refusal.diagnostic) from refusal
    # `bundle.opened` adds a heading after dispatch positions are recorded.
    placed = {
        key: {
            link: positions[at] + 1 if isinstance(at, int) else at
            for link, at in served.items()
        }
        for key, served in placed.items()
    }
    data = settled_links(
        root,
        unpruned,
        read,
        parsed,
        defined,
        captured,
        selected,
        contributing_sources,
        declarations,
        substitution,
        selectors,
        limits,
        run_files,
        charged_targets,
        charged_links,
    )
    try:
        check_data_overlaps(data)
    except DataOverlap as conflict:
        raise data_overlap(conflict) from conflict
    inline = {one.placing: one for one in data if one.placing}
    for placing, contribution in inline.items():
        if placing not in contributed:
            raise located_reference(
                input_failure(
                    "the data directive has no placement scope", UNSUPPORTED_CONSTRUCT
                ),
                contribution.target.reference,
            )
    try:
        literals = data_groups(data, limits)
    except Crossed as crossed:
        failure = crossing(crossed)
        raise BundleOutputFailure(failure.status, failure.diagnostic) from crossed
    headed = opened([*headed, *literals])
    assigned = fragments([heading for one in headed for heading in one.headings])
    targets = destination_map(headed, assigned)
    dispatching = anchors(placed, assigned)
    composing = contributions(contributed, headed, assigned)
    within = owned(copies, headed, assigned)
    built, _ = assembled(
        read,
        parsed,
        defined,
        selected,
        entries,
        targets,
        joins,
        placers,
        chains,
        limits,
        dispatching,
        declarations,
        substitution,
        composing,
        within=within,
        folder=folder,
        data=inline,
    )
    briefs = Composing(
        parsed,
        read,
        defined,
        limits,
        targets,
        dispatching,
        declarations,
        substitution,
        composing,
        within=within,
        folder=folder,
        data=inline,
    )
    with assembling(chains):
        groups, _ = subsections(
            built,
            parsed,
            read,
            bundle_file,
            briefs.brief,
            declarations,
            substitution,
        )
    protected = protected_headings(
        groups, read, parsed, entries, chains, declarations, substitution
    )
    groups, _positions = prune(groups, parsed, protected)
    groups = opened([*groups, *literals])
    bundled = assemble(groups)
    try:
        validate(
            bundled,
            groups,
            assigned,
            targets,
            read,
            parsed,
            limits.of(NESTING),
            dispatching,
            declarations,
            substitution,
            composing,
            bundle_file=bundle_file,
            within=within,
            folder=folder,
            inline_data={placing: one.key for placing, one in inline.items()},
            reusable_data={one.key for one in data if not one.placing},
        )
    except Unsafe as boundary:
        reached = chains.get(boundary.path or "", ())
        raise unsafe(boundary, reached) from boundary
    links: dict[tuple[Located, Served], tuple[Link, Hop]] = {}
    itself: dict[tuple[Location | None, str | None], Diagnostic] = {}
    for part, region in emitted_regions(groups, parsed):
        path = part.path
        chosen = Selection((region,))
        chain = chains.get(path, ())
        reading = substitution.composed(path, part.selecting)
        for link in dispatched_links(
            path, read[path], parsed[path], chosen, chain, declarations, reading
        ):
            links.setdefault((link.at, link.served), (link, hop_of(link, path, chain)))
        for warning in composing_itself(
            path, read[path], parsed[path], chosen, chain, reading
        ):
            itself.setdefault((warning.location, warning.reference), warning)
    return (
        bundled,
        coincident(groups, selected, joins, read, parsed, declarations, substitution),
        list(links.values()),
        list(itself.values()),
        tuple(groups),
        published_deferrals(groups, read, parsed, declarations, substitution, folder),
        data,
    )


def resource(destination: str, embedded: bool) -> bool:
    """Whether a destination requires the resource-portability warning.

    An absent path, scheme, authority or drive letter excludes a use.
    Other uses qualify when embedded or when `profile.is_markdown`
    rejects their suffix. `closure.components` owns splitting and
    `source.external` owns scheme and authority detection.
    """
    written = components(destination).path
    if not written or external(written) or DRIVE.match(written) is not None:
        return False
    return embedded or not is_markdown(written)


def resourced(bundled: str, budget: int) -> bool:
    """Whether the emitted bundle contains a resource use.

    `profile.parse` and `source.uses` read the emitted text; `resource`
    owns classification. Diagram occurrences follow `source.Click`.
    """
    tokens = parse(bundled, budget)
    return any(
        resource(use.destination, use.resource)
        for use in uses(tokens, tuple(regions(tokens)))
    )


def substituted(
    mapping: Substitution,
    quiet: Collection[tuple[str, tuple[str, str | None], str]],
) -> list[Diagnostic]:
    """One warning for each stub's `subst` pair a reference named.

    `closure.Redirects.record` owns occurrence recording and deduplication.
    The warning names the recorded link as
    `location` where the reference stands in a source, the destination
    the author wrote as `source`, and the substitute's identity as
    `resolved`; its message states the identity the reference would have
    resolved to, which is what tells two keys naming one stand-in apart.
    A quiet pair, as `routes` names one, is the route its author
    declared, so a reference using it raises nothing.
    """
    return [
        Diagnostic(
            WARNING,
            f"the reference {one.source!r} is redirected to the substitute "
            f"{one.resolved!r}, where it would have resolved to {one.would!r}",
            code=SUBST_USED,
            source=one.source,
            resolved=one.resolved,
            location=None if one.origin is None else located(one.origin),
        )
        for one in mapping.redirects.targets()
        if one.layer != "configuration" and (*one.pair, one.declared) not in quiet
    ]


def located(origin: str) -> Location:
    """One diagnostic location from the source position a reference carries.

    A position is written as its document and the line it stands on, and
    a reference reached by a link is always on one; the document alone
    is the whole of the position where no line is known.
    """
    document, marked, line = origin.rpartition(":")
    if not marked or not DECIMAL.match(line):
        return Location(origin, 1, 1)
    return Location(document, int(line), 1)


def publish(text: str, stream: IO[str]) -> None:
    """Write one response to standard output, or report that it was refused."""
    try:
        stream.write(text)
        stream.flush()
    except OSError as refused:
        raise refused_output(stream, refused) from refused


def publish_encoded(text: str, stream: IO[str]) -> None:
    """Write one response to standard output as its UTF-8 bytes.

    A stream over a binary buffer takes the bytes whatever its own
    encoding and newline translation, so the response is the same bytes
    a file holding it carries. A stream without one takes the text.
    """
    buffer = getattr(stream, "buffer", None)
    if buffer is None:
        publish(text, stream)
        return
    try:
        stream.flush()
        buffer.write(text.encode(ENCODING))
        buffer.flush()
    except OSError as refused:
        raise refused_output(stream, refused) from refused


def refused_output(stream: IO[str], refused: OSError) -> Failure:
    """Standard output refusing a response, as a publication failure.

    The refusing stream is replaced by the null device, so the run's
    exit does not write to it again.
    """
    if stream is sys.stdout:
        sys.stdout = open(os.devnull, "w")
    return Failure(
        PUBLICATION_FAILURE,
        Diagnostic(
            ERROR,
            f"standard output refused the response: {refused}",
            code=PUBLICATION_FAILED,
        ),
    )


@dataclass(frozen=True)
class Bundle:
    """A publication unit's `text`, file `name`, `warnings` and source `selection`."""

    text: str
    name: str
    warnings: Sequence[Diagnostic]
    selection: str


def hold_bundle_sizes(texts: Iterable[str], limits: Limits) -> None:
    """Apply the output-byte ceiling to each complete rendered bundle."""
    for text in texts:
        try:
            limits.hold(OUTPUT_BYTES, len(text.encode(ENCODING)))
        except Crossed as crossed:
            failure = crossing(crossed)
            raise BundleOutputFailure(failure.status, failure.diagnostic) from crossed


def named_bundles(bundles: Iterable[Bundle]) -> dict[str, Bundle]:
    """Index the publication set by unique output file path."""
    named: dict[str, Bundle] = {}
    for one in bundles:
        earlier = named.setdefault(one.name, one)
        if earlier is not one:
            raise colliding(one.name, earlier.selection, one.selection)
    return named


def hold_bundle_parents(named: Mapping[str, Bundle]) -> None:
    """Require each output bundle's parent paths to be free for directories."""
    for one in named.values():
        for parent in Path(one.name).parents:
            if (parent_bundle := named.get(parent.as_posix())) is not None:
                raise colliding(
                    parent.as_posix(), parent_bundle.selection, one.selection
                )


def hold_bundle_lengths(bundles: Sequence[Bundle], folder: Path, longest: int) -> None:
    """Check each derived directory and filename against the filesystem limit."""
    for one, path_parts in [
        (bundles[0], (folder.name,)),
        *((one, Path(one.name).parts) for one in bundles),
    ]:
        for component in path_parts:
            if len(os.fsencode(component)) > longest:
                raise overlong(one, component, longest)


def publication(
    bundles: Sequence[Bundle],
    folder: Path,
    limits: Limits,
    reporter: Reporter,
    check: bool,
    retained: bool = False,
    notices: Sequence[Diagnostic] = (),
    beside: Sequence[tuple[str, str]] = (),
) -> None:
    """Validate the publication set, emit its warnings and optionally write it.

    Output byte limits, distinct bundle names and filesystem name
    lengths are checked before warnings or bundle writes. The parent
    folder is created where absent. `occupied` owns the run-path
    check, and `publish_folder` owns replacement of the set.

    Bundle warnings are emitted in bundle order, followed by `notices`.
    When `check` is true, validation and warnings complete without
    writing bundle files; otherwise the set, each `beside` file as its
    name and text, and the `retained` request are passed to
    `publish_folder`, so the folder that stands holds them all.
    """
    hold_bundle_sizes((one.text for one in bundles), limits)
    named = named_bundles(bundles)
    if not folder.parent.is_dir():
        try:
            folder.parent.mkdir(parents=True)
        except OSError as error:
            raise Failure(
                PUBLICATION_FAILURE,
                Diagnostic(
                    ERROR,
                    f"the output folder {str(folder.parent)!r} cannot be made, so "
                    f"the run's bundles cannot be written under it",
                    code=PUBLICATION_FAILED,
                    remedy="name a folder the run can create, or one already there",
                ),
            ) from error
    longest = os.pathconf(folder.parent, "PC_NAME_MAX")
    hold_bundle_lengths(bundles, folder, longest)
    hold_bundle_parents(named)
    held = occupied(folder)
    if held is not None:
        raise occupied_failure(folder, held)
    for one in bundles:
        for warning in one.warnings:
            reporter.emit(warning)
    for notice in notices:
        reporter.emit(notice)
    if not check:
        publish_folder(
            [*((one.name, one.text) for one in bundles), *beside],
            folder,
            reporter,
            retained,
        )


def occupied(folder: Path) -> str | None:
    """What stands at the run folder's path, where a run folder cannot be placed.

    A run folder is a folder or the link a run once placed there, so a
    symbolic link is replaced as the link it is and a folder is the
    earlier set. Anything else — a regular file, a device, a socket or a
    named pipe under the run's own `.bundles` name — is material the run
    never wrote and cannot replace without destroying bytes it never
    read, so it is refused rather than renamed aside.
    """
    if not (folder.exists() or folder.is_symlink()):
        return None
    if folder.is_symlink() or folder.is_dir():
        return None
    return "a file" if folder.is_file() else "neither a folder nor a link"


def occupied_failure(folder: Path, held: str) -> Failure:
    """One path standing where the run's folder belongs, as a refusal."""
    return Failure(
        PUBLICATION_FAILURE,
        Diagnostic(
            ERROR,
            f"the output path {str(folder)!r} holds {held}, which is neither the "
            f"run folder a run writes nor a link to one, so the bundles cannot "
            f"be published without removing it",
            code=PUBLICATION_FAILED,
            remedy="remove or rename what stands there, or name another output folder",
        ),
    )


def overlong(one: Bundle, name: str, longest: int) -> BundleOutputFailure:
    """A name the run derives for one selection that its filesystem refuses."""
    return BundleOutputFailure(
        PUBLICATION_FAILURE,
        Diagnostic(
            ERROR,
            f"the run derives the name {name!r} for {one.selection!r}, "
            f"{len(os.fsencode(name))} bytes, longer than the {longest} the "
            f"output folder's filesystem allows",
            code=PUBLICATION_FAILED,
            remedy="shorten the source's path so its derived name fits",
        ),
    )


def colliding(name: str, earlier: str, later: str) -> BundleOutputFailure:
    """Two bundles that require the same output path."""
    return BundleOutputFailure(
        PUBLICATION_FAILURE,
        Diagnostic(
            ERROR,
            f"the bundles of {earlier!r} and {later!r} both "
            f"require the output path {name!r}",
            code=PUBLICATION_FAILED,
            remedy="rename one of the two sources so their derived names differ",
        ),
    )


def sibling(folder: Path, role: str) -> Path:
    """A hidden path beside the run's folder that nothing else names.

    Its length is fixed, whatever the run folder's name, so any run
    folder the filesystem accepts can be staged beside.
    """
    return folder.with_name(f".pf.{role}.{uuid.uuid4().hex}")


def publish_folder(
    files: Sequence[tuple[str, str]], folder: Path, reporter: Reporter, retained: bool
) -> None:
    """Publish a staged bundle folder, preserving the earlier set on failure.

    Each file, a name and its text, is written into a fresh sibling
    folder. The existing run
    path is renamed aside, then the staged folder is renamed into
    place; a reader sees a complete set or, between renames, no path.
    Symbolic links are renamed and removed without following them.

    A failure before placement restores the earlier path and removes
    staging. An unrestorable earlier set remains where `unrestored`
    reports it. Failure to remove an earlier set after publication
    leaves the new set published and reports its location. `retained`
    keeps the earlier set, creating an empty one first where absent.
    `sibling` owns staging names; `run_folder` owns the run path.
    """
    staged = sibling(folder, "new")
    try:
        staged.mkdir()
    except OSError as refused:
        raise refusal(folder, refused) from refused
    try:
        for name, text in files:
            destination = staged / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            with destination.open("x", encoding=ENCODING, newline="") as file:
                file.write(text)
    except OSError as refused:
        shutil.rmtree(staged, ignore_errors=True)
        raise refusal(staged / name, refused) from refused
    if retained and not (folder.exists() or folder.is_symlink()):
        folder.mkdir()
    aside = None
    if folder.exists() or folder.is_symlink():
        aside = sibling(folder, "old")
        try:
            os.rename(folder, aside)
        except OSError as refused:
            shutil.rmtree(staged, ignore_errors=True)
            raise refusal(folder, refused) from refused
    try:
        os.rename(staged, folder)
    except OSError as refused:
        shutil.rmtree(staged, ignore_errors=True)
        if aside is not None:
            try:
                os.rename(aside, folder)
            except OSError as stranded:
                raise unrestored(folder, aside, stranded) from refused
        raise refusal(folder, refused) from refused
    if aside is None:
        return
    try:
        if retained:
            raise PermissionError(errno.EACCES, "the run was asked to refuse it")
        if aside.is_dir() and not aside.is_symlink():
            shutil.rmtree(aside)
        else:
            aside.unlink()
    except OSError as refused:
        reporter.emit(
            Diagnostic(
                WARNING,
                f"the run's bundles are published, and the earlier set moved "
                f"aside to {str(aside)!r} could not be removed: {refused}",
                code=EARLIER_SET_RETAINED,
                remedy=f"remove {str(aside)!r}",
            )
        )


def refusal(destination: Path, refused: OSError) -> Failure:
    """One output path that refused the run's bundles, as a publication failure."""
    return Failure(
        PUBLICATION_FAILURE,
        Diagnostic(
            ERROR,
            f"the output path {str(destination)!r} refused the bundle: {refused}",
            code=PUBLICATION_FAILED,
            remedy="name a folder the run can write",
        ),
    )


def unrestored(folder: Path, aside: Path, refused: OSError) -> Failure:
    """A refused swap whose earlier set could not be put back where it stood."""
    return Failure(
        PUBLICATION_FAILURE,
        Diagnostic(
            ERROR,
            f"the output path {str(folder)!r} refused the bundle, and the earlier "
            f"set moved aside to {str(aside)!r} could not be restored: {refused}",
            code=PUBLICATION_FAILED,
            remedy=f"rename {str(aside)!r} to {str(folder)!r}",
        ),
    )


def selection_name(selection: BundleSelection) -> str:
    """Path and fragment with sorted, individually URL-escaped preset names.

    A nonempty selection adds a hyphen and joins declaration spellings with
    plus signs. Escaping each name keeps separators and path characters literal.
    """
    name = str(Path(selection.path).with_suffix("")).replace(os.sep, "_")
    if selection.fragment is not None:
        name += "__" + selection.fragment
    if selection.presets:
        name += "-" + "+".join(
            quote(preset, safe="") for preset in sorted(selection.presets)
        )
    return name


def bundle_file(selection: BundleSelection) -> str:
    """The run-relative output path with the source's directories.

    An upward directory segment is written as literal %2E%2E to keep
    every published file inside the run folder. The basename follows
    `selection_name` for fragments and presets.
    """
    path = Path(selection.path)
    parents = ("%2E%2E" if part == ".." else part for part in path.parent.parts)
    name = selection_name(replace(selection, path=path.name)) + BUNDLE_SUFFIX
    return "/".join((*parents, name))


def output_folder(options: argparse.Namespace) -> Path:
    """The folder -o names, resolved; the working directory where it names none."""
    return Path(options.output or CURRENT_FOLDER).resolve()


def run_folder(output: Path, entry: BundleSelection) -> Path:
    """The run's output path, using its entry's `selection_name` and bundle suffix."""
    return output / (selection_name(entry) + RUN_FOLDER_SUFFIX)


@dataclass(frozen=True)
class Bundled:
    """One bundle and its run evidence.

    `text`, `name` and `selection` identify the bundle. `hops` maps
    effective selections to dispatch occurrences. `leading` and
    `trailing` hold warnings around the run's depth warning. `captured`
    holds source captures and `unselected` unused preset names. `pairs`
    and `copied` hold group and copy substitution pairs; `linked` holds
    authored target identities by source. `models` is the run's level
    map and `substitution` its reference mapping. `choices` holds its local
    `ChoiceScope` records. `run_pairs` retains entry-layer declaration evidence
    independently of each document and copy's governing pairs. `records`
    holds the provenance of each group the text is assembled from, `read`
    each source the bundle read under the run's level map, and `entry` the
    reference the bundle was built for, its tags resolved. `references`
    holds each document's references in `contributing` order, and
    `placed` the ones `included` places in its group. `dispatches` holds
    each dispatched link the bundle carries, once for each target it
    reaches, and `deferrals` each deferring link it publishes, both in
    emission order. `substitution` records the substitutions this bundle
    performed. `data` records the structured contributions this bundle emits,
    and `run_files` holds the entry's shared data permissions.
    """

    text: str
    name: str
    selection: BundleSelection
    hops: Mapping[BundleSelection, Hop]
    leading: Sequence[Diagnostic]
    trailing: Sequence[Diagnostic]
    captured: Mapping[str, Capture]
    unselected: Mapping[str, tuple[str, ...]]
    pairs: Mapping[str, Mapping[tuple[str, str | None], Governed]]
    copied: Mapping[
        tuple[str, frozenset[str]], Mapping[tuple[str, str | None], Governed]
    ]
    linked: Mapping[str, frozenset[tuple[str, str | None]]]
    models: tuple[tuple[str, str], ...] = ()
    substitution: Substitution = UNSUBSTITUTED
    choices: tuple[ChoiceScope, ...] = ()
    run_pairs: tuple[tuple[tuple[str, str | None], Governed], ...] = ()
    records: tuple[Record, ...] = ()
    read: Mapping[str, Source] = field(default_factory=dict)
    entry: Reference | None = None
    references: Mapping[str, tuple[Reference, ...]] = field(default_factory=dict)
    placed: Mapping[str, tuple[Reference, ...]] = field(default_factory=dict)
    dispatches: tuple[Dispatched, ...] = ()
    deferrals: tuple[Deferral, ...] = ()
    follows: tuple[Dispatched, ...] = ()
    data: tuple[DataContribution, ...] = ()
    run_files: frozenset[str] = frozenset()

    def mapping(self) -> Substitution:
        """The mapping the bundle's links resolved by, as `governed` makes it."""
        return governed(self.substitution, self.pairs, self.copied)

    def in_force(self) -> Iterator[tuple[str, tuple[str, str | None], Governed]]:
        """Each pair in force for a document, its group's then its copies', by path."""
        if self.substitution.entry is not None:
            for key, pair in self.run_pairs:
                for preset, declaration in pair.declarations:
                    yield (
                        self.substitution.entry,
                        key,
                        replace(pair, preset=preset, pair=declaration),
                    )
        held = [
            *(((path, 0, ()), pairs) for path, pairs in self.pairs.items()),
            *(
                ((path, 1, tuple(sorted(tags))), pairs)
                for (path, tags), pairs in self.copied.items()
            ),
        ]
        for (path, _kind, _tags), pairs in sorted(held, key=lambda one: one[0]):
            for key, pair in pairs.items():
                for preset, declaration in pair.declarations or (
                    (pair.preset, pair.pair),
                ):
                    yield path, key, replace(pair, preset=preset, pair=declaration)


def bundle_inputs(
    root: Path,
    requested: Sequence[Reference],
    limits: Limits,
    declarations: Declarations,
    substitution: Substitution,
    run: frozenset[str],
    models: tuple[tuple[str, str], ...] | None,
    captured_entry: tuple[str, Opened] | None,
    reads: Reads,
    *,
    entry_owned: bool,
    charged_targets: set[tuple[str, str | None]],
    charged_links: set[int],
) -> tuple[
    dict[str, Source],
    dict[str, SourceTokens],
    dict[str, dict[str, Definition]],
    dict[str, Capture],
    list[Reference],
    list[Hop],
    Substitution,
    tuple[tuple[str, str], ...],
    tuple[ChoiceScope, ...],
]:
    """Discover one bundle's inputs and validate its choices and dispatch models."""
    try:
        read, parsed, defined, captured, found, hops, _ = traverse(
            root,
            requested,
            limits,
            declarations,
            substitution,
            run,
            captured_entry=captured_entry,
            entry_owned=entry_owned,
            reads=reads,
            charged_targets=charged_targets,
            charged_links=charged_links,
        )
    except Crossed as crossed:
        raise crossing(crossed) from crossed
    requested = found[: len(requested)]
    substitution = staked(substitution, requested[0], read, parsed[requested[0].path])
    if models is None:
        models = entry_models(requested[0], read[requested[0].path].conversion)
    read = checked_models(hops, read, models)
    choices = resolved(read, parsed, contributing(found), requested, hops, substitution)
    return read, parsed, defined, captured, found, hops, substitution, models, choices


def bundle_one(
    root: Path,
    requested: Sequence[Reference],
    options: argparse.Namespace,
    reads: Reads,
    substitution: Substitution = UNSUBSTITUTED,
    run: frozenset[str] = frozenset(),
    entry: BundleSelection | None = None,
    models: tuple[tuple[str, str], ...] | None = None,
    *,
    captured_entry: tuple[str, Opened] | None = None,
    run_files: frozenset[str] = frozenset(),
) -> Bundled:
    """Build one selection from `bundle_inputs` and collect its evidence.

    `run` supplies run names, `entry` the selection naming the run folder,
    and `models` its level map. An absent entry uses this bundle's selection
    for `run_folder`. `compose` constructs its output.

    `closure.bundle_selection` identifies dispatched selections;
    `closure.alternatives_of` expands a picking dispatch. `unselected`,
    `governing`, `copies` and `linked` supply evidence for run warnings.
    `Substitution.bundled` records this bundle's substitutions apart from
    the run's record, which receives each of them too. `reads` holds the
    invocation's region reads and probe answers, which the bundle reads
    by and adds to; its declarations are its own, as on any bundle.
    """
    limits = budgets(options)
    declared_entries(requested, Declarations(partial(reads.probe, root, limits)))
    declarations = Declarations(partial(reads.discover, root, limits))
    charged_targets: set[tuple[str, str | None]] = set()
    charged_links: set[int] = set()
    read, parsed, defined, captured, found, _, substitution, models, choices = (
        bundle_inputs(
            root,
            requested,
            limits,
            declarations,
            substitution.bundled(),
            run,
            models,
            captured_entry,
            reads,
            entry_owned=entry is None,
            charged_targets=charged_targets,
            charged_links=charged_links,
        )
    )
    requested = found[: len(requested)]
    if entry is None:
        run_files = frozenset(
            file
            for one in requested
            for file in allowed_data(read[one.path].conversion, (one.tags,), "run")
        )
    selected = bundle_selection(requested[0], read[requested[0].path].conversion)
    name = bundle_file(selected)
    named = {name: selected}
    written = run_folder(output_folder(options), selected if entry is None else entry)
    folder = BundleFolder(root.as_posix(), (written / name).parent.as_posix())

    def dispatched_file(reference: Reference) -> str:
        effective = bundle_selection(
            reference, replace(read[reference.path].conversion, run_entry=False)
        )
        file = bundle_file(effective)
        earlier = named.setdefault(file, effective)
        if earlier != effective:
            raise colliding(file, selection_text(earlier), selection_text(effective))
        return file

    def dispatched_relative(reference: Reference) -> str:
        return posixpath.relpath(
            dispatched_file(reference), posixpath.dirname(name) or "."
        )

    reached = contributing(found)
    pairs = governing(read, parsed, reached, requested, substitution)
    copied = copies(read, reached)
    bundled, coinciding, carried, itself, composed, deferring, data = compose(
        root,
        read,
        parsed,
        defined,
        captured,
        requested,
        found,
        limits,
        reads.structured(root),
        dispatched_relative,
        run_files,
        charged_targets,
        charged_links,
        declarations,
        governed(substitution, pairs, copied),
        folder,
    )
    dispatching: dict[BundleSelection, Hop] = {}
    dispatched: set[BundleSelection] = set()
    own: list[Hop] = []
    sent: list[Dispatched] = []
    follows: list[Dispatched] = []
    for link, hop in carried:
        conversion = replace(read[hop.target.path].conversion, run_entry=False)
        targets = hop_targets(hop, conversion)
        rows = follows if link.follow else sent
        rows.append(Dispatched(link, tuple(dispatched_file(one) for one in targets)))
        for target in targets:
            selection = bundle_selection(target, conversion)
            dispatching.setdefault(selection, replace(hop, target=target))
            if hop.follow or selection in dispatched:
                continue
            dispatched.add(selection)
            if hop.own and (not own or own[-1] is not hop):
                own.append(hop)
    trailing: list[Diagnostic] = []
    if resourced(bundled, limits.of(NESTING)):
        trailing.append(
            Diagnostic(
                WARNING,
                "the bundle names at least one resource, which it carries as the "
                "text its source wrote, so a reader opening the bundle from "
                "another directory may not find it",
                code=RESOURCE_PORTABILITY,
            )
        )
    return Bundled(
        bundled,
        name,
        selected,
        dispatching,
        [
            *coinciding,
            *(selfward(hop) for hop in own),
            *itself,
        ],
        trailing,
        captured,
        unselected(read, parsed, reached, requested),
        pairs,
        copied,
        {
            path: linked(
                path,
                parsed[path],
                tuple(regions(parsed[path])),
                run_files
                | allowed_data(
                    read[path].conversion,
                    (one.tags for one in reached[path]),
                    "document",
                ),
            )
            for path in {
                *(
                    path
                    for path, held in pairs.items()
                    if any(one.routing for one in held.values())
                ),
                *(
                    path
                    for (path, _tags), held in copied.items()
                    if any(one.routing for one in held.values())
                ),
            }
        },
        models,
        substitution,
        choices,
        tuple(
            (key, one)
            for trial in (True, False)
            for key, one in entry_pairs(
                requested[0], read[requested[0].path].conversion, trial
            ).items()
        )
        if entry is None
        else (),
        tuple(one.record for one in composed),
        read,
        requested[0],
        {path: tuple(held) for path, held in reached.items()},
        {path: tuple(included(held, parsed, read)) for path, held in reached.items()},
        tuple(sent),
        deferring,
        tuple(follows),
        data,
        run_files,
    )


def linked(
    document: str,
    tokens: SourceTokens,
    selected: Sequence[Token],
    eligible: Collection[str],
) -> frozenset[tuple[str, str | None]]:
    """The document and section each link in the selected regions of one document names.

    An identity is the one the link was written to name, before any
    `subst` pair redirects it. Markdown and eligible data pointers carry
    identities.
    """
    identities = set()
    for use in uses(tokens, selected):
        if use.resource:
            continue
        try:
            structured = data_target(document, use.destination)
        except Unresolvable:
            continue
        found = (
            named(document, use.destination)
            if structured is None
            else structured.reference
            if structured.reference.path in eligible
            else None
        )
        if found is not None:
            identities.add((found.path, found.fragment))
    return frozenset(identities)


def names(
    identities: Collection[tuple[str, str | None]], key: tuple[str, str | None]
) -> bool:
    """Whether a link naming one of these identities names a `subst` key.

    A key carrying a section is named by a link to that section, and a
    key naming a whole document by a link to the document or any of
    its sections.
    """
    path, fragment = key
    return key in identities or (
        fragment is None and any(one == path for one, _ in identities)
    )


def unused_presets(bundles: Iterable[Bundled]) -> list[Diagnostic]:
    """One warning for each preset no reference of the run selected.

    A preset one bundle leaves unselected and another selects governed
    content the run published, so a preset is unused only where every
    bundle carrying its document left it unselected. The warning carries the document
    as `source` and no location, in path order and then in the order the
    document declares its presets.
    """
    left: dict[str, tuple[str, ...]] = {}
    for one in bundles:
        for path, names in one.unselected.items():
            earlier = left.get(path, names)
            left[path] = tuple(name for name in earlier if name in names)
    return [
        Diagnostic(
            WARNING,
            f"the preset {name!r} of {path!r} is selected by no reference the run "
            f"bundled, so it governs nothing",
            code=PRESET_UNUSED,
            source=path,
            remedy="name the preset in the reaching link's title, or drop the preset",
        )
        for path in sorted(left)
        for name in left[path]
    ]


def routes(
    bundles: Iterable[Bundled],
) -> set[tuple[str, tuple[str, str | None], str]]:
    """The routing pairs the run put in force, by document, key and substitute.

    A pair a stub holds for one document, key and substitute in any
    bundle of the run is no route there. It stands in only for the
    substitute it names, so a routing pair naming another substitute for
    the same key stays a route.
    """
    routing: set[tuple[str, tuple[str, str | None], str]] = set()
    standing: set[tuple[str, tuple[str, str | None], str]] = set()
    for one in bundles:
        for path, key, pair in one.in_force():
            named = (path, key, identity(pair.substitute))
            (routing if pair.routing else standing).add(named)
    return routing - standing


def unused_pairs(bundles: Iterable[Bundled], mapping: Substitution) -> list[Diagnostic]:
    """One warning for each `subst` pair in force that no reference used.

    A run pair is unused where no selected reference in the bundle set used
    that layer's declared substitute. Document-local routing is unused where
    no link its document writes names its key, including links outside selected
    content. `Redirects.served` supplies layer-specific use. Equal contributions
    retain each declaration. An imported pair is one declaration however
    many documents import it, used where any of them uses it, so it warns
    at most once. The warning carries the key as its author wrote it as
    `source`, names the declaring document and preset in its message, and
    carries no location: bundle by bundle, each bundle's documents by
    path, and each document's pairs in the order its presets are read.
    """
    held: dict[tuple[str, str, tuple[str, str | None]], Governed] = {}
    written: dict[str, frozenset[tuple[str, str | None]]] = {}
    for one in bundles:
        for path, identities in one.linked.items():
            written[path] = written.get(path, frozenset()) | identities
        for path, key, pair in one.in_force():
            held.setdefault((path, pair.preset, key), pair)
    declarations: dict[
        tuple[Location, tuple[str, str | None]], tuple[Governed, Origin]
    ] = {}
    used: set[tuple[Location, tuple[str, str | None]]] = set()
    for (path, _preset, key), serving in held.items():
        stating = [((origin.location, key), origin) for origin in serving.pair.origins]
        for declared, origin in stating:
            declarations.setdefault(declared, (serving, origin))
        local = serving.routing and serving.scope == "document"
        data = structured_path(serving.substitute.path)
        authored = (
            local
            and (data or not structured_path(key[0]))
            and names(written.get(path, frozenset()), key)
        )
        applied = (not local or data) and mapping.redirects.served(
            (path, key),
            serving.substitute,
            "document"
            if serving.scope == "document"
            else "configuration"
            if serving.routing
            else "trial",
        )
        if authored or applied:
            used.update(declared for declared, _origin in stating)
    return [
        Diagnostic(
            WARNING,
            f"the subst key {origin.setting!r} of "
            f"{'' if origin.imports else 'prosiform.'}{origin.preset} in "
            f"{origin.document!r} names "
            + (
                (
                    "no link a document importing it writes"
                    if origin.imports
                    else "no link its document writes"
                )
                if serving.routing and serving.scope == "document"
                else "no reference the run resolved where it is in force"
            )
            + ", so it substitutes nothing",
            code=SUBST_UNUSED,
            source=origin.setting,
            remedy=(
                "name an identity an importing document links, or drop the pair"
                if serving.scope == "document" and origin.imports
                else "name an identity the declaring document links, or drop the pair"
                if serving.scope == "document"
                else "reference the setting in selected content, or drop the pair"
            ),
        )
        for declared, (serving, origin) in declarations.items()
        if declared not in used
    ]


@lru_cache(maxsize=128)
def trial_links(
    path: str, text: str, budget: int
) -> frozenset[tuple[str, str | None]] | None:
    """Authored destinations, or None when a link can open independent discovery."""
    tokens, _, _ = parsed_document(path, text, budget)
    destinations: set[tuple[str, str | None]] = set()
    for use in uses(tokens, tuple(regions(tokens))):
        if deferred(use.opening) or picks(use.tags):
            return None
        try:
            target = inside(path, use.destination)
            if structured_path(target.path) and (target.fragment or "").startswith(
                SEPARATOR
            ):
                structured = (
                    None if use.resource else data_target(path, use.destination)
                )
                if structured is None:
                    continue
                target = structured.reference
        except Unresolvable:
            continue
        if not target.external:
            destinations.add((target.path, target.fragment))
    return frozenset(destinations)


@dataclass(frozen=True)
class TrialBundle:
    """A trial's rendered bundle and the inherited inputs that can affect it."""

    target: Reference
    bundle: Bundled
    links: frozenset[tuple[str, str | None]]
    levels: frozenset[str]

    @classmethod
    def hold(
        cls, target: Reference, bundle: Bundled, budget: int
    ) -> "TrialBundle | None":
        """Keep a trial when its inputs cover every route and model it can read."""
        links: set[tuple[str, str | None]] = set()
        for path, source in bundle.read.items():
            reached = trial_links(path, source.text, budget)
            if reached is None:
                return None
            links.update(reached)
        levels = frozenset(
            preset.level
            for source in bundle.read.values()
            for preset in source.conversion.presets
            if preset.level is not None
        )
        return cls(target, bundle, frozenset(links), levels)

    def accepts(
        self,
        target: Reference,
        substitution: Substitution,
        models: tuple[tuple[str, str], ...],
        run_files: frozenset[str],
    ) -> bool:
        """Whether this trial shares the target's routing, models and data files."""
        original = self.bundle.substitution
        if (
            target != self.target
            or substitution.entry != original.entry
            or run_files != self.bundle.run_files
        ):
            return False
        for old, new in (
            (original.stubs, substitution.stubs),
            (original.configuration, substitution.configuration),
        ):
            for key in old.keys() | new.keys():
                if not names(self.links, key):
                    continue
                earlier, later = old.get(key), new.get(key)
                if earlier != later:
                    return False
                if (
                    structured_path(key[0])
                    and earlier is not None
                    and later is not None
                    and earlier.substitution_origins != later.substitution_origins
                ):
                    return False
        return {key: value for key, value in models if key in self.levels} == {
            key: value for key, value in self.bundle.models if key in self.levels
        }


def dispatched_set(
    root: Path,
    entry: Bundled,
    single: Collection[BundleSelection],
    options: argparse.Namespace,
    reads: Reads,
    run: frozenset[str] = frozenset(),
    trial_bundles: dict[BundleSelection, TrialBundle] | None = None,
) -> dict[BundleSelection, Bundled]:
    """Bundle each distinct dispatched selection once, transitively.

    Selections are visited in occurrence order. A selection equal to
    the run's entry reuses its bundle; other selections are passed to
    `bundle_one` under the entry's mapping, names and model map, and `reads`.
    """
    built: dict[BundleSelection, Bundled] = {}
    budget = budgets(options).of(NESTING)
    pending = list(entry.hops.items())
    while pending:
        selected, hop = pending.pop(0)
        if selected in built or selected in single:
            continue
        target = replace(hop.target, origin=None, chain=(hop.name,))
        prior = None if trial_bundles is None else trial_bundles.get(selected)
        if prior is not None and prior.accepts(
            target, entry.substitution, entry.models, entry.run_files
        ):
            one = prior.bundle
        else:
            one = bundle_one(
                root,
                [target],
                options,
                reads,
                entry.substitution,
                run,
                entry.selection,
                entry.models,
                run_files=entry.run_files,
            )
            if (
                trial_bundles is not None
                and (held := TrialBundle.hold(target, one, budget)) is not None
            ):
                if (
                    len(trial_bundles) == CHOICE_BUNDLE_CACHE_LIMIT
                    and selected not in trial_bundles
                ):
                    del trial_bundles[next(iter(trial_bundles))]
                trial_bundles[selected] = held
        built[selected] = one
        pending.extend(one.hops.items())
    return built


def selection_text(selected: BundleSelection) -> str:
    """One bundle selection as its destination and matched declared preset names."""
    destination = selected.path
    if selected.fragment is not None:
        destination += f"#{selected.fragment}"
    if selected.presets:
        names = json.dumps(sorted(selected.presets), ensure_ascii=False)
        destination += f" with presets {names}"
    return destination


def captured_once(captures: Iterator[Mapping[str, Capture]]) -> dict[str, Capture]:
    """Every source the run's bundles read, each as one read of it.

    Each bundle captures the sources it reads, so a source two bundles
    read is captured twice. Two captures holding different bytes or
    identities record a source written between the two reads, and the
    run's bundles would carry two versions of it, so the run is refused
    as one whose source changed.
    """
    found: dict[str, Capture] = {}
    for one in captures:
        for path, held in one.items():
            earlier = found.setdefault(path, held)
            if (earlier.digest, earlier.file_identity) != (
                held.digest,
                held.file_identity,
            ):
                raise changed(
                    path, "changed between two of the run's reads", held.chain
                )
    return found


def bundle_graph(
    root: Path,
    requested: Sequence[Reference],
    options: argparse.Namespace,
    mapping: Substitution,
    reads: Reads,
    *,
    captured_entry: tuple[str, Opened] | None = None,
    trial_bundles: dict[BundleSelection, TrialBundle] | None = None,
) -> tuple[Bundled, dict[BundleSelection, Bundled]]:
    """Build the entry and its generated bundles in memory, checking their graph.

    Every bundle the graph builds shares `reads`.
    """
    run = run_names(requested[0])
    first = bundle_one(
        root, requested, options, reads, mapping, run, captured_entry=captured_entry
    )
    run = run | frozenset(name.strip().casefold() for name in first.selection.presets)
    single = {first.selection}
    built = dispatched_set(root, first, single, options, reads, run, trial_bundles)
    try:
        cycle(
            first.hops,
            single,
            lambda target: first.hops if target in single else built[target].hops,
        )
    except Refused as refused:
        raise Failure(INPUT_FAILURE, refused.diagnostic) from refused
    return first, built


def inert_choice_witness(
    first: Bundled,
    others: Collection[Bundled],
    limits: Limits,
) -> bool:
    """Whether inert picks can share a build witness.

    Deferrals can carry run names into their titles. A dispatch back to the
    entry can also distinguish its selected names through graph identity, and
    another output path can collide with a possible entry bundle name.
    """
    base = bundle_file(replace(first.selection, presets=frozenset()))
    prefix = base.removesuffix(BUNDLE_SUFFIX) + "-"
    if any(
        first.selection.path in one.read or one.name.startswith(prefix)
        for one in others
    ):
        return False
    if any(
        preset.data is not None
        for preset in first.read[first.selection.path].conversion.presets
    ):
        return False
    for one in (first, *others):
        if any(hop.path == first.selection.path for hop in one.hops):
            return False
        if any(
            trial_links(path, source.text, limits.of(NESTING)) is None
            for path, source in one.read.items()
        ):
            return False
    return True


def widest_choice_names(
    selected: BundleSelection,
    options: Diagnostic,
    witness: frozenset[str],
    longest: int,
) -> bool:
    """Check the longest entry names that can be derived from this choice menu."""
    assert options.presets is not None
    widest = replace(
        selected,
        presets=frozenset(
            name for name in selected.presets if name.strip().casefold() not in witness
        )
        | frozenset(
            max(alternatives, key=lambda name: len(quote(name, safe="")))
            for group in options.presets.get("groups", [])
            if group["name"] in (options.required_groups or ())
            and (
                alternatives := [
                    one["name"]
                    for one in group["alternatives"]
                    if one["name"] is not None
                ]
            )
        ),
    )
    return (
        max(
            len(os.fsencode(selection_name(widest) + RUN_FOLDER_SUFFIX)),
            len(os.fsencode(Path(bundle_file(widest)).name)),
        )
        <= longest
    )


def separate_choice_folders(
    root: Path, reads: Collection[str], output: Path, selected: BundleSelection
) -> bool:
    """Rule out source paths inside any run folder derived by changing presets."""
    prefix = selection_name(replace(selected, presets=frozenset())) + "-"
    for source in sources(root, reads):
        if source.is_relative_to(output) and (path := source.relative_to(output).parts):
            if path[0].startswith(prefix) and path[0].endswith(RUN_FOLDER_SUFFIX):
                return False
    return True


def unpicked_choices(
    root: Path, reference: Reference, options: argparse.Namespace, reads: Reads
) -> EntryChoiceRequest | None:
    """Recover groups a provisional entry route may have fixed after a pick."""
    if reference.entry_picks:
        try:
            bundle_graph(
                root,
                [replace(reference, entry_picks=())],
                options,
                Substitution(),
                reads,
            )
        except EntryChoiceRequest as prompt:
            return prompt
        except CaptureFailure:
            raise
        except Failure:
            pass
    return None


def entry_resolution_failure(
    root: Path,
    reference: Reference,
    options: argparse.Namespace,
    failure: Failure,
    reads: Reads,
) -> Failure:
    """Return the menu for an unfinished entry or its surviving refusal."""
    initial = unpicked_choices(root, reference, options, reads)
    if isinstance(failure, EntryChoiceRequest):
        open_groups = (
            () if initial is None else initial.diagnostic.required_groups or ()
        )
        return entry_choice_outcome(
            root, reference, options, failure, reads, initially_open=open_groups
        )
    if initial is not None:
        return entry_choice_outcome(root, reference, options, initial, reads, failure)
    return failure


def execute(arguments: Sequence[str], stdout: IO[str], reporter: Reporter) -> int:
    """One invocation, from its command line to the status its outcome returns."""
    if not arguments:
        publish(GUIDE, stdout)
        return SUCCESS
    grammar = parser()
    options = grammar.parse_args(list(arguments))

    if options.explain_preset is not None:
        list_presets(options, stdout)
        return SUCCESS
    if options.verify is not None:
        return verify(options, reporter)
    if options.ledger > 1:
        raise usage_failure("--ledger is given at most once")
    if options.ledger and options.entry is None:
        raise usage_failure(
            "--ledger names the ledger of a run bundling one entry, and this "
            "command line names no entry reference"
        )
    informational = [
        name
        for name, given in (
            ("-C", options.codes),
            ("-v", options.version),
            ("-h", options.help),
        )
        if given
    ]
    if options.ledger and informational:
        raise usage_failure(
            f"--ledger names the ledger of a run bundling one entry, and "
            f"{', '.join(informational)}, which bundles nothing, was given beside it"
        )
    if options.help:
        publish(grammar.format_help(), stdout)
        return SUCCESS
    if options.version:
        publish(f"{NAME} {version('prosiform')} ({PROFILE})\n", stdout)
        return SUCCESS
    if options.codes:
        publish("".join(f"{code}\n" for code in CODES), stdout)
        return SUCCESS
    if options.presets is not None:
        list_presets(options, stdout)
        return SUCCESS

    fault = conformance_fault(os.environ)
    if options.entry is None:
        raise usage_failure("one entry reference is required")
    if options.output == STANDARD_OUTPUT:
        raise usage_failure(
            "-o - names standard output, which carries no bundle; -o names the "
            "folder the run's bundles are written under"
        )
    mapping = Substitution()
    requested = [entry(options.entry, options.pick)]
    for one in requested:
        if not one.path:
            raise usage_failure(
                f"the entry reference {one.original!r} names a fragment alone, and "
                f"a fragment alone names no document; name the section as "
                f"document#fragment",
                reference=one.original,
            )

    root = Path.cwd().resolve()
    requested = entered(requested)

    output = output_folder(options)
    reads = Reads()
    try:
        first, built = bundle_graph(root, requested, options, mapping, reads)
        folder = run_folder(output, first.selection)
        captured = captured_once(
            chain(
                (reads.yaml_captures(),),
                (one.captured for one in (first, *built.values())),
            )
        )
        hold_output_sources(root, captured, folder)
    except CaptureFailure:
        raise
    except Failure as failure:
        resolved = entry_resolution_failure(root, requested[0], options, failure, reads)
        if resolved is not failure:
            raise resolved from failure
        raise
    single = {first.selection}

    def onward(target: BundleSelection) -> Mapping[BundleSelection, Hop]:
        return first.hops if target in single else built[target].hops

    if fault == SOURCE_CHANGED_FAULT:
        rewrite_sources(root, captured)
    recheck(root, captured)
    if fault == INTERNAL_FAULT:
        raise Faulted("the run was asked to fail in itself")
    deep = analysed(first.hops, single, onward)
    bundles = [
        Bundle(
            first.text,
            first.name,
            [*first.leading, *deep, *first.trailing],
            selection_text(first.selection),
        ),
        *(
            Bundle(
                one.text,
                one.name,
                [*one.leading, *one.trailing],
                selection_text(selected),
            )
            for selected, one in built.items()
        ),
    ]
    ledger = (
        ledger_text(options, [first, *built.values()], captured, folder)
        if options.ledger
        else None
    )
    try:
        publication(
            bundles,
            folder,
            budgets(options),
            reporter,
            options.check,
            fault == CLEANUP_FAULT,
            [
                *substituted(mapping, routes((first, *built.values()))),
                *unused_pairs((first, *built.values()), mapping),
                *unused_presets((first, *built.values())),
            ],
            ()
            if ledger is None or options.check
            else (
                (LEDGER_FILE, ledger),
                (DIGEST_FILE, digest(ledger.encode(ENCODING))),
            ),
        )
    except BundleOutputFailure as failure:
        resolved = entry_resolution_failure(root, requested[0], options, failure, reads)
        if resolved is not failure:
            raise resolved from failure
        raise
    if ledger is not None and options.check:
        publish_encoded(ledger, stdout)
    return SUCCESS


def ledger_text(
    options: argparse.Namespace,
    bundles: Sequence[Bundled],
    captured: Mapping[str, Capture],
    folder: Path,
) -> str:
    """The run's ledger, projected from its bundles and captures and serialized.

    A record the projection cannot write fails the run as a ledger it
    cannot publish, naming the ledger's path in the run's folder, before
    anything is written.
    """
    invocation = Invocation(options.entry, tuple(options.pick), budgets(options))
    try:
        return serialize(project(invocation, bundles, captured))
    except (Unrecorded, Undeclared) as unwritable:
        raise Failure(
            PUBLICATION_FAILURE,
            Diagnostic(
                ERROR,
                f"the ledger {str(folder / LEDGER_FILE)!r} cannot be written: "
                f"{unwritable}",
                code=PUBLICATION_FAILED,
            ),
        ) from unwritable


REBUILD = "rebuild the bundle set"
RESTORE = "rebuild the bundle set, or restore the source the ledger records"
REQUEST = "rebuild the bundle set with --ledger"
DIGEST_LINE = re.compile(rb"([0-9a-f]{64})  ledger\.yaml\n")
"""The one line `ledger.digest` writes, its hash captured."""


def mismatch(message: str, path: str, remedy: str = REBUILD) -> Diagnostic:
    """One way a published set differs from its ledger, naming the path it concerns."""
    return Diagnostic(ERROR, message, code=LEDGER_MISMATCH, source=path, remedy=remedy)


def differing(
    what: str, named: str, path: str, recorded: str, data: bytes, remedy: str
) -> list[Diagnostic]:
    """A file whose bytes hash to other than the ledger records, or nothing."""
    found = hashed(data)
    if found == recorded:
        return []
    return [
        mismatch(
            f"the {what} {named!r} differs from the bytes the ledger records: "
            f"recorded {recorded}, found {found}",
            path,
            remedy,
        )
    ]


def verify(options: argparse.Namespace, reporter: Reporter) -> int:
    """Hold one published run folder to its ledger, reporting each difference.

    `--verify` names one folder and nothing else, so any option but `-d`
    beside it is invalid usage. `verified` owns the comparison; each
    finding is a diagnostic of its own, and any finding returns the
    input-failure status.
    """
    beside = [
        name
        for name, given in (
            ("an entry reference", options.entry is not None),
            ("--pick", bool(options.pick)),
            ("--ledger", bool(options.ledger)),
            ("-c", options.check),
            ("-o", options.output is not None),
            ("--budget", bool(options.budgets)),
            ("--presets", options.presets is not None),
            ("-C", options.codes),
            ("-v", options.version),
            ("-h", options.help),
        )
        if given
    ]
    if len(options.verify) > 1:
        raise usage_failure("--verify names one published folder; give it once")
    if beside:
        raise usage_failure(
            f"--verify names one published folder, and {', '.join(beside)} "
            f"was given beside it"
        )
    found = verified(Path.cwd().resolve(), options.verify[0])
    for one in found:
        reporter.emit(one)
    return INPUT_FAILURE if found else SUCCESS


def verified(root: Path, folder: str) -> list[Diagnostic]:
    """Each way the run folder `folder` names differs from the ledger inside it.

    The digest is read first, held to the one line `ledger.digest` writes,
    and the ledger's bytes held to it; a ledger that differs from its
    digest, or stands with none, is not read.
    `ledger.read` then holds the ledger to its schema before any other
    file is opened. `held_sources` and `held_bundles` compare the rest.
    Each path is named from the working directory `root`.
    """
    named = os.path.normpath(folder)
    at = root / named
    ledger_path = posixpath.join(named, LEDGER_FILE)
    if not at.is_dir():
        return [
            Diagnostic(
                ERROR,
                f"{named!r} names no folder, so no ledger records a set there",
                code=LEDGER_NOT_FOUND,
                source=named,
                remedy="name the folder a run published its bundles into",
            )
        ]
    digest_path = posixpath.join(named, DIGEST_FILE)
    try:
        line = read_source(at, DIGEST_FILE)
    except Absent:
        if not (at / LEDGER_FILE).exists():
            return [
                Diagnostic(
                    ERROR,
                    f"the folder {named!r} holds no {LEDGER_FILE}, so nothing "
                    f"records what it was built from",
                    code=LEDGER_NOT_FOUND,
                    source=ledger_path,
                    remedy=REQUEST,
                )
            ]
        return [
            mismatch(
                f"the folder {named!r} holds a ledger and no {DIGEST_FILE}, so "
                f"nothing holds the ledger to the bytes that were written",
                digest_path,
                REQUEST,
            )
        ]
    except (Unreadable, OSError) as refused:
        return [
            mismatch(
                f"the digest {digest_path!r} cannot be read as a regular file: "
                f"{refused}",
                digest_path,
            )
        ]
    recorded = DIGEST_LINE.fullmatch(line)
    if recorded is None:
        return [
            mismatch(
                f"the digest {digest_path!r} is not the one line sha256sum writes "
                f"for {LEDGER_FILE}",
                digest_path,
                REQUEST,
            )
        ]
    try:
        data = read_source(at, LEDGER_FILE)
    except Absent:
        return [
            Diagnostic(
                ERROR,
                f"the folder {named!r} holds no {LEDGER_FILE}, so nothing records "
                f"what it was built from",
                code=LEDGER_NOT_FOUND,
                source=ledger_path,
                remedy=REQUEST,
            )
        ]
    except (Unreadable, OSError) as refused:
        return [
            mismatch(
                f"the ledger {ledger_path!r} cannot be read as a regular file: "
                f"{refused}",
                ledger_path,
            )
        ]
    if line != digest(data).encode(ENCODING):
        return [
            mismatch(
                f"the ledger {ledger_path!r} differs from the digest written with "
                f"it: recorded {recorded[1].decode(ENCODING)}, found {hashed(data)}",
                ledger_path,
            )
        ]
    try:
        ledger = read_ledger(decode(data))
    except (UnicodeDecodeError, Illegible) as illegible:
        reason = (
            f"is not {ENCODING.upper()}"
            if isinstance(illegible, UnicodeDecodeError)
            else str(illegible)
        )
        return [
            mismatch(
                f"the ledger {ledger_path!r} {reason}",
                ledger_path,
                "verify the set with the build that wrote it, or rebuild it",
            )
        ]
    return [
        *held_sources(root, ledger["sources"]),
        *held_bundles(at, named, ledger["bundles"]),
    ]


def held_sources(root: Path, rows: Sequence[Mapping[str, Any]]) -> list[Diagnostic]:
    """Each source the ledger names whose bytes differ, in the ledger's order.

    A source is read from the working directory `root` as the build reads
    one, through `access.read_source`, walking any parent segments as the
    build walked them: an absolute path or one reaching its file through a
    symbolic link is refused with the build's own code, and a path no file
    system can name is refused as an access fault.
    """
    found: list[Diagnostic] = []
    for row in rows:
        path, recorded = row["path"], row["sha256"]
        try:
            data = read_source(root, path)
        except Outside:
            found.append(
                Diagnostic(
                    ERROR,
                    f"the source {path!r} the ledger records is an absolute path, "
                    f"which the working directory cannot contain",
                    code=SOURCE_OUTSIDE_ROOT,
                    source=path,
                    remedy="verify the set from the working directory it was built in",
                )
            )
        except Symlinked as linked:
            found.append(
                Diagnostic(
                    ERROR,
                    f"the source {path!r} the ledger records is reached through "
                    f"{linked}, a symbolic link",
                    code=SOURCE_SYMLINK,
                    source=path,
                    remedy=RESTORE,
                )
            )
        except Absent:
            found.append(
                mismatch(
                    f"the source {path!r} is not where the ledger records it: "
                    f"recorded {recorded}",
                    path,
                    RESTORE,
                )
            )
        except (OSError, ValueError) as error:
            found.append(
                Diagnostic(
                    ERROR,
                    f"the source {path!r} cannot be read: {error}",
                    code=SOURCE_ACCESS,
                    source=path,
                    remedy="check source permissions",
                )
            )
        else:
            found.extend(differing("source", path, path, recorded, data, RESTORE))
    return found


def held_bundles(
    at: Path, named: str, rows: Sequence[Mapping[str, Any]]
) -> list[Diagnostic]:
    """The folder's bundles against the ledger's list, in both directions.

    Each bundle the ledger names is read from the folder `at` as a regular
    file, in the ledger's order; then each file the folder holds that the
    ledger names neither as a bundle nor as itself or its digest, in name
    order. `named` is the folder as the working directory names it.
    """
    found: list[Diagnostic] = []
    listed = {row["file"] for row in rows}
    for row in rows:
        file, recorded = row["file"], row["sha256"]
        path = posixpath.join(named, file)
        try:
            data = read_source(at, file)
        except (Unreadable, OSError, ValueError):
            found.append(
                mismatch(
                    f"the bundle {file!r} is not in the folder the ledger records "
                    f"it in, as a regular file: recorded {recorded}",
                    path,
                )
            )
        else:
            found.extend(differing("bundle", file, path, recorded, data, REBUILD))
    allowed = listed | {LEDGER_FILE, DIGEST_FILE}
    directories = {parent for file in listed for parent in Path(file).parents}
    for item in sorted(at.rglob("*")):
        relative = item.relative_to(at)
        name = relative.as_posix()
        if name not in allowed and relative not in directories:
            found.append(
                mismatch(
                    f"the file {name!r} is in the folder and the ledger records no "
                    f"bundle of that name",
                    posixpath.join(named, name),
                )
            )
    return found


def main(
    argv: Sequence[str] | None = None,
    stdout: IO[str] | None = None,
    stderr: IO[str] | None = None,
) -> int:
    """The command, returning the status its outcome declares."""
    out = sys.stdout if stdout is None else stdout
    err = sys.stderr if stderr is None else stderr
    arguments = list(sys.argv[1:] if argv is None else argv)
    reporter = Reporter(err, diagnostic_format(arguments))
    try:
        return execute(arguments, out, reporter)
    except Failure as outcome:
        reporter.emit(outcome.diagnostic)
        return outcome.status
    except Exception as unexpected:  # noqa: BLE001 - the declared status 4
        reporter.emit(
            Diagnostic(
                ERROR,
                f"unexpected internal error: {unexpected!r}",
                code=UNEXPECTED_INTERNAL_ERROR,
            )
        )
        return INTERNAL_ERROR
