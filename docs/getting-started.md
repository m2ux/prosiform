# Getting Started

Install `pf`, run it on three small files, and read what comes back.

## Install

`pf` needs Python 3.13 or later on Linux or macOS. Use the release page for the version you want, or open the [latest stable release](https://github.com/m2ux/prosiform/releases/latest). The Python wheel (`.whl`) works on Linux and macOS. When the release has a Debian package (`.deb`), it installs with apt on Debian 13 and Ubuntu 26.04.

Download the package you want and `SHA256SUMS.txt` from the same release into an empty folder. Open a terminal there. On Linux, use `sha256sum` to verify the package.

```bash
sha256sum --check --ignore-missing SHA256SUMS.txt
```

On macOS, check the wheel's manifest entry when it is the only downloaded package.

```bash
grep '\.whl$' SHA256SUMS.txt | shasum -a 256 -c
```

If both packages are in the folder on macOS, run `shasum -a 256 -c SHA256SUMS.txt` to verify both digests.

Install the package once the check succeeds and prints its filename followed by `OK`.

### Python wheel

Install the wheel in a fresh Python environment. On Debian and Ubuntu, install `python3-venv` with `sudo apt install python3-venv` before creating the environment.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install ./prosiform-*.whl
pf -v
```

### Debian package

Install the verified Debian package with apt.

```bash
sudo apt install ./prosiform_*.deb
pf -v
```

A working install prints one line naming the build, such as `pf 0.40.1 (prosiform-markdown)`.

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

Each file opens with a YAML block between two `---` lines, carrying `prosiform: {}`. That line is its [**declaration**](glossary.md#day-one-terms). [Sources](writing/sources.md#the-basics) describes which linked files a run carries.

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

Run `pf` with no arguments, then follow the guidance it prints. Follow the Review section next.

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

- **The first heading from the skill is `Review`.**
  It follows the [bundle opening](running/bundles.md#the-bundles-opening).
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
  G->>F: opens SKILL.bundle.md
  G->>P: requests the guide
  P-->>G: prints the guide
```

*Figure 1. From Three Source Files to One Bundle.*

- **Try a different output folder.**
  `pf -o out SKILL.md` writes this example into `out`. [Invocation](../invocation.md#options) lists the options.
- **If the run fails, see [Diagnostics](running/diagnostics.md).**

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

Give the review procedure a bundle of its own with the [dispatch mark](writing/operators.md#the-basics). The mark is U+21C9 RIGHTWARDS PAIRED ARROWS. Copy it from this page or type it with your editor's Unicode input. In `SKILL.md`, step 1 becomes:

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

- **The Review bundle holds the task.**
  The Procedure and Rules headings are in `procedure.bundle.md`.
- **The Procedure bundle matches a run of `pf procedure.md`.**
  Compare its opening with [Bundles](running/bundles.md#the-bundles-opening).

[Operators](writing/operators.md) lists every mark, and [Dispatch](writing/dispatch.md) states what a marked link changes.

## Next

[Concepts](concepts.md): how a run works, on one page.
