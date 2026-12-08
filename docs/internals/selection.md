# Selection

How the run settles what each bundle carries, and in what order.

An entry's links add documents, which add more, and two routes can reach one section. The run settles all of that before it arranges anything, as the [**selection**](../glossary.md#selection-and-arrangement).

A reference naming one section takes that section and no body above it, whether a link writes it or the command line does.

![SKILL.md and rules.md beside the bundle: Entry, then Rules, Beta as a heading alone and Detail beneath it. Alpha is absent.](../images/sections.svg)

*`Beta` arrives as a heading alone, and unreached `Alpha` is absent.*

A document joined to a merged [**layout group**](../glossary.md#selection-and-arrangement) by fragment selections alone also contributes its title and introduction, as [Hierarchy](../writing/hierarchy.md#preamble-groups) states.

## Closure

The run starts at the [**entry reference**](../glossary.md#day-one-terms) and follows each [**dependency**](../glossary.md#references) the selected content carries until it reaches nothing more. The result is the [**closure**](../glossary.md#references).

- **A fragment alone names its own document.**
  It resolves against the source that writes it, wherever that source sits.
- **A sibling section is an ordinary reference.**
  A link is a self-reference only where it names the region it sits in.
- **Nothing expands twice.**
  A reference back to material the closure already holds resolves to that material's [**destination**](../glossary.md#addressing).
- **A mark changes what is followed.**
  A target reached by a deferral, same-agent bundle link or dispatch adds nothing to this closure ([Operators](../writing/operators.md)). A composition directive lands its target beneath the section writing it ([Composition](../writing/composition.md)).

```mermaid
flowchart LR
  Entry["entry: guide.md"] --> P["procedure.md"]
  Entry --> S["sync-mode.md"]
  P --> R["rules.md#shared"]
  S --> R
  R -. "reached twice, carried once" .-> Once["one copy in the bundle"]
```

*Figure 1. Two Paths to One Target Carry It Once.*

Design rule: [Explicitly linked source structure](https://github.com/m2ux/prosiform/blob/808962f6df0f795f17a79b8415613950c93e6c8f/artifacts/planning/2026-10-17-prosiform-v1/design.md#explicitly-linked-source-structure). Fixtures: [a second reference to one document](../../fixtures/traversal/a-second-reference-to-one-document), [a cycle of dependencies](../../fixtures/traversal/a-cycle-of-dependencies), [a link to another section of the same file](../../fixtures/self-reference/a-link-to-another-section-of-the-same-file).

## Consolidation

[**Consolidation**](../glossary.md#selection-and-arrangement) unions overlapping selections, so each [**region**](../glossary.md#sources) appears once and the larger region wins.

A destination is assigned from the target a reference resolved to, not from the region the reference sits in, so consolidating a child into a larger region leaves every destination as it was.

Reachability is settled before any output is arranged: a source the closure reaches late has its own dependencies followed before the closure is complete.

Fixtures: [a child then its whole document](../../fixtures/consolidation/a-child-then-its-whole-document), [a subsection and its section](../../fixtures/consolidation/a-subsection-and-its-section).

## Placement order

Sources stand in [**placement order**](../glossary.md#selection-and-arrangement): each is placed where the first reference names it. The run reads the entry, then the selected content of each placed source in turn, each in source order.

An entry linking Rules and then Conventions has them placed in that order after its own sections, and another link order writes another bundle.

A layout group stands where its first source is placed, and [Hierarchy](../writing/hierarchy.md#where-a-group-stands) states where a merged one stands.

A reference reaching a document already placed under the `group` pair it puts in force places nothing more, and resolves to the document where it stands. A reference putting another pair in force places the document in that pair's layout group too, as [Presets](../writing/presets.md#group-pairs) states.

Fixture: [groups in first link order](../../fixtures/determinism/groups-in-first-link-order).

## Structural ancestors

A heading above a selected section, with nothing of its own selected, is kept as a [**structural ancestor**](../glossary.md#selection-and-arrangement): generated structure, not a dependency. Its body is not bundled, its own links are not followed, and it is no substitute for selecting its section.

```mermaid
flowchart LR
  subgraph Source["source"]
    A["## Alpha"]
    B["## Beta"]
    D["### Detail"]
  end
  subgraph Bundle["emitted"]
    BA["### Alpha<br/>with its body"]
    BB["### Beta<br/>heading only"]
    BD["#### Detail<br/>with its body"]
  end
  A --> BA
  B --> BB
  D --> BD
```

*Figure 2. A Structural Ancestor Holds the Outline Alone.*

- **Each is emitted once.**
  Where the closure later selects an ancestor as content, the real heading with its body replaces it.
- **A title the file heading names is not emitted.**
  The [**file heading**](../glossary.md#selection-and-arrangement) stands in its place.

Design rule: [Heading-only structural ancestors](https://github.com/m2ux/prosiform/blob/808962f6df0f795f17a79b8415613950c93e6c8f/artifacts/planning/2026-10-17-prosiform-v1/design.md#heading-only-structural-ancestors). Fixtures: [an ancestor carries no body or sibling](../../fixtures/structural-ancestors/an-ancestor-carries-no-body-or-sibling), [a link to a heading-only ancestor](../../fixtures/ancestor-promotion/a-link-to-a-heading-only-ancestor), [a title the file heading already names](../../fixtures/structural-ancestors/a-title-the-file-heading-already-names).

## Boundaries

Selected regions are joined by blank lines, and the [**candidate**](../glossary.md#the-act-and-the-artifact) is reparsed. A boundary can absorb content into a code fence, list, block quote or HTML block its author did not intend. The run refuses such a boundary and does not repair it.

[Validation](validation.md#the-invariants) holds this property and names the code. [A nested list and the list below it](../../fixtures/boundary/a-nested-list-and-the-list-below-it) is refused this way, and in [the file heading between two groups](../../fixtures/boundary/the-file-heading-between-two-groups) a heading keeps two lists apart and the run publishes.

## What is not a dependency

Only linked material is bundled: the run infers nothing from a filename, a heading, or a document's position in a directory tree.

Bundling makes material available. It authorizes no procedure the bundle holds, and claims nothing about whether an agent obeys it.

## Next

[Destinations](destinations.md): how headings are named and links repointed.
