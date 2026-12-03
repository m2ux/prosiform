# Operators

The marks that change how a link's target is bundled.

## Why

A plain link to a declaring document carries that document into the bundle. Some material belongs elsewhere: in a later run, with a sub-agent, or beneath the step that cites it. One mark at the start of the link's text says which.

## Example

One step of `modes/review.md` links `protocols/publish.md` with the `⇉` mark. The run publishes a second bundle for that target, and the first bundle carries none of its content:

![modes/review.md, rules.md and protocols/publish.md on the left. On the right, two bundles: the entry's, with a dispatch link to ../protocols/publish.bundle.md, and that bundle on its own holding Publish.](../images/dispatch.svg)

*The link keeps its mark and points at the bundle to follow, and `publish.md` contributes no content to the bundle that linked it.*

## The basics

An [**operator**](../glossary.md#references) is a mark opening a link's text, followed by a space, as in `[⇉ Publish](../protocols/publish.md)`. It states how the target is bundled, in place of the default. There are four marks:

| Mark | Name | What `pf` does with the link | What the bundle's reader sees |
| --- | --- | --- | --- |
| `¬` | [**deferral**](../glossary.md#references) | Leaves the target out of this bundle, to be bundled by a run of its own | The link's text without the mark, pointing at the target's own source file |
| `⇉` | [**dispatch**](../glossary.md#references) | Bundles the target on its own, as a further bundle in the same run folder | The link with its mark, pointing at that bundle's file |
| `⫽` | [**parallel dispatch**](../glossary.md#references) | Bundles the target on its own, beside the other `⫽` targets of its section | The link's text without the mark, pointing at a sub-section that lists each of those bundles |
| `↳` | [**composition**](../glossary.md#references) | Places the target's section beneath the section writing the link | The link's text without the mark, pointing at the heading placed for it |

- **A mark needs its space.**
  A mark followed directly by text opens no operator. `[⇉Sync](sync.md)` is an ordinary link whose text happens to begin with an arrow, and the mark stays in the published text.
- **Three marks withhold the target.**
  Through a `¬`, `⇉` or `⫽` link, the target adds nothing to the bundle carrying the link: no content, no dependency and no layout group membership.
- **One mark places the target.**
  A `↳` link carries the target's section, beneath the section writing the link. [Composition](composition.md) states where it lands.
- **The target must be there.**
  An operator's target must exist, declare `prosiform` and carry the heading the link names. A bundle an agent will follow is one that can succeed.
- **Marks are written together.**
  Where a link carries two marks, no blank stands between them, and one blank stands between the last mark and the link's text. The run accepts one pair, `¬↳`.
- **The guide speaks to the agent.**
  `pf` run with no arguments prints the [**guide**](../glossary.md#the-act-and-the-artifact), which tells an agent what to do on meeting each mark in a bundle. This page states what `pf` does with the link and what it publishes. [Invocation](../../invocation.md#guide) says who reads the guide.

The run reads the opening of a link's text in this order:

```mermaid
flowchart TD
  Text["link text opens with marks"] --> Space{"a space follows<br/>the marks?"}
  Space -- no --> Plain["an ordinary link:<br/>the mark is text"]
  Space -- yes --> Second{"another symbol<br/>follows the space?"}
  Second -- "yes: ¬ ⇉ or ¬ ↳" --> Refused["refused: symbols<br/>are written together"]
  Second -- no --> Combined{"the marks written<br/>together"}
  Combined -- "¬⇉, ¬⫽, ⇉↳, ⫽↳ or ⇉⫽" --> Contradicts["refused: the marks<br/>cannot be carried out together"]
  Combined -- "¬, ⇉, ⫽, ↳ or ¬↳" --> Operator["an operator"]
  Operator --> Target{"names a Markdown document<br/>or section that declares?"}
  Target -- no --> RefusedToo["refused"]
  Target -- yes --> Withheld["withheld from this bundle,<br/>bundled as the mark states"]
```

*Figure 1. How a Mark at the Start of Link Text Is Read, and Where It Is Refused.*

## In depth

### Combinations

Each row shows a written form and how the run reads it:

| Written | Read as |
| --- | --- |
| `[¬ the rules](rules.md)` | A deferral, which withholds its target from this bundle |
| `[⇉ the rules](rules.md)` | A dispatch |
| `[⫽ the rules](rules.md)` | A parallel dispatch |
| `[↳ Inputs](a.md#in)` | A composition directive |
| `[¬↳ Inputs](a.md#in)` | A deferred directive, published as `[Inputs](#…)` |
| `[⇉Sync](a.md)`, `[⇉](a.md)`, `[↳](a.md)` | Ordinary links: a mark opens an operator only before a blank |
| `[¬ ⇉ the rules](rules.md)`, `[¬ ↳ Inputs](a.md#in)` | Refused: a blank between two symbols states no one operation |
| `[¬⇉ the rules](rules.md)`, `[¬⫽ the rules](rules.md)` | Refused: a dispatch is bundled up front, so no bundle publishes a deferred one |
| `[⇉↳ Inputs](a.md#in)`, `[⫽↳ Inputs](a.md#in)` | Refused: a dispatch sends material to a sub-agent and a directive places it inline, so the two contradict |
| `[⇉⫽ the rules](rules.md)` | Refused: two dispatch marks state two ways for one sub-agent to run |
| `[→](a.md#in)`, `[¬→](a.md#in)` | Refused: an arrow label states no operation |

- **The one pair.**
  A deferral combines with the composition mark alone, so `[¬↳ Outputs](call.md#outputs)` is a deferred composition. A later run places the section, as [Composition](composition.md#deferred-directives) states.
- **Marks in a title.**
  A mark belongs at the start of a link's text. The run refuses one written in a link's title, as [Presets](presets.md#title-grammar) states.
- **What a mark may name.**
  A `¬`, `⇉` or `⫽` mark states how a Markdown document or section that declares `prosiform` is bundled. The run refuses one on a link or an image naming anything else: a remote address, a resource, or a document that declares nothing. [Composition](composition.md#the-target) states what a `↳` link may name.
- **A target that is missing.**
  The run refuses an operator naming a document that does not exist, or a heading its document lacks.
- **Diagrams.**
  A diagram link's marks open the text of the element the link is drawn on, as [Diagram Links](diagram-links.md#operators-and-titles) states.

### Arrow labels

Composition has one mark, `↳`. The run refuses a link whose label is plain text of exactly one [**arrow**](../glossary.md#references), once the operator marks and blanks before it are set aside. The refusal names the link and points at `[↳ …]`. So `[→](a.md#out)`, `[¬→](a.md#out)`, `[&rarr;](a.md#out)` and a supplementary-plane `[🡒](a.md#out)` are refused alike.

An arrow is a scalar of the four Arrows blocks, or a Dingbats or Miscellaneous Symbols and Arrows scalar whose Unicode name holds `ARROW`. The marks `⇉` and `↳` stand apart from the rule: each alone as a label is an ordinary link.

Any other label is an ordinary link:

- a footnote mark, a superscript or a letter
- a label with a blank
- emphasis or code around the arrow
- two arrows
- a multi-scalar sequence

### What each mark publishes

This source writes one plain link and each of the four marks, `⫽` twice:

```markdown
---
prosiform: {}
---
# Guide

## Prepare

Keep to the [rules](rules.md#tests).

Leave the [¬ release notes](notes.md) to a later run.

Read what the call takes [↳ Inputs](call.md#inputs).

## Review

Hand on [⇉ the audit](audit.md).

Run [⫽ the code check](checks.md#code) beside [⫽ the test check](checks.md#tests).
```

`pf -o out guide.md` writes four bundles into `out/guide.bundles/`. The entry's bundle, `guide.bundle.md`, reads:

```markdown
# § Instructions

Run `pf`, then follow the guidance it prints. Follow [Guide](#guide) next.

# Guide

## Prepare

Keep to the [rules](#tests).

Leave the [release notes](../../notes.md) to a later run.

Read what the call takes [Inputs](#fetch).

### Inputs

#### Fetch

The address of the page.

## Review

Hand on [⇉ the audit](audit.bundle.md).

Run [the code check](#⫽-dispatch-set) beside [the test check](#⫽-dispatch-set).

### ⫽ Dispatch Set

[⇉ the code check](checks__code.bundle.md)
[⇉ the test check](checks__tests.bundle.md)

# Rules

### Tests

Every change carries a test.
```

The other three bundles are `audit.bundle.md`, `checks__code.bundle.md` and `checks__tests.bundle.md`. No bundle carries `notes.md`.

- **The marks come off.**
  A published link carries its text without the marks and the blanks after them. The one exception is a dispatch pointing at a bundle file, which keeps the `⇉` mark and one blank.
- **A deferral publishes its target's URI-escaped path.**
  The path runs from the folder the bundle is written into, so the bundle alone states where the target is, wherever its reader stands. Above, `notes.md` is published as `../../notes.md`, because the bundle's folder stands two below the one holding `notes.md`.
- **A deferral runs as written.**
  The published link keeps its fragment, and a link holding a fragment alone gains its document's path. Run from the bundle's folder, the link is an entry `pf` takes as written. [Presets](presets.md#what-a-deferral-carries) states what its title carries.

```mermaid
sequenceDiagram
  participant A as author
  participant P as pf
  participant R as bundle's reader
  A->>P: first run, on a source writing a ¬ link to notes.md
  P-->>R: a bundle whose link has no mark and points at ../../notes.md
  R->>P: second run, from the bundle's folder, with that link as its entry
  P-->>R: a bundle of notes.md
```

*Figure 2. The First Run Publishes a Deferred Link, and a Second Run Bundles Its Target.*

- **A dispatch publishes a link to a bundle file.**
  The link stands where its author wrote it, with its mark, pointing at the file its target is bundled to. [Dispatch](dispatch.md#what-a-dispatch-changes) states how that bundle is made.
- **A dispatch set publishes links to one sub-section.**
  Where the `⫽` links of one section, its [**set**](../glossary.md#references), name two or more distinct targets, each link is published without its mark, pointing at the section's `⫽ Dispatch Set` sub-section. [Dispatch](dispatch.md#dispatch-sets) states which links form a dispatch set, what the sub-section holds and what makes two targets distinct.
- **A dispatch set of one is a dispatch.**
  Each of its links is published as a `⇉` link to the target's bundle file, and the section gains no sub-section.
- **A composition publishes a link to the placed heading.**
  The link carries its text without the mark, pointing at the heading placed for its target, as [Composition](composition.md#where-it-lands) states.
- **What one author withheld stays withheld.**
  A deferral and a dispatch are never rewritten to a destination inside the bundle, even where another reference carried the target into it. Another author's reference does not change what this author withheld.

Three features change where a `⇉` link points, or what follows it:

- A dispatch carrying a [brief](../glossary.md#sources) points at a sub-section holding that brief, as [Briefs](briefs.md) states.
- A dispatch carrying a [pick token](../glossary.md#references) points at a sub-section listing one bundle for each choice, as [Choices](choices.md#a-picking-dispatch) states.
- A dispatch line names a model where its target states a [capability level](../glossary.md#sources), as [Models](models.md#where-the-model-is-published) states.

## What is refused

| Situation | Code | What to change |
| --- | --- | --- |
| A blank stands between two marks, as in `[¬ ⇉ …]` or `[¬ ↳ …]` | `E_UNSUPPORTED_CONSTRUCT` | Write the marks together, or keep one of them |
| A deferral mark is written against a dispatch mark, as `¬⇉` or `¬⫽` | `E_UNSUPPORTED_CONSTRUCT` | Keep one mark: defer the target, or dispatch it |
| A dispatch mark is written against the composition mark, as `⇉↳` or `⫽↳` | `E_UNSUPPORTED_CONSTRUCT` | Keep one mark: dispatch the target, or compose it |
| Two dispatch marks open one link, as `⇉⫽` | `E_UNSUPPORTED_CONSTRUCT` | Keep one dispatch mark |
| A link's label is exactly one arrow, as in `[→](…)` | `E_UNSUPPORTED_CONSTRUCT` | Write `↳`, a space and the link's text to compose the section |
| A `¬`, `⇉` or `⫽` link or image names a remote address, a resource or a document that declares nothing | `E_UNSUPPORTED_CONSTRUCT` | Declare `prosiform` in the target's frontmatter, or remove the mark |
| An operator names a document that does not exist, or a heading its document lacks | `E_TARGET_NOT_FOUND` | Name a document and a heading that exist |

[Diagnostics](../running/diagnostics.md) states what each code means.

## Contract

The contract design states the marks under [Link classification and resource handling](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#link-classification-and-resource-handling), in these rules:

- *The deferral mark*, *The dispatch operator* and *The parallel dispatch mark*
- *Operators that combine* and *An operator's target*
- *Dispatch links*, *Parallel dispatch sub-sections* and *A deferred link's destination*
- *A withheld link's target* and *A target that resolves to nothing*

Its [Section composition](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#section-composition) section states the arrow rule under *Operator marks*, and what a directive publishes under *The directive's link*.

These [fixtures](../../fixtures/README.md) hold a build to them:

- **A mark and its space:**
  [a-deferral-mark-with-no-space-after-it-opens-an-ordinary-link](../../fixtures/deferral/a-deferral-mark-with-no-space-after-it-opens-an-ordinary-link), [a-dispatch-mark-with-no-space-after-it-opens-an-ordinary-link](../../fixtures/dispatch/a-dispatch-mark-with-no-space-after-it-opens-an-ordinary-link), [a-parallel-mark-with-no-space-after-it-opens-an-ordinary-link](../../fixtures/parallel-dispatch/a-parallel-mark-with-no-space-after-it-opens-an-ordinary-link), [a-mark-with-no-space-after-it-is-text-beside-one](../../fixtures/dispatch/a-mark-with-no-space-after-it-is-text-beside-one) and [operator-marks-are-no-directive-label](../../fixtures/composition/operator-marks-are-no-directive-label).
- **The pair the run accepts:**
  [the-composition-mark-written-against-the-deferral-mark-is-a-deferred-directive](../../fixtures/composition/the-composition-mark-written-against-the-deferral-mark-is-a-deferred-directive) and [an-ordinary-deferred-label-is-a-deferral](../../fixtures/composition/an-ordinary-deferred-label-is-a-deferral).
- **A blank between marks:**
  [a-blank-between-the-marks-of-a-compound-operator](../../fixtures/dispatch/a-blank-between-the-marks-of-a-compound-operator) and [a-blank-between-the-deferral-mark-and-the-composition-mark-is-refused](../../fixtures/composition/a-blank-between-the-deferral-mark-and-the-composition-mark-is-refused).
- **A deferred dispatch:**
  [a-deferred-dispatch-is-refused](../../fixtures/dispatch/a-deferred-dispatch-is-refused) and [a-deferred-parallel-dispatch-is-refused](../../fixtures/parallel-dispatch/a-deferred-parallel-dispatch-is-refused).
- **A dispatch against a composition:**
  [a-dispatch-mark-written-against-the-composition-mark-is-refused](../../fixtures/composition/a-dispatch-mark-written-against-the-composition-mark-is-refused) and [a-parallel-mark-written-against-the-composition-mark-is-refused](../../fixtures/composition/a-parallel-mark-written-against-the-composition-mark-is-refused).
- **Two dispatch marks:**
  [a-link-carrying-two-dispatch-marks](../../fixtures/dispatch/a-link-carrying-two-dispatch-marks) and [a-link-carrying-the-parallel-mark-and-the-dispatch-operator](../../fixtures/parallel-dispatch/a-link-carrying-the-parallel-mark-and-the-dispatch-operator).
- **Arrow labels the run refuses:**
  [an-arrow-label-is-refused](../../fixtures/composition/an-arrow-label-is-refused), [a-deferred-arrow-label-is-refused](../../fixtures/composition/a-deferred-arrow-label-is-refused), [a-supplementary-arrow-label-is-refused](../../fixtures/composition/a-supplementary-arrow-label-is-refused) and [an-entity-decoding-to-one-arrow-is-refused](../../fixtures/composition/an-entity-decoding-to-one-arrow-is-refused).
- **Arrow labels behind a mark:**
  [a-blank-between-the-deferral-mark-and-an-arrow-label-is-refused](../../fixtures/composition/a-blank-between-the-deferral-mark-and-an-arrow-label-is-refused), [a-blank-between-the-dispatch-mark-and-an-arrow-label-is-refused](../../fixtures/composition/a-blank-between-the-dispatch-mark-and-an-arrow-label-is-refused), [a-dispatch-mark-written-against-an-arrow-label-is-refused](../../fixtures/composition/a-dispatch-mark-written-against-an-arrow-label-is-refused) and [a-parallel-mark-written-against-an-arrow-label-is-refused](../../fixtures/composition/a-parallel-mark-written-against-an-arrow-label-is-refused).
- **Labels that are ordinary links:**
  [non-arrow-labels-are-ordinary-links](../../fixtures/composition/non-arrow-labels-are-ordinary-links), [ascii-and-spaced-labels-are-ordinary-links](../../fixtures/composition/ascii-and-spaced-labels-are-ordinary-links), [formatted-labels-are-ordinary-links](../../fixtures/composition/formatted-labels-are-ordinary-links) and [multi-scalar-labels-are-ordinary-links](../../fixtures/composition/multi-scalar-labels-are-ordinary-links).
- **What a mark may name:**
  [a-deferred-link-naming-a-remote-address](../../fixtures/deferral/a-deferred-link-naming-a-remote-address), [a-deferred-link-naming-a-resource](../../fixtures/deferral/a-deferred-link-naming-a-resource), [a-deferred-image](../../fixtures/deferral/a-deferred-image), [a-deferred-link-naming-a-document-above-the-working-directory](../../fixtures/deferral/a-deferred-link-naming-a-document-above-the-working-directory), [a-dispatched-link-naming-a-remote-address](../../fixtures/dispatch/a-dispatched-link-naming-a-remote-address), [a-dispatched-link-naming-a-resource](../../fixtures/dispatch/a-dispatched-link-naming-a-resource), [a-dispatched-image](../../fixtures/dispatch/a-dispatched-image) and [a-parallel-link-naming-a-remote-address](../../fixtures/parallel-dispatch/a-parallel-link-naming-a-remote-address).
- **A target that is missing:**
  [operators-keep-the-absent-target-refusal](../../fixtures/inclusion/operators-keep-the-absent-target-refusal), [a-deferred-reference-naming-no-document](../../fixtures/deferral/a-deferred-reference-naming-no-document) and [a-deferred-reference-naming-no-heading](../../fixtures/deferral/a-deferred-reference-naming-no-heading).
- **What a deferral publishes:**
  [a-marked-reference-is-not-bundled](../../fixtures/deferral/a-marked-reference-is-not-bundled), [a-deferred-destination-named-from-the-bundle-folder](../../fixtures/deferral/a-deferred-destination-named-from-the-bundle-folder), [a-deferred-destination-resolves-from-an-output-folder-elsewhere](../../fixtures/deferral/a-deferred-destination-resolves-from-an-output-folder-elsewhere), [a-deferred-link-bundles-from-the-folder-its-bundle-is-in](../../fixtures/deferral/a-deferred-link-bundles-from-the-folder-its-bundle-is-in), [a-deferred-fragment-of-its-own-document](../../fixtures/deferral/a-deferred-fragment-of-its-own-document) and [a-deferral-stands-where-another-reference-carried-its-target](../../fixtures/deferral/a-deferral-stands-where-another-reference-carried-its-target).
- **What a dispatch and a dispatch set publish:**
  [a-dispatched-target-is-a-bundle-of-its-own](../../fixtures/dispatch/a-dispatched-target-is-a-bundle-of-its-own), [a-dispatch-link-keeps-its-text-and-one-blank-after-its-mark](../../fixtures/dispatch/a-dispatch-link-keeps-its-text-and-one-blank-after-its-mark), [a-set-in-one-section](../../fixtures/parallel-dispatch/a-set-in-one-section) and [a-set-of-one-target-publishes-as-an-inline-dispatch](../../fixtures/parallel-dispatch/a-set-of-one-target-publishes-as-an-inline-dispatch).

## Next

[Hierarchy](hierarchy.md) states how the bundle's headings are arranged.
