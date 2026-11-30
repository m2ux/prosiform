# <img src="docs/images/prosiform-mark.svg" alt="" height="32"> Prosiform

[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Profile: prosiform-markdown](https://img.shields.io/badge/profile-prosiform--markdown-blue.svg)](https://github.com/m2ux/prosiform/blob/aaf5317a5014739da27617ee4e9775f9bcba3a16/artifacts/planning/2026-10-17-prosiform-v1/design.md)
[![CommonMark](https://img.shields.io/badge/CommonMark-based-lightgrey.svg)](https://commonmark.org/)

A bundler for instruction sets written as linked Markdown. Give it a document or a section; it returns that content and the linked sources it reaches as validated bundles.

---
**[Invocation](invocation.md)** • **[Architecture](docs/architecture.md)** • **[Glossary](docs/glossary.md)** • **[Fixtures](fixtures/README.md)** • **[Docs](docs/README.md)** • **[Engineering](https://github.com/users/m2ux/projects/18/views/4)** • **[Examples](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-10-22-work-planner-compact-diagram/work-planner-compact.review.md)**

---

## 🎯 Overview

Agent skills are authored as collections of linked documents. Reaching the complete context for one operation means resolving that graph at read time. Prosiform moves that work into a bundling step, so retrieval stops being part of the reasoning task.

Authors can maintain shared content in a canonical home and reuse it across skills. The agent receives the selected material in one continuous document, with repeated content included once and links pointing to the relevant sections. Each bundle is validated before publication; invalid content produces an explicit failure. Completeness follows the links to declared sources.

### Why?

Leaving retrieval to the agent costs:

* **Missed prerequisites** — a link names a destination; it does not retrieve it
* **Unbounded reads** — linked content in a real skill spans to many documents when read whole
* **No completeness signal** — a prerequisite skipped and one never needed produce the same result
* **Duplicated rules** — shared context gets copied into each document rather than linked once

### How It Works

One run turns `SKILL.md` and its linked procedure and rules into one bundle. [Bundles](docs/bundles.md) walks through the example.

![A source tree and SKILL.md select Review Mode. Arrows trace its two Rules links to one Tests section. The bundle contains Work Planner, Review Mode and the test rules once, with every link pointing to its heading inside the bundle.](docs/images/run.svg)

## Installation

Requires Python 3.13+ on Linux or macOS. From the repository root:

```bash
pip install ./src
pf -v
```

### Substitution Metadata

Prosiform 0.39.0 uses `subst: {scope: run, pairs: [...]}`; document scope may omit `scope`. List-shaped `subst` is refused. A preset's `imports` list, each entry as `{path: shared/settings.md, preset: strict}`, flattens another preset's `levels` and `subst` pairs into it, as [Invocation](invocation.md#conversion-metadata) states. [Sources](docs/sources.md#frontmatter) owns the grammar. Use a pinned source revision and locked build when reproducing the [shared-profile example](docs/selection.md#shared-profile-binding).

## Usage

Sources declare `prosiform` in [YAML frontmatter](docs/sources.md#frontmatter). Run `pf` with no arguments for the agent guide. Each run writes a `.bundles` folder containing the entry's bundle and any dispatched bundles; [Invocation](invocation.md) covers options and output names.
