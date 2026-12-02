## Overview

Restructure the documentation under `docs/` so a skill author meets each concept in order, in plain language, with every rule stated on one page. The pages are written in the contract's order and density, so a newcomer finds no way in, one rule is told in several places, and several statements have drifted from the build.

Target: `main`

## Problem

- **A newcomer has no way in.**
  The [README's walkthrough sentence](https://github.com/m2ux/prosiform/blob/cc91bb167a498819309cd7e76b2630c73b7af7c3/README.md#L31) breaks off, no page walks a first run, and the [docs index](https://github.com/m2ux/prosiform/blob/cc91bb167a498819309cd7e76b2630c73b7af7c3/docs/README.md#L11) opens on the contract.
- **Pages follow the run, not the reader.**
  The index orders pages by pipeline stage, so an author meets closure and consolidation before learning what to write.
- **Terms arrive before they are explained.**
  The [frontmatter section](https://github.com/m2ux/prosiform/blob/cc91bb167a498819309cd7e76b2630c73b7af7c3/docs/sources.md#L46-L74) uses preset, `subst`, choice, stub, brief and level ahead of the pages introducing links. The glossary's 70 terms mark no starter set.
- **Prose is too dense to scan.** Across 17 pages and 32,160 words:
  - 21 paragraphs exceed 120 words and 53 sentences exceed 40;
  - the [guide summary](https://github.com/m2ux/prosiform/blob/cc91bb167a498819309cd7e76b2630c73b7af7c3/invocation.md#L14) is one sentence of 379 words;
  - 102 diagnostic codes stand in running prose beside the rules they refuse.
- **Pages are unevenly sized.**
  Dispatch holds 3,449 words and Selection 2,936, four topics each, while Destinations holds 848.
- **One rule is stated on several pages.**
  Operator combinations stand on four pages, the guide on three, link-title preset grammar on three and budgets on four.
- **Glossary entries restate rules.**
  Seven entries exceed 60 words, and [the guide's](https://github.com/m2ux/prosiform/blob/cc91bb167a498819309cd7e76b2630c73b7af7c3/docs/glossary.md#L16) holds 236.
- **The agent's guide is retold for readers it is not written for.**
  Invocation, Dispatch and the glossary each paraphrase the text `pf` prints for an agent, and no page states the link marks for an author.
- **Eight terms the pages rely on have no glossary row.**
  Brief, operator, declaration, file heading, local choice group, run-pf line, bundle set and link entry.
- **The contract is pinned at two revisions.**
  Six links cite `25b9048` and nine cite `d7e8924`.
- **The hardest ideas have no diagram.**
  All 27 Mermaid figures are flowcharts, and none shows preset layering, choice resolution, substitution lookup, a deferral across two runs or the dispatch hand-over.
- **Statements have drifted from the build.** Among seven:
  - a bundle opens on a `§ Instructions` heading, while [Dispatch](https://github.com/m2ux/prosiform/blob/cc91bb167a498819309cd7e76b2630c73b7af7c3/docs/dispatch.md#L176) states the run-pf line is its first bytes;
  - `pf --out` in [Sources](https://github.com/m2ux/prosiform/blob/cc91bb167a498819309cd7e76b2630c73b7af7c3/docs/sources.md#L92) and [Bundles](https://github.com/m2ux/prosiform/blob/cc91bb167a498819309cd7e76b2630c73b7af7c3/docs/bundles.md#L47) names no option;
  - [Dispatch](https://github.com/m2ux/prosiform/blob/cc91bb167a498819309cd7e76b2630c73b7af7c3/docs/dispatch.md#L155-L156) shows flat bundle names where a run writes nested folders;
  - the [glossary](https://github.com/m2ux/prosiform/blob/cc91bb167a498819309cd7e76b2630c73b7af7c3/docs/glossary.md#L51) refuses an authored heading equal to a dispatch-set heading, and [Dispatch](https://github.com/m2ux/prosiform/blob/cc91bb167a498819309cd7e76b2630c73b7af7c3/docs/dispatch.md#L199) admits one;
  - the [glossary](https://github.com/m2ux/prosiform/blob/cc91bb167a498819309cd7e76b2630c73b7af7c3/docs/glossary.md#L25) and [Hierarchy](https://github.com/m2ux/prosiform/blob/cc91bb167a498819309cd7e76b2630c73b7af7c3/docs/hierarchy.md#L81) disagree on what carries a preamble.

## Proposal

- **Skill authors are the first reader.**
  The index gives authors, operators and implementers a reading path each, and every page ends on a link to the next page of its path.
- **Concepts arrive in six rungs.**
  Start, Concepts, Writing Basics, Writing Advanced, Running and Internals. A page uses only terms an earlier rung introduced.
- **Pages sit in folders named for the reader's task.**
  `docs/` holds the index, getting started, concepts and the glossary. `writing/`, `running/`, `internals/` and `maintaining/` hold the rest.
- **Long pages split by topic.** Seventeen pages become 27:
  - getting started and concepts are new;
  - operators, presets, choices, substitution, briefs, models, diagram links, frontmatter, ledger and diagnostics each take a page.
- **A page keeps its contract term as its title, above a plain subtitle.**
  Page names, diagnostics and the glossary stay one vocabulary.
- **Every guide page follows one template.**
  Why, an example, the basics, a diagram, the detail, a table of what is refused, the contract's rules and fixtures, then the next page.
- **A rule has one owning page.**
  Every other page names the rule in one sentence and links its owner. A glossary entry holds at most two sentences and links its owner.
- **The guide stays the build's own text.**
  The docs say what `pf` prints for an agent and retell none of it. The operators page states the link marks for an author.
- **The glossary gains the eight terms it lacks.**
  The design's text carries each, so `make vocabulary` admits its row.
- **Diagrams carry what prose carries worst.**
  Eight are added, sequence diagrams among them for the flows between agents, and three restating a list go. Each shows one idea in at most nine nodes.
- **An overloaded word is always qualified.**
  A layout group and a choice group, a heading level and a capability level, are named in full wherever they stand.
- **`AGENTS.md` states the writing rules and `make prose` holds the countable ones.**
  The check holds the sentence and paragraph caps, one contract revision across every page, and each page's reachability from the index.
- **The restructure merges after the preset-imports change.**
  Its branch takes `main` in once that change lands and re-homes its documentation lines on the new pages.

## Acceptance Criteria

- [ ] **AC1.** Each page the planning record's page map lists stands at the path the map gives it, verified by listing the tracked files under `docs/`.
- [ ] **AC2.** Every link in every document the repository owns resolves, verified by `make links`.
- [ ] **AC3.** Every page under `docs/` is reachable by links from `docs/README.md`, verified by `make prose`.
- [ ] **AC4.** No sentence of prose under `docs/` or in `invocation.md` exceeds 40 words, verified by `make prose`.
- [ ] **AC5.** No paragraph of prose under `docs/` or in `invocation.md` exceeds 120 words, verified by `make prose`.
- [ ] **AC6.** Every link to the contract design names one revision, verified by `make prose`.
- [ ] **AC7.** Each glossary definition holds at most two sentences, verified by `make prose`.
- [ ] **AC8.** Each rule the planning record's owner table lists is stated on its owning page alone, verified by a search for that rule's stated marker across `docs/` and `invocation.md`.
- [ ] **AC9.** Each drifted statement the planning record lists agrees with the build, verified against the corpus fixture the record cites beside it.
- [ ] **AC10.** A fresh agent given `docs/README.md` bundles a three-file skill carrying one dispatch after opening pages of the first three rungs alone, verified by the walk the planning record holds.
- [ ] **AC11.** `AGENTS.md` states the page template, the writing limits and the owner rule, verified by reading its Documentation section.
- [ ] **AC12.** Every check the repository declares passes on the restructured tree, verified by `make check`.
- [ ] **AC13.** The glossary defines brief, operator, declaration, file heading, local choice group, run-pf line, bundle set and link entry, verified by reading its rows.
- [ ] **AC14.** No page under `docs/` and no section of `invocation.md` restates a rule of the guide `pf` prints, verified by a search for the guide's sentences across both.

## References

- **R1.** [Proposed structure](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-12-02-927-f47-documentation-structure/structure.md) — The reading rungs, page map, page template, owner table, diagram list, drifted statements and baseline measurements.
