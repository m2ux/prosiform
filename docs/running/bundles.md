# Bundles

What a run writes, where it writes it, and how the set reaches its reader.

## Why

A run whose entry dispatches writes more than one bundle, and a reader must see one run's whole set or none of it.

## Example

![A source tree and SKILL.md select Review Mode. Arrows trace its two Rules links to one Tests section. The bundle contains Work Planner, Review Mode and the test rules once, with every link pointing to its heading inside the bundle.](../images/run.svg)

*Figure 1. Three Files Are Read and One Bundle Is Written, Its Links Naming Headings Inside It.*

A run whose entry dispatches writes a second bundle, and each panel's header is its file's path.

![modes/review.md, rules.md and protocols/publish.md on the left. On the right, two panels titled modes_review.bundles/modes/review.bundle.md and modes_review.bundles/protocols/publish.bundle.md.](../images/dispatch.svg)

*Figure 2. The Run Folder Holds the Entry's Bundle and Its Dispatched Target's, Each Under Its Source's Directory.*

## The basics

- **A run writes a bundle set.**
  A [**bundle set**](../glossary.md#the-act-and-the-artifact) is one bundle for the entry, and one for each selection its dispatches reach that [Dispatch](../writing/dispatch.md#what-a-dispatch-changes) holds distinct.
- **The set stands in a run folder.**
  The [**run folder**](../glossary.md#day-one-terms) is named for the entry, and each bundle keeps its source's directories inside it.
- **Every bundle opens the same way.**
  The heading `§ Instructions` comes first, then one line telling its reader to run `pf`.
- **The run folder is swapped in whole.**
  [**Publication**](../glossary.md#checking-and-delivery) puts the whole set in place at once, so a reader sees one run's set or the one before it, never a mixture.
- **A failing run leaves the folder as it was.**
  Every bundle is validated before any is written, as [Diagnostics](diagnostics.md#failure) states.

A run of `modes/plan-mode.md`, which dispatches `modes/sync-mode.md`, writes both bundles:

```mermaid
flowchart TD
  Run["pf modes/plan-mode.md"] --> Folder["modes_plan-mode.bundles/"]
  Folder --> Entry["modes/plan-mode.bundle.md"]
  Folder --> Disp["modes/sync-mode.bundle.md"]
```

*Figure 3. One Run Folder Holds the Entry's Bundle and Each Dispatched Target's.*

## In depth

### The bundle's opening

The entry's bundle and each dispatched bundle open alike, on the H1 heading `§ Instructions`. The run writes it, and it answers to no source document.

The [**run-pf line**](../glossary.md#the-act-and-the-artifact) stands beneath the heading, followed by one blank line. It opens with an instruction whose wording the profile fixes, then links the first heading the bundle carries beneath it. A heading opening with `⫽`, as a dispatch-set sub-section's does, is passed over.

```markdown
# § Instructions

Run `pf`, then follow the guidance it prints. Follow [Guide](#guide) next.

# Guide

## Change

Plan the change as [the plan](#plan) states.

# Plan

1. Draft the change.
```

*From [a-bundle-using-neither-operator-opens-with-the-run-pf-line](../../fixtures/prosiform/a-bundle-using-neither-operator-opens-with-the-run-pf-line), whose line names `Guide`, the entry's title.*

- **Content above a title.**
  An entry keeps content that precedes its title, in its own order, between the line and the title.
- **A file heading.**
  A bundle of one section opens its content on a file heading, and the line names it.

A bundle carries no protocol paragraph and no section restating the [**guide**](../glossary.md#the-act-and-the-artifact), which `pf` with no arguments prints, as [Invocation](../../invocation.md#guide) states. The line comes first, so its reader holds the guide before meeting a `↳` line, a `⇉` link or a dispatch-set sub-section.

### Derived names

A bundle follows its source's path relative to the working directory. Inside the run folder, its parent directories mirror the source directories, and its basename takes the `.bundle.md` suffix. A section adds `__` and the fragment before that suffix. A source path segment of `..` becomes a literal `%2E%2E` directory.

| Selection, from the working directory | Bundle, inside the run folder |
| --- | --- |
| `modes/plan-mode.md` | `modes/plan-mode.bundle.md` |
| `shared/rules.md#every-rule` | `shared/rules__every-rule.bundle.md` |
| `../library/rules.md#run` | `%2E%2E/library/rules__run.bundle.md` |
| `entry.md`, selecting `codex` and `production` | `entry-codex+production.bundle.md` |

A selection carries the effective named presets its destination declares. Those names qualify the bundle's file name:

- **The qualifier.**
  A nonempty set appends `-` and the distinct matched names, in their declaration spelling, sorted by Unicode code point and joined with `+`. An empty set adds no qualifier.
- **Encoding.**
  Each name is UTF-8 percent-encoded except ASCII letters, digits, `-`, `.`, `_` and `~`, so a plus or slash within a name is no separator.
- **What changes nothing.**
  Unknown names, tag order, case and repetition do not change that effective set.

The run folder uses its entry's derived name, with path separators written as `_` and `.bundles` appended: `modes/plan-mode.md` gives `modes_plan-mode.bundles`.

A dispatched bundle's name describes its own selection, and the entry's presets qualify the run folder and the entry's bundle alone. The codex-production fixture publishes `child.bundle.md` beside `entry-codex+production.bundle.md` in `entry-codex+production.bundles`, as [Shared profile binding](../writing/substitution.md#shared-profile-binding) walks through.

A link between bundles is the relative path from the bundle writing it, with the file name URL-encoded. The working-directory naming fixture links `my rules__run.bundle.md` as `../shared/my%20rules__run.bundle.md`.

A name that collides with another, or that the output filesystem cannot hold, is refused before publication.

### Publication

A run publishes once every bundle is validated. It writes the whole set into a fresh folder beside the run folder's path, renames an earlier set at that path aside, renames the fresh folder onto the path, then removes the earlier set.

```mermaid
flowchart LR
  Write["write the set into<br/>a fresh folder beside"] --> Swap["rename it onto<br/>the run folder's path"]
  Swap --> Drop["remove the earlier set<br/>once the new one stands"]
  Swap -. "refused part-way" .-> Keep["the earlier set stands;<br/>the run fails and names it"]
  Drop -. "refused" .-> Warn["published, with<br/>W_EARLIER_SET_RETAINED"]
```

*Figure 4. The Swap in Order, and What Each Refusal Leaves Behind.*

- **The rest of the output folder.**
  The swap touches nothing else there, not even an author's folder named like the entry.
- **A symbolic link at that path.**
  The link is replaced as the link it is, and what it names is left as it was.
- **Anything else at that path.**
  A regular file there is material no run wrote, and the run refuses it, under `-c` as without it, and leaves it standing.
- **A failure part-way.**
  A failure before the fresh folder stands removes that folder and leaves the output folder as it was. Where the earlier set cannot be renamed back, the failure names the path it was moved aside to.
- **An earlier set that cannot be removed.**
  The run stays published and warns, naming the path holding that set.
- **A ledger.**
  A run given `--ledger` writes its ledger and digest into the fresh folder, as [Ledger](ledger.md) states.

### The output folder

`-o DIR` names the output folder the run folder is written into. The working directory is the default.

- **An absent folder is made.**
  The run makes the output folder, with any absent parents.
- **Two folders are refused.**
  They are `-o -`, as [Invocation](../../invocation.md#output) states, and a run folder holding any source the run reads.
- **A check run holds the same checks.**
  `-c` runs every check publication holds and writes no bundle: the output budget, the names, and what stands at the run folder's path. It makes an absent output folder as a publishing run does.

### Delivery

Publication is not [**delivery**](../glossary.md#checking-and-delivery). A bundle on disk has been validated, and the caller checks whether its transport carried every byte to an agent.

An agent-facing wrapper therefore:

- checks the process exit status, not the presence of Markdown
- verifies the complete output, and refuses one larger than its transport, never truncating it
- never substitutes a summary, a partial document or a list of links for oversized output

Completion counts, warnings and diagnostics belong to the caller's structured result, never to per-section envelopes inside the bundle.

## What is refused

The last row is a warning: the run publishes and exits `0`.

| Situation | Code | What to change |
| --- | --- | --- |
| Two distinct selections deriving one output path, as `a/b.md` and `a/b.markdown` both derive `a/b.bundle.md` | `E_PUBLICATION_FAILED` | Rename one source. |
| A bundle path that another bundle needs as a parent directory | `E_PUBLICATION_FAILED` | Rename one source. |
| A path component longer than the output filesystem's name limit | `E_PUBLICATION_FAILED` | Shorten the source's path. |
| Anything that is neither a folder nor a symbolic link at the run folder's path | `E_PUBLICATION_FAILED` | Remove or rename it, or name another output folder. |
| An output folder the run cannot make | `E_PUBLICATION_FAILED` | Name one the run can create. |
| An output path that refuses the write | `E_PUBLICATION_FAILED` | Name a folder the run can write. |
| `-o -` | `E_INVALID_USAGE` | Name a folder, or leave `-o` out. |
| A run folder holding a source the run reads | `E_INVALID_USAGE` | Name an output folder holding no source. |
| An earlier set that cannot be removed once the fresh folder stands | `W_EARLIER_SET_RETAINED` | Remove the path the warning names. |

## Contract

Design rules: [Automatic output names](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#automatic-output-names), *Publication* under [Validation and failure contract](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#validation-and-failure-contract), *The instruction heading* and *The run-pf line* under [Link classification and resource handling](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#link-classification-and-resource-handling), and [Agent delivery contract](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#agent-delivery-contract). Fixtures:

- [a-bundle-using-neither-operator-opens-with-the-run-pf-line](../../fixtures/prosiform/a-bundle-using-neither-operator-opens-with-the-run-pf-line)
- [an-entry-opening-on-content-above-its-title-opens-with-the-run-pf-line](../../fixtures/prosiform/an-entry-opening-on-content-above-its-title-opens-with-the-run-pf-line)
- [a-bundle-opening-on-a-file-heading-opens-with-the-run-pf-line](../../fixtures/prosiform/a-bundle-opening-on-a-file-heading-opens-with-the-run-pf-line)
- [a-bundle-using-both-operators-carries-no-protocol](../../fixtures/prosiform/a-bundle-using-both-operators-carries-no-protocol)
- [a-dispatched-bundle-named-from-the-working-directory](../../fixtures/dispatch/a-dispatched-bundle-named-from-the-working-directory)
- [codex-production](../../fixtures/run-substitution-scope/codex-production)
- [a-bundle-path-cannot-also-be-a-directory](../../fixtures/publication/a-bundle-path-cannot-also-be-a-directory)
- [a-successful-run-writes-only-the-bundle](../../fixtures/publication/a-successful-run-writes-only-the-bundle)
- [a-failing-run-publishes-no-bundle](../../fixtures/publication/a-failing-run-publishes-no-bundle)
- [a-file-at-the-run-folder-s-path-is-refused](../../fixtures/publication/a-file-at-the-run-folder-s-path-is-refused)
- [an-earlier-set-the-run-cannot-remove-warns](../../fixtures/publication/an-earlier-set-the-run-cannot-remove-warns)
- [an-author-folder-named-like-the-entry-is-left-untouched](../../fixtures/cli/an-author-folder-named-like-the-entry-is-left-untouched)
- [a-bundle-written-into-the-folder-o-names](../../fixtures/cli/a-bundle-written-into-the-folder-o-names)
- [an-output-folder-that-does-not-exist-is-made](../../fixtures/publication/an-output-folder-that-does-not-exist-is-made)
- [an-output-folder-that-cannot-be-made-fails](../../fixtures/publication/an-output-folder-that-cannot-be-made-fails)
- [standard-output-named-as-the-output-folder](../../fixtures/cli/standard-output-named-as-the-output-folder)
- [run-folder-holding-a-dependency-source](../../fixtures/cli/run-folder-holding-a-dependency-source)
- [a-check-run-into-a-folder-that-does-not-exist-makes-it](../../fixtures/publication/a-check-run-into-a-folder-that-does-not-exist-makes-it)

## Next

[Ledger](ledger.md) states the record a run can publish beside its bundles.
