# Hierarchy

How the headings of a bundle are arranged.

## Why

A bundle is one Markdown document, and a document is read from its headings. Whatever the run gathered has to arrive as a readable outline. That outline holds one heading for each document or group the run places, with each document's own headings beneath it in the shape its author wrote.

## Example

A bundle reads as an outline:

```
Guide                       ← the entry document's title
  Procedure                 ← its own first section
  Rules                     ← a group the guide's link placed, inside the guide
```

A merged group is where this shows most. Several files declaring one name share a heading, and their sections are pooled under it.

![SKILL.md, rules/tests.md and rules/reviews.md on the left. On the right, the bundle: under the Entry heading, one Rules heading holding a Tests subsection and a Reviews subsection, then a pooled Tests section split into a Tests variant and a Reviews variant.](../images/groups.svg)

*One heading for the group, one subsection naming each member, and the `Tests` both files declare pooled into one section split by document.*

## The basics

- **Each source takes one file heading.**
  Each contributing source becomes a [**file heading**](../glossary.md#selection-and-arrangement), an H1.
- **The file heading carries the document's title.**
  The title is the document's first heading, where that heading is its only H1 and sits at the document level. The file heading carries the title, so the title is not emitted again beneath it.
- **A document with no title is headed by its path.**
  The path runs from the [working directory](sources.md#the-working-directory), without its Markdown suffix, in [**title case**](../glossary.md#selection-and-arrangement).
- **File headings stand at the top level.**
  No heading stands above the file headings. A file heading stands at the top level of the bundle wherever its document is placed, and a directory names no division.
- **Source headings move down one heading level.**
  Beneath a file heading, a source H1 becomes H2, an H2 becomes H3, and so on. Every heading of one document moves by the same amount, whichever sections are selected, so the outline keeps the shape its author wrote.

```mermaid
flowchart TD
  H1["# Guide — the file heading"]
  H1 --> H2["## Procedure — a source H1, shifted"]
  H2 --> H3["### Steps — a source H2, shifted"]
  H1 --> H2b["## Rules — a source H1, shifted"]
```

*Figure 1. One File Heading per Source, with Every Source Level Shifted Down One.*

- **An absorbed title leaves the levels as written.**
  Where the file heading absorbs the document's title, it has taken the level the shift would make room for. The document's headings then keep their source levels.
- **A layout group is one division of the bundle.**
  By default a [**layout group**](../glossary.md#selection-and-arrangement) is one source document, and its division is that document's file heading.
- **A `group` pair joins a document to a merged group.**
  A document whose [**presets**](../glossary.md#sources) in force name a group in `group` joins that merged group. It shares one heading with every other document declaring the same name. [Frontmatter](frontmatter.md#group) states the field's shape.
- **The group's heading is its declared name in title case.**
  `harness-rules` heads `Harness-Rules`. A group is identified by its name exactly as declared, with no trimming or case folding.
- **Membership is explicit.**
  A document joined to a merged group is a [**member**](../glossary.md#selection-and-arrangement) of it. A declaration discovers no files, and an unannotated sibling keeps its own group.
- **Every member declares the same grouping depth.**
  The pair states a grouping depth beside the group's name: the source heading level whose sections the group merges. A disagreement between two members stops the run, which names both declarations.
- **Sections at the grouping depth are merged.**
  Each distinct heading text at that depth is emitted once, one level below the group's heading, with every member's contribution beneath it. Each deeper heading keeps its distance below it. A member's own heading at the grouping depth is replaced by the merged one.
- **A section two members share splits into variants.**
  Where two or more members contribute the same heading text, that section takes one [**variant**](../glossary.md#selection-and-arrangement) heading for each contributing document. A variant carries its document's text, lists and subheadings, which move one level down beneath it. Each item stays with its document, and a section one member alone contributes keeps that member's arrangement.

## In depth

### Titles and levels

- **A file heading is literal text.**
  Punctuation in a title or a path opens no link, image or HTML.
- **A link to the title reaches the file heading.**
  A reference to the title a file heading absorbed resolves to that file heading, a document's link to its own title among them.
- **A title is absorbed only where its section is emitted.**
  Where a selection leaves the title's section out, the file heading still carries the title's text. The document's headings then move down one level, as [the basics](#the-basics) state.
- **Setext headings become ATX where the shift requires it.**
  They keep their visible text.
- **Text in a code block is untouched.**
  Heading-like text inside a code block is no heading, and no level is written for it.
- **A heading beyond H6 stops the run.**
  A source heading that would land beyond H6 fails the run. The run does not flatten it or write an H7 as though it were a heading.

### What a pair places

- **Each link places the document under one pair.**
  Each link places the document under the one pair its selection puts in force, as [Presets](presets.md#group-pairs) states. Two links selecting different pairs place it in each of their groups, its selected content emitted once in each.
- **A pair places its own document's sections and no other's.**
  A linked document is placed by its own pair wherever a parent bundles it. It is arranged under that pair before the parent merges it, so it arrives with every group it placed already standing inside its division.
- **A link that bundles nothing places nothing.**
  A document may write a link it does not bundle: to a document that declares nothing, a target an [**operator**](../glossary.md#references) withholds, a remote address or a resource. Such a link stays that document's content where it was written.
- **A target only a deferral reaches joins no group.**
  The target of a [**deferral**](../glossary.md#references) is validated, and joins no group where no other link bundles it.

### Where a group stands

A merged group stands inside the division holding the document whose link placed its first member in that group. It stands there after everything that division carries of its own.

- **The entry's groups stand at the top level.**
  A group the entry places its first member in stands at the top level of the bundle.
- **No group stands inside itself.**
  A group whose first member is placed by a document standing inside that group stands at the top level too.
- **A later member joins the group where it stands.**
  The link that placed the first member decides the place, and no later link moves it.
- **A document in two groups has each group where its own link was written.**
  A document two links place under different pairs joins two groups, and each stands inside the division of the link that placed the document there.
- **A placing document in several groups.**
  Where the document writing the link itself stands in several groups, the group it places stands inside the first of them the bundle places.

Each division enclosing a group moves every heading of the group one level deeper. The group's heading therefore takes the level below the heading of the division holding it:

```
Entry                       ← the entry's file heading, H1
  Notes                     ← the group the entry's link placed, H2
    Titled                  ← a member's subsection, H3
    Findings                ← a merged section, H3
```

Nesting spends heading levels. A heading a nested group pushes beyond H6 stops the run, and the run does not lift the group to the top level. A shared document linked from deep divisions is where this bites. The author places the group's first member through a shallower document, such as the entry, or keeps the members' headings shallow.

### Preamble groups

A document may join a merged group through fragment selections alone, with no link selecting the whole of it. Such a document also contributes its [**preamble**](../glossary.md#sources): its H1 title and the content between that title and its first H2.

- **Why it is carried.**
  The preamble supplies the document's context without widening the run's [**closure**](../glossary.md#references) beyond the references that selected its sections. A whole-document selection already carries this material in the document's own group.
- **One preamble group for each folder.**
  The parent folder's name, in title case, heads one preamble group at H2 for all such documents sharing that folder. Within it, each filename without its Markdown suffix, in title case, names an H3 subsection. The subsection carries that document's preamble once, however many of its sections are selected.
- **Order.**
  Preamble groups follow the bundle's other groups, in the order their parent folders first contribute. Documents within each follow the source [**placement order**](../glossary.md#selection-and-arrangement).
- **Documents that take none.**
  A document at the working-directory root has no parent-folder group. A titled entry fragment already standing in its own group contributes no duplicate preamble group.
- **The subsection absorbs a matching title.**
  The filename subsection absorbs a title whose [**slug**](../glossary.md#addressing) agrees with the filename stem, as a file heading does. A title that does not agree remains beneath the subsection.
- **Links in a preamble.**
  They resolve from their source document and point at targets the bundle already carries. A target absent from the bundle keeps its readable source link. A preamble link creates no [**dependency**](../glossary.md#references) and opens no composition or dispatch.
- **Structural ancestors stay in the merged group.**
  The [**structural ancestors**](../glossary.md#selection-and-arrangement) needed to place selected sections remain in the declared merged group. They are no content for a member subsection, and an unselected absorbed title creates no empty member subsection there. The selected sections keep their declared grouping and variants.

### Member names

A member subsection names one member inside its merged group.

- **Who takes a subsection.**
  A member that contributes content above the grouping depth takes one subsection naming it. That content is its preamble, or a section shallower than the grouping depth.
- **A section holding only merged sections is no such content.**
  A shallower section may hold selected content at the grouping depth and nothing above it but headings. That content joins the merge, and the section's heading would name nothing beneath a subsection, so it opens none.
- **An empty section stays the member's content.**
  So does a shallower section whose subsections are not selected.
- **A reference to a section the merge carries.**
  A reference to a shallower section whose content joined the merge resolves to the first heading the group emits for a section it holds.
- **The name is the shortest run of the path that tells the member apart.**
  The run is measured against the group's other members, after dropping the segments they all share and a trailing word the group's heading already states. It is written in title case. `artifacts/epic-issue-body.md` contributes `Epic-Issue-Body` under `Artifacts`, and `guides/alpha/notes.md` beside `guides/beta/notes.md` contributes `Alpha/Notes`.
- **A name with no word falls back to the path.**
  A member whose name would carry no word, such as `rules/-.md`, is named by its path text: `Rules/-.md`.
- **One name serves every heading of the member.**
  The same name heads the member's subsection and every variant heading it carries, so a reader meets each member named one way.
- **The subsection absorbs a matching title.**
  A member's subsection absorbs the member's own title where the title's slug agrees with the file's stem, as a file heading absorbs a document's title. `notes/titled.md` titled `Titled` takes the subsection `Titled`, and the title is not emitted again.
- **An absorbed title earns a subsection.**
  A member whose title is absorbed takes its subsection even where everything else it carries sits at the grouping depth. So does a member the group emits nothing else from. Either subsection is the heading alone.
- **References to the member.**
  A whole-document reference to the member resolves to its subsection, and so does a reference to the title the subsection absorbed.
- **A title that does not match stays content.**
  A title above the grouping depth whose slug does not agree with the stem is that member's content where a reference selects it. It is emitted beneath the subsection.
- **Content sits one level below the subsection.**
  The shallowest heading the member emits beneath its subsection takes the level directly beneath it, and every other heading keeps its distance from that one. A title the subsection absorbs, or one no reference selects, therefore claims no level. Content opening at H3 takes that level as content opening at H2 does.
- **A member with nothing above the grouping depth takes no subsection.**
  This holds where all its content sits at the grouping depth and it has no title for a subsection to absorb. The merged sections it contributes to name it. A whole-document reference to it resolves to the first heading the group emits from it that no other member shares.
- **The entry can be the group's parent.**
  The first entry document is the group's parent where it is a member. The sections it carries at the grouping depth lead the group's merged sections in its own order, its contribution first where several members share one.
- **A titled parent opens the group.**
  Where the parent carries its title above the grouping depth, that title opens the group in place of the group's name. Its other content above that depth follows at the levels its author wrote. The entry takes no subsection, and the other members' subsections follow the merged sections.
- **References to a titled parent.**
  A whole-document reference to a titled parent resolves to the heading carrying its title.
- **Subsections gather under an overview where content follows them.**
  The member subsections sit beneath an `Overview` heading, the group's [**overview**](../glossary.md#selection-and-arrangement), where the group also emits merged sections and a member carries content beneath its subsection. Where every subsection is the heading alone, or the group emits no merged section, they sit directly beneath the group heading.

```mermaid
flowchart TD
  G["# Rules &nbsp;(merged group heading)"]
  G --> O["## Overview"]
  O --> M1["### Common"]
  O --> M2["### Agent-Rules"]
  G --> S["## Workflow"]
  S --> V1["### Common &nbsp;(variant)"]
  S --> V2["### Agent-Rules &nbsp;(variant)"]
```

*Figure 2. A Merged Group: Members Above the Grouping Depth, Merged Sections Split into Variants.*

### Composed sections

A [**composition directive**](../glossary.md#references) places its target's section beneath the section writing it, not in a division of its own, and a `group` pair places nothing a directive composes. [Composition](composition.md#where-it-lands) states where a composed section lands and the levels it takes.

### Two headings that read alike

Distinct file headings can coincide: two documents with one title, or two untitled documents whose paths differ only by extension or capitalization.

- **Both are published.**
  The later heading takes an [**ordinal**](../glossary.md#addressing), as any repeated heading does. The run warns once, naming the shared text and each source. A reader tells the two apart by where they stand.
- **Member headings follow the same rule.**
  Two member headings of one merged group whose complete paths still yield one name are both published, and the run warns.
- **Repeated headings inside one document are the author's own ambiguity.**
  The run refuses them earlier, when a fragment selects one, as [References](references.md#whole-documents-and-sections) states.

### Title case

Headings the run generates are written in title case: each word capitalized, the name's separators kept. A path keeps its slashes and hyphens, and each part of a hyphenated word is capitalized.

The convention covers what the run writes and nothing else. These keep their own spelling:

- A heading an author wrote.
- A document title carried by a file heading.
- A dispatch-set item's link text.
- A filesystem path a diagnostic names.

### Empty generated headings

A group, `Overview` or preamble heading the run generates is left out where nothing stands beneath it and no reference or entry names it. The run warns once for each heading it leaves out. Authored headings and structural ancestors are kept, and no link is redirected or left without a target.

## What is refused

| Situation | Code | What to change |
| --- | --- | --- |
| A source heading would land beyond H6, moved there by the level shift or by the divisions enclosing a nested group | `E_HEADING_DEPTH_OVERFLOW` | Flatten the source outline, or place the group's first member through a shallower document |
| Two members of one group declare different grouping depths | `E_GROUP_CONFLICT` | Declare one grouping depth in every member of the group |
| Two file headings, or two member headings of one merged group, carry one text | `W_COINCIDENT_HEADING` | The run publishes and warns; retitle one document or rename one path to tell them apart |
| A generated group, `Overview` or preamble heading would hold nothing | `W_EMPTY_SECTION` | The run publishes without the heading and warns; write the content it would hold, or leave it out |

[Diagnostics](../running/diagnostics.md) states what each code means.

## Contract

The design states the file heading, level shift and grouping rules in full, in [File-scoped hierarchy](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#file-scoped-hierarchy) and [Grouping](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#grouping). Each list below is headed by the design rules its fixtures hold a build to.

*Absorbed title*, *Group shift*, *Heading syntax*, *Containers* and *Depth overflow*:

- [every-level-moves-down-one](../../fixtures/hierarchy/every-level-moves-down-one)
- [a-setext-heading-becomes-atx](../../fixtures/hierarchy/a-setext-heading-becomes-atx)
- [a-setext-heading-an-absorbed-title-leaves](../../fixtures/hierarchy/a-setext-heading-an-absorbed-title-leaves)
- [headings-a-container-carries](../../fixtures/hierarchy/headings-a-container-carries)
- [a-reference-naming-an-absorbed-title](../../fixtures/absorbed-title/a-reference-naming-an-absorbed-title)
- [a-second-h1-leaves-the-title](../../fixtures/identity/a-second-h1-leaves-the-title)
- [same-basename-in-two-directories](../../fixtures/identity/same-basename-in-two-directories)
- [path-needing-escaping](../../fixtures/identity/path-needing-escaping)
- [a-source-heading-the-shift-pushes-past-the-sixth](../../fixtures/depth-overflow/a-source-heading-the-shift-pushes-past-the-sixth)

*Group membership*, *Consistent depth*, *Group naming*, *Document-keyed sections* and *Variants by document*:

- [one-entry-bundled-by-group](../../fixtures/grouping/one-entry-bundled-by-group)
- [one-entry-under-a-group](../../fixtures/grouping/one-entry-under-a-group)
- [conflicting-member-depths](../../fixtures/grouping/conflicting-member-depths)
- [a-rule-matching-no-document-in-the-closure](../../fixtures/grouping/a-rule-matching-no-document-in-the-closure)
- [one-spelling-for-every-generated-heading](../../fixtures/grouping/one-spelling-for-every-generated-heading)

*A file places its own sections*, *Composition from the leaves up* and *Nested groups*:

- [a-file-places-its-own-sections](../../fixtures/grouping/a-file-places-its-own-sections)
- [a-linked-file-is-composed-before-its-parent-merges-it](../../fixtures/grouping/a-linked-file-is-composed-before-its-parent-merges-it)
- [a-link-a-file-does-not-bundle-stays-its-content](../../fixtures/grouping/a-link-a-file-does-not-bundle-stays-its-content)
- [an-intermediate-group-nests-inside-its-parent](../../fixtures/grouping/an-intermediate-group-nests-inside-its-parent)
- [a-group-its-own-member-places-stands-at-the-top-level](../../fixtures/grouping/a-group-its-own-member-places-stands-at-the-top-level)
- [a-group-placed-by-a-document-in-two-groups](../../fixtures/grouping/a-group-placed-by-a-document-in-two-groups)
- [a-nested-group-pushing-a-heading-past-the-sixth-fails](../../fixtures/grouping/a-nested-group-pushing-a-heading-past-the-sixth-fails)

*Document content above the grouping depth*, *A heading for every member*, *The overview section* and *The parent arrangement*:

- [a-section-holding-only-merged-sections-opens-no-member-subsection](../../fixtures/grouping/a-section-holding-only-merged-sections-opens-no-member-subsection)
- [a-member-named-by-the-title-it-absorbs](../../fixtures/grouping/a-member-named-by-the-title-it-absorbs)
- [a-member-whose-name-carries-no-word-takes-its-path-text](../../fixtures/grouping/a-member-whose-name-carries-no-word-takes-its-path-text)
- [members-of-one-stem-in-different-directories](../../fixtures/grouping/members-of-one-stem-in-different-directories)
- [a-whole-document-reference-to-a-member](../../fixtures/grouping/a-whole-document-reference-to-a-member)
- [two-members-contributing-one-heading-text](../../fixtures/grouping/two-members-contributing-one-heading-text)
- [a-group-emitting-no-merged-section](../../fixtures/grouping/a-group-emitting-no-merged-section)
- [a-titled-parent-reached-as-a-whole-at-depth-two](../../fixtures/grouping/a-titled-parent-reached-as-a-whole-at-depth-two)

*Residual ambiguity*, and the coinciding file headings of *File-scoped hierarchy*:

- [two-documents-sharing-a-title](../../fixtures/identity/two-documents-sharing-a-title)
- [paths-differing-only-by-suffix](../../fixtures/identity/paths-differing-only-by-suffix)
- [two-members-whose-paths-differ-only-by-suffix](../../fixtures/grouping/two-members-whose-paths-differ-only-by-suffix)

*Empty Generated Wrappers*, which the design states under [Grouping](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#grouping), preamble groups and the level a member's content takes:

- [partial-selections-share-folder-preambles](../../fixtures/grouping/partial-selections-share-folder-preambles)
- [content-beneath-an-unselected-title-sits-one-level-below-its-subsection](../../fixtures/grouping/content-beneath-an-unselected-title-sits-one-level-below-its-subsection)
- [content-opening-below-h2-sits-one-level-below-its-subsection](../../fixtures/grouping/content-opening-below-h2-sits-one-level-below-its-subsection)

## Next

[Composition](composition.md) places a section beneath the step that needs it.
