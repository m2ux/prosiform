# <img src="docs/images/prosiform-mark.svg" alt="" height="32"> Prosiform

[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Profile: prosiform-markdown](https://img.shields.io/badge/profile-prosiform--markdown-blue.svg)](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md)
[![CommonMark](https://img.shields.io/badge/CommonMark-based-lightgrey.svg)](https://commonmark.org/)

A bundler for instruction sets written as linked Markdown. Give it a document or a section; it returns that content and the linked sources it reaches as validated bundles.

---
**[Getting Started](docs/getting-started.md)** • **[Concepts](docs/concepts.md)** • **[Invocation](invocation.md)** • **[Architecture](docs/internals/architecture.md)** • **[Glossary](docs/glossary.md)** • **[Fixtures](fixtures/README.md)** • **[Docs](docs/README.md)** • **[Engineering](https://github.com/users/m2ux/projects/18/views/4)** • **[Examples](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-10-22-work-planner-compact-diagram/work-planner-compact.review.md)** • **[Bundles](docs/running/bundles.md)**

---

## 🎯 Overview

Agent skills are authored as collections of linked documents. Reaching the complete context for one operation means resolving that graph at read time. Prosiform moves that work into a bundling step, so retrieval stops being part of the reasoning task.

Authors can maintain shared content in a canonical home and reuse it across skills. The agent receives the selected material in one continuous document, with repeated content carried once and links pointing to the relevant sections. Each bundle is validated before publication; invalid content produces an explicit failure. Completeness follows the links to declared sources.

### Why?

Leaving retrieval to the agent costs:

* **Missed prerequisites** — a link names a destination; it does not retrieve it
* **Unbounded reads** — linked content in a real skill spans to many documents when read whole
* **No completeness signal** — a prerequisite skipped and one never needed produce the same result
* **Duplicated rules** — shared context gets copied into each document rather than linked once

### How It Works

One run turns an entry file, typically linked from `SKILL.md`, into a [bundle set](docs/glossary.md#the-act-and-the-artifact): the entry's bundle, and one for each dispatched selection. [Getting Started](docs/getting-started.md) walks through a first run.

![A source tree and SKILL.md select Review Mode. Arrows trace its two Rules links to one Tests section. The bundle contains Work Planner, Review Mode and the test rules once, with every link pointing to its heading inside the bundle.](docs/images/run.svg)

## Installation

Requires Python 3.13+ on Linux or macOS. From the repository root:

```bash
pip install ./src
pf -v
```

## Usage

Run `pf` with no arguments for the agent guide.

Markdown sources declare `prosiform` in [YAML frontmatter](docs/writing/frontmatter.md).

A completed run writes a `.bundles` folder containing the entry Markdown bundle and any dispatched bundles, as [Bundles](docs/running/bundles.md) states.

[Concepts](docs/concepts.md) explains how a run works, on one page.
