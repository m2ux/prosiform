# Documentation

A map of the pages this repository owns, sorted by what a reader came to do.

## Start here

The repository's [README](../README.md) says what Prosiform is for.

| Page | Topic | Answers |
| --- | --- | --- |
| [Getting Started](getting-started.md) | 1 | Can I install `pf` and bundle three files? |
| [Concepts](concepts.md) | 2 | How does a run work, on one page? |

## Reading paths

A topic groups pages that answer one question. The [writing instructions](../AGENTS.md#documentation) explain when a topic can introduce terms.

- **Author.**
  Writes the [**sources**](glossary.md#day-one-terms) of a skill. Read [Getting Started](getting-started.md), [Concepts](concepts.md), [Writing basics](#topic-3-writing-basics), [Writing advanced](#topic-4-writing-advanced), then [Running](#topic-5-running).
- **Operator.**
  Runs `pf` and reads what comes back. Read [Getting Started](getting-started.md), then [Running](#topic-5-running) and [Operators](writing/operators.md).
- **Implementer.**
  Builds or changes a bundler. Read [Concepts](concepts.md) and [Internals](#topic-6-internals), then the [contract design](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md) and the [fixture corpus](../fixtures/README.md).

```mermaid
flowchart LR
  T1["Topic 1<br/>Getting Started"]
  T2["Topic 2<br/>Concepts"]
  T3["Topic 3<br/>Writing basics"]
  T4["Topic 4<br/>Writing advanced"]
  T5["Topic 5<br/>Running"]
  T6["Topic 6<br/>Internals"]
  Out["contract design<br/>and fixture corpus"]
  T1 -- author --> T2
  T2 -- author --> T3
  T3 -- author --> T4
  T4 -- author --> T5
  T1 -- operator --> T5
  T5 -- "operator, for the Operators page" --> T3
  T2 -- implementer --> T6
  T6 -- implementer --> Out
```

*Figure 1. Each Reader Follows a Different Path Through the Topics.*

## Topic 3: Writing basics

What do I write?

| Page | Topic | Answers |
| --- | --- | --- |
| [Sources](writing/sources.md) | 3 | What makes a file a source, and what confines a run? |
| [References](writing/references.md) | 3 | Which links are followed, and how does a link name a section? |
| [Operators](writing/operators.md) | 3 | What does each mark on a link ask `pf` to do? |
| [Hierarchy](writing/hierarchy.md) | 3 | Where does each source stand in the bundle? |
| [Composition](writing/composition.md) | 3 | How do I place a section beneath the section that links it? |
| [Dispatch](writing/dispatch.md) | 3 | How do I hand work to a sub-agent as a bundle of its own? |

## Topic 4: Writing advanced

How do I vary or reuse content?

| Page | Topic | Answers |
| --- | --- | --- |
| [Presets](writing/presets.md) | 4 | How does a link's title select a document's named settings? |
| [Choices](writing/choices.md) | 4 | How do I offer alternatives, and who picks one? |
| [Substitution](writing/substitution.md) | 4 | How do I make a link name other material? |
| [Briefs](writing/briefs.md) | 4 | What does an agent read before it hands a bundle on? |
| [Models](writing/models.md) | 4 | How do I state which model a sub-agent starts on? |
| [Diagram Links](writing/diagram-links.md) | 4 | How are the links a Mermaid diagram writes followed? |
| [Frontmatter](writing/frontmatter.md) | 4 | What may the `prosiform` block hold, field by field? |

## Topic 5: Running

What do I run, and what comes back?

| Page | Topic | Answers |
| --- | --- | --- |
| [Invocation](../invocation.md) | 5 | What do I type, and what does each exit status mean? |
| [Bundles](running/bundles.md) | 5 | What does a run write, under what names? |
| [Ledger](running/ledger.md) | 5 | What does a run record, and how do I verify a set? |
| [Diagnostics](running/diagnostics.md) | 5 | What does each error and warning mean? |

## Topic 6: Internals

Why did it do that?

| Page | Topic | Answers |
| --- | --- | --- |
| [Architecture](internals/architecture.md) | 6 | Which modules carry a run, and in what order? |
| [Selection](internals/selection.md) | 6 | What does a run take from each source, and in what order? |
| [Destinations](internals/destinations.md) | 6 | How is each heading named, and each link repointed? |
| [Validation](internals/validation.md) | 6 | What is a bundle held to before it is published? |

## Lookup

Pages read by looking something up, on any path.

| Page | Topic | Answers |
| --- | --- | --- |
| [Glossary](glossary.md) | Lookup | What does this term mean, and which page states its rules? |
| [Fixture corpus](../fixtures/README.md) | Lookup | What must a build do, stated as cases? |
| [Contract design](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md) | Lookup | What is the contract a build implements? |

## Maintaining

Pages for whoever keeps the repository.

| Page | Topic | Answers |
| --- | --- | --- |
| [Versioning](maintaining/versioning.md) | Lookup | What do the contract's and each build's version numbers assert? |
| [Diagram Renderer](maintaining/diagram-renderer.md) | Lookup | How do I draw an entry's files beside its bundles? |
| [Output budget](maintaining/output-budget.md) | Lookup | What does each named budget bound? |
| [Checks](../checks.md) | Lookup | What does each target of the [`Makefile`](../Makefile) assert? |
