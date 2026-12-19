"""Assert that each candidate-validation invariant can fail, and on what.

A validation pass nobody can break reports a guarantee nobody has, so
every check below is given a candidate or a provenance record that
disagrees with the other, and the invariant it names is asserted. The
corpus states what a correct run publishes; these are the cases beneath
it, where the candidate and its provenance are made to disagree on
purpose, which no source document can bring about against a build that
works.
"""

from collections.abc import Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import pytest
from markdown_it.token import Token

from prosiform import cli
from prosiform.bundle import Group, assemble
from prosiform.candidate import (
    DEPTH_SAFETY,
    EXACTLY_ONCE,
    GROUP_ISOLATION,
    NO_DEFINITION_LEAKAGE,
    NO_EXPANSION,
    NO_NEW_LINKS,
    NO_OMISSIONS,
    ONE_DESTINATION,
    ONE_MEMBER,
    OUTLINE_PRESERVATION,
    PRESERVATION,
    REFERENCE_PRESERVATION,
    TARGET_INTEGRITY,
    UNSAFE_BUNDLE_BOUNDARY,
    Invalid,
    Unsafe,
    dispatch_sections,
    dispatches,
    one_member,
    positions,
    validate,
)
from prosiform.cli import (
    assembled,
    bundle_file,
    destination_map,
)
from prosiform.closure import BundleSelection, Reference, Substitution, bundle_selection
from prosiform.composition import contributions
from prosiform.data_links import Contribution, reusable
from prosiform.grouping import merged, prepared
from prosiform.limits import NESTING, Limits, in_force
from prosiform.marks import DISPATCH_MARK
from prosiform.profile import REFERENCES, parse
from prosiform.provenance import (
    BRIEF_SECTION,
    FILENAME_WRAPPER,
    Ancestor,
    Carried,
    Contributing,
    Generated,
    Instruction,
    Origin,
    Part,
    Range,
    Record,
    Served,
)
from prosiform.rewrite import Definition, definitions
from prosiform.source import (
    HEADING_OPEN,
    Source,
    SourceTokens,
    fragments,
    level,
    lines,
    regions,
)

BUDGET = NESTING.default


@dataclass
class Built:
    """One bundled candidate, with every part the validation pass reads."""

    bundled: str
    groups: list[Group]
    assigned: list[str]
    targets: dict[tuple[str, str | None], str]
    read: dict[str, Source]
    parsed: dict[str, SourceTokens]
    composing: Contributing

    def validate(self) -> None:
        """Run the validation pass over this candidate as a bundling does."""
        validate(
            self.bundled,
            self.groups,
            self.assigned,
            self.targets,
            self.read,
            self.parsed,
            BUDGET,
            composing=self.composing,
            bundle_file=lambda reference: bundle_file(
                bundle_selection(reference, self.read[reference.path].conversion)
            ),
        )


def built(
    documents: dict[str, str], references: Sequence[str], whole: bool = True
) -> Built:
    """One candidate bundled from the sources and entry references given.

    The parts are produced by the command's own assembly, so the pass
    under test is given what a bundling gives it rather than a second
    construction written for the test.

    Every document is selected whole as well, which is what a run
    bundling the tree produces. A candidate carrying structural
    ancestors is the exception: an ancestor is a heading a selection
    left unselected, so a whole document leaves none, and such a case
    selects the references it names and nothing more.
    """
    read = {path: Source(text) for path, text in documents.items()}
    parsed: dict[str, SourceTokens] = {}
    defined: dict[str, dict[str, Definition]] = {}
    for path, text in documents.items():
        environment: dict[str, Any] = {}
        parsed[path] = parse(text, BUDGET, environment)
        defined[path] = definitions(environment.get(REFERENCES, {}), lines(text))
    requested = [named(one) for one in references]
    selected: dict[str, list[Reference]] = {}
    for one in requested:
        selected.setdefault(one.path, []).append(one)
    if whole:
        for path in documents:
            selected.setdefault(path, []).append(Reference(path, path))
    selected = dict(sorted(selected.items()))
    headed, placed = assembled(
        read,
        parsed,
        defined,
        selected,
        requested,
        None,
        {path: () for path in selected},
        {},
        {},
        in_force({}),
    )
    assigned = fragments([one for each in headed for one in each.headings])
    targets = destination_map(headed, assigned)
    composing = contributions(placed, headed, assigned)
    groups, _ = assembled(
        read,
        parsed,
        defined,
        selected,
        requested,
        targets,
        {path: () for path in selected},
        {},
        {},
        in_force({}),
        composing=composing,
    )
    bundled = assemble(groups)
    return Built(bundled, groups, assigned, targets, read, parsed, composing)


