# Selection

How the run settles what each bundle carries, and in what order.

An entry's links add documents, which add more, and two routes can reach one section. The run settles all of that before it arranges anything, and the settled result is the [**selection**](../glossary.md#selection-and-arrangement).

A reference naming one section takes that section and no body above it, whether a link writes it or the command line does.

![SKILL.md and rules.md on the left. On the right, the bundle: Entry with its link to Detail, then Rules, Beta as a heading alone, and Detail beneath it. Alpha's body is absent.](../images/sections.svg)

*`Beta` held a reached section, so it arrives as its heading alone. No reference reaches `Alpha`, so it is absent.*

A document joined to a merged [**layout group**](../glossary.md#selection-and-arrangement) by fragment selections alone also contributes its title and introduction, as [Hierarchy](../writing/hierarchy.md#preamble-groups) states.

## Closure

The run starts at the [**entry reference**](../glossary.md#day-one-terms), the command line's one positional argument. It follows each [**dependency**](../glossary.md#references) the selected content carries until it reaches nothing more. The result is the [**closure**](../glossary.md#references).

- **A fragment alone names its own document.**
  It resolves against the source that writes it, wherever that source sits.
- **A sibling section is an ordinary reference.**
  A link to another section of the same document is a self-reference only where it names the region it sits in.
- **Nothing expands twice.**
  A reference back to material the closure already holds resolves to that material's [**destination**](../glossary.md#addressing).
- **A withheld link is not followed.**
  A deferred or dispatched target adds nothing to this closure, as [Operators](../writing/operators.md) states.
- **A composition directive is followed.**
  Its target lands beneath the section writing it, as [Composition](../writing/composition.md) states.

```mermaid
flowchart LR
  Entry["entry: guide.md"] --> P["procedure.md"]
  Entry --> S["sync-mode.md"]
  P --> R["rules.md#shared"]
  S --> R
  R -. "reached twice, carried once" .-> Once["one copy in the bundle"]
```

*Figure 1. Two Paths to One Target Carry It Once, and Both Links Point at It.*

Design rule: [Explicitly linked source structure](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#explicitly-linked-source-structure). Fixtures:

- [a second reference to one document](../../fixtures/traversal/a-second-reference-to-one-document)
- [a cycle of dependencies](../../fixtures/traversal/a-cycle-of-dependencies)
- [a link to another section of the same file](../../fixtures/self-reference/a-link-to-another-section-of-the-same-file)

## Consolidation

[**Consolidation**](../glossary.md#selection-and-arrangement) unions overlapping selections, so each [**region**](../glossary.md#sources) appears once and the larger region wins. A link to a section and a later link to its whole document emit the section once.

A destination is assigned from the target a reference resolved to, not from the region the reference sits in, so consolidating a child into a larger region leaves every destination as it was.

Reachability is settled before any output is arranged. A source the closure reaches late has its own dependencies followed before the run declares the closure complete.

Fixtures:

- [a child then its whole document](../../fixtures/consolidation/a-child-then-its-whole-document)
- [a subsection and its section](../../fixtures/consolidation/a-subsection-and-its-section)

## Placement order

Sources stand in [**placement order**](../glossary.md#selection-and-arrangement): each is placed where the first reference names it. The run reads the entry, then the selected content of each placed source in turn, each in source order.

Take an entry document whose opening paragraph reads:

```markdown
Follow the [Procedure](#procedure), adhering to [Rules](../rules.md) and [Conventions](../conventions.md).
```

The bundle places Rules and then Conventions directly after the entry document's own sections, and another link order writes another bundle.

A layout group stands where its first source is placed, and [Hierarchy](../writing/hierarchy.md#where-a-group-stands) states where a merged one stands.

A reference reaching a document already placed under the `group` pair it puts in force places nothing more, and resolves to the document where it stands. A reference putting another pair in force places the document in that pair's layout group too, as [Presets](../writing/presets.md#group-pairs) states.

Fixture: [groups in first link order](../../fixtures/determinism/groups-in-first-link-order).

## Structural ancestors

Selecting `Alpha` and `Detail` from an outline of `## Alpha`, `## Beta`, `### Detail` keeps `Beta` as a heading and nothing else:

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

*Figure 2. A Structural Ancestor Holds the Outline, and Nothing Else of Its Section.*

- **Each is emitted once.**
  If the closure later selects an ancestor as content, the real heading with its body replaces it, so nothing is published twice.
- **A title the file heading names is not emitted.**
  The [**file heading**](../glossary.md#selection-and-arrangement) stands in its place.

Design rule: [Heading-only structural ancestors](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#heading-only-structural-ancestors). Fixtures:

- [an ancestor carries no body or sibling](../../fixtures/structural-ancestors/an-ancestor-carries-no-body-or-sibling)
- [a link to a heading-only ancestor](../../fixtures/ancestor-promotion/a-link-to-a-heading-only-ancestor)
- [a title the file heading already names](../../fixtures/structural-ancestors/a-title-the-file-heading-already-names)

## Boundaries

Selected regions are joined by blank lines, and the [**candidate**](../glossary.md#the-act-and-the-artifact) is reparsed. A boundary can absorb content into a code fence, list, block quote or HTML block its author did not intend. The run refuses such a boundary and does not repair it, so it never closes a fence its author left open.

[Validation](validation.md#the-invariants) holds this property and names the code. [A nested list and the list below it](../../fixtures/boundary/a-nested-list-and-the-list-below-it) is refused this way, and in [the file heading between two groups](../../fixtures/boundary/the-file-heading-between-two-groups) a heading keeps two lists apart and the run publishes.

## What is not a dependency

Only linked material is bundled. The run infers nothing from a filename, a heading, or a document's position in a directory tree.

Bundling makes material available. It authorizes no procedure the bundle holds, and the run makes no claim about whether an agent obeys it.

## Next

[Destinations](destinations.md): how each heading in a bundle is named, and each link repointed.
