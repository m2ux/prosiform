# Concepts

How a run works, on one page.

An instruction set for an AI agent is rarely one file: a `SKILL.md` links a procedure, and the procedure links its rules. Given a document, or one section of it, a run returns that text with everything it links to.

A run reads the files, follows the links, arranges the result, checks it and writes it out. Each section outlines one part and links the page stating it in full.

```mermaid
flowchart LR
  Entry["Entry reference<br/><i>pf SKILL.md</i>"] --> Capture["Capture each source"]
  Capture --> Closure["Resolve the closure"]
  Closure --> Arrange["Arrange groups<br/>and headings"]
  Arrange --> Validate["Validate<br/>the candidate"]
  Validate --> Publish["Publish<br/>the run folder"]
```

*Figure 1. One Run, from One Entry Reference to a Published Folder.*

## Terms

The [glossary](glossary.md) defines each term the contract uses, once.

| Term | Means |
| --- | --- |
| [**source document**](glossary.md#day-one-terms) | one Markdown file the run reads: a source for short |
| [**declaration**](glossary.md#day-one-terms) | the `prosiform` key heading a source, marking it as one a bundle carries |
| [**reference**](glossary.md#day-one-terms) | a link inside a source |
| [**section**](glossary.md#day-one-terms) | one heading and everything beneath it, up to the next heading of the same or a higher heading level |
| [**entry reference**](glossary.md#day-one-terms) | the document, section or link the command line names |
| [**bundle**](glossary.md#day-one-terms) | one Markdown document a run produces |
| [**bundle set**](glossary.md#the-act-and-the-artifact) | the entry's bundle, and one for each selection handed to another agent |
| [**run folder**](glossary.md#day-one-terms) | the folder a run publishes its bundle set into |
| run | one invocation of `pf` |

A run that hands nothing over produces a bundle set of one. The fixture [a dispatch to a target with a level names its model](../fixtures/dispatch/a-dispatch-to-a-target-with-a-level-names-its-model) produces four bundles: the entry's, and one for each of three documents it hands over.

## Source

Each Markdown file the run opens is a source, read once and held as bytes, so what the run checked is what it publishes.

The declaration sits in a source's [**frontmatter**](glossary.md#sources), the YAML block the file opens with, which never reaches the bundle. A link is followed only to a document that declares, wherever either file sits.

```mermaid
flowchart LR
  Doc["modes/review.md"]
  Doc -- "links" --> Ask{{"does the target<br/>declare prosiform?"}}
  Ask -- "declares" --> Rules["../rules.md<br/><i>followed</i>"]
  Ask -. "declares nothing" .-> Outside["../library/guide.md<br/><i>cited, not opened</i>"]
  Doc -- "read once" --> Copy["the run's copy<br/><i>bytes, hash, metadata</i>"]
```

*Figure 2. A Source Is Read Once, and Each Target's Declaration Decides Whether It Is Followed.*

In full: [Sources](writing/sources.md).

## Reference

Most references become a [**dependency**](glossary.md#references): the run pulls the target's content into the bundle and repoints the link at it. A link naming anything but a declaring Markdown document is carried as text, exactly as written.

An [**operator**](glossary.md#references) is a mark opening a link's text. Three withhold the target from this bundle:

- [**Deferral**](glossary.md#references), written `¬`. A later run bundles the target.
- [**Dispatch**](glossary.md#references), written `⇉`. The target is bundled on its own, for a sub-agent to follow.
- [**Parallel dispatch**](glossary.md#references), written `⫽`. The target is handed over with the other `⫽` links of its section.

The fourth mark, `↳`, opens a [**composition directive**](glossary.md#references), whose target is followed and lands beneath the section that writes the link.

```mermaid
flowchart LR
  Link["one link<br/>in a source"] --> Ask{"names Markdown<br/>that declares prosiform?"}
  Ask -- "no" --> Text["<b>text</b><br/><i>carried as authored</i>"]
  Ask -- "yes" --> Mark{"opens with<br/>¬ ⇉ or ⫽ ?"}
  Mark -- "nothing" --> Dep["<b>dependency</b><br/><i>content in this bundle</i>"]
  Mark -- "¬" --> Defer["<b>deferral</b><br/><i>a later run</i>"]
  Mark -- "⇉" --> Disp["<b>dispatch</b><br/><i>a bundle of its own</i>"]
  Mark -- "⫽" --> Par["<b>parallel dispatch</b><br/><i>several at once</i>"]
```

*Figure 3. A Reference Is Either Followed, Carried, or Withheld.*

In full: [References](writing/references.md) and [Operators](writing/operators.md).

## Selection

A reference names a whole document or one section, and each span it picks out is a [**region**](glossary.md#sources). Two references may name overlapping regions.

The run follows references until it reaches nothing more, keeps each region once, and settles them into one [**selection**](glossary.md#selection-and-arrangement), ordered by where each document is first named.

```mermaid
flowchart LR
  A["[Rules](../rules.md)"] --> W["whole document"]
  B["[Detail](rules.md#detail)"] --> S["one section"]
  W --> U["<b>one selection</b><br/><i>each region once</i>"]
  S --> U
  U --> O["<b>an order</b><br/><i>first reference wins</i>"]
```

*Figure 4. Overlapping References Settle into One Selection, in a Stated Order.*

A link's title can also select named [**presets**](glossary.md#sources) of its target, as [Presets](writing/presets.md#title-grammar) states. In full: [Selection](internals/selection.md).

## Hierarchy

A bundle is one Markdown document, so everything in it shares one heading tree. Each contributing source becomes one division of that tree, headed by its title: its [**file heading**](glossary.md#selection-and-arrangement). The source's own headings move down a heading level beneath it where it has not absorbed the source's title, as [Hierarchy](writing/hierarchy.md#the-basics) states.

Documents that declare one [**layout group**](glossary.md#selection-and-arrangement) in their frontmatter are merged under a single heading.

```mermaid
flowchart TB
  Bundle["<b>the bundle</b><br/><i>one heading tree</i>"]
  Bundle --> F1["# Work Planner<br/><i>a file heading</i>"]
  Bundle --> F2["# Rules<br/><i>a file heading</i>"]
  Bundle --> G["# Artifacts<br/><i>a declared layout group</i>"]
  G --> M1["## Overview<br/><i>one heading per member</i>"]
  G --> M2["## Queue<br/><i>a merged section</i>"]
```

*Figure 5. Every Source Becomes One Division, Unless It Declares a Layout Group.*

In full: [Hierarchy](writing/hierarchy.md), and [where a merged heading stands](writing/hierarchy.md#where-a-group-stands).

## Composition

A plain link gives its target a division of its own. A composition directive places the target beneath the step that needs it:

- The target's title heads a [**destination section**](glossary.md#selection-and-arrangement), one heading level below the step.
- Each directive adds a [**contribution**](glossary.md#selection-and-arrangement) beneath that heading: the target's content.

The mark requests placement and carries no other meaning. A deferred directive keeps its place, and a later run bundles its content.

```mermaid
flowchart LR
  Link["[↳ Inputs](read.md#inputs)<br/><i>in ## Prepare</i>"] -- "places" --> Dest["### Inputs<br/><i>a destination section</i>"]
  Dest --> Contrib["#### Read<br/><i>a contribution:<br/>the target's content</i>"]
  Deferred["[¬↳ Inputs](read.md#inputs)"] -. "deferred" .-> Line["[↳ Inputs](read.md#inputs)<br/><i>bundled by a later run</i>"]
```

*Figure 6. A Directive Places Its Target Beneath the Section That Writes It.*

In full: [Composition](writing/composition.md).

## Destination

Every heading the bundle emits takes a [**destination**](glossary.md#addressing): the fragment a Markdown renderer generates for it. Each bundled link is rewritten to the destination of what it named, and nothing else is rewritten.

```mermaid
flowchart LR
  subgraph Before["in the source"]
    L1["[Rules](../rules.md#tests)"]
    H1["## Tests"]
  end
  subgraph After["in the bundle"]
    H2["### Tests"]
    L2["[Rules](#tests)"]
  end
  L1 -- "resolved to" --> H1
  H1 -- "emitted as, then named" --> H2
  H2 -- "named, then followed by" --> L2
```

*Figure 7. The Heading Is Renamed Where It Lands, and the Link Follows It.*

In full: [Destinations](internals/destinations.md).

## Dispatch

A dispatch hands material to another agent: the target is bundled on its own in the same run folder, and the section that dispatched it names the bundle to follow.

```mermaid
flowchart LR
  Link["[⇉ Publish](publish.md)"] -- "withheld from<br/>the bundle carrying it" --> Target["<b>publish.bundle.md</b><br/><i>bundled on its own</i>"]
  Entry["<b>the entry's bundle</b>"] -- "a link names its file" --> Target
  Target -- "a sub-agent follows it" --> Agent["<b>the other agent</b><br/><i>its own context</i>"]
```

*Figure 8. Withheld Here, Bundled There, Followed by Another Agent.*

In full: [Dispatch](writing/dispatch.md).

## Bundle

The run writes its bundle set into one run folder, named for its entry, and swaps that folder in whole, as [Bundles](running/bundles.md#publication) states.

```mermaid
flowchart LR
  New["<b>the new set</b><br/><i>written whole beside</i>"] --> Swap["renamed onto<br/>the run folder's path"]
  Old["<b>the earlier set</b>"] -. "renamed aside first" .-> Swap
  Swap --> Done["<b>one set or the other</b><br/><i>never a mixture</i>"]
  Swap -. "earlier set<br/>could not be removed" .-> Warn["<i>published, with a warning</i>"]
```

*Figure 9. The Whole Set Is Written, Then Swapped In.*

A run given `--ledger` adds its [**ledger**](glossary.md#the-act-and-the-artifact) to the run folder in the same swap, as [Ledger](running/ledger.md) states.

## Validation

The run publishes nothing before every bundle of the set is built and has passed [**validation**](glossary.md#checking-and-delivery).

A bundle built and not yet published is a [**candidate**](glossary.md#the-act-and-the-artifact), held to a fixed list of properties. A failing run writes nothing, and reports a [**diagnostic**](glossary.md#checking-and-delivery) on standard error, with a stable code and an [exit status](../invocation.md#diagnostics).

```mermaid
flowchart TB
  Candidate["<b>the candidate</b><br/><i>built, not yet published</i>"] --> Checks{"every invariant<br/>holds?"}
  Checks -- "yes" --> Publish["<b>published</b><br/><i>exit 0</i>"]
  Checks -- "no" --> Nothing["<b>nothing written</b><br/><i>diagnostics on stderr, exit 1–4</i>"]
```

*Figure 10. Checked Before Written, and a Failure Writes Nothing.*

In full: [Validation](internals/validation.md) for each property, and [Diagnostics](running/diagnostics.md) for each code.

## Next

[Sources](writing/sources.md) states what makes a file a source.
