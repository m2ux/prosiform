# Documentation

A map of the pages this repository owns, sorted by what a reader came to do.

## Start here

The repository's [README](../README.md) says what Prosiform is for.

| Page | Rung | Answers |
| --- | --- | --- |
| [Getting Started](getting-started.md) | 1 | Can I install `pf` and bundle three files? |
| [Concepts](concepts.md) | 2 | How does a run work, on one page? |

## Reading paths

A rung holds the pages that answer one question. A page uses only the terms its own rung or an earlier one introduces.

- **Author.**
  Writes the [**sources**](glossary.md#day-one-terms) of a skill. Read rungs 1 to 5 in order.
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

| Page | Rung | Answers |
| --- | --- | --- |
| [Sources](writing/sources.md) | 3 | What makes a file a source, and what confines a run? |
| [References](writing/references.md) | 3 | Which links are followed, and how does a link name a section? |
| [Operators](writing/operators.md) | 3 | What does each mark on a link ask `pf` to do? |
| [Hierarchy](writing/hierarchy.md) | 3 | Where does each source stand in the bundle? |
| [Composition](writing/composition.md) | 3 | How do I place a section beneath the section that links it? |
| [Dispatch](writing/dispatch.md) | 3 | How do I hand work to a sub-agent as a bundle of its own? |

## Rung 4: Writing advanced

How do I vary or reuse content?

| Page | Rung | Answers |
| --- | --- | --- |
| [Presets](writing/presets.md) | 4 | How does a link's title select a document's named settings? |
| [Choices](writing/choices.md) | 4 | How do I offer alternatives, and who picks one? |
| [Substitution](writing/substitution.md) | 4 | How do I make a link name other material? |
| [Briefs](writing/briefs.md) | 4 | What does an agent read before it hands a bundle on? |
| [Models](writing/models.md) | 4 | How do I state which model a sub-agent starts on? |
| [Diagram Links](writing/diagram-links.md) | 4 | How are the links a Mermaid diagram writes followed? |
| [Frontmatter](writing/frontmatter.md) | 4 | What may the `prosiform` block hold, field by field? |

## Rung 5: Running

What do I run, and what comes back?

| Page | Rung | Answers |
| --- | --- | --- |
| [Invocation](../invocation.md) | 5 | What do I type, and what does each exit status mean? |
| [Bundles](running/bundles.md) | 5 | What does a run write, under what names? |
| [Ledger](running/ledger.md) | 5 | What does a run record, and how do I verify a set? |
| [Diagnostics](running/diagnostics.md) | 5 | What does each error and warning mean? |

## Rung 6: Internals

Why did it do that?

| Page | Rung | Answers |
| --- | --- | --- |
| [Architecture](internals/architecture.md) | 6 | Which modules carry a run, and in what order? |
| [Selection](internals/selection.md) | 6 | What does a run take from each source, and in what order? |
| [Destinations](internals/destinations.md) | 6 | How is each heading named, and each link repointed? |
| [Validation](internals/validation.md) | 6 | What is a bundle held to before it is published? |

## Lookup

Pages read by looking something up, on any path.

| Page | Rung | Answers |
| --- | --- | --- |
| [Glossary](glossary.md) | Lookup | What does this term mean, and which page states its rules? |
| [Fixture corpus](../fixtures/README.md) | Lookup | What must a build do, stated as cases? |
| [Contract design](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md) | Lookup | What is the contract a build implements? |

## Maintaining

Pages for whoever keeps the repository.

| Page | Rung | Answers |
| --- | --- | --- |
| [Versioning](maintaining/versioning.md) | Lookup | What do the contract's and each build's version numbers assert? |
| [Diagram Renderer](maintaining/diagram-renderer.md) | Lookup | How do I draw an entry's files beside its bundles? |
| [Output budget](maintaining/output-budget.md) | Lookup | What does each named budget bound? |
| [Checks](../checks.md) | Lookup | What does each target of the [`Makefile`](../Makefile) assert? |
