# <img src="docs/images/prosiform-mark.svg" alt="" height="32"> Prosiform

[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Profile: prosiform-markdown](https://img.shields.io/badge/profile-prosiform--markdown-blue.svg)](docs/design.md)
[![CommonMark](https://img.shields.io/badge/CommonMark-based-lightgrey.svg)](https://commonmark.org/)

A context assembler for agent instructions written as linked Markdown. Links state what an agent reads now, what waits for a later step and what a sub-agent receives; `pf` publishes each selection as a validated bundle.

---
**[Getting Started](docs/getting-started.md)** • **[Adoption](adoption.md)** • **[Documentation](docs/README.md)** • **[Invocation](invocation.md)** • **[Glossary](docs/glossary.md)** • **[Fixtures](fixtures/README.md)** • **[Project](https://github.com/users/m2ux/projects/18/views/4)**

---

## 🎯 Overview

Agent skills, and other instructions an agent follows, are authored as collections of linked documents. Reaching the complete context for one operation means resolving that graph at read time. Prosiform moves that work into a deterministic bundling step, so resolving a link stops being part of the reasoning task.

Authors keep shared content in one canonical home and reuse it across skills. A mark on a link states when its target is read, and by which agent. Each bundle is one continuous document, with repeated content carried once and links pointing to the sections they name. Every bundle is validated before publication, and a run that fails publishes nothing.

### Why?

Leaving retrieval to the agent costs:

* **Missed prerequisites** — a link names a destination; it does not retrieve it
* **Unbounded reads** — an agent opening a linked file reads the whole doc where one section was needed
* **No completeness signal** — a prerequisite skipped and one never needed produce the same result
* **Duplicated rules** — shared context gets copied into each document rather than linked once
* **Lossy hand-offs** — an agent starting a sub-agent restates its instructions rather than passing them on

### Where It Fits

* **Pays off** — skills that dispatch sub-agents, run on more than one harness or profile, or put stages on cheaper models
* **Pays less** — one agent reading a few documents: bundling saves tokens there and changes little else
* **Evidence** — the [diagram-following eval](evals/diagram-following/README.md) records pass rate, tokens and cost per form, and [Adoption](adoption.md) weighs them

### What It Does

* **Resolves the link graph** — follows each [link](docs/writing/references.md) to a declaring source, down to one section, carries every region once, and at a `↳` link [places the section](docs/writing/composition.md) beneath the step that needs it
* **Selects literal data** — [structured keys](example/structured-keys/README.md) bring a YAML or JSON value into the bundle through an ordinary link or a `↳` placement
* **Bundles on demand** — a `¬` [mark](docs/writing/operators.md) leaves a link's target out until the agent runs `pf` on it
* **Leaves open choices to the agent** — where a link leaves a choice open, `pf` lists the alternatives, each with the line stating when it fits, and the agent [picks](docs/writing/choices.md#the-pick-token) one
* **Hands work to sub-agents** — `⇉` [dispatches](docs/writing/dispatch.md) a target as a bundle of its own, and a dispatch can carry a [brief](docs/writing/briefs.md) for the dispatching agent; a dispatched bundle can dispatch in turn, and a chain past the [depth limit](docs/writing/dispatch.md#depth-and-cycles) raises a warning
* **Names a model by capability** — a stage states the [level](docs/writing/models.md) its work needs, the entry maps each level to a model, and every dispatch of the stage carries the result
* **Varies one source tree** — [presets](docs/writing/presets.md), exclusive [choices](docs/writing/choices.md) and [substitution](docs/writing/substitution.md) yield a bundle per project, practice or trial, with no file copied
* **Follows diagrams** — a Mermaid node's [link](docs/writing/diagram-links.md) is followed as a prose link is, so a drawn workflow leads into its sections
* **Validates before it publishes** — each bundle is [held to a record](docs/internals/validation.md) of what produced it, and every refusal carries a [stable code](docs/running/diagnostics.md)
* **Records the run on request** — with `--ledger`, a [ledger](docs/running/ledger.md) hashes what was read and written, and `--verify` holds a published set to it
* **Binds every build to one contract** — the [design](docs/design.md) and a [fixture corpus](fixtures/README.md) state the behaviour in no implementation's terms

### How It Works

In this example, _SKILL.md_ tells the agent to run `pf` and links _procedure.md_ with `↳`. Bare `pf` prints the guide, which tells the agent to bundle that link and follow the result. `pf procedure.md` follows the procedure's links to its tips and shared rules, and writes one validated bundle. The harness rules are marked `¬`, so each stays out until the agent bundles the one it needs.

![SKILL.md links to procedure.md. Both Rules links in Review point to the Rules heading, which contains a Tests subsection. Amber links point to deferred harness rules.](docs/images/run.svg)

### Scope

* **Not a workflow engine** — it executes no procedure, enforces no transition and cannot make an agent obey a bundle; isolating a sub-agent's workspace and honouring the model a dispatch names fall to the harness
* **Explicit links only** — a prerequisite no link names is not inferred, and a link to a remote address, an image or a document declaring nothing is carried as written
* **Markdown for instructions** — source documents follow the `prosiform-markdown` profile, which [refuses](docs/writing/sources.md#what-is-refused) raw HTML
* **A shell for the agent** — an agent following a bundle runs `pf`, so its harness needs the command on its path

## Installation

`pf` runs on Linux and macOS with Python 3.13 or later. The Python build is pre-1.0; [Versioning](docs/maintaining/versioning.md) states what its version number asserts. Download the wheel or the Debian package from [GitHub Releases](https://github.com/m2ux/prosiform/releases) and follow [Getting Started](docs/getting-started.md#install) to verify and install it.

## Usage

Give each source a `prosiform: {}` declaration in its frontmatter, and link sources as ordinary Markdown. In your SKILL.md, tell the agent to run `pf` and give it one `↳` link to the entry. `pf` prints the guide the agent needs to bundle that link (`pf <entry-point>.md`) and follow what it reads.

Check a skill as you write it with `pf -c <entry-point>.md`, which validates and publishes nothing.

Reading and editing sources in [Prosiform Studio](https://github.com/m2ux/prosiform-studio) is strongly recommended: it follows the links in Mermaid diagrams and code spans that most renderers leave inert.