def named(reference: str) -> Reference:
    """One entry reference, as the command line names a document or a section."""
    path, _, fragment = reference.partition("#")
    return Reference(reference, path, fragment or None)


def refused(one: Built) -> Invalid:
    """The refusal the validation pass raises over this candidate."""
    with pytest.raises(Invalid) as raised:
        one.validate()
    return raised.value


GUIDE = """# Guide

Opening prose the bundle carries as written.

## Rules

Each rule is a rule.

## Notes

Each rule is a rule.
"""

LINKED = """# Guide

The guide names [the note](note.md) and [a site](https://example.com).

## Rules

A literal [runner] stays literal.
"""

NOTE = """# Note

The note says so.
"""

HEADED = """# Note

The note says so.

## Detail

The detail the note holds.
"""

RULES = """# Rules

Each rule the quoted procedure names.
"""

DEFINED = """# Guide

> The quoted procedure names [the shared rules][rules].
>
> [rules]: rules.md

The guide carries nothing else.
"""

FENCED = """# Guide

A worked example:

```text
   indented, with   runs   of spaces

and a blank line inside the fence
```
"""


COMPOSING = """# Guide

## First step

Read the detail [↳ Detail](note.md#detail).

## Second step

Read it again [↳ Detail](note.md#detail).
"""


def test_a_candidate_carrying_composed_sections_validates() -> None:
    one = built({"guide.md": COMPOSING, "note.md": HEADED}, ["guide.md"])
    one.validate()
    assert one.bundled.count("The detail the note holds.") == 3
    assert len(one.composing[()]) == 2


def test_a_directive_pointing_at_another_heading_fails() -> None:
    one = built({"guide.md": COMPOSING, "note.md": HEADED}, ["guide.md"])
    one.composing = {
        placing: {link: one.assigned[0] for link in links}
        for placing, links in one.composing.items()
    }
    assert refused(one).invariant == TARGET_INTEGRITY


def test_a_contribution_whose_body_changed_fails() -> None:
    one = built({"guide.md": COMPOSING, "note.md": HEADED}, ["guide.md"])
    one.bundled = one.bundled.replace(
        "The detail the note holds.", "The detail the note lost.", 1
    )
    assert refused(one).invariant == PRESERVATION


def test_a_candidate_agreeing_with_its_provenance_validates() -> None:
    built({"guide.md": GUIDE}, ["guide.md"]).validate()


def test_a_candidate_carrying_bundled_and_literal_references_validates() -> None:
    built({"guide.md": LINKED, "note.md": NOTE}, ["guide.md"]).validate()


def test_a_candidate_whose_definition_was_removed_validates() -> None:
    built({"guide.md": DEFINED, "rules.md": RULES}, ["guide.md"]).validate()


def test_repeated_identical_prose_in_two_regions_is_not_duplication() -> None:
    one = built({"guide.md": GUIDE}, ["guide.md#rules", "guide.md#notes"])
    one.validate()
    assert one.bundled.count("Each rule is a rule.") == 2


def test_a_missing_selected_region_fails() -> None:
    one = built({"guide.md": GUIDE}, ["guide.md"])
    one.bundled = one.bundled.replace("\n\nEach rule is a rule.", "", 1)
    assert refused(one).invariant == NO_OMISSIONS


def test_a_region_the_provenance_does_not_account_for_fails() -> None:
    one = built({"guide.md": GUIDE}, ["guide.md"])
    one.bundled = f"{one.bundled}\nAn unaccounted paragraph.\n"
    assert refused(one).invariant == NO_EXPANSION


def test_a_destination_reaching_another_heading_fails() -> None:
    one = built({"guide.md": GUIDE}, ["guide.md#rules"])
    one.targets = dict(one.targets) | {("guide.md", "rules"): one.assigned[0]}
    assert refused(one).invariant == TARGET_INTEGRITY


def test_a_destination_reaching_no_heading_fails() -> None:
    one = built({"guide.md": GUIDE}, ["guide.md#rules"])
    one.targets = dict(one.targets) | {("guide.md", "rules"): "nowhere"}
    assert refused(one).invariant == TARGET_INTEGRITY


def merging(one: Built) -> Built:
    """The candidate with each of its groups recorded as a merged group."""
    one.groups = [
        replace(group, record=replace(group.record, merged=2)) for group in one.groups
    ]
    return one


