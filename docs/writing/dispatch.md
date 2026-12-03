# Dispatch

How a link hands its target to a sub-agent as a bundle of its own.

## Why

Some links point at material for a different agent: a review a sub-agent runs at another time, with its own context. Carrying that material would pad the bundle with instructions its reader does not follow, and leaving it out would lose the procedure. A dispatch bundles the material on its own, and the bundle that linked it says which bundle to hand over.

## Example

One step of `modes/review.md` carries the mark. The run opens three files and publishes two bundles: the entry's, which links the second, and the second on its own.

![The three source files on the left — modes/review.md, rules.md and protocols/publish.md — and on the right the two bundles the run wrote. modes/review.bundle.md opens on § Instructions, then holds Review Mode with its procedure, the dispatch link to ../protocols/publish.bundle.md, and the Tests section of rules.md. protocols/publish.bundle.md opens on § Instructions, then holds Publish alone.](../images/dispatch.svg)

*Every panel is the build's own output: the left column is what the run read, the right what it wrote.*

## The basics

- **Open the link's text with `⇉` and a space.**
  `[⇉ Publish](../protocols/publish.md)` is a [**dispatch**](../glossary.md#references). Its target adds nothing to the bundle carrying the link, as [Operators](operators.md#the-basics) states.
- **The target is bundled on its own.**
  The run writes a [**dispatched bundle**](../glossary.md#references) for the target into the same run folder, as if the target had been asked for on its own.
- **The link names the bundle to hand over.**
  [Operators](operators.md#what-each-mark-publishes) states what the published link of a dispatch and of a dispatch set looks like.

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

- **A condition stays in the prose.**
  The mark states no condition. One the author writes stays in the prose around the link.
- **Write `⫽` to dispatch several targets together.**
  The `⫽` links in one section's own content are one [**set**](../glossary.md#references). [Dispatch sets](#dispatch-sets) states what their section gains.
- **A dispatched bundle may dispatch again.**
  Its own dispatches are further bundles in the same run folder. [Depth and cycles](#depth-and-cycles) states how far a chain may run.

Three features build on a dispatch, and each has a page of its own:

- A target can state what its dispatcher does before handing it on, as [Briefs](briefs.md) states.
- A dispatch can name the model its sub-agent starts on, as [Models](models.md) states.
- A `⇉` link whose title carries a [pick token](../glossary.md#references) publishes one bundle for each choice left open, as [Choices](choices.md#a-picking-dispatch) states.

## In depth

### What a dispatch changes

A `⇉` or `⫽` link withholds its target from the bundle carrying it, and its target must exist and declare `prosiform`. [Operators](operators.md#the-basics) states both rules, and refuses a deferral mark written against a dispatch mark.

- **One bundle for each distinct effective selection.**
  The run follows its dispatches transitively and bundles each distinct effective [**selection**](../glossary.md#selection-and-arrangement) once. Every dispatch naming that selection names its one bundle.
- **What makes two selections distinct.**
  An effective selection is the canonical document, the fragment, and the named [**presets**](../glossary.md#sources) of the target that the link's title matches.
- **Different named presets give distinct bundles.**
  Two dispatches of one destination selecting different named presets produce two bundles, even where the presets' settings happen to agree.
- **Some tags add no bundle.**
  Reordered, repeated, differently cased and unknown tags name the same effective selection, so they share its one bundle.
- **Each dispatch names its selection's bundle file.**
  [Bundles](../running/bundles.md#derived-names) defines the file's name and the preset qualifier it takes.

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

- **A dispatched bundle is held to every rule an entry's bundle is.**
  A link in it resolves from the file that writes it. A deferred link contributes nothing, and a dispatched link is a further dispatch.
- **A refused target ends the run.**
  A target whose bundling is refused ends the run with that refusal, and the run publishes nothing.
- **Budgets hold for each bundle.**
  Each bundle is measured on its own. `depth` counts hops from that bundle's entry, and every other budget counts what that bundle alone opens, reaches and publishes. [Invocation](../../invocation.md#budgets) states the budgets.
- **The entry's run settings reach every dispatched bundle.**
  The entry fixes the substitution settings of the whole run, and each dispatched bundle follows them. That holds for a dispatch back into the entry's own source too. [Substitution](substitution.md#scope) states the rule, and [Shared profile binding](substitution.md#shared-profile-binding) shows it.
- **A lone `⇉` link adds no heading.**
  A section gains no generated structure for a `⇉` link that carries no brief and no pick token. A dispatch in a level-6 section therefore publishes like any other.
- **A dispatch link needs text.**
  A dispatched link with no text after its mark, as `[⇉ ](plan.md)`, shows its reader nothing, so the run refuses it.
- **A dispatch belongs in a section's body.**
  A heading the bundle emits as text alone has no link to publish, so the run refuses a dispatch written in one and names the link. The author writes the dispatch in the body beneath the heading.

Three kinds of heading are emitted as text alone:

- A referenced document's title that its [**file heading**](../glossary.md#selection-and-arrangement) absorbs.
- A merged group [**member**](../glossary.md#selection-and-arrangement)'s title that its subsection absorbs.
- A title standing above the selection.

The entry's own title heads its bundle, so a dispatch written there publishes.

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

- **A section's `⫽` links are one set.**
  The `⫽` links in a section's own content form one set, wherever its prose writes them. A child section's links form a set of its own.
- **A set of two or more gains one sub-section.**
  A set naming two or more distinct effective selections gains one [**dispatch-set sub-section**](../glossary.md#references), headed `⫽ Dispatch Set`.
- **The sub-section stands one level below its section.**
  It follows the section's own content and any destination sections [composition](composition.md#where-it-lands) places there. It precedes the section's child sections.

```mermaid
flowchart TD
  Section["## Change"] --> Own["its own content"]
  Section --> D2["### ⫽ Dispatch Set"]
  Section --> Child["### child sections"]
  D2 --> B2["review__source.bundle.md"]
  D2 --> B3["review__tests.bundle.md"]
```

*Figure 2. A Set's Sub-Section Sits Between a Section's Own Content and Its Child Sections.*

- **One line for each distinct effective selection.**
  The sub-section's body holds one bare dispatch-link line for each, in the order its first link is written. The line carries that first link's text without its mark, as `[⇉ Review the source](review__source.bundle.md)`.
- **The text is listed on one line.**
  Link text wrapped across lines is listed with each run of whitespace as one space.
- **The lines stand alone.**
  The sub-section carries no bullet marker and no instruction sentence.
- **A set states no order.**
  Its members are dispatched together, whatever order its lines stand in.
- **A selection named twice is listed once.**
  Two links of one set naming one effective selection share its line, and both point at the sub-section.
- **A dispatch set of one is a single dispatch.**
  A set whose links all name one effective selection gains no sub-section, and each link is published as [Operators](operators.md#what-each-mark-publishes) states.
- **A set above a group's first heading takes that heading's level.**
  Its sub-section has no section heading to stand below, so it takes the level of the first heading the group emits.
- **A sub-section needs a heading level.**
  A set in a level-6 section leaves no level for its sub-section, so the run refuses it. It does not invent a level. The same holds for a sub-section nested in a brief's or a set's sub-section, and for one a [**brief**](../glossary.md#sources) or a pick token needs.

A run carrying both kinds shows them together. Two `⫽` links form one set and publish one bundle each. A `⇉` link on its own publishes a third and stays where it was written:

![modes/review.md and three protocol files on the left. On the right, four panels: the entry's bundle with an inline dispatch link to publish and a dispatch-set sub-section listing two bundles, then code, tests and publish each as a bundle of their own.](../images/parallel.svg)

*The entry's bundle links what to hand over; the three procedures are bundled as if each had been asked for on its own.*

### Depth and cycles

[**Dispatch depth**](../glossary.md#references) is the number of dispatch hops along one chain, `⇉` and `⫽` alike, counted from the run's entry.

- **A fourth hop warns.**
  A chain reaching a fourth hop publishes, and the run warns. Flattening the chain is the author's optimisation, not a defect in the bundle. The limit is fixed.
- **A cycle is refused.**
  A chain returning to a bundle already on it would have its sub-agents dispatch one another without end. The run publishes nothing and names the chain.
- **The shortest cycle.**
  A dispatch naming the run's own single selection closes the shortest cycle. A link in a selected section naming the whole document that writes it is one such dispatch.
- **The analysis ends on any graph.**
  Neither the depth search nor the cycle search follows a target already on its chain.
- **Dispatching the writing document warns.**
  A dispatched link may name a section of the document that writes it, by fragment alone or through that document's own path. Where it closes no cycle, the run publishes and warns, because the sub-agent receives material the dispatching session's own document carries.
- **What the author changes.**
  The author moves the procedure to a document of its own, or links it without the operator.
- **Such a dispatch is still a hop.**
  A dispatch naming a section of the entry's own document counts toward dispatch depth like any other.

### Generated headings

A dispatch-set sub-section, a pick sub-section and a lifted brief each carry a heading the run generates.

- **A generated heading may share an authored heading's text.**
  Both are published. Their destinations take the [**ordinals**](../glossary.md#addressing) assigned in bundle heading order, as [Destinations](../internals/destinations.md#ordinals) states.
- **Each link keeps its own target.**
  An ordinary source link keeps its authored target, and a dispatch link points at its generated sub-section.
- **One text names one selection.**
  The run refuses two generated dispatch sub-sections that use the same text for different effective selections, and names the dispatch. A dispatch's link text identifies one selection throughout the bundle.

### Target shape

A dispatch hands a procedure to a sub-agent, and a target carrying no numbered step gives the sub-agent nothing to follow. The corpus treats that as a convention, not a defect, so such a target bundles with no diagnostic. The same holds for a `⫽` target holding a paragraph, a numbered list, or an item linking no document.

## What is refused

Every refusal below publishes nothing, in a dispatched bundle as in the entry's. A warning publishes.

| Situation | Code | What to change |
| --- | --- | --- |
| A chain of dispatches returns to a bundle already on it, or a dispatch names the run's own single selection | `E_DISPATCH_CYCLE` | Remove one dispatch of the chain, or point it at a document outside the chain |
| Two generated dispatch sub-sections use one text for different effective selections | `E_HEADING_COLLISION` | Give each selection's dispatch its own link text |
| A set's sub-section would stand past H6, in a level-6 section or nested in another sub-section | `E_HEADING_DEPTH_OVERFLOW` | Write the set in a shallower section |
| A dispatch stands in a heading the bundle emits as text alone | `E_UNSUPPORTED_CONSTRUCT` | Write the dispatch in the body beneath the heading |
| A dispatched link has no text after its mark | `E_UNSUPPORTED_CONSTRUCT` | Write the link's text after the mark and its space |
| A dispatched bundle crosses a budget | `E_RESOURCE_LIMIT` | Dispatch less into that bundle, or raise the budget |
| A chain of dispatches reaches a fourth hop | `W_DISPATCH_DEPTH` | The run publishes and warns; flatten the chain |
| A dispatch names a section of the document writing it and closes no cycle | `W_DISPATCH_SELF` | The run publishes and warns; move the procedure to a document of its own, or link it without the operator |

[Operators](operators.md#what-is-refused) lists what a mark itself is refused for, and [Diagnostics](../running/diagnostics.md) states what each code means.

## Contract

The contract design states these rules under [Link classification and resource handling](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#link-classification-and-resource-handling). Each list below is headed by the design rules its [fixtures](../../fixtures/README.md) hold a build to.

*Dispatched bundles* and *Dispatch links*:

- [a-dispatched-target-is-a-bundle-of-its-own](../../fixtures/dispatch/a-dispatched-target-is-a-bundle-of-its-own)
- [each-section-keeps-its-own-dispatch-link-inline](../../fixtures/dispatch/each-section-keeps-its-own-dispatch-link-inline)
- [several-joined-entries-each-dispatching](../../fixtures/dispatch/several-joined-entries-each-dispatching)
- [two-preset-selections-of-one-target](../../fixtures/dispatch/two-preset-selections-of-one-target)
- [equivalent-preset-requests-share-one-parallel-member](../../fixtures/dispatch/equivalent-preset-requests-share-one-parallel-member)
- [a-parallel-set-retains-distinct-preset-selections](../../fixtures/dispatch/a-parallel-set-retains-distinct-preset-selections)
- [a-dispatched-bundle-carrying-a-deferral-and-dispatching](../../fixtures/dispatch/a-dispatched-bundle-carrying-a-deferral-and-dispatching)
- [a-dispatched-target-crossing-the-file-budget](../../fixtures/dispatch/a-dispatched-target-crossing-the-file-budget)
- [a-dispatch-in-a-level-six-section-publishes](../../fixtures/dispatch/a-dispatch-in-a-level-six-section-publishes)
- [a-dispatch-link-with-no-text-is-refused](../../fixtures/dispatch/a-dispatch-link-with-no-text-is-refused)
- [a-dispatch-in-a-title-above-the-selection-is-refused](../../fixtures/dispatch/a-dispatch-in-a-title-above-the-selection-is-refused)
- [a-dispatch-in-an-absorbed-member-title-is-refused](../../fixtures/dispatch/a-dispatch-in-an-absorbed-member-title-is-refused)

*Parallel dispatch sub-sections*:

- [a-set-in-one-section](../../fixtures/parallel-dispatch/a-set-in-one-section)
- [a-section-carrying-both-operators](../../fixtures/parallel-dispatch/a-section-carrying-both-operators)
- [sets-in-sibling-and-nested-sections](../../fixtures/parallel-dispatch/sets-in-sibling-and-nested-sections)
- [a-target-named-twice-in-one-set-is-listed-once](../../fixtures/parallel-dispatch/a-target-named-twice-in-one-set-is-listed-once)
- [parallel-link-text-is-listed-on-one-line](../../fixtures/parallel-dispatch/parallel-link-text-is-listed-on-one-line)
- [a-set-of-one-target-publishes-as-an-inline-dispatch](../../fixtures/parallel-dispatch/a-set-of-one-target-publishes-as-an-inline-dispatch)
- [a-parallel-link-in-a-heading-of-a-set-of-one-publishes-as-a-dispatch](../../fixtures/parallel-dispatch/a-parallel-link-in-a-heading-of-a-set-of-one-publishes-as-a-dispatch)
- [a-set-in-a-level-six-section-is-refused](../../fixtures/parallel-dispatch/a-set-in-a-level-six-section-is-refused)

*Dispatch depth*, *Dispatch cycles* and *Dispatching its own document*:

- [a-chain-of-two-dispatches](../../fixtures/dispatch/a-chain-of-two-dispatches)
- [a-chain-of-three-dispatches](../../fixtures/dispatch/a-chain-of-three-dispatches)
- [a-fourth-dispatch-warns](../../fixtures/dispatch/a-fourth-dispatch-warns)
- [a-cycle-of-dispatches-is-refused](../../fixtures/dispatch/a-cycle-of-dispatches-is-refused)
- [a-dispatch-of-its-own-whole-document-is-a-cycle](../../fixtures/dispatch/a-dispatch-of-its-own-whole-document-is-a-cycle)
- [a-dispatch-of-a-section-of-its-own-document-by-fragment-warns](../../fixtures/dispatch/a-dispatch-of-a-section-of-its-own-document-by-fragment-warns)
- [a-dispatch-of-a-section-of-its-own-document-by-path-warns](../../fixtures/dispatch/a-dispatch-of-a-section-of-its-own-document-by-path-warns)
- [a-dispatched-section-of-the-entry-is-a-hop](../../fixtures/dispatch/a-dispatched-section-of-the-entry-is-a-hop)

*Generated heading collisions*:

- [a-dispatch-set-heading-publishes-beside-an-equal-authored-heading](../../fixtures/parallel-dispatch/a-dispatch-set-heading-publishes-beside-an-equal-authored-heading)
- [an-in-parallel-heading-publishes-beside-a-set](../../fixtures/parallel-dispatch/an-in-parallel-heading-publishes-beside-a-set)
- [a-dispatch-heading-publishes-beside-a-dispatch](../../fixtures/dispatch/a-dispatch-heading-publishes-beside-a-dispatch)
- [two-briefed-dispatches-of-one-text-and-two-selections-are-refused](../../fixtures/dispatch-brief/two-briefed-dispatches-of-one-text-and-two-selections-are-refused)

The target-shape convention of *Dispatched bundles*:

- [a-dispatched-document-carrying-no-step](../../fixtures/dispatch/a-dispatched-document-carrying-no-step)
- [a-dispatched-section-of-fields](../../fixtures/dispatch/a-dispatched-section-of-fields)
- [a-dispatched-section-carrying-steps](../../fixtures/dispatch/a-dispatched-section-carrying-steps)
- [a-target-holding-a-paragraph-publishes](../../fixtures/parallel-dispatch/a-target-holding-a-paragraph-publishes)
- [a-target-holding-a-numbered-list-publishes](../../fixtures/parallel-dispatch/a-target-holding-a-numbered-list-publishes)
- [a-target-holding-an-item-linking-no-document-publishes](../../fixtures/parallel-dispatch/a-target-holding-an-item-linking-no-document-publishes)

## Next

[Presets](presets.md) vary what a link selects from its target.
