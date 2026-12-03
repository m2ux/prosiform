# Bundles

What a run writes, where it writes it, and how the set reaches its reader.

## Why

One command can write more than one file. A bundle that dispatches work hands part of it to a sub-agent, and that part is a bundle of its own. So a run publishes a small set of files together, and a reader must see one run's whole set or none of it.

## Example

Three files show what a run does. `SKILL.md` links a procedure, and the procedure links the rules it is held to.

![A source tree and SKILL.md select Review Mode. Arrows trace its two Rules links to one Tests section. The bundle contains Work Planner, Review Mode and the test rules once, with every link pointing to its heading inside the bundle.](../images/run.svg)

*Figure 1. Three Files Are Read and One Bundle Is Written, Its Links Naming Headings Inside It.*

A run whose entry dispatches writes a second bundle. This run is a small skill: one mode that dispatches one protocol. Each panel's header is the file's path, so the bundle panels show the folder each one was written into.

![modes/review.md, rules.md and protocols/publish.md on the left. On the right, two panels titled modes_review.bundles/modes/review.bundle.md and modes_review.bundles/protocols/publish.bundle.md.](../images/dispatch.svg)

*Figure 2. The Run Folder Holds the Entry's Bundle and Its Dispatched Target's, Each Under Its Source's Directory.*

## The basics

