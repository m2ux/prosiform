# Documentation

A map of the pages this repository owns, sorted by what a reader came to do.

## Start here

Every reader starts with one of these two pages. The repository's [README](../README.md) says what Prosiform is for.

| Page | Rung | Answers |
| --- | --- | --- |
| [Getting Started](getting-started.md) | 1 | Can I install `pf` and bundle three files? |
| [Concepts](concepts.md) | 2 | How does a run work, on one page? |

## Reading paths

A rung holds the pages that answer one question. A page uses only the terms its own rung or an earlier one introduces, so each path reads its rungs in the order given.

- **Author.**
  Writes the [**sources**](glossary.md#day-one-terms) of a skill. Read rungs 1 to 4, then rung 5.
- **Operator.**
  Runs `pf` and reads what comes back. Read rung 1, then rung 5, then [Operators](writing/operators.md) from rung 3.
- **Implementer.**
  Builds or changes a bundler. Read rungs 2 and 6, then the [contract design](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md) and the [fixture corpus](../fixtures/README.md).

```mermaid
flowchart LR
  R1["rung 1<br/>Getting Started"]
  R2["rung 2<br/>Concepts"]
  R3["rung 3<br/>Writing basics"]
  R4["rung 4<br/>Writing advanced"]
  R5["rung 5<br/>Running"]
  R6["rung 6<br/>Internals"]
  Out["contract design<br/>and fixture corpus"]
  R1 -- author --> R2
  R2 -- author --> R3
  R3 -- author --> R4
  R4 -- author --> R5
  R1 -- operator --> R5
  R5 -- "operator, for the Operators page" --> R3
  R2 -- implementer --> R6
  R6 -- implementer --> Out
```

*Figure 1. Each Reader Takes the Rungs in an Order of Their Own.*

## Rung 3: Writing basics

What do I write?

| Page | Answers |
| --- | --- |
| [Sources](writing/sources.md) | What makes a file a source, and what confines a run? |
| [References](writing/references.md) | Which links are followed, which are carried as text, and how does a link name a section? |
| [Operators](writing/operators.md) | What does each mark on a link ask `pf` to do, and what does the bundle's reader then see? |
| [Hierarchy](writing/hierarchy.md) | Where does each source stand in the bundle, and at what heading level? |
| [Composition](writing/composition.md) | How do I place a section beneath the section that links it? |
| [Dispatch](writing/dispatch.md) | How do I hand part of the work to a sub-agent as a bundle of its own? |

## Rung 4: Writing advanced

How do I vary or reuse content?

| Page | Answers |
| --- | --- |
| [Presets](writing/presets.md) | How does a link's title select a document's named settings? |
| [Choices](writing/choices.md) | How do I offer alternatives, and who picks one? |
| [Substitution](writing/substitution.md) | How do I make a link name other material, for routing or for a trial? |
| [Briefs](writing/briefs.md) | What does an agent read before it hands a bundle to a sub-agent? |
| [Models](writing/models.md) | How do I state which model a sub-agent starts on? |
| [Diagram Links](writing/diagram-links.md) | How are the links a Mermaid diagram writes followed? |
| [Frontmatter](writing/frontmatter.md) | What may the `prosiform` block hold, field by field? |

## Rung 5: Running

What do I run, and what comes back?

| Page | Answers |
| --- | --- |
| [Invocation](../invocation.md) | What do I type, with which options, and what does each exit status mean? |
| [Bundles](running/bundles.md) | What does a run write, under what names, and how is it published? |
| [Ledger](running/ledger.md) | What does a run record about itself, and how do I verify a published set? |
| [Diagnostics](running/diagnostics.md) | What does each error and warning mean, and what do I change? |

## Rung 6: Internals

Why did it do that?

| Page | Answers |
| --- | --- |
| [Architecture](internals/architecture.md) | Which modules carry a run, and in what order? |
| [Selection](internals/selection.md) | How does a run settle what it takes from each source, and in what order? |
| [Destinations](internals/destinations.md) | How is each heading named, and how is each link repointed? |
| [Validation](internals/validation.md) | What is a bundle held to before it is published? |

## Lookup

Pages read by looking something up, on any path.

| Page | Answers |
| --- | --- |
| [Glossary](glossary.md) | What does this term mean, and which page states its rules? |
| [Fixture corpus](../fixtures/README.md) | What must a build do, stated as cases? |
| [Contract design](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md) | What is the contract a build implements? |

## Maintaining

Pages for whoever keeps the repository.

| Page | Answers |
| --- | --- |
| [Versioning](maintaining/versioning.md) | What do the contract's and each build's version numbers assert? |
| [Diagram Renderer](maintaining/diagram-renderer.md) | How do I draw the files one entry reads beside the bundles it writes? |
| [Output budget](maintaining/output-budget.md) | What does each named budget bound, and how large is a measured closure? |
| [Checks](../checks.md) | What does each target of the [`Makefile`](../Makefile) assert? |
