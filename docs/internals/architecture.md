# Architecture

The modules a run passes through.

The build lives in `src/prosiform`, one job to a module. [Concepts](../concepts.md) outlines the run, and the [glossary](../glossary.md) defines the table's terms.

## Modules

The package's `__init__` names the [**profile**](../glossary.md#the-act-and-the-artifact). `cli` calls the stages in turn, and no other module calls back into it.

| Module | Responsibility |
| --- | --- |
| `cli` | Reads the command line and its budgets, builds the entry's bundle and each dispatched one, puts presets and `subst` pairs in force, refuses misplaced operators and directives, and publishes the run folder. |
| `access` | Reads a source, or its frontmatter alone, through a rooted, no-follow directory walk, never past its budget. |
| `source` | Holds one source: removes its byte-order mark and frontmatter, indexes its headings and their slugs, and lists its regions and the links it uses. |
| `metadata` | Decodes YAML declarations from document frontmatter and settings files into presets. |
| `structured` | Reads captured YAML and JSON as typed data with exact numbers and located diagnostics. |
| `data_selection` | Resolves exact mapping paths against shared source captures. |
| `imports` | Resolves settings files and flattens their effective values into receiving presets before selection. |
| `listing` | Renders decoded presets, choice groups, stubs and imported values with their origins. |
| `choice_groups` | Resolves local alternative cardinality, selector requests and entry picks before selected presets are combined. |
| `entry` | Reads the command-line entry: a published Markdown link, `click` line or class diagram `link` line, through the readers that read an authored link, or a plain path. |
| `tags` | Normalizes complete preset-name lists, identifies selector requests and validates printable single-line names. |
| `marks` | Reads the operator marks a link's text opens with, a diagram link's element text among them. |
| `profile` | Configures the `prosiform-markdown` parser, reads the diagram links in `mermaid` fences as uses, and refuses what the profile does not admit. |
| `closure` | Normalises each reference from the file that writes it, classifies it by its target's declaration, and reads its operators and any directive label. |
| `data_links` | Resolves eligible data pointers and gives repeated selections a shared literal destination. |
| `bundle` | Builds one file group per contributing source from its selected regions, under a file heading with any structural ancestors, and joins the groups into the candidate behind the `§ Instructions` heading and the run-pf line. |
| `grouping` | Merges the members of a declared layout group under one heading, with their overview and variants. |
| `preamble` | Groups the title and introduction of each fragment-selected document beneath its parent folder, and resolves its preamble links to carried destinations. |
| `composition` | Places each composition directive's target in a destination section beneath the section that writes it, and builds the brief a dispatch carries. |
| `dispatch` | Inserts the lifted-brief and pick sub-sections, and finds dispatch cycles, deep chains and self-dispatch. |
| `rewrite` | Rewrites each bundled link to its destination, turns reference-style uses into inline links, and drops definitions. |
| `heading` | Title-cases every heading the bundle generates. |
| `provenance` | Records the source range or generated heading behind each part of the candidate. |
| `pruning` | Omits empty generated wrappers, retaining authored and addressed structure. |
| `candidate` | Reparses the candidate and holds it to its provenance before anything is published. |
| `ledger` | Projects a build's capture and provenance records into its ledger, writes it as YAML with its digest, and reads a published ledger back as data. |
| `limits` | Declares the [resource budgets](../design.md#resource-limits) and checks their limits. |
| `diagnostics` | Writes the diagnostic stream as text or JSON. |

The arranging modules rewrite each link as a group is built, and record its [**provenance**](../glossary.md#checking-and-delivery). Validation reads that record against the reparsed [**candidate**](../glossary.md#the-act-and-the-artifact). `ledger` projects the captured sources and that record into the run's [**ledger**](../glossary.md#the-act-and-the-artifact).

`limits`, `diagnostics` and `heading` serve every stage.

```mermaid
flowchart LR
  Access["access<br/><i>bytes</i>"] --> Source["source · metadata<br/><i>content, settings, headings</i>"]
  Source --> Profile["profile<br/><i>tokens and uses</i>"]
  Profile --> Closure["closure · data_links<br/><i>resolved references</i>"]
  Closure --> Arrange["bundle · grouping<br/>composition · dispatch · rewrite<br/><i>groups</i>"]
  Arrange --> Candidate["candidate<br/><i>a validated bundle</i>"]
  Arrange -. "records" .-> Provenance["provenance"]
  Provenance -. "read by" .-> Candidate
  Candidate --> Publish["cli<br/><i>the run folder</i>"]
  Provenance -. "projected by" .-> Ledger["ledger<br/><i>under --ledger</i>"]
  Ledger -.-> Publish
```

*Figure 1. Each Module Hands the Next What It Made.*

## Next

[Selection](selection.md) states what each bundle carries, in what order.
