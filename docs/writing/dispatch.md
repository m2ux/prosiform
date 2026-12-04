# Dispatch

How a link hands its target to a sub-agent as a bundle of its own.

## Why

Some links point at material for a different agent, such as a review a sub-agent runs with its own context. A dispatch bundles that material on its own, and the linking bundle says which bundle to hand over.

## Example

One step of `modes/review.md` carries the mark. The run opens three files and publishes two bundles: the entry's, linking the second, and the second on its own.

![Three source files beside the two bundles the run wrote: the entry's, holding the dispatch link and a section of rules.md, and the dispatched bundle, holding Publish alone.](../images/dispatch.svg)

*Every panel is the build's own output: on the left what the run read, on the right what it wrote.*

## The basics

- **Mark.**
  A link whose text opens with `⇉` and a space is a [**dispatch**](../glossary.md#references): `[⇉ Publish](../protocols/publish.md)`. Its target adds nothing to the bundle carrying the link, as [Operators](operators.md#the-basics) states.
- **Dispatched bundle.**
  The run writes a [**dispatched bundle**](../glossary.md#references) for the target into the same run folder, as if the target had been asked for on its own.
- **Link.**
  The published link names the bundle to hand over, as [Operators](operators.md#what-each-mark-publishes) states for a dispatch and a dispatch set.

```mermaid
sequenceDiagram
  participant A as agent
  participant P as pf
  participant S as sub-agent
  Note over P: one run writes the entry's bundle and the dispatched bundle into one run folder
  P-->>A: the entry's bundle, whose ⇉ link points at the dispatched bundle's file
  A->>S: the path of the dispatched bundle
  S->>S: follows the dispatched bundle
```

*Figure 1. `pf` Writes Both Bundles, and the Agent Hands the Sub-Agent the Path of the Second.*

- **Condition.**
  The mark states no condition. One the author writes stays in the prose around the link.
- **Sets.**
  The `⫽` links in one section's own content are its [**set**](../glossary.md#references), dispatched together as [Dispatch sets](#dispatch-sets) states.
- **Chains.**
  A dispatched bundle's own dispatches are further bundles in the same run folder, as far as [Depth and cycles](#depth-and-cycles) allows.

[Briefs](briefs.md), [Models](models.md) and [Choices](choices.md#a-picking-dispatch) each build on a dispatch.

## In depth

### What a dispatch changes

[Operators](operators.md#the-basics) states what a `⇉` or `⫽` target must be, and refuses a deferral mark written against a dispatch mark.

- The run follows its dispatches transitively and bundles each distinct effective [**selection**](../glossary.md#selection-and-arrangement) once. Every dispatch naming that selection names its one bundle file, whose name and preset qualifier [Bundles](../running/bundles.md#derived-names) defines.
- An effective selection is the canonical document, the fragment, and the named [**presets**](../glossary.md#sources) of the target that the link's title matches.
- Two dispatches of one destination selecting different named presets produce two bundles, even where the presets' settings agree. Reordered, repeated, differently cased and unknown tags name the same effective selection and share its bundle.

```markdown
[⇉ Checks](task.md "checks")

[⇉ Draft](task.md "draft")
```

bundles to

```markdown
[⇉ Checks](task-checks.bundle.md "checks")

[⇉ Draft](task-draft.bundle.md "draft")
```

*From [two-preset-selections-of-one-target](../../fixtures/dispatch/two-preset-selections-of-one-target).*

- A dispatched bundle is held to every rule an entry's bundle is, and to the [budgets](../../invocation.md#budgets) on its own. A link in it resolves as [Sources](sources.md#the-basics) states, a deferred link contributes nothing, and a dispatched link is a further dispatch.
- A target whose bundling is refused ends the run with that refusal, and the run publishes nothing.
- The entry fixes the substitution settings of the whole run, and each dispatched bundle follows them, a dispatch back into the entry's own source among them. [Substitution](substitution.md#scope) states the rule, and [Shared profile binding](substitution.md#shared-profile-binding) shows it.
- A section gains no generated structure for a `⇉` link carrying no [**brief**](../glossary.md#sources) and no [pick token](../glossary.md#references), so a dispatch in a section at heading level 6 publishes like any other.

- A heading the bundle emits as text alone has no link to publish, so the run refuses a dispatch written in one and names the link. The entry's own title heads its bundle, so a dispatch written there publishes.

Three kinds of heading are emitted as text alone:

- A referenced document's title that its [**file heading**](../glossary.md#selection-and-arrangement) absorbs.
- A merged group [**member**](../glossary.md#selection-and-arrangement)'s title that its subsection absorbs.
- A title standing above the selection.

### Dispatch sets

One section writes a `⇉` link and two `⫽` links:

```markdown
## Change

1. Apply: [⇉ Plan](plan.md).
2. Apply: [⫽ Review the source](review.md#source) and [⫽ Review the tests](review.md#tests).

### Detail

What changing involves.
```

bundles to

```markdown
## Change

1. Apply: [⇉ Plan](plan.bundle.md).
2. Apply: [Review the source](#⫽-dispatch-set) and [Review the tests](#⫽-dispatch-set).

### ⫽ Dispatch Set

[⇉ Review the source](review__source.bundle.md)
[⇉ Review the tests](review__tests.bundle.md)

### Detail

What changing involves.
```

*From [a-section-carrying-both-operators](../../fixtures/parallel-dispatch/a-section-carrying-both-operators).*

- The `⫽` links in a section's own content form one set, wherever its prose writes them. A child section's links form a set of its own.
- A set naming two or more distinct effective selections gains one [**dispatch-set sub-section**](../glossary.md#references), headed `⫽ Dispatch Set`, one heading level below its section. It follows the section's own content and any destination sections [composition](composition.md#where-it-lands) places there, and precedes the section's child sections.

```mermaid
flowchart TD
  Section["## Change"] --> Own["its own content"]
  Section --> D2["### ⫽ Dispatch Set"]
  Section --> Child["### child sections"]
  D2 --> B2["review__source.bundle.md"]
  D2 --> B3["review__tests.bundle.md"]
```

*Figure 2. A Set's Sub-Section Sits Between a Section's Own Content and Its Child Sections.*

- The sub-section's body holds one bare dispatch-link line for each distinct effective selection, in the order its first link is written. The line carries that first link's text without its mark, as `[⇉ Review the source](review__source.bundle.md)`, with each run of whitespace in wrapped text as one space.
- The sub-section carries no bullet marker and no instruction sentence, and the written order of its lines states no sequence.
- Two links of one set naming one effective selection share its line, and both point at the sub-section.
- A set whose links all name one effective selection gains no sub-section, and each link is published as [Operators](operators.md#what-each-mark-publishes) states.
- A set above a layout group's first heading has no section heading to stand below, so its sub-section takes the heading level of the first heading the layout group emits.
- A set in a section at heading level 6 leaves no heading level for its sub-section, so the run refuses it and invents none. The same holds for a sub-section nested in a brief's or a set's sub-section, and for one a brief or a pick token needs.

In a run carrying both kinds, two `⫽` links form one set and publish one bundle each, and a lone `⇉` link publishes a third and stays where it was written:

![A source file and three protocol files beside four bundles: the entry's, with an inline dispatch link and a dispatch-set sub-section, and one for each protocol.](../images/parallel.svg)

*The entry's bundle links what to hand over; each procedure is bundled as if asked for on its own.*

### Depth and cycles

[**Dispatch depth**](../glossary.md#references) is the number of dispatch hops along one chain, `⇉` and `⫽` alike, counted from the run's entry.

- A chain reaching a fourth hop publishes, and the run warns. The limit is fixed, and flattening the chain is the author's optimisation, not a defect in the bundle.
- A chain returning to a bundle already on it is a cycle: the run publishes nothing and names the chain. A dispatch naming the run's own single selection closes the shortest one, such as a link in a selected section naming the whole document that writes it.
- Neither the depth search nor the cycle search follows a target already on its chain, so the analysis ends on any graph.
- A dispatched link may name a section of the document that writes it, by fragment alone or through that document's own path. Where it closes no cycle, the run publishes and warns, because the sub-agent receives material the dispatching session's own document carries.
- A dispatch naming a section of the entry's own document counts toward dispatch depth like any other.

### Generated headings

A dispatch-set sub-section, a [pick sub-section](choices.md#a-picking-dispatch) and a [lifted brief](briefs.md) each carry a heading the run generates.

- A generated heading may share an authored heading's text. Both are published, their destinations taking the [**ordinals**](../glossary.md#addressing) assigned in bundle heading order, as [Destinations](../internals/destinations.md#ordinals) states. An ordinary source link keeps its authored target, and a dispatch link points at its generated sub-section.
- A dispatch's link text identifies one selection throughout the bundle. The run refuses two generated dispatch sub-sections that use one text for different effective selections, and names the dispatch.

### Target shape

A target carrying no numbered step gives the sub-agent nothing to follow, yet bundles with no diagnostic: the corpus treats that as a convention, not a defect. The same holds for a `⫽` target holding a paragraph, a numbered list, or an item linking no document.

## What is refused

Every refusal below publishes nothing, in a dispatched bundle as in the entry's. A warning publishes.

| Situation | Code | What to change |
| --- | --- | --- |
| A chain of dispatches closes a cycle | `E_DISPATCH_CYCLE` | Remove one dispatch of the chain, or point it outside the chain |
| Two generated dispatch sub-sections use one text for different effective selections | `E_HEADING_COLLISION` | Give each selection's dispatch its own link text |
| A generated sub-section would stand past H6 | `E_HEADING_DEPTH_OVERFLOW` | Write the set in a shallower section |
| A dispatch stands in a heading the bundle emits as text alone | `E_UNSUPPORTED_CONSTRUCT` | Write it in the body beneath the heading |
| A dispatched link has no text after its mark, as `[⇉ ](plan.md)` | `E_UNSUPPORTED_CONSTRUCT` | Write the text after the mark and its space |
| A dispatched bundle crosses a budget | `E_RESOURCE_LIMIT` | Dispatch less into that bundle, or raise the budget |
| A chain of dispatches reaches a fourth hop | `W_DISPATCH_DEPTH` | A warning; flatten the chain |
| A dispatch names a section of the document writing it and closes no cycle | `W_DISPATCH_SELF` | A warning; move the procedure to a document of its own, or link it without the operator |

[Operators](operators.md#what-is-refused) lists what a mark itself is refused for.

## Contract

Design rules, under [Link classification and resource handling](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#link-classification-and-resource-handling), then their [fixtures](../../fixtures/README.md):

- *Dispatched bundles*, *Dispatch links*: [a-dispatched-target-is-a-bundle-of-its-own](../../fixtures/dispatch/a-dispatched-target-is-a-bundle-of-its-own), [each-section-keeps-its-own-dispatch-link-inline](../../fixtures/dispatch/each-section-keeps-its-own-dispatch-link-inline), [several-joined-entries-each-dispatching](../../fixtures/dispatch/several-joined-entries-each-dispatching), [two-preset-selections-of-one-target](../../fixtures/dispatch/two-preset-selections-of-one-target), [equivalent-preset-requests-share-one-parallel-member](../../fixtures/dispatch/equivalent-preset-requests-share-one-parallel-member), [a-parallel-set-retains-distinct-preset-selections](../../fixtures/dispatch/a-parallel-set-retains-distinct-preset-selections), [a-dispatched-bundle-carrying-a-deferral-and-dispatching](../../fixtures/dispatch/a-dispatched-bundle-carrying-a-deferral-and-dispatching), [a-dispatched-target-crossing-the-file-budget](../../fixtures/dispatch/a-dispatched-target-crossing-the-file-budget), [a-dispatch-in-a-level-six-section-publishes](../../fixtures/dispatch/a-dispatch-in-a-level-six-section-publishes), [a-dispatch-link-with-no-text-is-refused](../../fixtures/dispatch/a-dispatch-link-with-no-text-is-refused), [a-dispatch-in-a-title-above-the-selection-is-refused](../../fixtures/dispatch/a-dispatch-in-a-title-above-the-selection-is-refused), [a-dispatch-in-an-absorbed-member-title-is-refused](../../fixtures/dispatch/a-dispatch-in-an-absorbed-member-title-is-refused).
- *Parallel dispatch sub-sections*: [a-set-in-one-section](../../fixtures/parallel-dispatch/a-set-in-one-section), [a-section-carrying-both-operators](../../fixtures/parallel-dispatch/a-section-carrying-both-operators), [sets-in-sibling-and-nested-sections](../../fixtures/parallel-dispatch/sets-in-sibling-and-nested-sections), [a-target-named-twice-in-one-set-is-listed-once](../../fixtures/parallel-dispatch/a-target-named-twice-in-one-set-is-listed-once), [parallel-link-text-is-listed-on-one-line](../../fixtures/parallel-dispatch/parallel-link-text-is-listed-on-one-line), [a-set-of-one-target-publishes-as-an-inline-dispatch](../../fixtures/parallel-dispatch/a-set-of-one-target-publishes-as-an-inline-dispatch), [a-parallel-link-in-a-heading-of-a-set-of-one-publishes-as-a-dispatch](../../fixtures/parallel-dispatch/a-parallel-link-in-a-heading-of-a-set-of-one-publishes-as-a-dispatch), [a-set-in-a-level-six-section-is-refused](../../fixtures/parallel-dispatch/a-set-in-a-level-six-section-is-refused).
- *Dispatch depth*, *Dispatch cycles*, *Dispatching its own document*: [a-chain-of-two-dispatches](../../fixtures/dispatch/a-chain-of-two-dispatches), [a-chain-of-three-dispatches](../../fixtures/dispatch/a-chain-of-three-dispatches), [a-fourth-dispatch-warns](../../fixtures/dispatch/a-fourth-dispatch-warns), [a-cycle-of-dispatches-is-refused](../../fixtures/dispatch/a-cycle-of-dispatches-is-refused), [a-dispatch-of-its-own-whole-document-is-a-cycle](../../fixtures/dispatch/a-dispatch-of-its-own-whole-document-is-a-cycle), [a-dispatch-of-a-section-of-its-own-document-by-fragment-warns](../../fixtures/dispatch/a-dispatch-of-a-section-of-its-own-document-by-fragment-warns), [a-dispatch-of-a-section-of-its-own-document-by-path-warns](../../fixtures/dispatch/a-dispatch-of-a-section-of-its-own-document-by-path-warns), [a-dispatched-section-of-the-entry-is-a-hop](../../fixtures/dispatch/a-dispatched-section-of-the-entry-is-a-hop).
- *Generated heading collisions*: [a-dispatch-set-heading-publishes-beside-an-equal-authored-heading](../../fixtures/parallel-dispatch/a-dispatch-set-heading-publishes-beside-an-equal-authored-heading), [an-in-parallel-heading-publishes-beside-a-set](../../fixtures/parallel-dispatch/an-in-parallel-heading-publishes-beside-a-set), [a-dispatch-heading-publishes-beside-a-dispatch](../../fixtures/dispatch/a-dispatch-heading-publishes-beside-a-dispatch), [two-briefed-dispatches-of-one-text-and-two-selections-are-refused](../../fixtures/dispatch-brief/two-briefed-dispatches-of-one-text-and-two-selections-are-refused).
- The target-shape convention of *Dispatched bundles*: [a-dispatched-document-carrying-no-step](../../fixtures/dispatch/a-dispatched-document-carrying-no-step), [a-dispatched-section-of-fields](../../fixtures/dispatch/a-dispatched-section-of-fields), [a-dispatched-section-carrying-steps](../../fixtures/dispatch/a-dispatched-section-carrying-steps), [a-target-holding-a-paragraph-publishes](../../fixtures/parallel-dispatch/a-target-holding-a-paragraph-publishes), [a-target-holding-a-numbered-list-publishes](../../fixtures/parallel-dispatch/a-target-holding-a-numbered-list-publishes), [a-target-holding-an-item-linking-no-document-publishes](../../fixtures/parallel-dispatch/a-target-holding-an-item-linking-no-document-publishes).

## Next

[Presets](presets.md) vary what a link selects from its target.