def test_a_heading_answering_two_members_of_a_group_fails() -> None:
    one = merging(built({"guide.md": GUIDE, "note.md": NOTE}, []))
    shared = one.groups[0].record
    heading = shared.headings[0]
    other = ("note.md", "note")
    assert other not in heading.answers
    one.groups[0] = replace(
        one.groups[0],
        record=replace(
            shared,
            headings=(
                replace(heading, answers=(*heading.answers, other)),
                *shared.headings[1:],
            ),
        ),
    )
    caught = refused(one)
    assert caught.invariant == ONE_MEMBER
    assert "guide.md" in caught.detail
    assert "note.md" in caught.detail


def test_a_candidate_whose_merged_headings_each_answer_one_member_validates() -> None:
    merging(built({"guide.md": GUIDE, "note.md": NOTE}, [])).validate()


def grouped(documents: dict[str, str], depth: int) -> Group:
    """One merged group over the sources, built by the grouping arrangement."""
    return merged(
        "rules",
        depth,
        [
            prepared(
                path, parse(text), lines(text), {}, None, None, depth, conversions={}
            )
            for path, text in sorted(documents.items())
        ],
    )


def test_a_variant_heading_answers_its_own_document() -> None:
    one_member(
        [
            grouped(
                {
                    "rules/a.md": "# A\n\n## Steps\n\nOne.\n",
                    "rules/b.md": "# B\n\n## Steps\n\nTwo.\n",
                },
                2,
            )
        ]
    )


def test_a_merged_heading_one_document_contributes_answers_that_member() -> None:
    one_member(
        [
            grouped(
                {
                    "rules/a.md": "# A\n\n## Steps\n\nOne.\n",
                    "rules/b.md": "# B\n\n## Notes\n\nTwo.\n",
                },
                2,
            )
        ]
    )


def test_a_destination_map_the_candidate_does_not_generate_fails() -> None:
    one = built({"guide.md": GUIDE}, ["guide.md"])
    one.assigned = [*one.assigned[:-1], "renamed"]
    assert refused(one).invariant == ONE_DESTINATION


def test_an_emitted_heading_the_provenance_does_not_record_fails() -> None:
    one = built({"guide.md": GUIDE}, ["guide.md"])
    one.bundled = f"{one.bundled}\n## An unrecorded heading\n"
    assert refused(one).invariant == NO_EXPANSION


def test_a_surviving_definition_fails() -> None:
    one = built({"guide.md": DEFINED, "rules.md": RULES}, ["guide.md"])
    one.bundled = f"{one.bundled}\n[rules]: rules.md\n"
    assert refused(one).invariant == NO_DEFINITION_LEAKAGE


def test_literal_bracketed_text_becoming_a_link_fails() -> None:
    one = built({"guide.md": LINKED, "note.md": NOTE}, ["guide.md"])
    one.bundled = one.bundled.replace(
        "A literal [runner] stays literal.",
        "A literal [runner](runner.md) stays literal.",
    )
    assert refused(one).invariant == NO_NEW_LINKS


def test_a_rewritten_link_showing_other_text_fails() -> None:
    one = built({"guide.md": LINKED, "note.md": NOTE}, ["guide.md"])
    one.bundled = one.bundled.replace("[the note]", "[the other note]")
    assert refused(one).invariant == REFERENCE_PRESERVATION


def test_an_unmarked_link_pointing_elsewhere_fails() -> None:
    one = built({"guide.md": LINKED, "note.md": NOTE}, ["guide.md"])
    one.bundled = one.bundled.replace("https://example.com", "https://elsewhere.test")
    assert refused(one).invariant == REFERENCE_PRESERVATION


DIAGRAMMED = """# Guide

```mermaid
flowchart LR
    Open([Open]) --> Note([Note])
    %% the note links nowhere yet
    click Open href "note.md"
```
"""


def test_a_candidate_carrying_a_rewritten_diagram_destination_validates() -> None:
    one = built({"guide.md": DIAGRAMMED, "note.md": NOTE}, ["guide.md"])
    one.validate()
    assert 'click Open href "#note"' in one.bundled


def test_a_diagram_destination_pointing_elsewhere_fails() -> None:
    one = built({"guide.md": DIAGRAMMED, "note.md": NOTE}, ["guide.md"])
    one.bundled = one.bundled.replace('href "#note"', 'href "#guide"')
    assert refused(one).invariant == REFERENCE_PRESERVATION


def test_a_diagram_destination_left_as_its_source_wrote_it_fails() -> None:
    one = built({"guide.md": DIAGRAMMED, "note.md": NOTE}, ["guide.md"])
    one.bundled = one.bundled.replace('href "#note"', 'href "note.md"')
    assert refused(one).invariant == REFERENCE_PRESERVATION


