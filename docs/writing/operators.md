# Operators

The marks that change how a link's target is bundled.

## Why

A plain link to a declaring document carries that document into the bundle. Some material belongs in a later run, with a sub-agent, or beneath the step that cites it, and one mark opening the link's text says which.

## Example

One step of `modes/review.md` links `protocols/publish.md` with the `⇉` mark:

![Three source files beside two bundles: the entry's, with a dispatch link to ../protocols/publish.bundle.md, and that bundle on its own.](../images/dispatch.svg)

*The link keeps its mark and points at a second bundle.*

## The basics

An [**operator**](../glossary.md#references) is a mark opening a link's text, followed by a space, as in `[⇉ Publish](../protocols/publish.md)`:

| Mark | Name | What `pf` does with the link | What the bundle's reader sees |
| --- | --- | --- | --- |
| `¬` | [**deferral**](../glossary.md#references) | Leaves the target out, to be bundled by a run of its own | The text without the mark, pointing at the target's source file |
| `→` | [**same-agent bundle link**](../glossary.md#references) | Bundles the target on its own in the same run folder | An ordinary link to the generated bundle, which the current agent opens and reads |
| `⇉` | [**dispatch**](../glossary.md#references) | Bundles the target on its own, as a further bundle in the same run folder | The link with its mark, where it was written, pointing at that bundle's file |
| `⫽` | [**parallel dispatch**](../glossary.md#references) | Bundles the target on its own, beside the other `⫽` targets of its section | The text without the mark, pointing at a sub-section listing those bundles |
| `↳` | [**composition**](../glossary.md#references) | Places the target's section beneath the section writing the link, as [Composition](composition.md) states | The text without the mark, pointing at the heading placed for it |

- **A mark needs its space.**
  A mark followed by no blank opens no operator: `[⇉Sync](a.md)`, `[⇉](a.md)` and `[↳](a.md)` are ordinary links, and the mark stays in the published text.
- **Four marks withhold the target.**
  Through a `¬`, `→`, `⇉` or `⫽` link, the target adds nothing to the bundle carrying the link: no content, no dependency and no layout group membership.
- **The target must be there.**
  An operator's target must exist, declare `prosiform` and carry the heading the link names.
- **Marks are written together.**
  Two marks stand with no blank between them, and one blank before the link's text. The run accepts one pair, `¬↳`.
- **The guide speaks to the agent.**
  `pf` run with no arguments prints the [**guide**](../glossary.md#the-act-and-the-artifact), telling an agent what to do on meeting each mark ([Invocation](../../invocation.md#guide)).

```mermaid
flowchart TD
  Text["link text opens with marks"] --> Space{"a space follows<br/>the marks?"}
  Space -- no --> Plain["an ordinary link:<br/>the mark is text"]
  Space -- yes --> Second{"another symbol<br/>follows the space?"}
  Second -- "yes, as ¬ ⇉ or ¬ ↳:<br/>symbols are written together" --> Refused["refused"]
  Second -- no --> Combined{"the marks written<br/>together"}
  Combined -- "any other combination" --> Refused
  Combined -- "¬, →, ⇉, ⫽, ↳ or ¬↳" --> Target{"names a Markdown document<br/>or section that declares?"}
  Target -- no --> Refused
  Target -- yes --> Operator["an operator: withheld from this bundle,<br/>bundled as the mark states"]
```

*Figure 1. How a Mark Is Read.*

## In depth

### Combinations

- `[¬↳ Outputs](call.md#outputs)`, the one pair, is a deferred composition, published as `[Outputs](#…)`. A later run places the section ([Composition](composition.md#deferred-directives)).
- Every other combination is refused. A blank between two marks is also refused.
- The run refuses a mark written in a link's title ([Presets](presets.md#title-grammar)).
- A `¬`, `→`, `⇉` or `⫽` mark names a link to a Markdown document or section that declares `prosiform`, and a `↳` mark what [Composition](composition.md#the-target) states.
- A diagram link's marks open the text of the element the link is drawn on ([Diagram Links](diagram-links.md#operators-and-titles)).

### Arrow labels

The run refuses a link whose label is plain text of exactly one [**arrow**](../glossary.md#references), once the operator marks and blanks before it are set aside. The refusal names the link and points at `[↳ …]`. Write `[→ Outputs](a.md#out)` for a same-agent bundle link. With a bare arrow as the label, `[→](a.md#out)`, `[¬→](a.md#out)`, `[&rarr;](a.md#out)` and a supplementary-plane `[🡒](a.md#out)` are refused alike.

An arrow is a scalar of the four Arrows blocks, or a Dingbats or Miscellaneous Symbols and Arrows scalar whose Unicode name holds `ARROW`. `⇉` and `↳` stand apart: each alone as a label is an ordinary link.

A label opening with no operator can be an ordinary link: a footnote mark, a superscript or a letter, a label with a blank, emphasis or code around the arrow, two arrows, or a multi-scalar sequence.

### What each mark publishes

One source writes each of the five marks:

```markdown
…
## Prepare

Leave the [¬ release notes](notes.md) to a later run.

Read what the call takes [↳ Inputs](call.md#inputs).

## Review

Open the [→ review procedure](review.md#procedure).

Hand on [⇉ the audit](audit.md).

Run [⫽ the code check](checks.md#code) beside [⫽ the test check](checks.md#tests).
```

`pf -o out guide.md` writes five bundles into `out/guide.bundles/`, and none carries `notes.md`. The entry's bundle, `guide.bundle.md`, holds:

```markdown
…
## Prepare

Leave the [release notes](../../notes.md) to a later run.

Read what the call takes [Inputs](#fetch).

### Inputs

#### Fetch

The address of the page.

## Review

Open the [review procedure](review__procedure.bundle.md).

Hand on [⇉ the audit](audit.bundle.md).

Run [the code check](#⫽-dispatch-set) beside [the test check](#⫽-dispatch-set).

### ⫽ Dispatch Set

[⇉ the code check](checks__code.bundle.md)
[⇉ the test check](checks__tests.bundle.md)
…
```

- A published link carries its text without the marks and the blanks after them, except a dispatch pointing at a bundle file, which keeps `⇉` and one blank.
- A deferral publishes its target's URI-escaped path from the folder the bundle is written into.
- The deferral keeps its fragment, and one holding a fragment alone gains its document's path. Run from the bundle's folder, it is an entry `pf` takes as written, its title carrying what [Presets](presets.md#what-a-deferral-carries) states.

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

*Figure 2. A Deferral's Second Run.*

- The `⫽` links in one section's own content are its [**set**](../glossary.md#references). Where they name two or more distinct targets, each points at the section's `⫽ Dispatch Set` sub-section ([Dispatch](dispatch.md#dispatch-sets)). Each link of a set of one is published as a `⇉` link to the target's bundle file.

- A same-agent bundle link points at its generated bundle file even when another reference carries the target into the main bundle. Each distinct document, fragment and effective preset selection has one generated bundle.

A [brief](../glossary.md#sources), a [pick token](../glossary.md#references) or a [capability level](../glossary.md#sources) changes where a `⇉` link points or what follows it ([Briefs](briefs.md), [Choices](choices.md#a-picking-dispatch), [Models](models.md#where-the-model-is-published)).

## What is refused

| Situation | Code | What to change |
| --- | --- | --- |
| A blank stands between two marks, as `[¬ ⇉ …]` or `[¬ ↳ …]` | `E_UNSUPPORTED_CONSTRUCT` | Write them together, or keep one |
| A deferral mark against a dispatch mark, as `¬⇉` or `¬⫽` | `E_UNSUPPORTED_CONSTRUCT` | Defer or dispatch |
| A dispatch mark against the composition mark, as `⇉↳` or `⫽↳` | `E_UNSUPPORTED_CONSTRUCT` | Dispatch or compose |
| Two dispatch marks open one link, as `⇉⫽`, or `→` is combined with another mark | `E_UNSUPPORTED_CONSTRUCT` | Keep one |
| A link's label is exactly one arrow, as `[→](…)` | `E_UNSUPPORTED_CONSTRUCT` | Write `↳`, a space and the link's text |
| A `¬`, `→`, `⇉` or `⫽` link or image names a remote address, a resource or a document declaring nothing | `E_UNSUPPORTED_CONSTRUCT` | Declare `prosiform` in the target, or remove the mark |
| An operator names a document that does not exist, or a heading its document lacks | `E_TARGET_NOT_FOUND` | Name an existing document and heading |

## Contract

[Prose and graph links](../../fixtures/same-agent-links/prose-and-graph) holds publication and the ledger to the same-agent bundle rule.

The design's [Link classification and resource handling](https://github.com/m2ux/prosiform/blob/23aa0aed7a7aec42a3f1a3096d73dd6450e7c300/artifacts/planning/2026-10-17-prosiform-v1/design.md#link-classification-and-resource-handling) and [Section composition](https://github.com/m2ux/prosiform/blob/23aa0aed7a7aec42a3f1a3096d73dd6450e7c300/artifacts/planning/2026-10-17-prosiform-v1/design.md#section-composition) state these rules, held by these [fixtures](../../fixtures/README.md):
[a-deferral-mark-with-no-space-after-it-opens-an-ordinary-link](../../fixtures/deferral/a-deferral-mark-with-no-space-after-it-opens-an-ordinary-link),
[a-dispatch-mark-with-no-space-after-it-opens-an-ordinary-link](../../fixtures/dispatch/a-dispatch-mark-with-no-space-after-it-opens-an-ordinary-link),
[a-parallel-mark-with-no-space-after-it-opens-an-ordinary-link](../../fixtures/parallel-dispatch/a-parallel-mark-with-no-space-after-it-opens-an-ordinary-link),
[a-mark-with-no-space-after-it-is-text-beside-one](../../fixtures/dispatch/a-mark-with-no-space-after-it-is-text-beside-one),
[operator-marks-are-no-directive-label](../../fixtures/composition/operator-marks-are-no-directive-label),
[the-composition-mark-written-against-the-deferral-mark-is-a-deferred-directive](../../fixtures/composition/the-composition-mark-written-against-the-deferral-mark-is-a-deferred-directive),
[an-ordinary-deferred-label-is-a-deferral](../../fixtures/composition/an-ordinary-deferred-label-is-a-deferral),
[a-blank-between-the-marks-of-a-compound-operator](../../fixtures/dispatch/a-blank-between-the-marks-of-a-compound-operator),
[a-blank-between-the-deferral-mark-and-the-composition-mark-is-refused](../../fixtures/composition/a-blank-between-the-deferral-mark-and-the-composition-mark-is-refused),
[a-deferred-dispatch-is-refused](../../fixtures/dispatch/a-deferred-dispatch-is-refused),
[a-deferred-parallel-dispatch-is-refused](../../fixtures/parallel-dispatch/a-deferred-parallel-dispatch-is-refused),
[a-dispatch-mark-written-against-the-composition-mark-is-refused](../../fixtures/composition/a-dispatch-mark-written-against-the-composition-mark-is-refused),
[a-parallel-mark-written-against-the-composition-mark-is-refused](../../fixtures/composition/a-parallel-mark-written-against-the-composition-mark-is-refused),
[a-link-carrying-two-dispatch-marks](../../fixtures/dispatch/a-link-carrying-two-dispatch-marks),
[a-link-carrying-the-parallel-mark-and-the-dispatch-operator](../../fixtures/parallel-dispatch/a-link-carrying-the-parallel-mark-and-the-dispatch-operator),
[an-arrow-label-is-refused](../../fixtures/composition/an-arrow-label-is-refused),
[a-deferred-arrow-label-is-refused](../../fixtures/composition/a-deferred-arrow-label-is-refused),
[a-supplementary-arrow-label-is-refused](../../fixtures/composition/a-supplementary-arrow-label-is-refused),
[an-entity-decoding-to-one-arrow-is-refused](../../fixtures/composition/an-entity-decoding-to-one-arrow-is-refused),
[a-blank-between-the-deferral-mark-and-an-arrow-label-is-refused](../../fixtures/composition/a-blank-between-the-deferral-mark-and-an-arrow-label-is-refused),
[a-blank-between-the-dispatch-mark-and-an-arrow-label-is-refused](../../fixtures/composition/a-blank-between-the-dispatch-mark-and-an-arrow-label-is-refused),
and [a-dispatch-mark-written-against-an-arrow-label-is-refused](../../fixtures/composition/a-dispatch-mark-written-against-an-arrow-label-is-refused).

Other fixtures are [a-parallel-mark-written-against-an-arrow-label-is-refused](../../fixtures/composition/a-parallel-mark-written-against-an-arrow-label-is-refused),
[non-arrow-labels-are-ordinary-links](../../fixtures/composition/non-arrow-labels-are-ordinary-links),
[ascii-and-spaced-labels-are-ordinary-links](../../fixtures/composition/ascii-and-spaced-labels-are-ordinary-links),
[formatted-labels-are-ordinary-links](../../fixtures/composition/formatted-labels-are-ordinary-links),
[multi-scalar-labels-are-ordinary-links](../../fixtures/composition/multi-scalar-labels-are-ordinary-links),
[a-deferred-link-naming-a-remote-address](../../fixtures/deferral/a-deferred-link-naming-a-remote-address),
[a-deferred-link-naming-a-resource](../../fixtures/deferral/a-deferred-link-naming-a-resource),
[a-deferred-image](../../fixtures/deferral/a-deferred-image),
[a-deferred-link-naming-a-document-above-the-working-directory](../../fixtures/deferral/a-deferred-link-naming-a-document-above-the-working-directory),
[a-dispatched-link-naming-a-remote-address](../../fixtures/dispatch/a-dispatched-link-naming-a-remote-address),
[a-dispatched-link-naming-a-resource](../../fixtures/dispatch/a-dispatched-link-naming-a-resource),
[a-dispatched-image](../../fixtures/dispatch/a-dispatched-image),
[a-parallel-link-naming-a-remote-address](../../fixtures/parallel-dispatch/a-parallel-link-naming-a-remote-address),
[operators-keep-the-absent-target-refusal](../../fixtures/inclusion/operators-keep-the-absent-target-refusal),
[a-deferred-reference-naming-no-document](../../fixtures/deferral/a-deferred-reference-naming-no-document),
[a-deferred-reference-naming-no-heading](../../fixtures/deferral/a-deferred-reference-naming-no-heading),
[a-marked-reference-is-not-bundled](../../fixtures/deferral/a-marked-reference-is-not-bundled),
[a-deferred-destination-named-from-the-bundle-folder](../../fixtures/deferral/a-deferred-destination-named-from-the-bundle-folder),
[a-deferred-destination-resolves-from-an-output-folder-elsewhere](../../fixtures/deferral/a-deferred-destination-resolves-from-an-output-folder-elsewhere),
[a-deferred-link-bundles-from-the-folder-its-bundle-is-in](../../fixtures/deferral/a-deferred-link-bundles-from-the-folder-its-bundle-is-in),
[a-deferred-fragment-of-its-own-document](../../fixtures/deferral/a-deferred-fragment-of-its-own-document),
[a-deferral-stands-where-another-reference-carried-its-target](../../fixtures/deferral/a-deferral-stands-where-another-reference-carried-its-target),
[a-dispatched-target-is-a-bundle-of-its-own](../../fixtures/dispatch/a-dispatched-target-is-a-bundle-of-its-own),
[a-dispatch-link-keeps-its-text-and-one-blank-after-its-mark](../../fixtures/dispatch/a-dispatch-link-keeps-its-text-and-one-blank-after-its-mark),
[a-set-in-one-section](../../fixtures/parallel-dispatch/a-set-in-one-section),
and [a-set-of-one-target-publishes-as-an-inline-dispatch](../../fixtures/parallel-dispatch/a-set-of-one-target-publishes-as-an-inline-dispatch).

## Next

[Hierarchy](hierarchy.md) states how the bundle's headings are arranged.
