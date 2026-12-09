# Concepts

How a run works, on one page.

An instruction set for an AI agent is rarely one file: a `SKILL.md` links a procedure, and the procedure links its rules. Given a document, or one section of it, a run returns that text with everything it links to. Each section here outlines one part of a run and links the page stating it in full.

```mermaid
flowchart LR
  Entry["Entry reference<br/><i>pf SKILL.md</i>"] --> Capture["Capture each source"]
  Capture --> Closure["Resolve the closure"]
  Closure --> Arrange["Arrange groups<br/>and headings"]
  Arrange --> Validate["Validate<br/>the candidate"]
  Validate --> Publish["Publish<br/>the run folder"]
```

*Figure 1. One Run, from Entry Reference to Published Folder.*

## Terms

The [glossary](glossary.md) defines every term.

| Term | Means |
| --- | --- |
| [**source document**](glossary.md#day-one-terms) | one Markdown file the run reads: a source for short |
| [**declaration**](glossary.md#day-one-terms) | the `prosiform` key heading a source, marking it as one a bundle carries |
| [**reference**](glossary.md#day-one-terms) | a link inside a source |
| [**section**](glossary.md#day-one-terms) | one heading and everything beneath it, up to the next heading of the same or a higher level |
| [**entry reference**](glossary.md#day-one-terms) | the document, section or link the command line names |
| [**bundle**](glossary.md#day-one-terms) | one Markdown document a run produces |
| [**bundle set**](glossary.md#the-act-and-the-artifact) | the entry's bundle, and one for each selection handed to another agent |
| [**run folder**](glossary.md#day-one-terms) | the folder a run publishes its bundle set into |
| run | one invocation of `pf` |

A run that hands nothing over produces a bundle set of one. The fixture [a dispatch to a target with a level names its model](../fixtures/dispatch/a-dispatch-to-a-target-with-a-level-names-its-model) produces four.

## Source

[Sources](writing/sources.md#the-basics) explains how a declaration in [**frontmatter**](glossary.md#sources) affects what the run reads.

```mermaid
flowchart LR
  Doc["modes/review.md"]
  Doc -- "links" --> Ask{{"does the target<br/>declare prosiform?"}}
  Ask -- "declares" --> Rules["../rules.md<br/><i>followed</i>"]
  Ask -. "declares nothing" .-> Outside["../library/guide.md<br/><i>citation</i>"]
  Doc -- "read once" --> Copy["the run's copy<br/><i>bytes, hash, metadata</i>"]
```

*Figure 2. A Target's Declaration Decides Whether It Is Followed.*

In full: [Sources](writing/sources.md).

## Reference

[References](writing/references.md) traces which links become [**dependencies**](glossary.md#references). [Operators](writing/operators.md) explains the marks that shape what the run publishes.

```mermaid
flowchart LR
  Link["one link<br/>in a source"] --> Ask{"names Markdown<br/>that declares prosiform?"}
  Ask -- "no" --> Text["<b>text</b><br/><i>carried as authored</i>"]
  Ask -- "yes" --> Mark{"opens with<br/>¬ → ⇉ or ⫽ ?"}
  Mark -- "nothing" --> Dep["<b>dependency</b><br/><i>content in this bundle</i>"]
  Mark -- "¬" --> Defer["<b>deferral</b><br/><i>a later run</i>"]
  Mark -- "→" --> Follow["<b>same-agent bundle link</b><br/><i>a plain link to a generated bundle</i>"]
  Mark -- "⇉" --> Disp["<b>dispatch</b><br/><i>a bundle of its own</i>"]
  Mark -- "⫽" --> Par["<b>parallel dispatch</b><br/><i>a dispatch-set entry</i>"]
```

*Figure 3. A Reference Is Followed, Carried or Withheld.*

In full: [References](writing/references.md) and [Operators](writing/operators.md).

## Selection

A reference names a whole document or one section, and each span it picks out is a [**region**](glossary.md#sources). The run follows references until it reaches nothing more, and settles the regions into one [**selection**](glossary.md#selection-and-arrangement).

```mermaid
flowchart LR
  A["[Rules](../rules.md)"] --> W["whole document"]
  B["[Detail](rules.md#detail)"] --> S["one section"]
  W --> U["<b>one selection</b><br/><i>each region once</i>"]
  S --> U
  U --> O["<b>an order</b><br/><i>first reference wins</i>"]
```

*Figure 4. Overlapping References Settle into One Ordered Selection.*

A link's title can also select named [**presets**](glossary.md#sources) of its target, as [Presets](writing/presets.md#title-grammar) states. In full: [Selection](internals/selection.md).

## Hierarchy

A bundle shares one heading tree. Each contributing source becomes one division of it under its [**file heading**](glossary.md#selection-and-arrangement), and documents declaring one [**layout group**](glossary.md#selection-and-arrangement) are merged under a single heading.

```mermaid
flowchart TB
  Bundle["<b>the bundle</b><br/><i>one heading tree</i>"]
  Bundle --> F1["# Work Planner<br/><i>a file heading</i>"]
  Bundle --> F2["# Rules<br/><i>a file heading</i>"]
  Bundle --> G["# Artifacts<br/><i>a declared layout group</i>"]
  G --> M1["## Overview<br/><i>one heading per member</i>"]
  G --> M2["## Queue<br/><i>a merged section</i>"]
```

*Figure 5. One Division per Source or Layout Group.*

In full: [Hierarchy](writing/hierarchy.md), and [where a merged heading stands](writing/hierarchy.md#where-a-group-stands).

## Composition

A plain link gives its target a division of its own. A composition directive places the target beneath the step that needs it: its title heads a [**destination section**](glossary.md#selection-and-arrangement), and its content is a [**contribution**](glossary.md#selection-and-arrangement) beneath that.

```mermaid
flowchart LR
  Link["[↳ Inputs](read.md#inputs)<br/><i>in ## Prepare</i>"] -- "places" --> Dest["### Inputs<br/><i>a destination section</i>"]
  Dest --> Contrib["#### Read<br/><i>a contribution:<br/>the target's content</i>"]
  Deferred["[¬↳ Inputs](read.md#inputs)"] -. "deferred" .-> Line["[↳ Inputs](read.md#inputs)<br/><i>bundled by a later run</i>"]
```

*Figure 6. A Directive Places Its Target Beneath Its Section.*

In full: [Composition](writing/composition.md).

## Destination

Every heading the bundle emits takes a [**destination**](glossary.md#addressing), the fragment a Markdown renderer generates for it, and each bundled link is rewritten to the destination of what it named.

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

*Figure 7. The Link Follows Its Heading.*

In full: [Destinations](internals/destinations.md).

## Dispatch

```mermaid
flowchart LR
  Link["[⇉ Publish](publish.md)"] -- "withheld from<br/>the bundle carrying it" --> Target["<b>publish.bundle.md</b><br/><i>bundled on its own</i>"]
  Entry["<b>the entry's bundle</b>"] -- "a link names its file" --> Target
  Target -- "has material for" --> Agent["<b>the other agent</b><br/><i>its own context</i>"]
```

*Figure 8. A Dispatch Has Its Own Bundle.*

In full: [Dispatch](writing/dispatch.md).

## Bundle

The run folder is the result of [publication](running/bundles.md#publication).

```mermaid
flowchart LR
  Entry["SKILL.bundle.md"] --> Set["bundle set"]
  Procedure["procedure.bundle.md"] --> Set
  Set --> Folder["published run folder"]
```

*Figure 9. Both Bundles Belong to the Same Run.*

[Ledger](running/ledger.md) describes a run's optional [**ledger**](glossary.md#the-act-and-the-artifact).

## Validation

[Validation](internals/validation.md) describes the checks on a [**candidate**](glossary.md#the-act-and-the-artifact). [Diagnostics](running/diagnostics.md) explains a refusal.

```mermaid
flowchart TB
  Candidate["<b>the candidate</b><br/><i>built, not yet published</i>"] --> Checks{"every invariant<br/>holds?"}
  Checks -- "yes" --> Publish["bundle is ready"]
  Checks -- "no" --> Report["diagnostic describes the failure"]
```

*Figure 10. A Candidate Has to Pass Validation.*

In full: [Validation](internals/validation.md) and [Diagnostics](running/diagnostics.md).

## Next

[Sources](writing/sources.md): what makes a file a source.