def test_a_dropped_diagram_click_fails() -> None:
    one = built({"guide.md": DIAGRAMMED, "note.md": NOTE}, ["guide.md"])
    one.bundled = one.bundled.replace('click Open href "#note"', "%% no click")
    assert refused(one).invariant == NO_NEW_LINKS


def test_an_added_diagram_click_fails() -> None:
    one = built({"guide.md": DIAGRAMMED, "note.md": NOTE}, ["guide.md"])
    one.bundled = one.bundled.replace(
        "%% the note links nowhere yet", 'click Note href "#note"'
    )
    assert refused(one).invariant == NO_NEW_LINKS


DEFERRING_CLICK = """# Guide

```mermaid
flowchart LR
    Open([Open]) --> Note([¬ Note])
    click Note "note.md" "draft"
```
"""


def test_a_deferring_click_carrying_its_tooltip_as_written_validates() -> None:
    one = built({"guide.md": DEFERRING_CLICK, "note.md": NOTE}, ["guide.md"])
    one.validate()
    assert 'Note([¬ Note])\n    click Note "note.md" "draft"' in one.bundled


def test_a_click_whose_tooltip_the_bundle_changed_fails() -> None:
    one = built({"guide.md": DEFERRING_CLICK, "note.md": NOTE}, ["guide.md"])
    one.bundled = one.bundled.replace('"note.md" "draft"', '"note.md" "checks"')
    assert refused(one).invariant == REFERENCE_PRESERVATION


def test_a_click_whose_node_text_the_bundle_changed_fails() -> None:
    one = built({"guide.md": DEFERRING_CLICK, "note.md": NOTE}, ["guide.md"])
    one.bundled = one.bundled.replace("Note([¬ Note])", "Note([¬ A note])")
    assert refused(one).invariant == REFERENCE_PRESERVATION


def test_a_deferring_click_pointing_at_its_target_s_heading_fails() -> None:
    one = built({"guide.md": DEFERRING_CLICK, "note.md": NOTE}, ["guide.md"])
    one.bundled = one.bundled.replace('"note.md" "draft"', '"#note" "draft"')
    assert refused(one).invariant == REFERENCE_PRESERVATION


COMPOSING_CLICK = """# Guide

## First step

```mermaid
flowchart LR
    Read([Read]) --> Detail([↳ Detail])
    click Detail "note.md#detail"
```
"""


def test_a_composing_click_pointing_at_its_contribution_validates() -> None:
    one = built({"guide.md": COMPOSING_CLICK, "note.md": HEADED}, ["guide.md"])
    one.validate()
    assert 'click Detail "#note"\n' in one.bundled


@pytest.mark.parametrize("label", ["↳ Detail", "Other detail"])
def test_a_composing_click_with_an_incorrect_published_label_fails(label: str) -> None:
    one = built({"guide.md": COMPOSING_CLICK, "note.md": HEADED}, ["guide.md"])
    one.bundled = one.bundled.replace("Detail([Detail])", f"Detail([{label}])")
    assert refused(one).invariant == REFERENCE_PRESERVATION


def test_a_composing_click_pointing_at_its_target_section_fails() -> None:
    one = built({"guide.md": COMPOSING_CLICK, "note.md": HEADED}, ["guide.md"])
    one.bundled = one.bundled.replace('"#note"\n', '"#detail"\n')
    assert refused(one).invariant == REFERENCE_PRESERVATION


SEQUENCED = """# Guide

```mermaid
sequenceDiagram
    participant Open
    link Open: The note @ note.md
    links Open: {"Note": "note.md"}
```
"""


def test_a_candidate_carrying_rewritten_sequence_menu_destinations_validates() -> None:
    one = built({"guide.md": SEQUENCED, "note.md": NOTE}, ["guide.md"])
    one.validate()
    assert "link Open: The note @ #35;note\n" in one.bundled
    assert 'links Open: {"Note": "#35;note"}' in one.bundled


def test_a_sequence_menu_entry_spelling_its_anchor_bare_names_nothing() -> None:
    one = built({"guide.md": SEQUENCED, "note.md": NOTE}, ["guide.md"])
    one.bundled = one.bundled.replace("@ #35;note", "@ #note")
    assert refused(one).invariant == NO_NEW_LINKS


def test_a_sequence_menu_value_spelling_its_anchor_bare_names_nothing() -> None:
    one = built({"guide.md": SEQUENCED, "note.md": NOTE}, ["guide.md"])
    one.bundled = one.bundled.replace('"#35;note"', '"#note"')
    assert refused(one).invariant == NO_NEW_LINKS


