# Bundles

One command can produce more than one file. A bundle that dispatches work hands part of it to a sub-agent, and that part is a bundle of its own — so what reaches disk is not one document but a small set of them, published together.

That set is a **bundle set**: one bundle for the entry, and one for each effective selection the run's dispatches reach. A selection is its canonical document, fragment and matching named presets. Two dispatches of one document under different presets receive separate bundles; equivalent requests share one. The run writes them into a folder of its own, and the folder is what a reader is pointed at.

## The shape of a result

Three files show what a run does. `SKILL.md` links a procedure; the procedure links the rules it is held to.

![A source tree and SKILL.md select Review Mode. Arrows trace its two Rules links to one Tests section. The bundle contains Work Planner, Review Mode and the test rules once, with every link pointing to its heading inside the bundle.](images/run.svg)

*Three files read, one bundle written. The links that named other files now name headings in this one.*

```mermaid
flowchart TD
  Run["pf modes/plan-mode.md"] --> Folder["modes_plan-mode.bundles/"]
  Folder --> Entry["modes_plan-mode.bundle.md"]
  Folder --> Disp["modes_sync-mode.bundle.md"]
```

*Figure 1. One Run Folder Holds the Entry's Bundle and Each Dispatched Target's.*

## Derived names

A selection's name is its path relative to the working directory, without the Markdown suffix, with each separator written as `_`. A section adds `__` and the fragment.

A selection carries the effective named presets its destination declares. A nonempty set appends `-` and the distinct matched names, preserving declaration spelling, sorted by Unicode code point and joined with `+`. Each name is UTF-8 percent-encoded except ASCII letters, digits, `-`, `.`, `_` and `~`, so a literal plus or slash within a name cannot become a separator. For example, selecting `codex` gives `workflow-codex.bundle.md`; selecting `recorded` and `codex` gives `workflow-codex+recorded.bundle.md`. Unknown names, tag order, case and repetition do not change that effective set. An empty set adds no qualifier. Links URL-encode the resulting filename. Two distinct selections producing the same name fail before publication.

The entry name with `.bundles` appended names the run folder; with `.bundle.md` appended it names the entry bundle. Each dispatched selection uses its own name inside that same folder.

The example is a real run of a small skill: one mode that dispatches one protocol. Each panel's header is the file's path, so the bundle panels show the folder each one was written into.

![modes/review.md, rules.md and protocols/publish.md on the left. On the right, two panels titled modes_review.bundles/modes_review.bundle.md and modes_review.bundles/protocols_publish.bundle.md.](images/dispatch.svg)

*The entry names the folder. The dispatched target sits beside it under its own selection's name, with its own preset qualifier where selected.*

Each dispatched target's bundle sits in the same folder under its own selection's name.

