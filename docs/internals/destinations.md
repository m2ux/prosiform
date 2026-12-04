# Destinations

How a link finds its heading once the heading stands in a bundle.

Copying a section into a bundle breaks every link that pointed at it. So the run names every heading in the bundle, and repoints each link at the name of what it reached: a [**destination**](../glossary.md#addressing).

## The destination

A destination is a fragment of the bundle, not of its source, so it is assigned over the whole bundle and not file by file. It is the [**slug**](../glossary.md#addressing) a renderer derives from the heading's text, with a counter where two headings share one.

A heading whose text is unique in the bundle needs no qualification, and a reference from one source's division to another is spelled like a reference within one. Two documents with the same heading text show the counter:

![SKILL.md, a/guide.md and b/guide.md on the left. On the right, the bundle: Entry linking to #procedure and #procedure-1, then two Guide headings each with a Procedure section.](../images/destinations.svg)

*Both links still reach the section they named, the second through the ordinal `1`.*

```text
#heading-slug        a heading whose slug is unique in the bundle
#heading-slug-1      the second heading in the bundle to carry that slug
```

The bundle adds no HTML elements and no identifiers to mark a destination: a renderer indexes the headings it already emits.

[Hierarchy](../writing/hierarchy.md#two-headings-that-read-alike) states the warning for two file headings that read alike. Design rule: [Bundle destinations](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#bundle-destinations).

## Ordinals

Headings are walked in bundle order, and each takes its slug. A heading whose slug an earlier heading carries takes the slug and an [**ordinal**](../glossary.md#addressing), whatever its heading level. Ordinals count from one and pass over any already in use.

The walk covers every heading the bundle emits:

- the `§ Instructions` heading every bundle opens on, which [Bundles](../running/bundles.md#the-bundles-opening) states
- file headings, and a merged layout group's headings
- structural ancestors and selected source headings
- headings inside a retained container
- dispatch-set sub-sections
- composition's destination sections and contribution headings

The opening heading is the first of the walk, so it takes the destination `#§-instructions` in every bundle. The run-pf line beneath it is a paragraph, so the walk passes over it.

- **A heading reading `Instructions`.**
  Its slug differs from the opening heading's, so a link to it is rewritten to `#instructions`.
- **A heading reading `§ Instructions`.**
  It is the second heading to carry that slug, so a link to it is rewritten to `#§-instructions-1`.

```mermaid
flowchart TD
  F["# Guide"] --> A["## Run → #run"]
  A --> B["### Run → #run-1"]
  B --> C["### Notes → #notes"]
  C --> D["## Run → #run-2"]
```

*Figure 1. Each Repeat Takes the Next Ordinal, Whatever Its Heading Level.*

In a source, an edit elsewhere changes how many similar headings precede a target, so a stored ordinal silently repoints. A bundle's ordinals are assigned and checked in one run.

Fixtures: [two targets sharing a slug](../../fixtures/rewriting/two-targets-sharing-a-slug), [a heading a container carries](../../fixtures/destinations/a-heading-a-container-carries) and [collision with a natural suffix](../../fixtures/headings/collision-with-a-natural-suffix).

## Source fragments

A fragment is resolved against the original document, before anything is arranged, so a destination follows from source identity, not from traversal order.

A source heading's own fragment is the slug its visible text produces. Nothing numbers two headings of one source apart, so the run refuses a fragment naming a slug two of them produce, and the author retitles one. [References](../writing/references.md#what-is-refused) carries its code.

Design rule: [Source-heading resolution](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#source-heading-resolution). Fixtures: [source heading fragments](../../fixtures/destinations/source-heading-fragments), [two headings sharing a slug](../../fixtures/identity/two-headings-sharing-a-slug) and [an ordinal names no source heading](../../fixtures/identity/an-ordinal-names-no-source-heading).

## Rewriting

[**Rewriting**](../glossary.md#addressing) repoints a bundled reference at the destination of the target it resolved to. Every other link is published by a rule another page states:

- A link the run does not follow keeps the bytes its author wrote, as [References](../writing/references.md#what-is-carried-as-text) states.
- A deferred link, a dispatched link and a link of a dispatch set are published as [Operators](../writing/operators.md#what-each-mark-publishes) states.
- A composition directive, deferred or not, points at the contribution heading it places, as [Composition](../writing/composition.md#where-it-lands) states.

[Validation](validation.md#the-invariants) holds each rewritten link to the destination of what it named. Fixtures: [no link names a source path](../../fixtures/rewriting/no-link-names-a-source-path) and [a destination a coinciding slug would reach elsewhere](../../fixtures/candidate-validation/a-destination-a-coinciding-slug-would-reach-elsewhere).

## Definitions

Reference-style links resolve against their own source's definitions alone: `[runner]` in one document stays literal even if another document defines it.

Selected content's reference-style uses are converted to inline links, and every definition is removed from the emitted content, the unused ones too. A definition left behind would be an edge validation does not account for.

Design rule: [Source-local reference interpretation](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#source-local-reference-interpretation). Fixtures: [a reference-style link](../../fixtures/rewriting/a-reference-style-link), [an unused definition is removed](../../fixtures/reference/an-unused-definition-is-removed) and [a bracket another source defines](../../fixtures/literal-bracket/a-bracket-another-source-defines).

## What validation holds

Four [**invariants**](../glossary.md#checking-and-delivery) read the map that assigned destinations: Resolution, Target integrity, Uniqueness and No new content, as [Validation](validation.md#the-invariants) states.

## Next

[Validation](validation.md) states the checks a run holds its output to.