def test_a_sequence_menu_entry_naming_another_heading_fails() -> None:
    one = built({"guide.md": SEQUENCED, "note.md": NOTE}, ["guide.md"])
    one.bundled = one.bundled.replace("@ #35;note", "@ #35;guide")
    assert refused(one).invariant == REFERENCE_PRESERVATION


def test_a_click_spelling_its_anchor_as_an_entity_fails() -> None:
    one = built({"guide.md": DIAGRAMMED, "note.md": NOTE}, ["guide.md"])
    one.bundled = one.bundled.replace('href "#note"', 'href "#35;note"')
    assert refused(one).invariant == REFERENCE_PRESERVATION


def test_reformatted_untouched_bytes_fail() -> None:
    one = built({"guide.md": GUIDE}, ["guide.md"])
    one.bundled = one.bundled.replace(
        "Opening prose the bundle carries as written.",
        "Opening prose the bundle carries as  written.",
    )
    assert refused(one).invariant == PRESERVATION


def test_a_repaired_code_example_fails() -> None:
    one = built({"guide.md": FENCED}, ["guide.md"])
    one.bundled = one.bundled.replace("   indented, with   runs   of spaces", "tidied")
    assert refused(one).invariant == PRESERVATION


def test_a_blank_line_removed_from_inside_a_code_example_fails() -> None:
    one = built({"guide.md": FENCED}, ["guide.md"])
    one.bundled = one.bundled.replace(
        "of spaces\n\nand a blank line", "of spaces\nand a blank line"
    )
    assert refused(one).invariant == PRESERVATION


def test_a_heading_emitted_at_another_level_fails() -> None:
    one = built({"guide.md": GUIDE}, ["guide.md"])
    one.bundled = one.bundled.replace("\n## Rules", "\n### Rules")
    assert refused(one).invariant == OUTLINE_PRESERVATION


def test_a_recorded_level_beyond_the_sixth_fails() -> None:
    one = built({"guide.md": GUIDE}, ["guide.md"])
    one.groups = [overflowing(one.groups[0])]
    assert refused(one).invariant == DEPTH_SAFETY


def test_a_source_heading_recorded_at_the_group_level_fails() -> None:
    one = built({"guide.md": GUIDE, "note.md": HEADED}, ["guide.md"])
    wrapped = next(each for each in one.groups if each.record.path != "guide.md")
    one.groups = [promoted(wrapped) if each is wrapped else each for each in one.groups]
    assert refused(one).invariant == GROUP_ISOLATION


def test_a_region_recorded_twice_fails() -> None:
    one = built({"guide.md": GUIDE}, ["guide.md"])
    one.groups = [doubled(one.groups[0])]
    assert refused(one).invariant == EXACTLY_ONCE


def test_a_filename_wrapper_does_not_stand_in_for_a_missing_region() -> None:
    one = built({"guide.md": GUIDE}, ["guide.md"])
    emptied = replace(one.groups[0].record, parts=())
    one.groups = [replace(one.groups[0], record=emptied)]
    assert refused(one).invariant == NO_EXPANSION


def overflowing(one: Group) -> Group:
    """The group with one carried heading recorded beyond the sixth level."""
    first = one.record.carried()[0]
    deepened = replace(
        first,
        level=7,
        origins=(replace(first.origins[0], level=7 - first.origins[0].shift),),
    )
    return replace(
        one,
        record=replace(
            one.record,
            headings=tuple(
                deepened if each is first else each for each in one.record.headings
            ),
        ),
    )


def promoted(one: Group) -> Group:
    """The group with one carried heading recorded at its filename heading's level."""
    first = one.record.carried()[0]
    raised = replace(
        first,
        level=1,
        origins=(replace(first.origins[0], level=1 - first.origins[0].shift),),
    )
    return replace(
        one,
        record=replace(
            one.record,
            headings=tuple(
                raised if each is first else each for each in one.record.headings
            ),
        ),
    )


def doubled(one: Group) -> Group:
    """The group with one source range recorded twice."""
    first = one.record.ranges[0]
    return replace(one, record=replace(one.record, parts=(first, *one.record.parts)))


def test_a_generated_record_carries_no_source_range() -> None:
    one = built({"guide.md": GUIDE, "note.md": NOTE}, ["guide.md"])
    wrapped = next(each for each in one.groups if each.record.path != "guide.md")
    wrapper = wrapped.record.headings[0]
    assert isinstance(wrapper, Generated)
    assert not hasattr(wrapper, "origin")


