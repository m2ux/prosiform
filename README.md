# <img src="docs/images/prosiform-mark.svg" alt="" height="32"> Prosiform

[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Profile: prosiform-markdown](https://img.shields.io/badge/profile-prosiform--markdown-blue.svg)](https://github.com/m2ux/prosiform/blob/23aa0aed7a7aec42a3f1a3096d73dd6450e7c300/artifacts/planning/2026-10-17-prosiform-v1/design.md)
[![CommonMark](https://img.shields.io/badge/CommonMark-based-lightgrey.svg)](https://commonmark.org/)

A bundler for instruction sets written as linked Markdown. Give it a document or a section; it returns that content and the linked sources it reaches as validated bundles.

---
**[Documentation](docs/README.md)** • **[Concepts](docs/concepts.md)** • **[Invocation](invocation.md)** • **[Architecture](docs/internals/architecture.md)** • **[Glossary](docs/glossary.md)** • **[Fixtures](fixtures/README.md)** • **[Engineering](https://github.com/users/m2ux/projects/18/views/4)**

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

In this example, _SKILL.md_ points to _procedure.md_, which declares _prosiform_ metadata. An agent loading the skill follows the instruction to run `pf`, acquires the returned grammar guide and interprets the _↳_ to bundle the procedure (`pf procedure.md`) which includes it tips, shared rules etc.

![SKILL.md links to procedure.md. Both Rules links in Review point to the Rules heading, which contains a Tests subsection. Amber links point to deferred harness rules.](docs/images/run.svg)

## Installation

Download the wheel from [GitHub Releases](https://github.com/m2ux/prosiform/releases) and follow [Getting Started](docs/getting-started.md#install) to verify and install it.

## Usage

Normal usage is to instruct an agent to run `pf` from your SKILL.md. This provides the agent with the grammar and guide it needs to deploy (`pf <entry-point>.md`) and follow your bundle(s).

Use of [MarkSpec](https://github.com/m2ux/markspec) for managing Prosiform’s linked Markdown files is strongly recommended.
