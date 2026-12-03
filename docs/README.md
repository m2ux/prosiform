# Documentation

A map of the pages this repository owns, sorted by what a reader came to do.

## Reading Paths

Each path names its pages in reading order.

- **Author.**
  Writes the sources of a skill. Read [Writing](#writing) from the top, then [Running](#running).
- **Operator.**
  Runs `pf` and reads what comes back. Read [Invocation](../invocation.md), then [Running](#running).
- **Implementer.**
  Builds or changes a bundler. Read [Internals](#internals), then the [contract design](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md) and the [fixture corpus](../fixtures/README.md).

## Writing

What an author writes in a source.

| Page | Answers |
| --- | --- |
| [Sources](writing/sources.md) | What a source is, how its declaration and presets select it, and what confines a run |
| [References](writing/references.md) | Which links are dependencies, which are text, and what an operator states |
| [Hierarchy](writing/hierarchy.md) | File headings, groups, member names and the level shift |
| [Composition](writing/composition.md) | How a directive places a section beneath the section that writes it |
| [Dispatch](writing/dispatch.md) | How dispatched material becomes a bundle of its own |

## Running

What a run takes and what it returns.

| Page | Answers |
| --- | --- |
| [Invocation](../invocation.md) | The command line, its options and its exit statuses |
| [Bundles](running/bundles.md) | The bundle set, derived names, publication, the output folder and delivery |

## Internals

Why a run did what it did.

| Page | Answers |
| --- | --- |
| [Architecture](internals/architecture.md) | The whole run, and the modules that carry it |
| [Selection](internals/selection.md) | How the closure is reached, which presets are in force, and how the closure is ordered |
| [Destinations](internals/destinations.md) | How a heading is named and how each link is rewritten |
| [Validation](internals/validation.md) | The invariants a bundle is held to, the diagnostics and the budgets |

## Lookup

| Page | What it is |
| --- | --- |
| [Glossary](glossary.md) | Every term the contract uses, defined once |
| [Fixture corpus](../fixtures/README.md) | The behavioural contract, stated as cases |
| [Versioning](maintaining/versioning.md) | What the contract's and each build's version numbers assert |
| [Diagram Renderer](maintaining/diagram-renderer.md) | Draw the files one entry reads beside the bundles it writes, and re-render the example panels |
| [Output budget](maintaining/output-budget.md) | What each named budget bounds, and the bundled size of a measured closure |
| [Checks](../checks.md) | Each target the [`Makefile`](../Makefile) declares and what it asserts |