def test_a_carried_record_names_the_source_heading_it_answers_to() -> None:
    one = built({"guide.md": GUIDE}, ["guide.md#rules"])
    carried = one.groups[0].record.carried()
    assert carried[0] == Carried(
        "Rules", 2, (Origin("guide.md", 5, 2, "rules", 0),), (("guide.md", "rules"),)
    )


def test_a_range_names_the_lines_of_its_source_it_occupies() -> None:
    one = built({"guide.md": DEFINED, "rules.md": RULES}, ["guide.md"])
    quote = Range("guide.md", (2, 5), (4,))
    assert quote in one.groups[0].record.ranges


def test_a_definition_line_is_recorded_as_removed_rather_than_absent() -> None:
    one = built({"guide.md": DEFINED, "rules.md": RULES}, ["guide.md"])
    quote = next(one for one in one.groups[0].record.ranges if one.lines == (2, 5))
    assert quote.removed == (4,)


UNTERMINATED = """# Guide

A worked example:

~~~markdown
## Stop

An example the document never closes.
"""

ADJACENT = """# Guide

- The item the first list carries.

[notes]: notes.md

- The item the second list carries.
"""

NESTED = """# Guide

- The item the outer list carries.
  - The item nested inside it.

[notes]: notes.md

- The item the list below carries.
"""

MARKUP = """# Guide

- The item the list carries.

[notes]: notes.md

    <div>Markup the source wrote as a code example.</div>
"""

TERMINATED = """# Guide

~~~yaml
blocks:
  - the first
  - the second
~~~

- The item the list below the example carries.
"""


def unsafely(one: Built) -> Unsafe:
    """The boundary the validation pass refuses this candidate for."""
    with pytest.raises(Unsafe) as raised:
        one.validate()
    return raised.value


def test_a_group_an_unterminated_code_example_absorbs_fails() -> None:
    one = built({"guide.md": UNTERMINATED, "note.md": NOTE}, ["guide.md"])
    boundary = unsafely(one)
    assert boundary.code == UNSAFE_BUNDLE_BOUNDARY
    assert boundary.container == "code example"
    assert boundary.absorbed == "the heading for 'note.md'"
    assert boundary.carried == "the region at lines (4, 8) of 'guide.md'"


def test_an_unterminated_code_example_is_refused_rather_than_closed() -> None:
    one = built({"guide.md": UNTERMINATED, "note.md": NOTE}, ["guide.md"])
    unsafely(one)
    assert one.bundled.count("~~~") == 1


def test_a_list_the_list_above_it_absorbs_fails() -> None:
    boundary = unsafely(built({"guide.md": ADJACENT}, ["guide.md"]))
    assert boundary.container == "list"
    assert boundary.absorbed == "the region at lines (6, 7) of 'guide.md'"


def test_a_region_a_nested_container_absorbs_fails() -> None:
    assert unsafely(built({"guide.md": NESTED}, ["guide.md"])).container == "list"


def test_a_code_example_a_list_reads_as_markup_fails() -> None:
    boundary = unsafely(built({"guide.md": MARKUP}, ["guide.md"]))
    assert boundary.container == "list"
    assert boundary.path == "guide.md"


def test_a_terminated_example_whose_entries_look_like_a_list_validates() -> None:
    built({"guide.md": TERMINATED}, ["guide.md"]).validate()


OUTLINED = """## Alpha

Alpha body.

### One

One body.
"""


def test_a_structural_ancestor_holds_as_the_heading_it_records() -> None:
    built({"guide.md": OUTLINED}, ["guide.md#one"], whole=False).validate()


def test_an_ancestor_the_group_drops_fails() -> None:
    one = built({"guide.md": OUTLINED}, ["guide.md#one"], whole=False)
    carried = one.groups[0]
    kept = carried.record.ancestors()[0]
    one.groups = [
        replace(
            carried,
            parts=tuple(part for part in carried.parts if part != "### Alpha"),
            record=replace(
                carried.record,
                headings=tuple(
                    each for each in carried.record.headings if each is not kept
                ),
                parts=tuple(each for each in carried.record.parts if each is not kept),
            ),
        )
    ]
    one.bundled = one.bundled.replace("### Alpha\n\n", "", 1)
    one.assigned = [name for name in one.assigned if name != "alpha"]
    assert refused(one).invariant == OUTLINE_PRESERVATION


def test_an_ancestor_placing_no_part_fails() -> None:
    one = built({"guide.md": OUTLINED}, ["guide.md#one"], whole=False)
    carried = one.groups[0]
    stray = Ancestor("Beta", 3, (Origin("guide.md", 99, 2, "beta", 1),))
    one.groups = [
        replace(
            carried,
            record=replace(carried.record, headings=(*carried.record.headings, stray)),
        )
    ]
    assert refused(one).invariant == NO_EXPANSION


