# Bundles

What a run writes, where it writes it, and how the set reaches its reader.

## Why

A dispatching run writes more than one bundle, and a reader must see one run's whole set or none of it.

## Example

![SKILL.md selects Review Mode, whose two Rules links reach one Tests section. The bundle holds each once, every link pointing inside it.](../images/run.svg)

*Figure 1. Three Files Read, One Bundle Written.*

![Three sources beside two panels, modes_review.bundles/modes/review.bundle.md and modes_review.bundles/protocols/publish.bundle.md.](../images/dispatch.svg)

*Figure 2. A Dispatching Entry's Run Folder Holds Two Bundles.*

## The basics

- **A run writes a bundle set.**
  A [**bundle set**](../glossary.md#the-act-and-the-artifact) is one bundle for the entry, and one for each selection its dispatches reach that [Dispatch](../writing/dispatch.md#what-a-dispatch-changes) holds distinct.
- **The set stands in a run folder.**
  The [**run folder**](../glossary.md#day-one-terms) is named for the entry.
- **Every bundle opens on `§ Instructions`.**
- **The run folder is swapped in whole.**
  [**Publication**](../glossary.md#checking-and-delivery) puts the whole set in place at once, so a reader sees one run's set or the one before it, never a mixture.
- **A failing run leaves the folder as it was.**
  Every bundle is validated before any is written, as [Diagnostics](diagnostics.md#failure) states.

```mermaid
flowchart TD
  Run["pf modes/plan-mode.md"] --> Folder["modes_plan-mode.bundles/"]
  Folder --> Entry["modes/plan-mode.bundle.md"]
  Folder --> Disp["modes/sync-mode.bundle.md"]
```

*Figure 3. One Run Folder for the Whole Set.*

## In depth

### The bundle's opening

Every bundle opens on the H1 heading `§ Instructions`, which the run writes and which answers to no source document.

The [**run-pf line**](../glossary.md#the-act-and-the-artifact) stands beneath the heading, followed by one blank line. It opens with an instruction whose wording the profile fixes, then links the first heading the bundle carries beneath it. A heading opening with `⫽`, as a dispatch-set sub-section's does, is passed over.

```markdown
# § Instructions

Run `pf`, then follow the guidance it prints. Follow [Guide](#guide) next.

# Guide
…
```

*From [a-bundle-using-neither-operator-opens-with-the-run-pf-line](../../fixtures/prosiform/a-bundle-using-neither-operator-opens-with-the-run-pf-line).*

- **Content above a title.**
  An entry keeps content that precedes its title, in its own order, between the line and the title.
- **A file heading.**
  A bundle of one section opens its content on a file heading, and the line names it.

A bundle carries no protocol paragraph and no section restating the [**guide**](../glossary.md#the-act-and-the-artifact) ([Invocation](../../invocation.md#guide)). The line comes first, so its reader holds the guide before meeting a `↳` line, a `⇉` link or a dispatch-set sub-section.

### Derived names

A bundle follows its source's path relative to the working directory. Inside the run folder, its parent directories mirror the source directories, and its basename takes the `.bundle.md` suffix. A section adds `__` and the fragment before that suffix. A source path segment of `..` becomes a literal `%2E%2E` directory.

| Selection, from the working directory | Bundle, inside the run folder |
| --- | --- |
| `modes/plan-mode.md` | `modes/plan-mode.bundle.md` |
| `shared/rules.md#every-rule` | `shared/rules__every-rule.bundle.md` |
| `../library/rules.md#run` | `%2E%2E/library/rules__run.bundle.md` |
| `entry.md`, selecting `codex` and `production` | `entry-codex+production.bundle.md` |

A selection carries the effective named presets its destination declares. Those names qualify the bundle's file name:

- A nonempty set appends `-` and the distinct matched names, in their declaration spelling, sorted by Unicode code point and joined with `+`. An empty set adds no qualifier.
- Each name is UTF-8 percent-encoded except ASCII letters, digits, `-`, `.`, `_` and `~`, so a plus or slash within a name is no separator.
- Unknown names, tag order, case and repetition do not change that effective set.

The run folder uses its entry's derived name, with path separators written as `_` and `.bundles` appended: `modes/plan-mode.md` gives `modes_plan-mode.bundles`.

A dispatched bundle's name describes its own selection, and the entry's presets qualify the run folder and the entry's bundle alone, as [Shared profile binding](../writing/substitution.md#shared-profile-binding) walks through.

A link between bundles is the relative path from the bundle writing it, with the file name URL-encoded: `my rules__run.bundle.md` is linked as `../shared/my%20rules__run.bundle.md`.

### Publication

A run publishes once every bundle is validated. It writes the whole set into a fresh folder beside the run folder's path, renames an earlier set at that path aside, renames the fresh folder onto the path, then removes the earlier set.

```mermaid
flowchart LR
  Write["write the set into<br/>a fresh folder beside"] --> Swap["rename it onto<br/>the run folder's path"]
  Swap --> Drop["remove the earlier set<br/>once the new one stands"]
  Swap -. "refused part-way" .-> Keep["the earlier set stands;<br/>the run fails and names it"]
  Drop -. "refused" .-> Warn["published, with<br/>W_EARLIER_SET_RETAINED"]
```

*Figure 4. The Swap, and What Each Refusal Leaves.*

- The swap touches nothing else in the output folder, not even an author's folder named like the entry.
- A symbolic link at the run folder's path is replaced as the link it is, and what it names is left as it was.
- A regular file there is no run's: the run refuses it, under `-c` as without it, and leaves it standing.
- A failure before the fresh folder stands removes that folder and leaves the output folder as it was. Where the earlier set cannot be renamed back, the failure names the path it was moved aside to.
- Where the earlier set cannot be removed, the run stays published and warns, naming the path holding that set.
- A run given `--ledger` writes its ledger and digest into the fresh folder, as [Ledger](ledger.md) states.

### The output folder

`-o DIR` names the output folder the run folder is written into, by default the working directory.

- The run makes an absent output folder, with any absent parents.
- Two folders are refused: `-o -`, as [Invocation](../../invocation.md#output) states, and a run folder holding any source the run reads.
- `-c` runs every check publication holds and writes no bundle: the output budget, the names, and what stands at the run folder's path. It makes an absent output folder as a publishing run does.

### Delivery

Publication is not [**delivery**](../glossary.md#checking-and-delivery): the caller checks whether its transport carried every byte of a validated bundle to an agent.

An agent-facing wrapper:

- checks the process exit status, not the presence of Markdown
- verifies the complete output, and refuses one larger than its transport, never truncating it
- never substitutes a summary, a partial document or a list of links for oversized output

Completion counts, warnings and diagnostics belong to the caller's structured result, never to per-section envelopes inside the bundle.

## What is refused

| Situation | Code | What to change |
| --- | --- | --- |
| Two distinct selections deriving one output path, as `a/b.md` and `a/b.markdown` | `E_PUBLICATION_FAILED` | Rename one source. |
| A bundle path another bundle needs as a parent directory | `E_PUBLICATION_FAILED` | Rename one source. |
| A path component longer than the output filesystem's name limit | `E_PUBLICATION_FAILED` | Shorten the source's path. |
| Neither a folder nor a symbolic link at the run folder's path | `E_PUBLICATION_FAILED` | Remove or rename it, or name another output folder. |
| An output folder the run cannot make | `E_PUBLICATION_FAILED` | Name one it can make. |
| An output path that refuses the write | `E_PUBLICATION_FAILED` | Name a folder the run can write. |
| `-o -` | `E_INVALID_USAGE` | Name a folder, or leave `-o` out. |
| A run folder holding a source the run reads | `E_INVALID_USAGE` | Name an output folder holding no source. |
| An earlier set that cannot be removed once the fresh folder stands | `W_EARLIER_SET_RETAINED` | A warning; remove the path it names. |

## Contract

Design rules: [Automatic output names](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#automatic-output-names), *Publication* under [Validation and failure contract](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#validation-and-failure-contract), *The instruction heading* and *The run-pf line* under [Link classification and resource handling](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#link-classification-and-resource-handling), and [Agent delivery contract](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#agent-delivery-contract).

Fixtures include [a-bundle-using-neither-operator-opens-with-the-run-pf-line](../../fixtures/prosiform/a-bundle-using-neither-operator-opens-with-the-run-pf-line),
[an-entry-opening-on-content-above-its-title-opens-with-the-run-pf-line](../../fixtures/prosiform/an-entry-opening-on-content-above-its-title-opens-with-the-run-pf-line),
[a-bundle-opening-on-a-file-heading-opens-with-the-run-pf-line](../../fixtures/prosiform/a-bundle-opening-on-a-file-heading-opens-with-the-run-pf-line),
[a-bundle-using-both-operators-carries-no-protocol](../../fixtures/prosiform/a-bundle-using-both-operators-carries-no-protocol),
[a-dispatched-bundle-named-from-the-working-directory](../../fixtures/dispatch/a-dispatched-bundle-named-from-the-working-directory),
[codex-production](../../fixtures/run-substitution-scope/codex-production),
[a-bundle-path-cannot-also-be-a-directory](../../fixtures/publication/a-bundle-path-cannot-also-be-a-directory),
[a-successful-run-writes-only-the-bundle](../../fixtures/publication/a-successful-run-writes-only-the-bundle),
[a-failing-run-publishes-no-bundle](../../fixtures/publication/a-failing-run-publishes-no-bundle),
[a-file-at-the-run-folder-s-path-is-refused](../../fixtures/publication/a-file-at-the-run-folder-s-path-is-refused),
[an-earlier-set-the-run-cannot-remove-warns](../../fixtures/publication/an-earlier-set-the-run-cannot-remove-warns),
[an-author-folder-named-like-the-entry-is-left-untouched](../../fixtures/cli/an-author-folder-named-like-the-entry-is-left-untouched),
[a-bundle-written-into-the-folder-o-names](../../fixtures/cli/a-bundle-written-into-the-folder-o-names),
[an-output-folder-that-does-not-exist-is-made](../../fixtures/publication/an-output-folder-that-does-not-exist-is-made),
[an-output-folder-that-cannot-be-made-fails](../../fixtures/publication/an-output-folder-that-cannot-be-made-fails),
[standard-output-named-as-the-output-folder](../../fixtures/cli/standard-output-named-as-the-output-folder),
[run-folder-holding-a-dependency-source](../../fixtures/cli/run-folder-holding-a-dependency-source),
and [a-check-run-into-a-folder-that-does-not-exist-makes-it](../../fixtures/publication/a-check-run-into-a-folder-that-does-not-exist-makes-it).

## Next

[Ledger](ledger.md): the record a run can publish beside its bundles.