The [shared-profile example](selection.md#shared-profile-binding) publishes `entry-codex+production.bundle.md` beside `child.bundle.md`. The child's filename describes its own selection; the entry's profile identity belongs to the run folder and root name. [The substitution mapping](selection.md#the-substitution-mapping) governs its setting links.

Directories and group names never rename an output. Parent segments above the working directory are kept as filename text, never joined into the output path.

File and directory names use hyphens rather than underscores. A path separator is written as `_` in that derived name, and an underscore in the source path is written as `_` there too, so a hyphen keeps a directory boundary visible in the filename. A source path that contains an underscore remains valid and bundles.

Two bundles of one run that derive one name are refused with `E_PUBLICATION_FAILED`, naming both selections, before any bundle is written: an entry `a/b.md` dispatching `a_b.md` is one such run. So is a run folder or bundle name longer than the output folder's filesystem allows, naming the selection it derives from.

## Command blocks

A [command block](sources.md#the-profile) is written for a renderer, and a bundle is read as text, so the bundle emits the block as its content. The `<big><pre>` and `</pre></big>` tags are dropped, and so is a line they leave holding nothing else. A strong emphasis enclosing a link's whole text is unwrapped, and each character reference the parser decodes as text is written as the character it names, such as `&lt;` as `<`, `&gt;` as `>` and `&#92;` as `\`, while one in a code span, a link's destination or title or an autolink, one after a backslash and one naming no character stay as written. A line the compaction leaves opening with a character the parser would read as a block of its own, such as the `>` a decoded `&gt;` writes or a `#` the dropped tags leave first, takes a backslash before that character, or before the delimiter after a list number, so every line stays the text of the block's paragraph. Other emphasis stays, and the links are rewritten as any paragraph's are. The block the sources page shows reaches the bundle as:

```markdown
pf --out '[<folder>](#folder)' \
  [<entry>](#entry)
```

A backslash ending a line is a hard line break, so the lines keep the breaks the source wrote. Character references and emphasis outside a command block are emitted as written. Validation reads the raw `<folder>` a decoded reference leaves as the text it spells.

## Publication

The run folder is written whole beside the earlier one and renamed onto it. An earlier set standing there is renamed aside first and removed once the new folder stands, so a reader sees one run's set or the one before it, never a mixture. Under `--ledger` the run's `ledger.yaml` and `ledger.yaml.sha256` are written into that folder with the bundles, so the folder that stands holds all of them or the run publishes nothing.

Nothing else in the output folder is touched, not even an author's folder named like the entry. A symbolic link standing at the run folder's path is replaced as the link it is, and whatever it names is left as it was. Anything else at that path, a regular file among them, is material no run wrote: the run refuses it with `E_PUBLICATION_FAILED`, under `-c` as without it, and leaves it where it stands.

A failure before the new folder stands removes it and leaves the output folder as it was. An earlier set that cannot be removed once the new one stands leaves the run published, and warns with the path that holds it.

```mermaid
flowchart LR
  Write["write the set into<br/>a fresh folder beside"] --> Swap["rename it onto<br/>the run folder's path"]
  Swap --> Drop["remove the earlier set<br/>once the new one stands"]
  Swap -. "refused part-way" .-> Keep["the earlier set stands;<br/>the run fails and names it"]
  Drop -. "refused" .-> Warn["published, with<br/>W_EARLIER_SET_RETAINED"]
```

*Figure 2. The Swap In Order, and What Each Refusal Leaves Behind.*

## The ledger

A run given [`--ledger`](../invocation.md#options) also publishes its ledger: what the build read, selected and wrote, so a later reader can hold the sources and the bundles to it. The ledger is projected from the run's own records and is never read by a run, so the bundles, diagnostics and exit status are the same with the option and without it. The design's [Build ledger](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#build-ledger) section states every field and its order, and the [ledger schema](../fixtures/ledger.schema.json), numbered `1` by the ledger's `schema` key, admits each field it writes.

- **`ledger.yaml`** is YAML, each string double-quoted. It names the build and its version, the entry and each `--pick` as written and every budget in force, and the run's level map with the document and preset declaring each level.
- **Sources:** each source the run opened, with the SHA-256 of its raw bytes and its use: `content` where a bundle carries its bytes, `metadata` where the run read only its declaration, as it does a deferred target's.
- **Bundles:** each bundle the run wrote, with its SHA-256, its role, `entry` or `dispatched`, the document and presets it bundles, and a dispatched bundle's level and model. Under each bundle stand the source lines it carries and the presets they were carried under, each `subst` pair it used, one row for each dispatch and deferral it writes, and one for each dispatch carrying a brief.
- **`ledger.yaml.sha256`** is the ledger's own SHA-256 in the line `sha256sum` writes, so `sha256sum -c ledger.yaml.sha256` checks it from the run folder. It sits beside the ledger, so it reports a ledger changed by accident; a caller guarding against deliberate change keeps the line somewhere else.
- **Check mode:** `-c --ledger` writes to standard output the ledger the same command line without `-c` publishes, byte for byte, and publishes nothing.

A ledger records the build alone. Its model is the name the build published on a dispatch, not the model, provider or effort a sub-agent ran on; delivery, and whether the work was done well, are the agent harness's evidence. Warnings stay on standard error, and no row names the line a setting is declared on. A ledger states facts and no policy: what a reader accepts of them is the reader's to decide.

The [build-ledger example](../example/build-ledger/README.md) is a small dispatching run whose ledger a test holds to the schema and to the files the run writes.

### Verifying a published set

`pf --verify FOLDER` holds one published run folder to the ledger inside it, as the design's [Verification](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#verification) section states, and writes nothing.

- **The digest first.** The ledger's bytes are held to `ledger.yaml.sha256` before the ledger is read; a ledger that differs from it, or stands without it, is reported and not read.
- **The ledger.** The ledger is read under the rules frontmatter is read by and held to schema `1` before any source or bundle is opened. One that does not parse, states another schema, departs from it, or names one bundle or source twice is refused.
- **Sources.** Each source is opened from the working directory as a build opens one, and its bytes hashed. A path with parent segments is walked as the build walked it; an absolute path, or one reached through a symbolic link, is refused with the build's own code.
- **Bundles.** Each bundle is read from the folder as a regular file, and the folder's files are compared with the ledger's list in both directions.
- **Reports.** Each differing path is a diagnostic of its own, naming the path from the working directory. An unchanged set exits `0` with both streams empty, and any finding exits `1`: `E_LEDGER_MISMATCH` for a source, bundle or ledger that differs or is absent, `E_LEDGER_NOT_FOUND` for a folder holding no ledger.

Verification reads a set the caller trusts to be the one published, and states nothing about who wrote the ledger.

## The output folder

`-o DIR` names the folder the run's own folder is written into, made with any absent parents if it is absent. The working directory is the default. `-o -` is refused: standard output carries no bundle, only the guide, an informational response, a check run's ledger, or nothing.

A run folder holding any source the run reads is refused, so a run can never write over its own input.

An output folder the run cannot make is refused with `E_PUBLICATION_FAILED`. `-c` runs every check publication holds — the output budget, the names, and what stands at the run folder's path — and writes no bundle; it makes an absent output folder as a publishing run does.

## Delivery

Publication is not delivery. A bundle written to disk has been validated; whether a caller's transport carried every byte to an agent is a separate fact the caller checks.

An agent-facing wrapper should therefore:

- check the process exit status rather than the presence of Markdown
- verify complete output and refuse one larger than its transport, rather than truncating it
- never substitute a summary, a partial document, or a list of links for oversized output

The bundle itself carries no commentary. Completion counts, warnings and diagnostics belong to the caller's structured result, never to per-section envelopes inside the bundle.
