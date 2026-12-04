# Composition

How a link places a section beneath the step that needs it.

## Why

An ordinary link bundles the material a procedure step needs as a division of its own, away from the step. A [**composition directive**](../glossary.md#references) places it beneath the step.

## Example

One step writes three directives. Two targets are titled `Inputs`, so they share one [**destination section**](../glossary.md#selection-and-arrangement):

```markdown
## Prepare

Read the path [↳ Inputs](read.md#inputs), then write the text [↳ Inputs](write.md#inputs).

Keep what was read [↳ Outputs](read.md#outputs).
```

bundles to

```markdown
## Prepare

Read the path [Inputs](#read), then write the text [Inputs](#write).

Keep what was read [Outputs](#read-1).

### Inputs

#### Read

The path to read.

#### Write

The text to write.

### Outputs

#### Read

The text read.
```

*From [titles-from-several-sources-share-one-destination-section](../../fixtures/composition/titles-from-several-sources-share-one-destination-section). Each directive keeps its text without the mark and points at the heading naming its target's parent.*

## The basics

- **Mark.**
  A link whose text opens with `↳` and a space is a directive: `[↳ Inputs](read.md#inputs)`. The mark requests placement alone, and the run reads no meaning into the link's text or the placed section's title.
- **Target.**
  A directive names one section of a document that declares `prosiform`, never a whole document.
- **Scope.**
  The [**scope**](../glossary.md#selection-and-arrangement) is the section holding the directive, at the heading the bundle emits for it. Everything the directive places stands beneath it.
- **Destination section.**
  Each target title heads one, a heading level below the scope. Directives in one scope naming same-titled targets share it, and sibling steps each carry their own.
- **Contribution.**
  Each directive adds a [**contribution**](../glossary.md#selection-and-arrangement) one heading level below its destination section: a heading naming the target's parent, then the target's body and subsections at their relative depth.
- **Link.**
  The link stays where it is written and points at its contribution's heading. [Operators](operators.md#what-each-mark-publishes) states its published text.
- **Deferral.**
  `[¬↳ Inputs](read.md#inputs)`, the [**deferral**](../glossary.md#references) mark written against the composition mark, leaves the section for a later run to compose, as [Deferred directives](#deferred-directives) states.

## In depth

### Recognition

A reference-style link written with the mark is a directive too. A `↳` followed directly by other text opens none, as [Operators](operators.md#the-basics) states. Neither does an image, an autolink, a link inside code or bracketed text the parser leaves unresolved. [Operators](operators.md#combinations) states how the mark combines with the others, and [Arrow labels](operators.md#arrow-labels) which labels the run refuses.

### The target

The target resolves as any reference does, through the writing document's [**substitution mapping**](../glossary.md#references) too, as [Substitution](substitution.md) states. [What is refused](#what-is-refused) lists the targets the run refuses.

A deferred directive is held to the same rules, because its contribution is named by the heading its target section opens with.

A fragment's defect is reported ahead of a failure of the [**presets**](../glossary.md#sources) the link's title selects.

So it is ahead of a failure of the [**alternatives**](../glossary.md#sources) the title picks.

### Where it lands

A directive in a preamble, or in a heading the bundle emits as text alone, has no scope.

- Titles match exactly as written: `Inputs` and `inputs` take two destination sections.

- Two parents carrying one title keep a contribution each, the later heading taking an [**ordinal**](../glossary.md#addressing) as any repeated heading does.
- Destination sections stand in the order their first directive is written, and contributions within one in the order of their directives.
- Composed headings sit below the scope at whatever heading level it reached.
- Destination sections follow the scope's own content, before its [**dispatch-set sub-section**](../glossary.md#references) and its child sections.

```mermaid
flowchart TD
  Scope["## Prepare<br/><i>the scope</i>"] --> Own["its own content"]
  Scope --> Dest["### Inputs<br/><i>a destination section</i>"]
  Scope --> Disp["### ⫽ Dispatch Set<br/><i>a set's sub-section</i>"]
  Scope --> Child["### child sections"]
  Dest --> C1["#### Read<br/><i>a contribution</i>"]
  Dest --> C2["#### Write<br/><i>a contribution</i>"]
```

*Figure 1. Destination Sections Stand Between the Scope's Content and Its Dispatch-Set Sub-Section.*

### Composed content

A contribution is its source's content.

- Its links resolve from its source's directory and against its source's definitions, and a diagnostic inside it names that source.
- A document it links is bundled, deferred or dispatched as from anywhere else.
- A repeated directive contributes each time, and an ordinary link to the same section keeps its own meaning.
- A document only directives reach takes no layout group and no copy of its own. One an ordinary link also reaches keeps what that link bundles beside its contributions.
- A dispatch written inside a contribution of a document only directives reach publishes like any other, as [Dispatch](dispatch.md) states.
- A directive inside composed content composes beneath the heading holding it there.
- A composed section's link to one of its own subsections points at that subsection's heading in the same copy, and bundles nothing. The same subsection linked from anywhere else is bundled as any section is.

### Cycles and self-composition

- A directive whose target holds it, or holds a directive on the chain that placed it, closes a cycle. The run names the closing directive, each earlier one and the chain of sections.
- A directive naming a section of its own document, by fragment or by its own path, publishes with a warning where it closes no cycle.
- A deferred directive composes nothing in the run, so it closes no cycle and raises no warning.

### Budgets

Composition adds no budget of its own. Each contribution's bytes count toward `output-bytes` as it is composed, so a multiplying composition stops at the first contribution crossing it. Each directive is a hop toward `depth`, the budget on [**expansion depth**](../glossary.md#references). [Invocation](../../invocation.md#budgets) states the budgets.

### Presets and substitution

A directive's title tags select the target's presets, as [Presets](presets.md#title-grammar) states, and those presets govern the contribution.

- A contribution's links resolve through the `subst` pairs of the presets its directive selects, layered over the target's `default`, and through no other preset. [Substitution](substitution.md#scope) states a pair's scope.
- A section composed once with a tag selecting a preset that routes one of its links, and once without, publishes each copy with its own route. Another reference reaching the document, composing or bundling, routes neither.
- Two contributions whose presets map one key to two [**substitutes**](../glossary.md#references) each publish with their own.
- Two contributions picking different alternatives each publish with their own pick, counted as [Choices](choices.md#choice-groups) states.
- Where an ordinary link bundles the document, its layout group resolves under the presets of the references bundling it, and no directive's presets reach it.
- A dispatch's [**brief**](../glossary.md#sources) follows the presets its dispatch selects in the same way, as [Briefs](briefs.md) states.
- A `subst` pair the writing document declares redirects a directive as it redirects any link that document writes.
- A `group` pair places no contribution, as [Hierarchy](hierarchy.md#composed-sections) states.
- An immediate directive and a later bundling of its deferred form use the same title tags, which the deferred contribution keeps in the title of its generated `↳` line. Scope and target headings supply no selection.

### Deferred directives

A deferred directive contributes no content, but keeps its place. The run emits its destination section and contribution heading, and the link points at that heading. The contribution's body is one generated line, `[↳ <title>](<path>)`, naming the target's heading and the target's path from the folder the bundle is in.

```markdown
## Fetch the page

Call the fetcher [↳ Contract](fetch.md#contract); its body is composed by a later run [¬↳ Implementation](fetch.md#implementation).
```

bundles to

```markdown
## Fetch the page

Call the fetcher [Contract](#fetch); its body is composed by a later run [Implementation](#fetch-1).

### Contract

#### Fetch

Takes a URL and returns the page it names.

### Implementation

#### Fetch

[↳ Implementation](../fetch.md#implementation)
```

*From [a-composed-contract-leaves-its-deferred-implementation-absent](../../fixtures/composition/a-composed-contract-leaves-its-deferred-implementation-absent).*


- The `↳` line is the entry that activates the target, run as written from the bundle's folder: `pf '[↳ Implementation](../fetch.md#implementation)'` bundles an untagged target. A line carrying title tags selects the target's presets by them, and its `↳` mark is ignored.
- The activating run is held to every rule an entry is, composing the target's own immediate directives and deferring its deferred ones again.
- The deferring run asserts that the target exists and that its fragment names one section. The activating run validates the body.

## What is refused

Every refusal below publishes nothing, under `-c` as without it, and in a dispatched bundle as in the entry's. Composition raises no code of its own.

| Situation | Code | What to change |
| --- | --- | --- |
| A directive names a document or section that does not exist | `E_TARGET_NOT_FOUND` | Name a section the target document holds |
| Its fragment names a slug two headings of its document share | `E_AMBIGUOUS_SOURCE_HEADING` | Retitle one heading |
| Its fragment names a heading a container carries, such as a list or a block quote | `E_NESTED_SECTION_TARGET` | Name a heading at the document level |
| It names a whole document, a document that declares nothing, a remote address or a resource | `E_UNSUPPORTED_CONSTRUCT` | Name a section of a document that declares `prosiform`, or drop the mark |
| It stands in a preamble, or in a heading the bundle emits as text alone, such as a title its file heading absorbs | `E_UNSUPPORTED_CONSTRUCT` | Write it in the body of a section |
| Its target has no parent heading for the contribution to name | `E_UNSUPPORTED_CONSTRUCT` | Name a section beneath a heading |
| Its target holds it, or holds a directive on the chain that placed it | `E_UNSUPPORTED_CONSTRUCT` | Remove one directive of the cycle, or defer it |
| One scope holds an immediate and a deferred directive naming one section | `E_UNSUPPORTED_CONSTRUCT` | Compose the section in that scope, or defer it |
| An authored child heading of the scope equals a destination section's heading in text | `E_HEADING_COLLISION` | Retitle the authored heading |
| A composed heading would land past H6 | `E_HEADING_DEPTH_OVERFLOW` | Write the directive in a shallower section, or flatten the target |
| A contribution crosses `output-bytes`, or a directive hop crosses `depth` | `E_RESOURCE_LIMIT` | Compose less, or raise the budget |
| A directive names a section of its own document and closes no cycle | `W_COMPOSE_SELF` | A warning; the document already carries the section, so move it out or drop the mark |

[Operators](operators.md#what-is-refused) lists what a mark itself is refused for.

## Contract

Design rules, under [Section composition](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#section-composition), then their [fixtures](../../fixtures/README.md):

- *Recognition*: [a-reference-style-directive-is-a-directive](../../fixtures/composition/a-reference-style-directive-is-a-directive), [a-composition-mark-with-no-space-after-it-opens-an-ordinary-link](../../fixtures/composition/a-composition-mark-with-no-space-after-it-opens-an-ordinary-link), [local-diagram-labels-follow-their-published-destinations](../../fixtures/composition/local-diagram-labels-follow-their-published-destinations), [a-mark-in-code-or-unresolved-brackets-is-text](../../fixtures/composition/a-mark-in-code-or-unresolved-brackets-is-text).
- *The eligible target*: [a-directive-naming-a-missing-document-is-refused](../../fixtures/composition/a-directive-naming-a-missing-document-is-refused), [a-directive-naming-a-missing-section-is-refused](../../fixtures/composition/a-directive-naming-a-missing-section-is-refused), [a-directive-naming-a-whole-document-is-refused](../../fixtures/composition/a-directive-naming-a-whole-document-is-refused), [a-directive-naming-a-document-that-declares-nothing-is-refused](../../fixtures/composition/a-directive-naming-a-document-that-declares-nothing-is-refused), [a-deferred-directive-naming-a-document-that-declares-nothing-is-refused](../../fixtures/composition/a-deferred-directive-naming-a-document-that-declares-nothing-is-refused), [a-deferred-directive-in-composed-content-naming-a-shared-fragment-is-refused](../../fixtures/composition/a-deferred-directive-in-composed-content-naming-a-shared-fragment-is-refused), [a-deferred-directive-naming-a-heading-a-container-carries-is-refused](../../fixtures/composition/a-deferred-directive-naming-a-heading-a-container-carries-is-refused), [a-directive-naming-a-shared-fragment-and-two-alternatives-reports-the-fragment](../../fixtures/composition/a-directive-naming-a-shared-fragment-and-two-alternatives-reports-the-fragment), [a-directive-naming-a-remote-address-is-refused](../../fixtures/composition/a-directive-naming-a-remote-address-is-refused), [a-directive-naming-a-resource-is-refused](../../fixtures/composition/a-directive-naming-a-resource-is-refused).
- *The destination scope*, *Destination sections*, *Contributions*, *Heading depth*, *Generated heading collisions*, *Order*, *Matching*, *The directive's link*: [a-directive-in-a-preamble-has-no-scope](../../fixtures/composition/a-directive-in-a-preamble-has-no-scope), [a-directive-in-an-absorbed-title-has-no-scope](../../fixtures/composition/a-directive-in-an-absorbed-title-has-no-scope), [a-directive-in-a-title-above-the-selection-has-no-scope](../../fixtures/composition/a-directive-in-a-title-above-the-selection-has-no-scope), [sibling-steps-each-carry-their-own-destination-section](../../fixtures/composition/sibling-steps-each-carry-their-own-destination-section), [titles-from-several-sources-share-one-destination-section](../../fixtures/composition/titles-from-several-sources-share-one-destination-section), [same-titled-parents-keep-a-contribution-each](../../fixtures/composition/same-titled-parents-keep-a-contribution-each), [a-target-with-no-parent-heading-is-refused](../../fixtures/composition/a-target-with-no-parent-heading-is-refused), [nested-headings-keep-their-relative-depth](../../fixtures/composition/nested-headings-keep-their-relative-depth), [a-multi-paragraph-body-is-carried-whole](../../fixtures/composition/a-multi-paragraph-body-is-carried-whole), [a-list-is-carried-as-written](../../fixtures/composition/a-list-is-carried-as-written), [a-table-is-carried-as-written](../../fixtures/composition/a-table-is-carried-as-written), [a-directive-composing-past-the-sixth-level-is-refused](../../fixtures/composition/a-directive-composing-past-the-sixth-level-is-refused), [an-authored-heading-equal-to-a-destination-section-is-refused](../../fixtures/composition/an-authored-heading-equal-to-a-destination-section-is-refused), [destination-sections-follow-first-reference-order](../../fixtures/composition/destination-sections-follow-first-reference-order), [titles-match-exactly-as-written](../../fixtures/composition/titles-match-exactly-as-written).
- *The source of composed content*, *Every occurrence composes*, *Inline-only targets*, *Nested directives*: [a-contribution-resolves-links-from-its-source-directory](../../fixtures/composition/a-contribution-resolves-links-from-its-source-directory), [colliding-definitions-resolve-against-their-own-source](../../fixtures/composition/colliding-definitions-resolve-against-their-own-source), [a-diagnostic-inside-a-contribution-names-its-source](../../fixtures/composition/a-diagnostic-inside-a-contribution-names-its-source), [a-link-inside-a-contribution-bundles-its-target](../../fixtures/composition/a-link-inside-a-contribution-bundles-its-target), [a-composed-section-s-link-to-its-own-subsection-points-at-its-copy](../../fixtures/composition/a-composed-section-s-link-to-its-own-subsection-points-at-its-copy), [a-repeated-directive-contributes-each-time](../../fixtures/composition/a-repeated-directive-contributes-each-time), [ordinary-and-composing-links-to-one-section-each-keep-their-meaning](../../fixtures/composition/ordinary-and-composing-links-to-one-section-each-keep-their-meaning), [a-target-only-directives-reach-takes-no-group](../../fixtures/composition/a-target-only-directives-reach-takes-no-group), [an-inclusion-of-another-section-keeps-only-that-section](../../fixtures/composition/an-inclusion-of-another-section-keeps-only-that-section), [an-inclusion-of-the-composed-section-keeps-its-group](../../fixtures/composition/an-inclusion-of-the-composed-section-keeps-its-group), [a-dispatch-in-an-inline-only-contribution-publishes-inline](../../fixtures/composition/a-dispatch-in-an-inline-only-contribution-publishes-inline), [a-directive-inside-a-contribution-composes-beneath-it](../../fixtures/composition/a-directive-inside-a-contribution-composes-beneath-it).
- *Composition cycles*, *Composing its own document*: [a-directive-composing-its-own-section-is-refused](../../fixtures/composition/a-directive-composing-its-own-section-is-refused), [a-contribution-composing-its-own-section-is-refused](../../fixtures/composition/a-contribution-composing-its-own-section-is-refused), [a-cycle-of-directives-is-refused](../../fixtures/composition/a-cycle-of-directives-is-refused), [a-directive-composing-a-section-of-its-own-document-by-fragment-warns](../../fixtures/composition/a-directive-composing-a-section-of-its-own-document-by-fragment-warns), [a-directive-composing-a-section-of-its-own-document-by-path-warns](../../fixtures/composition/a-directive-composing-a-section-of-its-own-document-by-path-warns).
- *Budgets*: [a-multiplying-composition-crossing-the-output-budget](../../fixtures/composition/a-multiplying-composition-crossing-the-output-budget), [a-directive-is-a-hop-toward-the-expansion-depth](../../fixtures/composition/a-directive-is-a-hop-toward-the-expansion-depth).
- *Presets and `subst`*: [a-selected-preset-governs-the-contribution](../../fixtures/composition/a-selected-preset-governs-the-contribution), [each-contribution-follows-its-own-presets](../../fixtures/composition/each-contribution-follows-its-own-presets), [a-copy-picking-no-alternative-beside-one-picking-one-is-refused](../../fixtures/composition/a-copy-picking-no-alternative-beside-one-picking-one-is-refused), [two-copies-mapping-one-key-to-two-substitutes-publish](../../fixtures/composition/two-copies-mapping-one-key-to-two-substitutes-publish), [two-copies-picking-different-alternatives-publish](../../fixtures/composition/two-copies-picking-different-alternatives-publish), [the-writers-subst-redirects-a-directive](../../fixtures/composition/the-writers-subst-redirects-a-directive), [a-selected-group-pair-places-no-contribution](../../fixtures/composition/a-selected-group-pair-places-no-contribution), [an-immediate-directive-is-held-to-no-target-heading](../../fixtures/composition/an-immediate-directive-is-held-to-no-target-heading), [a-deferral-whose-step-and-target-select-no-preset-is-kept](../../fixtures/composition/a-deferral-whose-step-and-target-select-no-preset-is-kept), [a-deferral-whose-step-and-target-select-one-preset-is-kept](../../fixtures/composition/a-deferral-whose-step-and-target-select-one-preset-is-kept), [a-tagged-deferral-with-different-target-heading](../../fixtures/composition/a-tagged-deferral-with-different-target-heading), [an-untagged-deferral-with-a-preset-word-in-its-target-heading](../../fixtures/composition/an-untagged-deferral-with-a-preset-word-in-its-target-heading).
- *Deferred composition*, *Activation*, and a dispatched bundle's [opening](../running/bundles.md#the-bundles-opening): [a-composed-contract-leaves-its-deferred-implementation-absent](../../fixtures/composition/a-composed-contract-leaves-its-deferred-implementation-absent), [a-section-composed-and-deferred-in-one-step-is-refused](../../fixtures/composition/a-section-composed-and-deferred-in-one-step-is-refused), [a-deferred-directive-is-activated-by-the-run-its-line-names](../../fixtures/composition/a-deferred-directive-is-activated-by-the-run-its-line-names), [a-deferred-body-that-fails-is-deferred-without-failing](../../fixtures/composition/a-deferred-body-that-fails-is-deferred-without-failing), [a-deferred-body-that-fails-fails-when-activated](../../fixtures/composition/a-deferred-body-that-fails-fails-when-activated), [a-deferred-directive-in-a-dispatched-bundle-opens-with-the-run-pf-line](../../fixtures/dispatch/a-deferred-directive-in-a-dispatched-bundle-opens-with-the-run-pf-line).
- *Failure*: [a-composition-failing-in-a-check-run-publishes-nothing](../../fixtures/composition/a-composition-failing-in-a-check-run-publishes-nothing), [a-composition-failing-under-a-named-output-folder-publishes-nothing](../../fixtures/composition/a-composition-failing-under-a-named-output-folder-publishes-nothing), [a-composition-failing-in-a-dispatched-bundle-publishes-nothing](../../fixtures/composition/a-composition-failing-in-a-dispatched-bundle-publishes-nothing).

## Next

[Dispatch](dispatch.md) hands a section to a sub-agent as a bundle of its own.
