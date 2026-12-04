# Getting Started

Install `pf`, run it on three small files, and read what comes back.

## Install

`pf` needs Python 3.13 or later, on Linux or macOS. From the repository root:

```bash
pip install ./src
pf -v
```

A working install prints one line naming the build, such as `pf 0.39.0 (prosiform-markdown)`.

## A first bundle

A skill is a few Markdown files, and an ordinary Markdown [**link**](glossary.md#day-one-terms) from one to another, as in `[procedure](procedure.md)`, says the first needs the second.

`pf` follows those links and writes a [**bundle**](glossary.md#day-one-terms): one Markdown file holding a task and everything its links reach.

Each file `pf` reads is a [**source**](glossary.md#day-one-terms). This walk uses three, in one folder. `SKILL.md` states the task and links the procedure:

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

Each file opens with a YAML block between two `---` lines, carrying `prosiform: {}`. That line is the file's [**declaration**](glossary.md#day-one-terms), saying the file belongs in a bundle. `pf` follows a link only into a file that declares ([Sources](writing/sources.md)). The block's other lines mean nothing to `pf`.

Run `pf` from the folder holding the files, naming the file to start from, the run's [**entry**](glossary.md#day-one-terms):

```bash
pf SKILL.md
```

A run that succeeds prints nothing. It writes the [**run folder**](glossary.md#day-one-terms) beside the three files, named for the entry with `.bundles` added:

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

- **It opens on `§ Instructions`.**
  Every bundle does, and the line beneath is for the agent given the bundle. Run with no arguments, `pf` prints a [**guide**](glossary.md#the-act-and-the-artifact) written for that agent.
- **Each file arrives once, under its own title,** without its YAML block.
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

*Figure 1. The Agent Given the Bundle Opens No Other File.*

- **`-o` moves the output.**
  `pf -o out SKILL.md` writes the run folder into `out`, making it if absent. [Invocation](../invocation.md) lists every option.
- **A failed run writes nothing.**
  It prints what is wrong and where, and [Diagnostics](running/diagnostics.md) explains each message.

## One section link

The procedure links the whole of `rules.md`, though step 2 needs only the first rule. A heading and everything beneath it, up to the next heading of the same heading level or higher, is a [**section**](glossary.md#day-one-terms).

A link names a section by adding `#` and the heading to the file's path, written as a Markdown renderer links it: lower case, with a hyphen for each space. In `procedure.md`, step 2 becomes:

```markdown
2. Hold it to the [test rule](rules.md#tests).
```

Run `pf SKILL.md` again, and the run replaces the run folder. In the bundle, step 2 and the rules read:

```markdown
2. Hold it to the [test rule](#tests).
…
# Rules

### Tests

Every change carries a test that fails without it.
```

- **Only the section arrived.**
  No link names `Names`, so it is absent.
- **The file's title stays.**
  `Rules` names the file `Tests` came from, and `Tests` stands one heading level lower than written, as [Hierarchy](writing/hierarchy.md) states.
- **The link points at the section.**
  `rules.md#tests` became `#tests`, and [References](writing/references.md) states every rule for naming a section.

## One dispatch

A second agent can take one part of a skill and read nothing else. A mark on a link asks for that: open the link's text with `⇉` and a space. The mark is U+21C9 RIGHTWARDS PAIRED ARROWS: copy it from this page or a source, or type it with the editor's or system's Unicode input. In `SKILL.md`, step 1 becomes:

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

`SKILL.bundle.md` holds the task and stops at the link, which keeps its mark and points at the second file. Beneath its opening it reads:

```markdown
# Review

Review a change before it merges.

1. Follow the [⇉ procedure](procedure.bundle.md).
2. Report what you found.
```

- **The marked link carries nothing into the first bundle.**
- **What the link names is bundled on its own.**
  `procedure.bundle.md` is the bundle `pf procedure.md` writes: it opens on `§ Instructions`, then holds the procedure and the one rule it links, as above.
- **A second agent follows the second bundle.**
  The guide tells the first agent how to hand it on.

[Operators](writing/operators.md) lists every mark, and [Dispatch](writing/dispatch.md) states what a marked link changes.

## Next

[Concepts](concepts.md): how a run works, on one page.
