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

A document declares its presets, as [Sources](sources.md#frontmatter) states, and each reference reaching it decides which of them are in force. The design's [Presets](https://github.com/m2ux/prosiform/blob/25b9048ed3bb710ee428c76492fa15ce772732c0/artifacts/planning/2026-10-17-prosiform-v1/design.md#presets) section states every rule in full.

- **`default` always applies.** A document's `default` preset is in force wherever it is bundled. The tag `default` selects no named preset, and a document whose references select none bundles under `default` alone, unless one of its alternatives changes the selected content, as the rule below on alternatives states.
- **A link title selects complete names.** `[Plan](guide.md#plan "checks,draft")` selects the destination's `checks` and `draft` presets. Split the title on literal commas, trim surrounding Unicode whitespace, compare without case, and ignore empty, repeated and unknown ordinary names. Tokens beginning with `?` are selector requests, validated as [References](references.md#the-pick-token) states. Matching follows declaration order. `Checks and Draft` is one complete name, not two tags, and the list has no escape or quoting syntax for a comma inside a name. Shell quotes keep one argument together; they do not change this list grammar. Headings and visible labels supply no selection; a preamble link selects by its title like any other link.
- **An entry selects as its link does.** `pf '[Plan](guide.md#plan "checks,draft")'` supplies the same selection, the operator marks opening a link entry ignored. A plain path, as in `pf guide.md#plan`, selects no named preset.
- **Selected presets layer over `default`.** A selected preset's `group` pair holds over `default`'s, and its substitute for a `subst` key holds over `default`'s for that key. The presets one tag list selects union their settings, and two of them stating different `group` pairs, or mapping one `subst` key to two substitutes, fail the run with `E_INVALID_USAGE` and exit status 2, naming both presets.
- **A preset governs its own document.** The presets in force decide the group a document's selected content joins, as [Hierarchy](hierarchy.md#groups) states, and the target each link it writes resolves to. A document it links is governed by that document's own presets, as its incoming link title selects them, and a dispatched or deferred target by its own when it is bundled. The run's stubs alone reach further, as the rule below on stubs states.
- **Each link selects for itself.** Two links reaching one document may put different presets of it in force, and one run then places that document under each `group` pair they select.
- **A document declares local alternatives.** A preset holding `choice` is an [alternative](glossary.md#sources), with a choice line stating when to pick it and a local choice group identifying its exclusive set. [Sources](sources.md#frontmatter) states both declaration forms. A title selects alternatives by their complete names; an entry's `--pick` answers a requested group. Ordinary presets remain additive, and an alternative's routing pairs govern only its declaring document.
- **Each relevant choice group has one selected member.** Count each local group on the union of the presets the carrying references select in that bundle, and each composed copy on its own presets. A group is relevant where an alternative routes a link in selected content or changes a carried document's layout; layout places no composed copy. Several selected members of one group fail even when it is irrelevant. Missing or conflicting choices fail with `E_ALTERNATIVE_UNRESOLVED`, exit 2, listing all affected groups in first-alternative declaration order and each group's alternatives with their choice lines. An irrelevant group needs no member, while an explicit alternative still selects its preset. Independent groups can each supply one alternative; ordinary presets and entry stubs retain their own scope.
- **Requests and picks resolve before preset union.** Validate selector tokens in lexical order of their trimmed Unicode-case-folded raw spelling, then picks in command-line order, then group cardinality and the dispatch open-group limit, and finally selected-preset layout and routing conflicts. A missing requested group needs one `--pick`; a missing unrequested relevant group needs an alternative in the title. One report aggregates both kinds with their own remedies. [References](references.md#the-pick-token) states selector refusals, and [Dispatch](dispatch.md#briefs) states how a brief retains fixed choices independently of the open group.
- **The entry declares the run's stubs.** A preset holding `stub` is a [stub](glossary.md#sources), which binds trial material. The run's entry alone declares stubs, and each name in its title selects the stub so named: `pf '[Plan](guide.md "recorded")'` puts the entry's `recorded` stub in force. A stub's `subst` pairs redirect the links of every document the run bundles, in every bundle, dispatched bundles among them, whatever reference reaches the document, and a stub's pair holds over a pair of the document writing the link for one key, since a trial exists to replace the material it names. A `stub` preset in any other document the run bundles fails the run with `E_STUB_OFF_ENTRY` and exit status 1, publishing nothing, so a document under test carries no trial material; a stage tested alone is entered through a small entry of its own, a shim, that declares the stubs and dispatches it. The entry's names select no ordinary preset and no alternative beyond the entry's own document, so those keep the selection their reaching links give them. A stub in force is one of the entry's named presets, so it joins the [preset qualifier](bundles.md#derived-names) of the entry's bundle.
- **A deferral carries the run's names.** A deferred link is published with the run's names in its title, after the tags its author wrote, so the run that bundles it, whose entry is the deferred target, selects that target's stubs of the same names; the pairs of this run's entry reach this run alone. Under `pf '[Plan](guide.md "recorded")'`, `[¬ Review](review.md "checks")` publishes `[Review](review.md "checks, recorded")`. Selector tokens survive where authored on the target reference and supply no carried run name. A name the title already states is not repeated, and one naming a preset of the target other than a stub is left out, since the later run's entry title would select it. A deferring diagram link's tooltip and a deferred directive's `↳` line carry the names the same way, a deferring diagram link carrying no tooltip gaining one after its destination that holds them.
- **A preset nothing selected warns.** A preset of a document the run's bundles carry that no reference reaching it selected, in any bundle of the run, raises `W_PRESET_UNUSED`, naming the document and the preset, and the run publishes at exit status 0. `default` is never unused, an alternative no reference picked raises none, because a set of alternatives leaves at least all but one unpicked wherever its document is bundled, and a stub nothing selected raises none, because only a trial selects the material it binds. A document reached only through a deferral raises none: the run bundling the deferral reads its presets.

## Independent Choices In Practice

The [local-choice-groups example](../example/local-choice-groups/README.md) binds a component independently of its test. Its worker declares two named groups and an ordinary layout preset; its entry alone declares the recorded-data stub. The [harness/profile source](../example/local-choice-groups/harness-profiles/workflow.md) routes two harnesses and two profiles through explicit local links, with every pairing available. Choosing a profile in that source governs its own links; the group name grants no wider configuration scope.

## The substitution mapping

A `subst` pair states that a link names something else, so a document routes a link to the material a preset selects, and a trial builds a bundle against stand-in material without the tree under test being edited. The design's [Link classification and resource handling](https://github.com/m2ux/prosiform/blob/25b9048ed3bb710ee428c76492fa15ce772732c0/artifacts/planning/2026-10-17-prosiform-v1/design.md#link-classification-and-resource-handling) section states the mapping in full. A preset's `subst` is the only channel a substitution has, and a document whose presets in force state none bundles its links as authored. The [project-lifecycle example](../example/project-lifecycle/README.md) binds a skill's engineering lifecycle this way: one document's presets each substitute a different SDLC's practice for the default its links name, and the skill's entry selects one preset by a tagged link.

A document's group is written once, so its links resolve through the `subst` pairs of every preset the references bundling it put in force, by whichever of them reached it: a pair one reference selects redirects a link in content another reference bundled. Two of those presets mapping one key to two substitutes fail the run with `E_INVALID_USAGE` and exit status 2. A section a directive composes, or a dispatch carries as its brief, is a copy of its own, so its links resolve through the pairs of its target's `default` and of the presets that directive or dispatch selects alone, as [Composition](composition.md#presets-and-subst) states: those presets put nothing in force for the group, and two copies mapping one key to two substitutes each publish with their own. The pairs reach only the links that document writes; a document it links, a substitute and a dispatched target each resolve their links under their own presets, so a substitute's fragment-only link names a section of that substitute.

A key is the identity a reference normalized to, so `./rules.md` and `rules.md` name one key. A key carrying a fragment redirects that section alone and takes precedence over a key naming the whole document, which covers the document and every fragment of it. The key resolves from the declaring document's directory, as every other path it writes does, so one declaration reads the same wherever the run starts. The substitute resolves as a link written in the key's document would: from the key's directory, so a substitute beside its key is written as its file name, as `{../references/rules.md: strict-rules.md}`, and a substitute naming a section alone names a section of the key's document, as `{rules.md#strict: "#lenient"}`. A side carrying `..` reaches a document above the working directory.

The mapping is consulted before the target is asked whether it declares, so a key naming a document that declares nothing, or none at all, makes the reference a dependency on the substitute. The substitute is the target outright: its title, its group and depth, its own declaration and its own links are the ones the run uses, and the bundle reads as if the author had written its path in the link. A pair redirects a deferred, dispatched or composing link as it does any other.

An entry reference is written by no document, so no pair redirects it: the run bundles the document it names and is named for the path the caller wrote. The pairs of the run's stubs are the entry's, so their keys resolve from the entry and are in force for the links every document of the run writes, as [the rule on stubs](#presets-in-force) states. A pair is used only by a link in content the run selected. A stub's pair stands in for material under test, so the run flags it: one a link used warns with `W_SUBST_USED` once, at the first link that used it, naming that link, the identity it would have resolved to and the substitute, and one no link used, even a pair whose only link sits in a heading outside the selection, warns with `W_SUBST_UNUSED`, naming its document.

Every other pair, one `default`, an ordinary preset or an alternative states, is a [routing pair](glossary.md#sources): it routes its document's links where its author declared, so a link using it raises nothing. It warns with `W_SUBST_UNUSED` only where no link its document writes names its key, and a pair whose link sits in a section the run did not bundle stays silent. A stub's pair mapping a key a document routes holds, as [the rule on stubs](#presets-in-force) states, and warns as a stand-in.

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