def test_a_structural_ancestor_does_not_stand_in_for_a_missing_region() -> None:
    one = built({"guide.md": OUTLINED}, ["guide.md#one"], whole=False)
    carried = one.groups[0]
    body = carried.record.ranges[-1]
    one.groups = [
        replace(
            carried,
            record=replace(
                carried.record,
                parts=tuple(each for each in carried.record.parts if each is not body),
            ),
        )
    ]
    assert refused(one).invariant == NO_EXPANSION


def test_an_ancestor_emitted_as_something_other_than_a_heading_fails() -> None:
    one = built({"guide.md": OUTLINED}, ["guide.md#one"], whole=False)
    carried = one.groups[0]
    one.groups = [
        replace(
            carried,
            parts=tuple(
                "Alpha" if part == "### Alpha" else part for part in carried.parts
            ),
        )
    ]
    one.bundled = one.bundled.replace("### Alpha", "Alpha", 1)
    one.assigned = [name for name in one.assigned if name != "alpha"]
    assert refused(one).invariant == NO_EXPANSION


def test_an_ancestor_publishing_a_live_link_fails() -> None:
    one = built({"guide.md": OUTLINED}, ["guide.md#one"], whole=False)
    carried = one.groups[0]
    linked = "### [Alpha](#one)"
    one.groups = [
        replace(
            carried,
            parts=tuple(
                linked if part == "### Alpha" else part for part in carried.parts
            ),
        )
    ]
    one.bundled = one.bundled.replace("### Alpha", linked, 1)
    assert refused(one).invariant == NO_NEW_LINKS


NESTED_IMAGE = """# Guide

A picture ![of the [shared rules](rules.md) it names](plan.png).
"""

RULES = """# Rules

Every rule the procedure requires.
"""


def test_a_link_inside_image_alternative_content_validates() -> None:
    built({"guide.md": NESTED_IMAGE, "rules.md": RULES}, ["guide.md"]).validate()


def test_a_link_inside_image_alternative_content_the_bundle_altered_fails() -> None:
    one = built({"guide.md": NESTED_IMAGE, "rules.md": RULES}, ["guide.md"])
    carried = one.groups[0]
    one.groups = [
        replace(
            carried,
            parts=tuple(
                part.replace("[shared rules](#rules)", "[other rules](#rules)")
                for part in carried.parts
            ),
        ),
        *one.groups[1:],
    ]
    one.bundled = one.bundled.replace(
        "[shared rules](#rules)", "[other rules](#rules)", 1
    )
    assert refused(one).invariant == REFERENCE_PRESERVATION


def pointing(destination: str) -> None:
    """Hold one dispatched link's destination to a bundle file or its brief."""
    headings = (
        Generated("Guide", 1, FILENAME_WRAPPER),
        Generated("Plan", 2, BRIEF_SECTION),
    )
    record = Record("guide.md", None, headings, ())
    reached = {
        fragment: (record, heading)
        for fragment, heading in zip(["guide", "plan"], headings, strict=True)
    }
    dispatches(
        reached,
        {
            ("guide.md", 0, ()): {
                (("plan.md", None), frozenset(), DISPATCH_MARK): destination
            }
        },
        lambda _reference: "plan.bundle.md",
    )


def test_a_dispatch_map_naming_the_other_preset_variant_fails() -> None:
    checked = bundle_file(BundleSelection("plan.md", presets=frozenset({"checks"})))
    drafted = bundle_file(BundleSelection("plan.md", presets=frozenset({"draft"})))
    served = (("plan.md", None), frozenset({"checks"}), DISPATCH_MARK)
    with pytest.raises(Invalid) as raised:
        dispatches(
            {},
            {("guide.md", 0, ()): {served: drafted}},
            lambda _reference: checked,
        )
    assert raised.value.invariant == TARGET_INTEGRITY
    assert "selection differs" in str(raised.value)


def listed(tokens: SourceTokens) -> list[tuple[Record, Part, Token]]:
    """Each region of a bundle of generated sub-sections, paired as it is written."""
    record = Record("guide.md", None, (), ())
    return [
        (
            record,
            Generated(span.content, level(span), BRIEF_SECTION)
            if span.type == HEADING_OPEN
            else Instruction(""),
            span,
        )
        for span in regions(tokens)
    ]


