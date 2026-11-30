# Architecture Overview — Entry-Owned Profiles

> architecture-overview · [m2ux/prosiform#901](https://github.com/m2ux/prosiform/pull/901) · 2026-11-29

## Summary

An author selects a profile at the compilation entry, and its substitutions reach the generated bundle set. The compiler separates run configuration, trial overrides and document-local mappings. Harness and profile choices remain independent.

## Structure

The measured change crosses four compiler modules: `cli` coordinates compilation, `metadata` validates declarations, `closure` resolves and records substitutions, and `listing` renders preset inspection. The arrows below are five indexed import relationships, rather than inferred directory layers.

```mermaid
---
title: Components — Entry-Owned Profiles
---
flowchart LR
    subgraph Compiler [Prosiform Compiler]
        CLI[cli.py]
        Metadata[metadata.py]
        Closure[closure.py]
        Listing[listing.py]
    end
    CLI -->|imports declaration types| Metadata
    CLI -->|imports resolution machinery| Closure
    CLI -->|imports inspection renderer| Listing
    Closure -->|imports declaration types| Metadata
    Listing -->|imports declaration types| Metadata
    style CLI fill:#c8e6c9,stroke:#2e7d32
    style Metadata fill:#c8e6c9,stroke:#2e7d32
    style Closure fill:#c8e6c9,stroke:#2e7d32
    style Listing fill:#c8e6c9,stroke:#2e7d32
```

### Declaration and Selection

- **`metadata._substitution`.**
  Validates the canonical `subst` object, its ordered pairs and its document/run scope. The default scope is document; empty pairs remain a valid declaration.
- **`cli.staked`.**
  Establishes the compilation entry's configuration and trial maps. Run activation belongs to the initial compilation reference, including when a later reference names the same source file.
- **`cli.entry_pairs`.**
  Uses the compiler's preset matching rules to collect the selected entry mappings and their origins.

### Resolution and Inspection

- **`closure.Substitution`.**
  Carries the effective mappings through source resolution and generated child bundles.
- **`closure.Redirects`.**
  Retains mapping contributions and usage so unused run pairs warn once across the bundle set.
- **`listing.details`.**
  Renders declared scope and pairs without activating a preset or opening its substitution targets.

## Behaviour

Six measured paths explain validation, entry capture, local-choice projection, mapping use and inspection.

### Validate a Substitution Declaration

A preset declaration reaches the scope validator before its mappings can participate in compilation.

```mermaid
---
title: Sequence — Validate Substitution
---
sequenceDiagram
    participant Metadata as metadata.py
    Metadata->>Metadata: _preset
    Metadata->>Metadata: _substitution
    Metadata-->>Metadata: validated scope and pairs
```

- **Validation boundary.**
  [`_preset`](https://github.com/m2ux/prosiform/blob/80695c2fb7a5b6059ad3f6550153becc57e324a2/src/prosiform/metadata.py#L548) calls [`_substitution`](https://github.com/m2ux/prosiform/blob/80695c2fb7a5b6059ad3f6550153becc57e324a2/src/prosiform/metadata.py#L668); malformed shapes and unsupported scope values fail here.
- **Maintained source grammar.**
  Maintained declarations and their expected outputs use the object shape, so the public examples exercise the same grammar as the compiler.

### Capture the Entry Configuration

Compilation establishes the entry-owned mapping state before resolving the selected bundle.

```mermaid
---
title: Sequence — Capture Entry Configuration
---
sequenceDiagram
    participant CLI as cli.py
    participant Closure as closure.py
    CLI->>CLI: main → execute → bundle_one
    CLI->>CLI: staked
    CLI->>Closure: Substitution.stubbed
    Closure-->>CLI: entry-bound substitution state
```

- **Entry ownership.**
  [`staked`](https://github.com/m2ux/prosiform/blob/80695c2fb7a5b6059ad3f6550153becc57e324a2/src/prosiform/cli.py#L2834) captures the maps. Later references cannot activate run presets through cached documents or same-file section references.
- **Selection before conflicts.**
  The entry validates selector requests, picks and cardinality before reporting a captured run-layer conflict. Fresh deferrals supply their own selection context.
- **Separate layers.**
  Trial mappings and selected entry configuration are separate from writer-local mappings. At the same key, trial wins over configuration, which wins over local mapping; exact keys are considered before whole-document keys.
- **Independent compilation.**
  A deferred workflow starts its own compilation configuration. A deferred setting link retains its selected concrete target.

### Resolve Picked Run Bindings

The entry map uses valid picks from each run-affecting choice group before local relevance is evaluated. A missing group does not hide another group’s binding.

```mermaid
---
title: Sequence — Resolve Picked Run Bindings
---
sequenceDiagram
    participant CLI as cli.py
    participant Choices as choice_groups.py
    CLI->>CLI: staked → prospective_run_entry
    CLI->>Choices: resolve
    Choices-->>CLI: valid projected group selection
```

The full local selection validates requests, picks and cardinality against that map. The projection supplies configuration context; it does not accept the compilation.

### Resolve and Account for a Mapping

Traversal resolves a referenced target through the effective mapping and records its contribution.

```mermaid
---
title: Sequence — Resolve a Mapping
---
sequenceDiagram
    participant CLI as cli.py
    participant Closure as closure.py
    CLI->>CLI: main → execute → bundle_one
    CLI->>CLI: traverse → required
    CLI->>Closure: inside
    Closure->>Closure: Substitution.redirect
    Closure->>Closure: Redirects.record
    Closure-->>CLI: selected target and contribution
```

- **Transport boundary.**
  [`traverse`](https://github.com/m2ux/prosiform/blob/80695c2fb7a5b6059ad3f6550153becc57e324a2/src/prosiform/cli.py#L3056) supplies the effective state used by inclusion, composition, briefs and generated descendants.
- **Selection and provenance.**
  [`redirect`](https://github.com/m2ux/prosiform/blob/80695c2fb7a5b6059ad3f6550153becc57e324a2/src/prosiform/closure.py#L352) resolves the target; [`record`](https://github.com/m2ux/prosiform/blob/80695c2fb7a5b6059ad3f6550153becc57e324a2/src/prosiform/closure.py#L216) preserves contributing declarations. Conflicting same-layer contributions refuse compilation; equal contributions retain their origins.
- **Local choice relevance.**
  Candidate alternatives use the shared lookup on authored links with isolated usage records. Exact local keys can establish relevance; a key reached only after the one permitted redirect cannot.
- **Unused configuration.**
  An explicitly selected run profile may be unused or empty. Unused pairs warn once for the bundle set, while writer-local choice relevance retains its selected-content rule.

### Inspect a Preset

The listing command reads declarations and renders their declared scope without building output.

```mermaid
---
title: Sequence — Inspect a Preset
---
sequenceDiagram
    participant CLI as cli.py
    participant Listing as listing.py
    CLI->>CLI: main → execute → list_presets
    CLI->>Listing: render
    Listing->>Listing: details
    Listing-->>CLI: declared preset description
```

- **Inspection output.**
  [`details`](https://github.com/m2ux/prosiform/blob/80695c2fb7a5b6059ad3f6550153becc57e324a2/src/prosiform/listing.py#L10) distinguishes document and run scope, including explicitly empty pairs.
- **Executable guide.**
  The public example separates harness and profile sources and links byte-checked parent and child bundles. Its command reproduces those paths without a custom output directory.

## What Changed

### Compiler

- **Entry-owned configuration.**
  The compiler binds one run profile to the generated bundle set and accounts for every contribution and use.
- **Canonical declarations.**
  The scope-bearing object is the supported substitution grammar across maintained inputs.

### Authoring and Inspection

- **Visible scope.**
  Authors can inspect a declaration without resolving or publishing its targets, and can follow a complete harness/profile example from source to output.

The pull request's [Changes](https://github.com/m2ux/prosiform/pull/901) lists the delivered changes; this overview explains their relationships.

## Reading Order

1. **[metadata.py](https://github.com/m2ux/prosiform/blob/80695c2fb7a5b6059ad3f6550153becc57e324a2/src/prosiform/metadata.py#L668)** — the accepted declaration shape and scope validation.
2. **[cli.py](https://github.com/m2ux/prosiform/blob/80695c2fb7a5b6059ad3f6550153becc57e324a2/src/prosiform/cli.py#L2775)** — entry selection, mapping capture and ownership guards.
3. **[closure.py](https://github.com/m2ux/prosiform/blob/80695c2fb7a5b6059ad3f6550153becc57e324a2/src/prosiform/closure.py#L310)** — mapping precedence, resolution and recorded contributions.
4. **[listing.py](https://github.com/m2ux/prosiform/blob/80695c2fb7a5b6059ad3f6550153becc57e324a2/src/prosiform/listing.py#L10)** — declaration-only inspection.
5. **[README.md](https://github.com/m2ux/prosiform/blob/80695c2fb7a5b6059ad3f6550153becc57e324a2/README.md)** — the public profile example and reproducible bundle links.

## Risks and Watch Points

- **Activation through a reused source.**
  Source-file identity alone cannot establish entry ownership. Same-file and cached-reference regression cases cover that boundary. An untagged composed copy consumes the captured profile without reopening its choice; an explicit off-entry activation still refuses compilation.
- **Inspection side effects.**
  A listing must describe declarations without selecting them, opening missing targets or writing bundles; focused controls cover those conditions.
- **Measurement limits.**
  The fresh graph identified 141 changed symbols and 66 affected reported flows. All reported flows were retrieved in order, but graph process generation is capped and static calls can omit dynamic callers. These measurements support the diagrams, not a claim of exhaustive runtime coverage.

## References

- **R1.** [Compiler and source validation](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-11-29-894-i20-e02-w01-nested-substitution-metadata) — tests, source inventories, failures and review receipts.
- **R2.** [Guide validation](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-11-29-894-i20-e02-w04-scope-guide-and-preset) — exact command, source and byte-matched bundles.
- **R3.** [Bounded consumption trial](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-11-29-894-i20-e02-w05-bounded-profile-consumption-evidence) — frozen inputs, method and native observations.

- **R4.** [Repair graph method](repair-2026-11-30/graph-method.md) — exact repaired-head measurements and discarded incomplete index results.

- **R5.** [E01 retrospective](e01-retrospective-2026-11-30/report.md) — historical findings, picked-profile correction and current source-bound checks.
