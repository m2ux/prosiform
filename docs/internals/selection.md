# Selection

How the run settles what each bundle carries, and in what order.

Following the links answers which files belong in the bundle. It does not yet answer what to take from each one, or where each piece goes.

The command line names a document, or a section of one, and that is only the start. Its links add more, which add more again, and two routes can arrive at the same section. The run settles all of that before it arranges anything, and the settled result is the [**selection**](../glossary.md#selection-and-arrangement).

A reference naming one section takes that section and no body above it, whether a link writes it or the command line does. A heading that held the section arrives as a heading alone, and a section no reference reaches is absent.

![SKILL.md and rules.md on the left. On the right, the bundle: Entry with its link to Detail, then Rules, Beta as a heading alone, and Detail beneath it. Alpha's body is absent.](../images/sections.svg)

*Two sections were reached and the one between them was not, so `Beta` arrives as its heading alone. `Alpha` is not in the bundle at all.*

A document joined to a merged [**layout group**](../glossary.md#selection-and-arrangement) by fragment selections alone also contributes its title and introduction, as [Hierarchy](../writing/hierarchy.md#preamble-groups) states.

## Closure

The run starts at the [**entry reference**](../glossary.md#day-one-terms), the command line's one positional argument. It follows each [**dependency**](../glossary.md#references) the selected content carries, and repeats until it reaches nothing more. The result is the [**closure**](../glossary.md#references): everything the bundle will contain.

Three rules settle what a reference adds:

- **A fragment alone names its own document.**
  A reference written as a fragment alone resolves against the source that writes it, wherever that source sits.
- **A sibling section is an ordinary reference.**
  A link to another section of the same document is a self-reference only where it names the region it sits in.
- **Nothing expands twice.**
  A reference back to material the closure already holds resolves to that material's [**destination**](../glossary.md#addressing).

```mermaid
flowchart LR
  Entry["entry: guide.md"] --> P["procedure.md"]
  Entry --> S["sync-mode.md"]
  P --> R["rules.md#shared"]
  S --> R
  R -. "reached twice, carried once" .-> Once["one copy in the bundle"]
```

*Figure 1. Two Paths to One Target Carry It Once, and Both Links Point at It.*

Two kinds of link carry a mark that changes what the closure takes:

- **A withheld link is not followed.**
  A deferred or dispatched target adds nothing to this closure, as [Operators](../writing/operators.md) states.
- **A composition directive is followed.**
  Its target lands beneath the section writing it, as [Composition](../writing/composition.md) states.

The design's [Explicitly linked source structure](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#explicitly-linked-source-structure) section states the rule. The fixtures [a second reference to one document](../../fixtures/traversal/a-second-reference-to-one-document), [a cycle of dependencies](../../fixtures/traversal/a-cycle-of-dependencies) and [a link to another section of the same file](../../fixtures/self-reference/a-link-to-another-section-of-the-same-file) hold a build to it.

## Consolidation

Selections overlap. A link to a section and a later link to its whole document would emit the section twice if each were carried as written.

[**Consolidation**](../glossary.md#selection-and-arrangement) unions the overlaps, so each [**region**](../glossary.md#sources) appears once and the larger region wins. A child selection is satisfied by its parent.

A destination is assigned from the target a reference resolved to, not from the region the reference sits in. Consolidating a child into a larger region therefore leaves every destination as it was.

Reachability is settled before any output is arranged. A source the closure reaches late has its own dependencies followed before the run declares the closure complete.

The fixtures [a child then its whole document](../../fixtures/consolidation/a-child-then-its-whole-document) and [a subsection and its section](../../fixtures/consolidation/a-subsection-and-its-section) hold a build to these rules.

## Placement order

Sources stand in [**placement order**](../glossary.md#selection-and-arrangement): each is placed where the first reference names it. The run reads the entry, then the selected content of each placed source in turn, each in source order.

That order is the author's, not the discovery's. Take an entry document whose opening paragraph reads:

```markdown
Follow the [Procedure](#procedure), adhering to [Rules](../rules.md) and [Conventions](../conventions.md).
```

The bundle places Rules and then Conventions directly after the entry document's own sections. Writing the links in another order writes another bundle.

```mermaid
flowchart TD
  Entry["# Guide Mode<br/>(the entry document's own sections)"] --> P["# Procedure"]
  Entry --> R["# Rules"]
  Entry --> C["# Conventions"]
```

*Figure 2. Siblings Stand in the Order the Author Wrote the Links In.*

A layout group stands where its first source is placed, and [Hierarchy](../writing/hierarchy.md#where-a-group-stands) states where a merged one stands.

A reference reaching a document already placed under the `group` pair it puts in force places nothing more. It resolves to the document where it stands. A reference putting another pair in force places the document in that pair's layout group too, as [Presets](../writing/presets.md#group-pairs) states.

The fixture [groups in first link order](../../fixtures/determinism/groups-in-first-link-order) holds a build to this order.

## Structural ancestors

Selecting `Alpha` and `Detail` from an outline of `## Alpha`, `## Beta`, `### Detail` leaves `Beta` with no content to contribute. The bundle keeps `Beta` as a heading and nothing else:

```markdown
### Alpha

Selected Alpha content.

### Beta

#### Detail

Selected Detail content.
```

That heading is a [**structural ancestor**](../glossary.md#selection-and-arrangement): generated structure, not a dependency. Its body is not bundled, its own links are not followed, and it is no substitute for selecting its section.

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

*Figure 3. A Structural Ancestor Holds the Outline, and Nothing Else of Its Section.*

Two rules keep ancestors honest:

- **Each is emitted once.**
  If the closure later selects an ancestor as content, the real heading with its body replaces it, so nothing is published twice.
- **A title the file heading names is not emitted.**
  The [**file heading**](../glossary.md#selection-and-arrangement) stands in its place.

The design's [Heading-only structural ancestors](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#heading-only-structural-ancestors) section states the rule. The fixtures [an ancestor carries no body or sibling](../../fixtures/structural-ancestors/an-ancestor-carries-no-body-or-sibling), [a link to a heading-only ancestor](../../fixtures/ancestor-promotion/a-link-to-a-heading-only-ancestor) and [a title the file heading already names](../../fixtures/structural-ancestors/a-title-the-file-heading-already-names) hold a build to it.

## Boundaries

Selected regions are joined by blank lines, and the [**candidate**](../glossary.md#the-act-and-the-artifact) is reparsed. A boundary can absorb content into a code fence, list, block quote or HTML block its author did not intend. The run refuses such a boundary and does not repair it, so it never closes a fence its author left open.

Boundaries is one of the properties [Validation](validation.md#the-invariants) holds, and that page names the code the run reports. The fixture [a nested list and the list below it](../../fixtures/boundary/a-nested-list-and-the-list-below-it) is refused this way. In [the file heading between two groups](../../fixtures/boundary/the-file-heading-between-two-groups), a heading keeps two lists apart and the run publishes.

## What is not a dependency

Only linked material is bundled. A shared rule reaches a bundle because a procedure links it. The run infers nothing from a filename, a heading, or a document's position in a directory tree.

Bundling makes material available. It does not authorize running every procedure the bundle holds, and the run makes no claim about whether an agent obeys it.

## Next

[Destinations](destinations.md): how each heading in a bundle is named, and each link repointed.
