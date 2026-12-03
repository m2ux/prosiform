# Getting Started

Install `pf`, run it on three small files, and read what comes back.

## Install

`pf` needs Python 3.13 or later, on Linux or macOS. From the repository root:

```bash
pip install ./src
pf -v
```

`pf -v` prints one line naming the build, such as `pf 0.39.0 (prosiform-markdown)`. That line means the install worked.

## A first bundle

A skill is a few Markdown files, and a [**link**](glossary.md#day-one-terms) from one to another says the first needs the second. The link is ordinary Markdown, as in `[procedure](procedure.md)`.

`pf` follows those links and writes a [**bundle**](glossary.md#day-one-terms): one Markdown file holding a task and everything its links reach. An agent given the bundle opens no other file.

Each file `pf` reads is a [**source**](glossary.md#day-one-terms). This walk uses three, side by side in one folder. `SKILL.md` states the task and links the procedure:

```markdown
---
name: review
description: Review a change before it merges.
prosiform: {}
---

# Review

Review a change before it merges.

1. Follow the [procedure](procedure.md).
2. Report what you found.
```

`procedure.md` states the steps and links the rules:

```markdown
---
prosiform: {}
---

# Procedure

1. Read the change from top to bottom.
2. Hold it to the [rules](rules.md).
3. List each rule it breaks.
```

`rules.md` holds two rules, each under its own heading:

```markdown
---
prosiform: {}
---

# Rules

## Tests

Every change carries a test that fails without it.

## Names

A name says what the thing is, not how it is built.
```

Each file opens with a YAML block between two `---` lines, and the block carries `prosiform: {}`. That line is the file's [**declaration**](glossary.md#day-one-terms): it says the file belongs in a bundle. `pf` follows a link only into a file that declares, and [Sources](writing/sources.md) states what happens to any other link. The block's other lines are the skill's own and mean nothing to `pf`.

Run `pf` from the folder holding the files, and name the file to start from. That file is the run's [**entry**](glossary.md#day-one-terms):

```bash
pf SKILL.md
```

This run prints nothing: it succeeded. It writes one folder beside the three files, the [**run folder**](glossary.md#day-one-terms), named for the entry with `.bundles` added:

```bash
ls -R
```

```text
.:
SKILL.bundles
SKILL.md
procedure.md
rules.md

./SKILL.bundles:
SKILL.bundle.md
```

`SKILL.bundles/SKILL.bundle.md` is the bundle:

```markdown
# § Instructions

Run `pf`, then follow the guidance it prints. Follow [Review](#review) next.

# Review

Review a change before it merges.

1. Follow the [procedure](#procedure).
2. Report what you found.

# Procedure

1. Read the change from top to bottom.
2. Hold it to the [rules](#rules).
3. List each rule it breaks.

# Rules

## Tests

Every change carries a test that fails without it.

## Names

A name says what the thing is, not how it is built.
```

Read it against the three files:

- **It opens on `§ Instructions`.**
  Every bundle does. The line beneath is for the agent given the bundle. Run with no arguments, `pf` prints a [**guide**](glossary.md#the-act-and-the-artifact) written for the agent that follows a bundle.
- **Each file arrives once, under its own title.**
  The YAML blocks are gone, and the three files read as one document.
- **Each link points inside the bundle.**
  `procedure.md` became `#procedure`, and `rules.md` became `#rules`.

```mermaid
sequenceDiagram
  participant A as author
  participant P as pf
  participant F as run folder
  participant G as agent
  A->>P: runs pf SKILL.md, naming the entry
  P->>P: follows the links from SKILL.md to the other two sources
  P->>F: writes SKILL.bundle.md
  G->>F: reads the bundle and opens no other file
  G->>P: runs pf with no arguments
  P-->>G: prints the guide
```

*Figure 1. One Run Writes One Bundle, and the Agent Given It Opens No Other File.*

Two more facts help before the next step:

- **`-o` moves the output.**
  `pf -o out SKILL.md` writes the run folder into `out`, and makes `out` if it is absent. [Invocation](../invocation.md) lists every option.
- **A failed run writes nothing.**
  A run that cannot finish prints what is wrong and where. [Diagnostics](running/diagnostics.md) explains each message.

## One section link

The procedure links the whole of `rules.md`, so both rules arrive, and step 2 needs only the first. A heading and everything beneath it, up to the next heading of the same heading level or higher, is a [**section**](glossary.md#day-one-terms).

A link names a section by adding `#` and the heading to the file's path. Write the heading as a Markdown renderer links it: lower case, with a hyphen for each space. In `procedure.md`, step 2 becomes:

```markdown
2. Hold it to the [test rule](rules.md#tests).
```

Run the same command again:

```bash
pf SKILL.md
```

The run replaces the run folder. The bundle opens as before, and from the procedure on it reads:

```markdown
# Procedure

1. Read the change from top to bottom.
2. Hold it to the [test rule](#tests).
3. List each rule it breaks.

# Rules

### Tests

Every change carries a test that fails without it.
```

- **Only the section arrived.**
  `Names` and its rule are absent, because no link names them.
- **The file's title stays.**
  `Rules` stands above the section, so a reader sees which file `Tests` came from. `Tests` stands one heading level lower than its author wrote it, and [Hierarchy](writing/hierarchy.md) states why.
- **The link points at the section.**
  `rules.md#tests` became `#tests`.

[References](writing/references.md) states every rule for naming a section.

## One dispatch

A long skill is easier to follow when a second agent takes one part of it and reads nothing else. A mark on a link asks for that: open the link's text with `⇉` and a space. In `SKILL.md`, step 1 becomes:

```markdown
1. Follow the [⇉ procedure](procedure.md).
```

Run `pf` again, then list the run folder:

```bash
pf SKILL.md
ls SKILL.bundles
```

```text
SKILL.bundle.md
procedure.bundle.md
```

The run wrote two bundles. `SKILL.bundle.md` holds the task and stops at the link, which keeps its mark and points at the second file:

```markdown
# § Instructions

Run `pf`, then follow the guidance it prints. Follow [Review](#review) next.

# Review

Review a change before it merges.

1. Follow the [⇉ procedure](procedure.bundle.md).
2. Report what you found.
```

`procedure.bundle.md` holds the procedure and the one rule it links:

```markdown
# § Instructions

Run `pf`, then follow the guidance it prints. Follow [Procedure](#procedure) next.

# Procedure

1. Read the change from top to bottom.
2. Hold it to the [test rule](#tests).
3. List each rule it breaks.

# Rules

### Tests

Every change carries a test that fails without it.
```

- **The marked link carries nothing into the first bundle.**
  The procedure and its rule are absent from `SKILL.bundle.md`.
- **What the link names is bundled on its own.**
  `procedure.bundle.md` is the bundle `pf procedure.md` writes. It opens on `§ Instructions` and holds everything its own links reach.
- **A second agent follows the second bundle.**
  The guide tells the first agent how to hand it on, so the skill's own text need not.

[Operators](writing/operators.md) lists every mark, and [Dispatch](writing/dispatch.md) states what a marked link changes.

## Next

[Concepts](concepts.md) explains how a run works, on one page.
