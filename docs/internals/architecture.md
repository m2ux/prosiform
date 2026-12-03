# Architecture

The modules a run passes through.

The build lives in `src/prosiform`. Each module does one job and hands its result to the next, and this page names each one. [Concepts](../concepts.md) outlines the run those modules carry out, and the [glossary](../glossary.md) defines the terms the table uses.

## Modules

A run passes through the modules below. The package's `__init__` stands beside them and names the [**profile**](../glossary.md#the-act-and-the-artifact). `cli` drives the run and calls the stages in turn, and no other module calls back into it.

| Module | Responsibility |
| --- | --- |
| `cli` | The `pf` command: reads the command line and its budgets, builds the entry's bundle and each dispatched one, puts presets and `subst` pairs in force, refuses misplaced operators and directives, and publishes the run folder. |
| `access` | Reads a source, or its frontmatter alone, through a rooted, no-follow directory walk, never past the budget it is given. |
| `source` | Holds one source: removes its byte-order mark and frontmatter, indexes its headings and their slugs, and lists its regions and the links it uses. |
| `metadata` | Decodes a frontmatter block's YAML into conversion settings: each preset's `group` pair, `subst` pairs, `choice`, `stub`, `brief`, `level` and `levels`. |
| `listing` | Renders decoded presets, local choice groups and stubs as a human-readable declaration listing. |
| `choice_groups` | Resolves local alternative cardinality, selector requests and entry picks before selected presets are combined. |
| `entry` | Reads the command-line entry: a published Markdown link, `click` line or class diagram `link` line, through the readers that read an authored link, or a plain path. |
| `tags` | Normalizes complete preset-name lists, identifies selector requests and validates printable single-line names. |
| `marks` | Reads the operator marks a link's text opens with, a diagram link's element text among them. |
| `profile` | Configures the `prosiform-markdown` parser, reads the diagram links in `mermaid` fences as uses, and refuses what the profile does not admit. |
| `closure` | Normalises each reference from the file that writes it, classifies it by its target's declaration, and reads its operators and any directive label. |
| `bundle` | Builds one file group per contributing source from its selected regions, under a file heading and with any structural ancestors, and joins the groups into the candidate behind the `§ Instructions` heading and the run-pf line. |
| `grouping` | Merges the members of a declared layout group under one heading, with their overview and variants. |
| `preamble` | Groups the title and introduction of each fragment-selected document beneath its parent folder, and resolves its preamble links to carried destinations. |
| `composition` | Places each composition directive's target in a destination section beneath the section that writes it, and builds the brief a dispatch carries. |
| `dispatch` | Inserts the dispatch-set sub-sections, and finds dispatch cycles, deep chains and self-dispatch. |
| `rewrite` | Rewrites each bundled link to its destination, turns reference-style uses into inline links, and drops definitions. |
| `heading` | Title-cases every heading the bundle generates. |
| `provenance` | Records the source range or generated heading each part of the candidate came from. |
| `pruning` | Omits empty generated wrappers while retaining authored and addressed structure. |
| `candidate` | Reparses the candidate and holds it to its provenance before anything is published. |
| `ledger` | Projects a build's capture and provenance records into its ledger, writes the ledger as YAML with its digest, and reads a published ledger back as data. |
| `limits` | Declares the eight budgets and counts each against its boundary. |
| `diagnostics` | Writes the diagnostic stream as text or JSON. |

A source's bytes become its content and settings, then the parser's tokens and uses, then classified references. The arranging modules turn the selection into groups. They rewrite each link as a group is built, and record its [**provenance**](../glossary.md#checking-and-delivery): which source region produced which span of output.

Validation reads that record against the reparsed [**candidate**](../glossary.md#the-act-and-the-artifact), and `cli` publishes what passes.

Under `--ledger`, `ledger` projects the captured sources and the provenance record into the run's [**ledger**](../glossary.md#the-act-and-the-artifact), which `cli` publishes with the bundles.

`limits`, `diagnostics` and `heading` serve every stage. The modules on the main line each hand the next what they made.

```mermaid
flowchart LR
  Access["access<br/><i>bytes</i>"] --> Source["source · metadata<br/><i>content, settings, headings</i>"]
  Source --> Profile["profile<br/><i>tokens and uses</i>"]
  Profile --> Closure["closure<br/><i>classified references</i>"]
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

[Selection](selection.md): how the run settles what each bundle carries, and in what order.