def test_a_dispatch_section_listing_the_other_preset_variant_fails() -> None:
    tokens = parse("# Guide\n\n## Plan\n\n[⇉ Plan](draft.bundle.md)\n")
    serving: dict[Served, str] = {
        (("plan.md", None), frozenset({"checks"}), DISPATCH_MARK): "#plan"
    }
    with pytest.raises(Invalid) as raised:
        dispatch_sections(
            tokens,
            ["guide", "plan"],
            {("guide.md", 0, ()): serving},
            lambda reference: next(iter(reference.tags)) + ".bundle.md",
            {},
            listed(tokens),
        )
    assert raised.value.invariant == TARGET_INTEGRITY
    assert "effective bundle files" in str(raised.value)


@pytest.mark.parametrize("destination", ["#plan", "plan.bundle.md"])
def test_a_dispatch_pointing_at_its_brief_section_or_a_bundle_file_holds(
    destination: str,
) -> None:
    pointing(destination)


@pytest.mark.parametrize("destination", ["#guide", "#nowhere"])
def test_a_dispatch_pointing_at_no_brief_sub_section_is_invalid(
    destination: str,
) -> None:
    with pytest.raises(Invalid) as caught:
        pointing(destination)
    assert caught.value.invariant == TARGET_INTEGRITY


def test_links_in_two_cells_of_one_row_are_located_apart() -> None:
    tokens = parse("| x | y |\n| --- | --- |\n| [a](a.md) | [b](b.md) |\n")
    table = next(token for token in tokens if token.type == "table_open")
    assert list(positions("guide.md", tokens, table)) == [
        ("guide.md", 2, 0, 0),
        ("guide.md", 2, 1, 0),
    ]


def test_two_clicks_on_one_line_are_located_apart() -> None:
    tokens = parse('```mermaid\nflowchart LR\nclick A "a.md"; click B "b.md"\n```\n')
    fence = next(token for token in tokens if token.type == "fence")
    assert list(positions("guide.md", tokens, fence)) == [
        ("guide.md", 2, 0, 9),
        ("guide.md", 2, 0, 25),
    ]


COMMAND = """# Guide

<big><pre>
pf --out '[**&lt;folder&gt;**](#folder)' &#92;
  run
</pre></big>

## Folder

The folder.
"""


def test_a_compacted_command_block_passes() -> None:
    one = built({"guide.md": COMMAND}, ["guide.md"])
    assert "pf --out '[<folder>](#folder)' \\\n  run\n" in one.bundled
    one.validate()


def test_a_compacted_command_block_showing_other_text_fails() -> None:
    one = built({"guide.md": COMMAND}, ["guide.md"])
    one.bundled = one.bundled.replace("  run\n", "  walk\n")
    assert refused(one).invariant == PRESERVATION


def test_a_compacted_command_block_link_showing_other_text_fails() -> None:
    one = built({"guide.md": COMMAND}, ["guide.md"])
    one.bundled = one.bundled.replace("[<folder>]", "[<file>]")
    assert refused(one).invariant == REFERENCE_PRESERVATION


def test_a_raw_tag_outside_a_command_block_is_not_read_as_text() -> None:
    one = built(
        {"guide.md": "# Guide\n\nSee [&lt;folder&gt;](#guide).\n"}, ["guide.md"]
    )
    one.bundled = one.bundled.replace("[&lt;folder&gt;]", "[<folder>]")
    assert refused(one).invariant == REFERENCE_PRESERVATION


def test_reusable_data_must_follow_its_own_destination(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "entry.md").write_text(
        "---\nprosiform:\n  default: {data: {files: [policy.json]}}\n---\n"
        "# Entry\n\n[One](policy.json#/one) and [Two](policy.json#/two).\n"
    )
    (tmp_path / "policy.json").write_text('{"one":1,"two":2}')

    def exchanged(data: Sequence[Contribution], limits: Limits) -> list[Group]:
        [result] = reusable(data, limits)
        wrapper, heading_one, json_one, heading_two, json_two = result.parts
        first, one, second, two = result.record.parts
        return [
            replace(
                result,
                parts=(wrapper, heading_one, json_two, heading_two, json_one),
                record=replace(result.record, parts=(first, two, second, one)),
            )
        ]

    options = cli.parser().parse_args(["entry.md"])
    requested = cli.entered([cli.entry(options.entry, options.pick)])
    monkeypatch.setattr(cli, "data_groups", exchanged)
    with pytest.raises(Invalid) as caught:
        cli.bundle_graph(tmp_path, requested, options, Substitution(), cli.Reads())
    assert caught.value.invariant == TARGET_INTEGRITY
    assert "does not carry the reusable data selection" in caught.value.detail
