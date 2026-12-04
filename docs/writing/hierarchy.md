# Hierarchy

How the headings of a bundle are arranged.

## Why

A bundle is one Markdown document, read from its headings, so they must keep the outline each author wrote.

## Example

![Three source files beside the bundle that merges them under one Rules heading.](../images/groups.svg)

*One group heading, a subsection for each member, shared sections split by document.*

## The basics

- **File heading.**
  Each contributing source takes one [**file heading**](../glossary.md#selection-and-arrangement), an H1 with no heading above it, wherever its document is placed. A directory names no division.
- **Title.**
  It carries the document's title, the first heading where that is the only document-level H1, and the title is not emitted again.
- **No title.**
  An untitled document is headed by its path from the [working directory](sources.md#the-working-directory), without its Markdown suffix, in [**title case**](../glossary.md#selection-and-arrangement).
- **Level shift.**
  Beneath a file heading, every heading of a document moves down one heading level, whichever sections are selected. Where the file heading absorbs the title, they keep their source levels.

```mermaid
flowchart TD
  H1["# Guide — the file heading"]
  H1 --> H2["## Procedure — a source H1, shifted"]
  H2 --> H3["### Steps — a source H2, shifted"]
  H1 --> H2b["## Rules — a source H1, shifted"]
```

*Figure 1. One File Heading per Source.*

- **Layout group.**
  A [**layout group**](../glossary.md#selection-and-arrangement) is one division of the bundle, by default one source document under its file heading.
- **Merged group.**
  Documents whose [**presets**](../glossary.md#sources) in force name one group in [`group`](frontmatter.md#group) share one heading.
- **Group heading.**
  The name identifies the group exactly as declared, with no trimming or case folding, and heads it in title case, as `Harness-Rules`.
- **Membership.**
  Each such document is a [**member**](../glossary.md#selection-and-arrangement). A declaration discovers no files, and an unannotated sibling keeps its own group.
- **Grouping depth.**
  The pair also states the source heading level whose sections the group merges. Members that disagree stop the run, which names both declarations.
- **Merged sections.**
  Each distinct heading text at the grouping depth is emitted once, one level below the group's heading, replacing each member's own, with every member's contribution beneath it. Deeper headings keep their distance.
- **Variants.**
  A section several members contribute takes one [**variant**](../glossary.md#selection-and-arrangement) heading for each contributing document, with that document's text, lists and subheadings one level down. A section one member contributes keeps its arrangement.

## In depth

### Titles and levels

- Punctuation in a file heading opens no link, image or HTML. A reference to an absorbed title, a document's link to its own title among them, resolves to the file heading.
- Where a selection leaves out the title's section, the file heading carries the title's text but absorbs nothing, so the document's headings move down one level.
- Setext headings become ATX where the shift requires, keeping their text. Heading-like text in a code block is no heading and takes no level.
- A heading that would land beyond H6 stops the run, which neither flattens it, writes an H7, nor lifts a nested group to the top level.

### What a pair places

- Each link places the document under the one pair its selection puts in force ([Presets](presets.md#group-pairs)). Links selecting different pairs place it in each group, its selected content emitted once in each.
- A pair places no other document's sections. A linked document is arranged under its own pair before a parent merges it, arriving with every group it placed inside its division.
- A link stays content where written, placing nothing, when it names a document that declares nothing, a target an [**operator**](../glossary.md#references) withholds, a remote address or a resource.
- A [**deferral**](../glossary.md#references)'s target is validated, and joins no group unless another link bundles it.

### Where a group stands

A merged group stands inside the division of the document whose link placed its first member, after that division's own content. Later members join it there, and no later link moves it.

- It stands at the top level where the entry places its first member, or where a document inside that group does: no group stands inside itself.
- A document two links place under different pairs joins two groups, each inside the division of the link that placed it there.
- A group placed by a document standing in several groups stands inside the first of them the bundle places.

Each enclosing division moves the group's headings one level deeper.

### Preamble groups

A document joining a merged group through fragment selections alone, with no link selecting the whole of it, also contributes its [**preamble**](../glossary.md#sources): its H1 title and the content before its first H2.

- The run's [**closure**](../glossary.md#references) is not widened, and a whole-document selection carries the preamble in the document's own group.
- The parent folder's name heads one preamble group at H2 for all such documents in that folder. Each filename without its Markdown suffix heads an H3 subsection carrying that document's preamble once, however many sections are selected. Both take title case.
- Preamble groups follow the bundle's other groups, in the order their folders first contribute. Documents within each follow the source [**placement order**](../glossary.md#selection-and-arrangement). A document at the working-directory root takes none, nor does a titled entry fragment already standing in its own group.
- The subsection absorbs a title whose [**slug**](../glossary.md#addressing) agrees with the filename stem; any other title stays beneath it.
- A preamble's links resolve from their source document to targets the bundle carries, and an absent target keeps its readable source link. They create no [**dependency**](../glossary.md#references) and open no composition or dispatch.
- The [**structural ancestors**](../glossary.md#selection-and-arrangement) that place selected sections stay in the declared merged group and are no content for a member subsection. An unselected absorbed title creates no empty member subsection, and selected sections keep their declared grouping and variants.

### Member names

- A member with content above the grouping depth takes a subsection naming it: its preamble or a shallower section, even an empty one or one whose subsections are not selected.
- A shallower section holding only headings above its selected content at the grouping depth opens none: the content joins the merge, and a reference to the section resolves to the first heading the group emits for a section it holds.
- The name is the shortest run of the path telling the member from the others, in title case, after dropping segments all members share and a trailing word the group's heading states. `artifacts/epic-issue-body.md` gives `Epic-Issue-Body` under `Artifacts`, and `guides/alpha/notes.md` beside `guides/beta/notes.md` gives `Alpha/Notes`. A name with no word is the path text, as `Rules/-.md`. One name heads the member's subsection and each of its variant headings.
- The subsection absorbs a title whose slug agrees with the file's stem. Such a member takes its subsection, the heading alone, even where all else it carries sits at the grouping depth or the group emits nothing else from it. Any other title above the grouping depth is content beneath the subsection where a reference selects it.
- A whole-document reference to the member, or a reference to the absorbed title, resolves to the subsection.
- The shallowest heading a member emits beneath its subsection sits directly below it, whether it opens at H2 or H3, and the rest keep their distance. An absorbed or unselected title claims no level.
- A member with all its content at the grouping depth and no title to absorb takes none, and its merged sections name it. A whole-document reference resolves to the first heading the group emits from it that no other member shares.
- The first entry document, where it is a member, is the group's parent. Its sections at the grouping depth lead the merged sections in its own order, its contribution first in a shared one.
- A parent's title above the grouping depth opens the group in place of the group's name, its other content above that depth following at the levels written. The entry takes no subsection, other members' subsections follow the merged sections, and a whole-document reference to the parent resolves to its title's heading.
- Member subsections sit beneath an `Overview` heading, the group's [**overview**](../glossary.md#selection-and-arrangement), where the group emits merged sections and a member carries content beneath its subsection. Otherwise they sit directly beneath the group heading.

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

*Figure 2. A Merged Group.*

### Composed sections

A [**composition directive**](../glossary.md#references) places its target beneath the section writing it ([Composition](composition.md#where-it-lands)), and a `group` pair places nothing it composes.

### Two headings that read alike

Two file headings can coincide: documents sharing a title, or untitled documents whose paths differ only by extension or capitalization. So can two member headings of one merged group whose complete paths yield one name. Both are published, the later taking an [**ordinal**](../glossary.md#addressing), and the run warns once, naming the shared text and each source. A repeated heading inside one document is refused when a fragment selects it ([References](references.md#whole-documents-and-sections)).

### Title case

Generated headings take title case: each word and each part of a hyphenated word capitalized, a path's slashes and hyphens kept. An authored heading, a title a file heading carries, a dispatch-set item's link text and a filesystem path a diagnostic names keep their own spelling.

### Empty generated headings

A generated group, `Overview` or preamble heading is left out where nothing stands beneath it and no reference or entry names it, and the run warns once for each. Authored headings and structural ancestors stay, and no link is redirected or left without a target.

## What is refused

| Situation | Code | What to change |
| --- | --- | --- |
| A heading would land beyond H6, through the level shift or a nested group | `E_HEADING_DEPTH_OVERFLOW` | Flatten the outline, or place the group's first member through a shallower document |
| Members of one group declare different grouping depths | `E_GROUP_CONFLICT` | Declare one depth in every member |
| Two file headings, or two member headings of one group, carry one text | `W_COINCIDENT_HEADING` | A warning; retitle or rename one |
| A generated group, `Overview` or preamble heading would hold nothing | `W_EMPTY_SECTION` | A warning; write its content |

## Contract

The design's [File-scoped hierarchy](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#file-scoped-hierarchy) and [Grouping](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#grouping) state these rules, held by these fixtures:
[every-level-moves-down-one](../../fixtures/hierarchy/every-level-moves-down-one),
[a-setext-heading-becomes-atx](../../fixtures/hierarchy/a-setext-heading-becomes-atx),
[a-setext-heading-an-absorbed-title-leaves](../../fixtures/hierarchy/a-setext-heading-an-absorbed-title-leaves),
[headings-a-container-carries](../../fixtures/hierarchy/headings-a-container-carries),
[a-reference-naming-an-absorbed-title](../../fixtures/absorbed-title/a-reference-naming-an-absorbed-title),
[a-second-h1-leaves-the-title](../../fixtures/identity/a-second-h1-leaves-the-title),
[same-basename-in-two-directories](../../fixtures/identity/same-basename-in-two-directories),
[path-needing-escaping](../../fixtures/identity/path-needing-escaping),
[a-source-heading-the-shift-pushes-past-the-sixth](../../fixtures/depth-overflow/a-source-heading-the-shift-pushes-past-the-sixth),
[one-entry-bundled-by-group](../../fixtures/grouping/one-entry-bundled-by-group),
[one-entry-under-a-group](../../fixtures/grouping/one-entry-under-a-group),
[conflicting-member-depths](../../fixtures/grouping/conflicting-member-depths),
[a-rule-matching-no-document-in-the-closure](../../fixtures/grouping/a-rule-matching-no-document-in-the-closure),
[one-spelling-for-every-generated-heading](../../fixtures/grouping/one-spelling-for-every-generated-heading),
[a-file-places-its-own-sections](../../fixtures/grouping/a-file-places-its-own-sections),
[a-linked-file-is-composed-before-its-parent-merges-it](../../fixtures/grouping/a-linked-file-is-composed-before-its-parent-merges-it),
[a-link-a-file-does-not-bundle-stays-its-content](../../fixtures/grouping/a-link-a-file-does-not-bundle-stays-its-content),
and [an-intermediate-group-nests-inside-its-parent](../../fixtures/grouping/an-intermediate-group-nests-inside-its-parent).

Other fixtures include [a-group-its-own-member-places-stands-at-the-top-level](../../fixtures/grouping/a-group-its-own-member-places-stands-at-the-top-level),
[a-group-placed-by-a-document-in-two-groups](../../fixtures/grouping/a-group-placed-by-a-document-in-two-groups),
[a-nested-group-pushing-a-heading-past-the-sixth-fails](../../fixtures/grouping/a-nested-group-pushing-a-heading-past-the-sixth-fails),
[a-section-holding-only-merged-sections-opens-no-member-subsection](../../fixtures/grouping/a-section-holding-only-merged-sections-opens-no-member-subsection),
[a-member-named-by-the-title-it-absorbs](../../fixtures/grouping/a-member-named-by-the-title-it-absorbs),
[a-member-whose-name-carries-no-word-takes-its-path-text](../../fixtures/grouping/a-member-whose-name-carries-no-word-takes-its-path-text),
[members-of-one-stem-in-different-directories](../../fixtures/grouping/members-of-one-stem-in-different-directories),
[a-whole-document-reference-to-a-member](../../fixtures/grouping/a-whole-document-reference-to-a-member),
[two-members-contributing-one-heading-text](../../fixtures/grouping/two-members-contributing-one-heading-text),
[a-group-emitting-no-merged-section](../../fixtures/grouping/a-group-emitting-no-merged-section),
[a-titled-parent-reached-as-a-whole-at-depth-two](../../fixtures/grouping/a-titled-parent-reached-as-a-whole-at-depth-two),
[two-documents-sharing-a-title](../../fixtures/identity/two-documents-sharing-a-title),
[paths-differing-only-by-suffix](../../fixtures/identity/paths-differing-only-by-suffix),
[two-members-whose-paths-differ-only-by-suffix](../../fixtures/grouping/two-members-whose-paths-differ-only-by-suffix),
[partial-selections-share-folder-preambles](../../fixtures/grouping/partial-selections-share-folder-preambles),
[content-beneath-an-unselected-title-sits-one-level-below-its-subsection](../../fixtures/grouping/content-beneath-an-unselected-title-sits-one-level-below-its-subsection),
and [content-opening-below-h2-sits-one-level-below-its-subsection](../../fixtures/grouping/content-opening-below-h2-sits-one-level-below-its-subsection).

## Next

[Composition](composition.md) places a section beneath the step that needs it.