- **A run writes a bundle set.**
  A [**bundle set**](../glossary.md#the-act-and-the-artifact) is one bundle for the entry, and one for each distinct selection the run's dispatches reach. [Dispatch](../writing/dispatch.md#what-a-dispatch-changes) states what makes two selections distinct.
- **The set stands in a run folder.**
  The [**run folder**](../glossary.md#day-one-terms) is a folder of the run's own, and it is what a reader is pointed at. It is named for the entry, with `.bundles` appended.
- **`-o DIR` says where the run folder goes.**
  The run folder is written into the output folder that `-o DIR` names. The working directory is the default.
- **A bundle sits where its source sits.**
  Inside the run folder a bundle keeps its source's directories, and its file name ends in `.bundle.md`.
- **Every bundle opens the same way.**
  A bundle opens on the heading `§ Instructions`, with one line beneath it that tells its reader to run `pf`.
- **The run folder is swapped in whole.**
  [**Publication**](../glossary.md#checking-and-delivery) writes the whole set beside the run folder's path and renames it into place. A reader sees one run's set or the one before it, never a mixture.
- **A run that fails leaves the folder as it was.**
  Every bundle is validated before any is written, as [Diagnostics](diagnostics.md#failure) states.

A run of `modes/plan-mode.md`, whose entry dispatches `modes/sync-mode.md`, writes one run folder holding both bundles.

```mermaid
flowchart TD
  Run["pf modes/plan-mode.md"] --> Folder["modes_plan-mode.bundles/"]
  Folder --> Entry["modes/plan-mode.bundle.md"]
  Folder --> Disp["modes/sync-mode.bundle.md"]
```

*Figure 3. One Run Folder Holds the Entry's Bundle and Each Dispatched Target's.*

## In depth

### The bundle's opening

Every bundle a run writes opens on the H1 heading `§ Instructions`. The entry's bundle and each dispatched bundle open alike, whatever they hold. The run writes the heading itself, and the heading answers to no source document.

One line stands beneath the heading, followed by one blank line. It is the [**run-pf line**](../glossary.md#the-act-and-the-artifact). It opens with an instruction whose wording the profile fixes:

```markdown
Run `pf`, then follow the guidance it prints.
```

The line then names the heading to follow next. It links the first heading the bundle carries beneath it, as `Follow [Guide](#guide) next.` A heading that opens with `⫽`, as a dispatch-set sub-section's does, is passed over.

A fixture whose entry uses no operator expects this bundle:

```markdown
# § Instructions

Run `pf`, then follow the guidance it prints. Follow [Guide](#guide) next.

# Guide

## Change

Plan the change as [the plan](#plan) states.

# Plan

1. Draft the change.
```

*From [a-bundle-using-neither-operator-opens-with-the-run-pf-line](../../fixtures/prosiform/a-bundle-using-neither-operator-opens-with-the-run-pf-line).*

The expected bundle opens on `§ Instructions`. The line beneath it names `Guide`, the entry's title, as the heading to follow next. The two source documents follow, each under its own H1.

Everything a bundle carries sits beneath the line:

- **Content above a title.**
  An entry whose content precedes its title keeps that content, in its own order, between the line and the title. The [content-above-its-title fixture](../../fixtures/prosiform/an-entry-opening-on-content-above-its-title-opens-with-the-run-pf-line) holds a build to it.
- **A file heading.**
  A bundle of one section opens its content on a file heading, and the line names that heading. The [file-heading fixture](../../fixtures/prosiform/a-bundle-opening-on-a-file-heading-opens-with-the-run-pf-line) holds a build to it.

A bundle states no rule for following it. `pf` with no arguments prints the [**guide**](../glossary.md#the-act-and-the-artifact), which holds those rules, as [Invocation](../../invocation.md#guide) states. A bundle carries no protocol paragraph and no section that restates the guide. The line comes first, so its reader holds the guide before it meets a `↳` line, a `⇉` link or a dispatch-set sub-section.

### Derived names

A bundle follows its source's path relative to the working directory. Inside the run folder, its parent directories mirror the source directories, and its basename takes the `.bundle.md` suffix. A section adds `__` and the fragment before that suffix. A source path segment of `..` becomes a literal `%2E%2E` directory inside the run folder.

| Selection, from the working directory | Bundle, inside the run folder |
| --- | --- |
| `modes/plan-mode.md` | `modes/plan-mode.bundle.md` |
| `shared/rules.md#every-rule` | `shared/rules__every-rule.bundle.md` |
| `../library/rules.md#run` | `%2E%2E/library/rules__run.bundle.md` |
| `entry.md`, selecting `codex` and `production` | `entry-codex+production.bundle.md` |

The second row is the [working-directory naming fixture](../../fixtures/dispatch/a-dispatched-bundle-named-from-the-working-directory), and the fourth is the [codex-production fixture](../../fixtures/run-substitution-scope/codex-production).

A selection carries the effective named presets its destination declares. Those names qualify the bundle's file name:

- **The qualifier.**
  A nonempty set appends `-` and the distinct matched names. The names keep their declaration spelling, are sorted by Unicode code point and are joined with `+`.
- **Encoding.**
  Each name is UTF-8 percent-encoded except ASCII letters, digits, `-`, `.`, `_` and `~`. So a literal plus or slash within a name cannot become a separator.
- **What changes nothing.**
  Unknown names, tag order, case and repetition do not change that effective set. An empty set adds no qualifier.

The run folder uses its entry's derived name, with path separators written as `_` and `.bundles` appended. A run of `modes/plan-mode.md` therefore writes `modes_plan-mode.bundles`.

A dispatched bundle's name describes its own selection, and the entry's presets belong to the run folder and the entry's bundle alone. The codex-production fixture publishes `child.bundle.md` beside `entry-codex+production.bundle.md`, in the run folder `entry-codex+production.bundles`. [Shared profile binding](../writing/substitution.md#shared-profile-binding) walks through that run.

A link between bundles is the relative path from the bundle that writes the link, and it URL-encodes the resulting file name. The working-directory naming fixture publishes `my rules__run.bundle.md` and links it as `../shared/my%20rules__run.bundle.md`.

Two distinct selections that derive one output path are refused before publication. So are a file that would occupy another bundle's parent directory, and a path component longer than the output filesystem's name limit.

### Publication

A run publishes once every bundle is validated. Publication takes four steps in order:

1. The run writes the whole set into a fresh folder beside the run folder's path.
2. An earlier set standing at that path is renamed aside.
3. The fresh folder is renamed onto the run folder's path.
4. The earlier set is removed.

A reader therefore sees one run's set or the one before it, never a mixture.

```mermaid
flowchart LR
  Write["write the set into<br/>a fresh folder beside"] --> Swap["rename it onto<br/>the run folder's path"]
  Swap --> Drop["remove the earlier set<br/>once the new one stands"]
  Swap -. "refused part-way" .-> Keep["the earlier set stands;<br/>the run fails and names it"]
  Drop -. "refused" .-> Warn["published, with<br/>W_EARLIER_SET_RETAINED"]
```

*Figure 4. The Swap in Order, and What Each Refusal Leaves Behind.*

The swap touches the run folder's path and nothing else:

- **The rest of the output folder.**
  Nothing else in the output folder is touched, not even an author's folder named like the entry.
- **A symbolic link at the run folder's path.**
  The link is replaced as the link it is, and whatever it names is left as it was.
- **Anything else at that path.**
  A regular file standing there is material no run wrote. The run refuses it, under `-c` as without it, and leaves it where it stands.
- **A failure part-way.**
  A failure before the fresh folder stands removes that folder and leaves the output folder as it was. Where the earlier set cannot be renamed back, the failure names the path it was moved aside to.
- **An earlier set that cannot be removed.**
  The run stays published and warns, naming the path that holds the earlier set.
- **A ledger.**
  A run given `--ledger` writes its ledger and digest into the fresh folder with the bundles. The folder that stands holds all of them or the run publishes nothing, as [Ledger](ledger.md) states.

### The output folder

`-o DIR` names the folder the run folder is written into. The working directory is the default.

- **An absent folder is made.**
  The run makes the output folder, with any absent parents. An output folder the run cannot make is refused.
- **Standard output is no folder.**
  `-o -` is refused, because standard output carries no bundle, as [Invocation](../../invocation.md#output) states.
- **A run never writes over its input.**
  A run folder holding any source the run reads is refused.
- **A check run holds the same checks.**
  `-c` runs every check publication holds and writes no bundle. Those checks are the output budget, the names, and what stands at the run folder's path. A check run makes an absent output folder as a publishing run does.

### Delivery

Publication is not [**delivery**](../glossary.md#checking-and-delivery). A bundle written to disk has been validated. Whether a caller's transport carried every byte to an agent is a separate fact, and the caller checks it.

An agent-facing wrapper therefore:

- checks the process exit status, not the presence of Markdown
- verifies the complete output, and refuses one larger than its transport, never truncating it
- never substitutes a summary, a partial document or a list of links for oversized output

The bundle itself carries no commentary. Completion counts, warnings and diagnostics belong to the caller's structured result, never to per-section envelopes inside the bundle.

## What is refused

The last row is a warning: the run publishes and exits `0`.

| Situation | Code | What to change |
| --- | --- | --- |
| Two selections deriving one output path, as `a/b.md` and `a/b.markdown` both derive `a/b.bundle.md` | `E_PUBLICATION_FAILED` | Rename one of the two sources so their derived names differ. |
| A bundle path that another bundle needs as a directory | `E_PUBLICATION_FAILED` | Rename one of the two sources. |
| A run folder or bundle name longer than the output filesystem allows | `E_PUBLICATION_FAILED` | Shorten the source's path so its derived name fits. |
| A regular file, or anything else that is neither a folder nor a symbolic link, at the run folder's path | `E_PUBLICATION_FAILED` | Remove or rename what stands there, or name another output folder. |
| An output folder the run cannot make | `E_PUBLICATION_FAILED` | Name a folder the run can create, or one already there. |
| An output path that refuses the write | `E_PUBLICATION_FAILED` | Name a folder the run can write. |
| `-o -` | `E_INVALID_USAGE` | Name a folder, or leave `-o` out. |
| A run folder holding a source the run reads | `E_INVALID_USAGE` | Name an output folder that holds no source. |
| An earlier set that cannot be removed once the fresh folder stands | `W_EARLIER_SET_RETAINED` | Remove the path the warning names. |

## Contract

The design states these rules in four places:

- [Automatic output names](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#automatic-output-names): the selection, the preset qualifier and the run folder's name.
- *Publication* under [Validation and failure contract](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#validation-and-failure-contract): the swap and what each refusal leaves behind.
- *The instruction heading* and *The run-pf line* under [Link classification and resource handling](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#link-classification-and-resource-handling): the bundle's opening.
- [Agent delivery contract](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#agent-delivery-contract): what a wrapper checks.

These fixtures hold a build to them:

- **The opening.**
  [a-bundle-using-neither-operator-opens-with-the-run-pf-line](../../fixtures/prosiform/a-bundle-using-neither-operator-opens-with-the-run-pf-line), [an-entry-opening-on-content-above-its-title-opens-with-the-run-pf-line](../../fixtures/prosiform/an-entry-opening-on-content-above-its-title-opens-with-the-run-pf-line), [a-bundle-opening-on-a-file-heading-opens-with-the-run-pf-line](../../fixtures/prosiform/a-bundle-opening-on-a-file-heading-opens-with-the-run-pf-line) and [a-bundle-using-both-operators-carries-no-protocol](../../fixtures/prosiform/a-bundle-using-both-operators-carries-no-protocol).
- **Names.**
  [a-dispatched-bundle-named-from-the-working-directory](../../fixtures/dispatch/a-dispatched-bundle-named-from-the-working-directory), [codex-production](../../fixtures/run-substitution-scope/codex-production) and [a-bundle-path-cannot-also-be-a-directory](../../fixtures/publication/a-bundle-path-cannot-also-be-a-directory).
- **The swap.**
  [a-successful-run-writes-only-the-bundle](../../fixtures/publication/a-successful-run-writes-only-the-bundle), [a-failing-run-publishes-no-bundle](../../fixtures/publication/a-failing-run-publishes-no-bundle), [a-file-at-the-run-folder-s-path-is-refused](../../fixtures/publication/a-file-at-the-run-folder-s-path-is-refused), [an-earlier-set-the-run-cannot-remove-warns](../../fixtures/publication/an-earlier-set-the-run-cannot-remove-warns) and [an-author-folder-named-like-the-entry-is-left-untouched](../../fixtures/cli/an-author-folder-named-like-the-entry-is-left-untouched).
- **The output folder.**
  [a-bundle-written-into-the-folder-o-names](../../fixtures/cli/a-bundle-written-into-the-folder-o-names), [an-output-folder-that-does-not-exist-is-made](../../fixtures/publication/an-output-folder-that-does-not-exist-is-made), [an-output-folder-that-cannot-be-made-fails](../../fixtures/publication/an-output-folder-that-cannot-be-made-fails), [standard-output-named-as-the-output-folder](../../fixtures/cli/standard-output-named-as-the-output-folder), [run-folder-holding-a-dependency-source](../../fixtures/cli/run-folder-holding-a-dependency-source) and [a-check-run-into-a-folder-that-does-not-exist-makes-it](../../fixtures/publication/a-check-run-into-a-folder-that-does-not-exist-makes-it).

## Next

[Ledger](ledger.md) states the record a run can publish beside its bundles.
