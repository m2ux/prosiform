# Destinations

How a link finds its heading once the heading stands in a bundle.

Copying a section into a bundle breaks every link that pointed at it, because the section has left the place the link names. Its heading stands somewhere else, in a different document, and a reader following the link has to land on that heading.

So the run names every heading in the bundle, and repoints each link at the name of what it reached. That name is a [**destination**](../glossary.md#addressing).

## The destination

A destination is a fragment of the bundle, not of its source, so it is assigned over the whole bundle and not file by file. It is the [**slug**](../glossary.md#addressing) a renderer derives from the heading's text, with a counter where two headings share one.

A section whose heading text is unique in the bundle needs no qualification. A reference from one source's division of the bundle to another is spelled like a reference within one.

Two documents with the same heading text make the point, because the second has to be told apart from the first.

![SKILL.md, a/guide.md and b/guide.md on the left. On the right, the bundle: Entry linking to #procedure and #procedure-1, then two Guide headings each with a Procedure section.](../images/destinations.svg)

*Both links still reach the section they named. The second took the ordinal `1`, which keeps it apart from the first, and the run warned that two file headings read alike.*

```text
#heading-slug        a heading whose slug is unique in the bundle
#heading-slug-1      the second heading in the bundle to carry that slug
```

The bundle adds no HTML elements and no identifiers to mark a destination. The headings it already emits are what a renderer indexes, so a destination is a name for a place and not markup in it.

Two file headings that read alike both publish, and the run warns, as [Hierarchy](../writing/hierarchy.md#two-headings-that-read-alike) states. The design's [Bundle destinations](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#bundle-destinations) section states how a destination is assigned.

## Ordinals

Headings are walked in bundle order, and each takes its slug. A heading whose slug an earlier heading carries takes the slug and an [**ordinal**](../glossary.md#addressing). Ordinals count from one and pass over any already in use.

The walk covers every heading the bundle emits, whatever generated it:

- the `§ Instructions` heading every bundle opens on, which [Bundles](../running/bundles.md#the-bundles-opening) states
- file headings, and a merged layout group's headings
- structural ancestors and selected source headings
- headings inside a retained container
- dispatch-set sub-sections
- composition's destination sections and contribution headings

The opening heading is the first heading of the walk, so it takes the destination `#§-instructions` in every bundle. Two cases follow for a source heading of a similar name:

- **A heading reading `Instructions`.**
  Its slug is `instructions`, which differs from the opening heading's, so a link to it is rewritten to `#instructions`.
- **A heading reading `§ Instructions`.**
  It is the second heading to carry the opening heading's slug, so a link to it is rewritten to `#§-instructions-1`.

The run-pf line beneath the opening heading is a paragraph, so the walk passes over it.

Each repeat takes the next ordinal, whatever its level.

```mermaid
flowchart TD
  F["# Guide"] --> A["## Run → #run"]
  A --> B["### Run → #run-1"]
  B --> C["### Notes → #notes"]
  C --> D["## Run → #run-2"]
```

*Figure 1. Headings Are Walked in Bundle Order, and Each Repeat Takes the Next Ordinal, Whatever Its Level.*

An ordinal is safe in a bundle in a way it is not in a source. In a source, an edit elsewhere changes how many similar headings precede a target, so a stored link silently repoints. A bundle is generated whole in one pass and validated against the map that produced it, so every ordinal it carries is assigned and checked in the same run.

The fixtures [two targets sharing a slug](../../fixtures/rewriting/two-targets-sharing-a-slug), [a heading a container carries](../../fixtures/destinations/a-heading-a-container-carries) and [collision with a natural suffix](../../fixtures/headings/collision-with-a-natural-suffix) hold a build to the walk.

## Source fragments

A fragment is resolved against the original document, before anything is arranged. A destination therefore follows from source identity, not from traversal order.

A source heading's own fragment is the slug its visible text produces. Nothing numbers two headings of one source apart, so a fragment names a heading by what its author wrote, not by how many similar headings precede it.

Two headings in one source producing one slug are not told apart. The run refuses a fragment that needs one of them, and the author retitles one. The refusal table of [References](../writing/references.md#what-is-refused) carries its code.

The design's [Source-heading resolution](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#source-heading-resolution) section states the slug rule. The fixtures [source heading fragments](../../fixtures/destinations/source-heading-fragments), [two headings sharing a slug](../../fixtures/identity/two-headings-sharing-a-slug) and [an ordinal names no source heading](../../fixtures/identity/an-ordinal-names-no-source-heading) hold a build to these rules.

## Rewriting

[**Rewriting**](../glossary.md#addressing) repoints a bundled reference at the destination of the target it resolved to. A reference the run bundled is a reference the bundle carries, so each one has a destination.

Every other link is published by a rule another page states:

- A link the run does not follow keeps the bytes its author wrote, as [References](../writing/references.md#what-is-carried-as-text) states.
- A deferred link, a dispatched link and a link of a dispatch set are published as [Operators](../writing/operators.md#what-each-mark-publishes) states.
- A composition directive, deferred or not, points at the contribution heading it places, as [Composition](../writing/composition.md#where-it-lands) states.

A rewritten link reaches the destination of what it named, not one whose slug coincides.

```mermaid
flowchart LR
  subgraph Source
    L["Run the check<br/>(modes/sync-mode.md#run)"]
  end
  subgraph Bundle
    D["Sync Mode"] --> R["Run<br/>(sync-mode)"]
  end
  L -- "resolved, then rewritten" --> R
```

*Figure 2. A Link Reaches the Destination of What It Named, Not One Whose Slug Coincides.*

The fixtures [no link names a source path](../../fixtures/rewriting/no-link-names-a-source-path) and [a destination a coinciding slug would reach elsewhere](../../fixtures/candidate-validation/a-destination-a-coinciding-slug-would-reach-elsewhere) hold a build to this.

## Definitions

Reference-style links resolve against their own source's definitions alone. `[runner]` in one document stays literal even if another document defines it.

Selected content's reference-style uses are converted to inline links, and every definition is removed from the emitted content, the unused ones too. A definition left behind would be an edge the bundle carries that validation does not account for.

The design's [Source-local reference interpretation](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#source-local-reference-interpretation) section states the rule. The fixtures [a reference-style link](../../fixtures/rewriting/a-reference-style-link), [an unused definition is removed](../../fixtures/reference/an-unused-definition-is-removed) and [a bracket another source defines](../../fixtures/literal-bracket/a-bracket-another-source-defines) hold a build to these rules.

## What validation holds

The map that assigned destinations is the map validation checks against. Four [**invariants**](../glossary.md#checking-and-delivery) read it: Resolution, Target integrity, Uniqueness and No new content. [Validation](validation.md#the-invariants) states what each one holds.

## Next

[Validation](validation.md): the checks a run holds its own output to before it publishes.
