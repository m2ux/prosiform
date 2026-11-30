# Architecture Overview — Build Ledger

> architecture-overview · [m2ux/prosiform#905](https://github.com/m2ux/prosiform/pull/905) · 2026-11-30

## Summary

A run given `--ledger` publishes `ledger.yaml`, a YAML record of what the build read, selected and wrote, and its SHA-256 digest beside its bundles; `-c --ledger` writes the same ledger to standard output. `pf --verify FOLDER` reads a published folder back and reports each source, bundle or ledger that no longer matches. The change lands in the command line (`cli`), a new `ledger` module and the records the bundler already keeps, and gives a caller evidence it can hold a published set to.

## Structure

The command line gathers what each bundle carried while it bundles, hands those records to `ledger` to project and serialize, and publishes the text in the same folder swap as the bundles. Verification reads the ledger back through the frontmatter reader and the build's rooted file access. The corpus runner holds every fixture's expected ledger to the published JSON Schema.

```mermaid
---
title: Components — Build Ledger
---
flowchart LR
    Operator([Operator])

    subgraph CLI [cli]
        Execute[execute]
        BundleOne[bundle_one / compose]
        LedgerText[ledger_text]
        Publication[publication / publish_folder]
        Verify[verify / verified]
    end

    subgraph Records [Capture records]
        Closure[closure: Redirects, level_origins]
        Dispatch[dispatch: links_in, Dispatched]
        Provenance[provenance: Deferral]
    end

    subgraph LedgerArea [ledger]
        Project[project / serialize / digest]
        Read[read / SHAPE]
    end

    Metadata[metadata.loaded]
    Access[access.read_source]
    Folder[(run folder)]

    subgraph Corpus [checks]
        Runner[runner / manifests]
        Schema[(ledger.schema.json)]
    end

    Operator -->|pf --ledger| Execute
    Operator -->|pf --verify| Verify
    Execute -->|bundles| BundleOne
    BundleOne -->|records links, deferrals, substitutions| Records
    Execute -->|Bundled list, captures| LedgerText
    LedgerText -->|project, serialize| Project
    Project -->|level origins| Closure
    Execute -->|bundles, ledger, digest| Publication
    Publication -->|swap in whole| Folder
    Verify -->|digest, read| Read
    Read -->|parse YAML| Metadata
    Verify -->|rooted no-follow reads| Access
    Access -->|bytes| Folder
    Runner -->|validate expected ledger| Schema

    style Execute fill:#c8e6c9,stroke:#2e7d32
    style BundleOne fill:#c8e6c9,stroke:#2e7d32
    style LedgerText fill:#c8e6c9,stroke:#2e7d32
    style Publication fill:#c8e6c9,stroke:#2e7d32
    style Verify fill:#c8e6c9,stroke:#2e7d32
    style Closure fill:#c8e6c9,stroke:#2e7d32
    style Dispatch fill:#c8e6c9,stroke:#2e7d32
    style Provenance fill:#c8e6c9,stroke:#2e7d32
    style Project fill:#c8e6c9,stroke:#2e7d32
    style Read fill:#c8e6c9,stroke:#2e7d32
    style Metadata fill:#c8e6c9,stroke:#2e7d32
    style Runner fill:#c8e6c9,stroke:#2e7d32
    style Schema fill:#c8e6c9,stroke:#2e7d32
    style Access fill:#f5f5f5,stroke:#9e9e9e
    style Folder fill:#f5f5f5,stroke:#9e9e9e
```

### cli

- **`Bundled`.**
  The record of one built bundle. It now also holds its groups' provenance `records`, the sources it `read`, its `entry` reference, the `references` and `placed` references of each document, its `dispatches` and its `deferrals`.
- **`bundle_one` and `compose`.**
  Build one bundle. `compose` returns each written dispatch link once per target it reaches, the groups it assembled and the deferrals `published_deferrals` reads from them; `bundle_one` gives the bundle its own substitution record through `Substitution.bundled`.
- **`ledger_text`.**
  Projects and serializes the run's ledger before anything is written; a record it cannot write fails the run with `E_PUBLICATION_FAILED`.
- **`publication` and `publish_folder`.**
  Stage every file, bundles plus the `beside` pair `ledger.yaml` and `ledger.yaml.sha256`, in one sibling folder and swap it in whole.
- **`verify`, `verified`, `held_sources`, `held_bundles`.**
  Hold one published folder to its digest, its ledger, the sources it names and the bundles in the folder, one diagnostic per differing path.

### Capture records

- **`closure.Redirects.bundled`.**
  A bundle's own substitution record, which passes every record on to the run's, so run warnings still see the whole run.
- **`closure.level_origins`.**
  The level map with the presets holding each level; `level_map` reads it.
- **`dispatch.links_in`, `Written`, `Dispatched`.**
  `links_in` reads every link a region writes before classification; `Dispatched` pairs one dispatch link with the bundle files it reaches.
- **`provenance.Deferral`.**
  One deferring link a bundle publishes: where it is written, its target, the run names its title carries and the link as published. `Composing.activation` records one for a deferred directive.

### ledger

- **`project`, `serialize`, `digest`.**
  The ledger as ordered data from the run's `Bundled` records and captures, its YAML text with every string double-quoted, and the `sha256sum` line for its bytes. A carried source with no captured bytes raises `Unrecorded`; a served substitution no pair in force declares raises `Undeclared`.
- **`read` and `SHAPE`.**
  Schema `1` stated in the build: `read` parses a ledger through `metadata.loaded` and refuses another schema, a departure from `SHAPE`, or a bundle or source named twice, raising `Illegible`.

### checks

- **`runner.compare_published_ledger` and `compare_ledger`.**
  Hold a fixture's `expected.ledger` to `fixtures/ledger.schema.json`, compare it as data with the build version set aside, and hold the digest to its checksum line. Triage files ledger drift as stream drift.

## Behaviour

Two flows: publishing a ledger with a run, and verifying a published folder.

### Publish a Ledger

`pf --ledger ENTRY` starts it; it yields the run folder holding the bundles, `ledger.yaml` and its digest.

```mermaid
---
title: Sequence — Publish a Ledger
---
sequenceDiagram
    actor Operator
    participant Execute as cli.execute
    participant BundleOne as cli.bundle_one
    participant LedgerText as cli.ledger_text
    participant Project as ledger.project
    participant Publication as cli.publication
    participant Folder as run folder

    Operator->>Execute: pf --ledger ENTRY
    Execute->>BundleOne: build entry and dispatched bundles
    BundleOne-->>Execute: Bundled records
    Execute->>Execute: recheck captured sources
    Execute->>LedgerText: bundles, captures, folder
    LedgerText->>Project: invocation, bundles, captures
    Project-->>LedgerText: ordered ledger data
    LedgerText-->>Execute: serialized YAML
    Execute->>Publication: bundles, beside ledger and digest
    Publication->>Folder: stage all files, swap in whole
    Execute-->>Operator: exit 0
```

- **Projection before writing.**
  `ledger_text` runs after `recheck` and before `publication`, so a ledger the run cannot write leaves any earlier set standing.
- **One swap.**
  The ledger and digest are staged with the bundles; the folder that stands holds all of them or the earlier set.
- **Check mode.**
  Under `-c` nothing is staged and `publish_encoded` writes the ledger's UTF-8 bytes to standard output, equal to the published file.

### Verify a Published Set

`pf --verify FOLDER` starts it; it yields one diagnostic per differing path and exit `1`, or nothing and exit `0`.

```mermaid
---
title: Sequence — Verify a Published Set
---
sequenceDiagram
    actor Operator
    participant Verify as cli.verify
    participant Verified as cli.verified
    participant Read as ledger.read
    participant Access as access.read_source
    participant Held as held_sources / held_bundles

    Operator->>Verify: pf --verify FOLDER
    Verify->>Verified: working directory, folder
    Verified->>Access: read ledger.yaml.sha256
    Verified->>Access: read ledger.yaml
    Verified->>Verified: hold bytes to digest
    Verified->>Read: decoded ledger text
    Read-->>Verified: data held to schema 1
    Verified->>Held: source rows, bundle rows
    Held->>Access: rooted no-follow reads
    Held-->>Verified: mismatch diagnostics
    Verified-->>Verify: findings
    Verify-->>Operator: diagnostics, exit 0 or 1
```

- **Digest first.**
  A ledger that differs from its digest, or stands without one, is reported and never parsed.
- **Usage.**
  `--verify` beside an entry or any option but `-d`, or given twice, is `E_INVALID_USAGE` before any file is read.
- **Sources from the working directory.**
  Sources are re-read as the build reads them, parent segments walked; an absolute path or a symbolic link keeps the build's own code.

## What Changed

### cli

- **Publication.**
  `--ledger` adds the ledger and digest to the run folder's swap, or the ledger to standard output under `-c`.
- **Verification.**
  `--verify FOLDER` holds a published folder to its ledger, with `E_LEDGER_MISMATCH` and `E_LEDGER_NOT_FOUND`.

### Capture records

- **Per-bundle facts.**
  Each bundle keeps its provenance, its dispatch links, its deferrals and its own substitutions, and the level map keeps the presets holding each level.

### ledger

- **New module.**
  Projection, serialization, digest and the schema-1 reader.

### checks and corpus

- **Ledger fixtures.**
  `expected.ledger` in a manifest, `fixtures/ledger.schema.json`, and the publication, check-mode, failure, row and verification fixtures under `fixtures/ledger/`.

## Reading Order

1. **[src/prosiform/cli.py — execute](https://github.com/m2ux/prosiform/blob/90fc2ee309058729bb1ab732c2058d45be6d1b5e/src/prosiform/cli.py#L5580-L5715)** — where `--verify` branches off and `--ledger` is projected and published.
2. **[src/prosiform/cli.py — ledger_text](https://github.com/m2ux/prosiform/blob/90fc2ee309058729bb1ab732c2058d45be6d1b5e/src/prosiform/cli.py#L5717-L5742)** — the one call into the projection and its failure.
3. **[src/prosiform/ledger.py — project](https://github.com/m2ux/prosiform/blob/90fc2ee309058729bb1ab732c2058d45be6d1b5e/src/prosiform/ledger.py#L706-L766)** — the ledger's shape, then `bundle`, `carried` and `substitutions` above it.
4. **[src/prosiform/cli.py — Bundled and bundle_one](https://github.com/m2ux/prosiform/blob/90fc2ee309058729bb1ab732c2058d45be6d1b5e/src/prosiform/cli.py#L5139-L5216)** — the records the projection reads.
5. **[src/prosiform/cli.py — published_deferrals](https://github.com/m2ux/prosiform/blob/90fc2ee309058729bb1ab732c2058d45be6d1b5e/src/prosiform/cli.py#L2664-L2748)** — how deferral rows are read from emitted groups.
6. **[src/prosiform/closure.py — Redirects](https://github.com/m2ux/prosiform/blob/90fc2ee309058729bb1ab732c2058d45be6d1b5e/src/prosiform/closure.py#L209-L271)** — per-bundle substitution records feeding the run's.
7. **[src/prosiform/cli.py — publication and publish_folder](https://github.com/m2ux/prosiform/blob/90fc2ee309058729bb1ab732c2058d45be6d1b5e/src/prosiform/cli.py#L4871-L5077)** — the shared swap.
8. **[src/prosiform/cli.py — verify to held_bundles](https://github.com/m2ux/prosiform/blob/90fc2ee309058729bb1ab732c2058d45be6d1b5e/src/prosiform/cli.py#L5773-L6020)** — verification.
9. **[src/prosiform/ledger.py — SHAPE and read](https://github.com/m2ux/prosiform/blob/90fc2ee309058729bb1ab732c2058d45be6d1b5e/src/prosiform/ledger.py#L967-L1105)** — the reader verification trusts.
10. **[checks/runner.py — compare_ledger](https://github.com/m2ux/prosiform/blob/90fc2ee309058729bb1ab732c2058d45be6d1b5e/checks/runner.py#L461-L530)** — how the corpus holds a fixture's ledger.

## Risks and Watch Points

- **Two schema statements.**
  `ledger.SHAPE` and `fixtures/ledger.schema.json` state schema `1` twice; `src/tests/test_ledger_verify.py` holds them to the same cases, and a field added to one must be added to both.
- **Bundle-scoped substitution records.**
  `bundle_one` now records into a per-bundle `Redirects` that forwards to the run's; any new run-level warning must read the run mapping, as `substituted` and `unused_pairs` do.
- **Verification trusts the folder.**
  The digest sits beside the ledger, so it detects accidental change only, as `docs/bundles.md` states.
- **Deferral `published` form.**
  `published` restates a link in one Markdown form; a single-quoted or parenthesised title, or a backslash-escaped label, reads differently from the bundle's own bytes, as the design's deferrals row states.

## References

- **R1.** [Build ledger design](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-10-17-prosiform-v1/design.md#build-ledger) — every ledger field and its order.
- **R2.** [Verification design](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-10-17-prosiform-v1/design.md#verification) — the verification contract.
- **R3.** [Review pull request Changes](https://github.com/m2ux/prosiform/pull/905) — the change-by-change listing.
