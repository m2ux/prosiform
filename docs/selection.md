# Selection

Following the links answers which files belong in the bundle. It does not yet answer what to take from each one, or where each piece goes.

The command line asks for a document, or a section of one — that is the start, not the whole. Following its links adds more, which add more again, and two routes can arrive at the same section. The run settles all of that before arranging anything, and the settled result is the **selection**.

An entry naming one section takes that section and its source's title and introduction. Other unselected sections carry no body of their own. A document joined to a merged group by a fragment selection contributes that title and introduction once to a folder-named group, as [Hierarchy](hierarchy.md#preamble-groups) states; a document outside a merged group retains its own file-group arrangement.

![SKILL.md and rules.md on the left. On the right, the bundle: Entry with its link to Detail, then Rules, Beta as a heading alone, and Detail beneath it. Alpha's body is absent.](images/sections.svg)

*Two sections were reached and the one between them was not, so `Beta` arrives as its heading alone. `Alpha` is not in the bundle at all.*

## Closure

The run starts at the **entry reference**, the command line's one positional argument, and follows each dependency the selected content carries. It repeats until nothing new is reachable. The result is the **closure**: everything the bundle will contain.

Fragment-only references resolve against their own source document wherever that source sits. A link to a sibling section of the same document is an ordinary reference; it is not a self-reference unless it names the region it sits in.

A reference back to material the closure already holds resolves to that material's destination. It expands nothing twice.

```mermaid
flowchart LR
  Entry["entry: guide.md"] --> P["procedure.md"]
  Entry --> S["sync-mode.md"]
  P --> R["rules.md#shared"]
  S --> R
  R -. "reached twice, carried once" .-> Once["one copy in the bundle"]
```

*Figure 1. Two Paths to One Target Carry It Once, and Both Links Point at It.*

A link an operator withholds is not followed: a deferred or dispatched target contributes nothing to this closure, as [References](references.md#operators) states. A composition directive is followed, and its target lands beneath the section writing it, as [Composition](composition.md) states.

## Presets in force

A document declares its presets, as [Sources](sources.md#frontmatter) states, and each reference reaching it decides which of them are in force. The design's [Presets](https://github.com/m2ux/prosiform/blob/aaf5317a5014739da27617ee4e9775f9bcba3a16/artifacts/planning/2026-10-17-prosiform-v1/design.md#presets) section states every rule in full.

- **`default` always applies.** A document's `default` preset is in force wherever it is bundled. The tag `default` selects no named preset, and a document whose references select none bundles under `default` alone, unless one of its alternatives changes the selected content, as the rule below on alternatives states.
- **A link title selects complete names.** `[Plan](guide.md#plan "checks,draft")` selects the destination's `checks` and `draft` presets. Split the title on literal commas, trim surrounding Unicode whitespace, compare without case, and ignore empty, repeated and unknown ordinary names. Tokens beginning with `?` are selector requests, validated as [References](references.md#the-pick-token) states. Matching follows declaration order. `Checks and Draft` is one complete name, not two tags, and the list has no escape or quoting syntax for a comma inside a name. Shell quotes keep one argument together; they do not change this list grammar. Headings and visible labels supply no selection; a preamble link selects by its title like any other link.
- **An entry selects as its link does.** `pf '[Plan](guide.md#plan "checks,draft")'` supplies the same selection, the operator marks opening a link entry ignored. A plain path, as in `pf guide.md#plan`, selects no named preset.
- **Selected presets layer over `default`.** A selected layout group holds over default. Writer-local selected pairs layer over default at the same key. Selected presets agree on layout and on substitutes within each substitution layer; incompatible same-layer contributions fail with `E_INVALID_USAGE`, naming both declarations. [The substitution mapping](#the-substitution-mapping) owns cross-layer priority.
- **A preset governs its own document.** Selected presets govern layout and writer-local routing. An incoming link selects its destination presets independently. [The substitution mapping](#the-substitution-mapping) owns entry run configuration and trial reach.
- **Each link selects for itself.** Two links reaching one document may put different presets of it in force, and one run then places that document under each `group` pair they select.
- **A document declares local alternatives.** A preset holding `choice` is an [alternative](glossary.md#sources), with a choice line and a local choice group. [Sources](sources.md#frontmatter) owns the declaration. A title selects complete alternative names; `--pick` answers a requested group. Ordinary presets remain additive. The substitution scope belongs to the preset, independently of its choice group.
- **Each relevant choice group has one selected member.** Count each local group on the union of its carrying references in a bundle, and each composed copy independently. A document-local group is relevant where an alternative routes a link in selected content or changes carried layout. An entry group with a run-scoped alternative supplies configuration and needs no consumed-link proof, even for an empty no-override profile. An explicitly selected run profile may be unused; its unused pairs warn as [the mapping](#the-substitution-mapping) states. Several selected members fail even for an irrelevant group. Missing or conflicting choices fail with `E_ALTERNATIVE_UNRESOLVED`, exit 2, listing each affected group and its choices. Document-local irrelevant-group requests retain their refusal.
- **Requests and picks resolve before preset union.** Validate selector tokens in lexical order of their trimmed Unicode-case-folded raw spelling, then picks in command-line order, then group cardinality and the dispatch open-group limit, and finally selected-preset layout and routing conflicts. A missing requested group needs one `--pick`; a missing unrequested relevant group needs an alternative in the title. One report aggregates both kinds with their own remedies. [References](references.md#the-pick-token) states selector refusals, and [Dispatch](dispatch.md#briefs) states how a brief retains fixed choices independently of the open group.
- **The entry selects run configuration and stubs.** A selected named entry preset may declare run substitution scope; a trial stub declaring pairs states it explicitly. The entry freezes these layers after its choice selection, and the map reaches inclusion, composition, briefs and transitive dispatched bundles. A bundled source may declare inactive run presets and stubs. Entry tag names activate no equally named nested preset. Explicit off-entry activation fails at the reference and declaration, also for cached references: a stub uses `E_STUB_OFF_ENTRY`, exit 1, and ordinary run configuration uses `E_INVALID_USAGE`, exit 2. Nothing is published. The effective named entry presets remain part of its [bundle selection](bundles.md#derived-names).
- **A deferral carries the run's names.** A deferred link is published with the run's names in its title, after the tags its author wrote, so the run that bundles it, whose entry is the deferred target, selects that target's stubs of the same names; the pairs of this run's entry reach this run alone. Under `pf '[Plan](guide.md "recorded")'`, `[¬ Review](review.md "checks")` publishes `[Review](review.md "checks, recorded")`. Selector tokens survive where authored on the target reference and supply no carried run name. A name the title already states is not repeated, and one naming a preset of the target other than a stub is left out, since the later run's entry title would select it. A deferring diagram link's tooltip and a deferred directive's `↳` line carry the names the same way, a deferring diagram link carrying no tooltip gaining one after its destination that holds them.
- **A preset nothing selected warns.** A preset of a document the run's bundles carry that no reference reaching it selected, in any bundle of the run, raises `W_PRESET_UNUSED`, naming the document and the preset, and the run publishes at exit status 0. `default` is never unused, a preset an [import](sources.md#imports) names counts as selected, an alternative no reference picked raises none, because a set of alternatives leaves at least all but one unpicked wherever its document is bundled, and a stub nothing selected raises none, because only a trial selects the material it binds. A document reached only through a deferral raises none: the run bundling the deferral reads its presets.

## Imported settings

A receiving preset's `levels` and `subst` pairs are its own together with those of every preset it [imports](sources.md#imports), transitively, before any rule above reads them. Selection, layering over `default`, the level map, the substitution mapping, composition, briefs, alternatives, stubs and the listing each read that flattened value, so an import adds no layer, precedence or channel of its own. The design's [Preset imports](https://github.com/m2ux/prosiform/blob/aaf5317a5014739da27617ee4e9775f9bcba3a16/artifacts/planning/2026-10-17-prosiform-v1/design.md#preset-imports) section states every rule in full.

- **Equal values coalesce, unequal ones refuse.** Declarations giving one level one model, or one key one substitute, are one value carrying every origin. Two declarations giving them different values fail with `E_INVALID_USAGE`, exit 2, whether both are imported or one is the receiving preset's own: a receiving preset does not override what it imports. After flattening, a selected preset layers over `default` as the rules above state.
- **Origins are lexical.** An imported pair's key resolves from the directory of the document declaring the pair, and its substitute from the key's directory, so a pair reads the same in every importer. The [ledger](bundles.md#the-ledger) writes each imported setting's declaring document and preset as `declared` and `preset`, with each preset importing it under `imports`.
- **Reach follows the receiver.** Imported `levels` enter the run's [level map](dispatch.md#models) only where the entry puts the receiving preset in force. Imported pairs serve at the receiving preset's scope: a selected named entry preset or a trial stub stating `scope: run` makes them run configuration or stand-ins, activated off the entry as any run preset is refused, and any other receiving preset routes its own document's links. A dispatched target's imported pairs route that bundle's links, a composed copy's or a brief's route that copy, and a plain deferral resolves no import of its target.
- **Grouped receiving presets keep their roles.** An alternative receiving imports stays in its local choice group under its own choice line, and its imported pairs are its own, counting toward its relevance as pairs written in place do. A receiving preset's layout `group` stays its own. A target can hold neither, so an import never adds a member to a group.
- **The listing names each origin.** `pf --presets` lists a receiving preset's imports, then each level and pair it holds through them with the document and preset declaring it, as [Preset Listing](../invocation.md#preset-listing) states, reading each target's frontmatter and writing nothing.
- **Unused imported pairs warn once.** Under a document-scoped receiver, an imported pair raises `W_SUBST_UNUSED` once across the run where no document importing it writes a link naming its key; under a run-scoped receiver or a stub, where no reference of the bundle set used it.

The [preset-imports example](../example/preset-imports/README.md) states one entry's levels and one worker's substitution pair in a shared settings document, and bundles the same Markdown as its counterpart writing both in place.

## Independent Choices In Practice

The [local-choice-groups example](../example/local-choice-groups/README.md) binds a component independently of its test. Its worker declares two named groups and an ordinary layout preset; its entry alone declares the recorded-data stub. The [harness/profile source](../example/local-choice-groups/harness-profiles/workflow.md) routes two harnesses and two profiles through explicit local links, with every pairing available. Choosing a profile in that source governs its own links; the group name grants no wider configuration scope.

### Shared Profile Binding

The public synthetic fixtures use an application-defined `profile` choice group for entry-owned configuration, independently of the harness. The [entry declaration](../fixtures/run-substitution-scope/codex-production/source/entry.md) uses document scope for the harness and `subst: {scope: run, pairs: [{profiles/current.md: production.md}]}` for the profile. The logical `profiles/current.md` need not exist: the selected file is [profiles/production.md](../fixtures/run-substitution-scope/codex-production/source/profiles/production.md), because the replacement resolves beside the key.

The [child source](../fixtures/run-substitution-scope/codex-production/source/child.md) links `profiles/current.md#board-number` and defers `profiles/current.md#report-owner`. Its [emitted bundle](../fixtures/run-substitution-scope/codex-production/expected/child.bundle.md) contains the literal board value `820002`, excludes the report-owner body, and publishes the deferred destination `../profiles/production.md#report-owner` from the run folder. The [root bundle](../fixtures/run-substitution-scope/codex-production/expected/entry-codex+production.bundle.md) contains Codex and dispatches `child.bundle.md`. Selecting fixture configuration yields board `810001` and a concrete `fixture.md#report-owner` destination. Field values remain authored text; bundling selects sections rather than parsing application settings.

| Harness / Profile | Executable Case | Root Snapshot | Child Snapshot |
| --- | --- | --- | --- |
| Codex / Production | [Invocation](../fixtures/run-substitution-scope/codex-production/manifest.toml) | [Root](../fixtures/run-substitution-scope/codex-production/expected/entry-codex+production.bundle.md) | [Child](../fixtures/run-substitution-scope/codex-production/expected/child.bundle.md) |
| Codex / Fixture | [Invocation](../fixtures/run-substitution-scope/codex-fixture/manifest.toml) | [Root](../fixtures/run-substitution-scope/codex-fixture/expected/entry-codex+fixture.bundle.md) | [Child](../fixtures/run-substitution-scope/codex-fixture/expected/child.bundle.md) |
| Claude / Production | [Invocation](../fixtures/run-substitution-scope/claude-production/manifest.toml) | [Root](../fixtures/run-substitution-scope/claude-production/expected/entry-claude+production.bundle.md) | [Child](../fixtures/run-substitution-scope/claude-production/expected/child.bundle.md) |
| Claude / Fixture | [Invocation](../fixtures/run-substitution-scope/claude-fixture/manifest.toml) | [Root](../fixtures/run-substitution-scope/claude-fixture/expected/entry-claude+fixture.bundle.md) | [Child](../fixtures/run-substitution-scope/claude-fixture/expected/child.bundle.md) |

The expected files above are byte-checked output snapshots. Their deferred paths resolve from the actual run folder beside the source's `profiles` directory. To reproduce the first case with a build of this source, run from its `source` directory:

```text
pf '[Entry](entry.md "codex, production")'
```

The command exits `0` and publishes the two byte-checked bundles above. Each manifest supplies its exact invocation; the repository corpus runs all four. These fixtures inspect public synthetic text and start no application operation or agent trial. A [deferred workflow](../fixtures/run-substitution-scope/deferred-workflow-boundary/manifest.toml) remains a separate run, and a [fresh deferred profile](../fixtures/run-substitution-scope/fresh-deferred-profile/manifest.toml) demonstrates its own selection. [The substitution mapping](#the-substitution-mapping) owns their boundary.

## The substitution mapping

A `subst` pair states that a link names something else, so a document routes a link to the material a preset selects, and a trial builds a bundle against stand-in material without the tree under test being edited. The design's [Link classification and resource handling](https://github.com/m2ux/prosiform/blob/aaf5317a5014739da27617ee4e9775f9bcba3a16/artifacts/planning/2026-10-17-prosiform-v1/design.md#link-classification-and-resource-handling) section states the mapping in full. A preset's `subst` is the only channel a substitution has, and a link with no applicable writer-local or captured run pair retains its authored destination. The [project-lifecycle example](../example/project-lifecycle/README.md) binds a skill's engineering lifecycle this way: one document's presets each substitute a different SDLC's practice for the default its links name, and the skill's entry selects one preset by a tagged link.

A document's group is written once, so its links resolve through the writer-local `subst` pairs of every preset the references bundling it put in force, by whichever of them reached it: a pair one reference selects redirects a link in content another reference bundled. Two of those presets mapping one key to two substitutes fail the run with `E_INVALID_USAGE` and exit status 2. A section a directive composes, or a dispatch carries as its brief, is a copy of its own, so its links resolve through the pairs of its target's `default` and of the presets that directive or dispatch selects alone, as [Composition](composition.md#presets-and-subst) states: those presets put nothing in force for the group, and two copies mapping one key to two substitutes each publish with their own. The pairs reach only the links that document writes; a document it links, a substitute and a dispatched target each resolve their links under their own presets, so a substitute's fragment-only link names a section of that substitute.

A key is the identity a reference normalized to, so `./rules.md` and `rules.md` name one key. A key carrying a fragment redirects that section alone and takes precedence over a key naming the whole document, which covers the document and every fragment of it. The key resolves from the declaring document's directory, as every other path it writes does, so one declaration reads the same wherever the run starts. The substitute resolves as a link written in the key's document would: from the key's directory, so a substitute beside its key is written as its file name, as `{../references/rules.md: strict-rules.md}`, and a substitute naming a section alone names a section of the key's document, as `{rules.md#strict: "#lenient"}`. A side carrying `..` reaches a document above the working directory.

Lookup considers the exact document/fragment key before the whole-document key. At each key, entry trial pairs take priority over entry configuration, then writer-local pairs. A writer exact-section key therefore holds over an entry whole-document key. The mapped value supplies its explicit fragment; an absent replacement fragment preserves the input fragment. Each reference redirects once.

The mapping is consulted before the target is asked whether it declares, so a key naming a document that declares nothing, or none at all, makes the reference a dependency on the substitute. The substitute is the target outright: its title, its group and depth, its own declaration and its own links are the ones the run uses, and the bundle reads as if the author had written its path in the link. A pair redirects a deferred, dispatched or composing link as it does any other.

An entry reference is written by no document, so no pair redirects it. [Entry activation](#presets-in-force) owns the captured run map; every dispatched child reuses it. A deferred setting link publishes its concrete selected file and fragment. A deferred workflow starts another compilation and establishes its own map; carried names supply no inherited pairs.

A trial pair used by selected content reports `W_SUBST_USED` once at its first use. A configuration or writer-local routing pair raises no used warning. Genuine unused run pairs warn with `W_SUBST_UNUSED` once across the complete bundle set, attributed to their declaring preset. Writer-local routing pairs warn only where no link of their document names the key; a link outside selected content still establishes that local route. Equal same-layer contributions retain every declaration origin. Trial, configuration and local records retain distinct layers.

## Consolidation

Selections overlap. Asking for a section and then for its parent document would otherwise emit the section twice.

**Consolidation** unions the overlaps, so each region appears once and the larger region wins. A child selection is satisfied by its parent. Destinations are assigned from the target a reference resolved to, not from the region the reference sits in, so consolidating a child into a larger region leaves every destination as it was.

Reachability is settled before any output is arranged. A source an expansion newly reaches has its own dependencies followed before the run declares the closure complete.

## Placement order

Sources are placed in the order the first reference names them: the entry, then each placed source's selected content in turn, in source order.

That order is the author's, not the discovery's. A preamble reading

```markdown
Follow the [Procedure](#procedure), adhering to [Rules](../rules.md) and [Conventions](../conventions.md).
```

places Rules and then Conventions directly after the entry document's own sections. Writing the links in a different order writes a different bundle.

```mermaid
flowchart TD
  Entry["# Guide Mode<br/>(the entry document's own sections)"] --> P["# Procedure"]
  Entry --> R["# Rules"]
  Entry --> C["# Conventions"]
```

*Figure 2. Siblings Stand in the Order the Author Wrote the Links In.*

A group stands where its first source is placed, a merged group inside the division of the document whose link placed its first member in it, as [Hierarchy](hierarchy.md#where-a-group-stands) states. A reference reaching a document already placed under the pair it puts in force places nothing more and resolves to the document where it stands; one putting another pair in force places the document in that pair's group too.

## Structural ancestors

Selecting `Detail` from an outline of `## Alpha`, `## Beta`, `### Detail` leaves `Beta` with no content to contribute. The bundle keeps `Beta` as a heading and nothing else:

```markdown
### Alpha

Selected Alpha content.

### Beta

#### Detail

Selected Detail content.
```

That heading is a **structural ancestor**: generated structure, not a dependency. Its body is not bundled, its own links are not followed, and it is not a substitute for selecting its section.

```mermaid
flowchart LR
  subgraph Source["source"]
    A["## Alpha"]
    B["## Beta"]
    D["### Detail"]
  end
  subgraph Bundle["emitted"]
    BA["### Alpha<br/>with its body"]
    BB["### Beta<br/>heading only"]
    BD["#### Detail<br/>with its body"]
  end
  A --> BA
  B --> BB
  D --> BD
```

*Figure 3. A Structural Ancestor Holds the Outline, and Nothing Else of Its Section.*

Two rules keep ancestors honest:

- Each is emitted once. If discovery later selects it as content, the heading is replaced by the real one with its body rather than published twice.
- An ancestor the generated file heading already names is not emitted at all, since the file heading stands in its place.

## Boundaries

Selected regions are separated by blank lines, and the candidate is reparsed. A boundary that would absorb content into an unintended code fence, list, block quote or HTML block is refused rather than repaired. The run does not close a fence its author left open.

## What is not a dependency

Only linked material is bundled. A shared rule reaches a bundle because a procedure links it; it is not inferred from a filename, a heading, or a document's position in a directory tree.

Inclusion makes material available. It does not authorize executing every procedure the bundle now contains, and the run makes no claim about whether an agent obeys it.
