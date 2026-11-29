# Architecture Overview — Local Choice Groups

> architecture-overview · [m2ux/prosiform#896](https://github.com/m2ux/prosiform/pull/896) · 2026-11-29

## Summary

Prosiform turns linked Markdown instructions into a validated set of bundles. Independent local choice groups let an author select a component and a test, or a harness and a profile, separately. Compiler bindings survive dispatch and deferral; inspection lists declarations, and native evaluation retains actual work from fresh child contexts.

## Structure

The change reaches six compiler modules and the native evaluation owners. The existing source reader supplies decoded metadata; a pure selection service resolves local groups; the command driver applies those facts to its existing traversal and bundle construction. A separate renderer presents declarations without invoking that construction path. Native observation and evaluation selection have their own measured caller/callee boundaries.

```mermaid
---
title: Components — Local Choice Groups
---
flowchart LR
    subgraph Driver [Compilation Driver]
        CLI[cli]
    end
    subgraph Reading [Declaration Reading]
        Source[source]
        Metadata[metadata]
    end
    subgraph Selection [Local Selection]
        Choices[choice_groups]
        Tags[tags]
    end
    subgraph Presentation [References And Inspection]
        Closure[closure]
        Listing[listing]
        Limits[limits]
    end
    CLI -->|read declarations| Source
    Source -->|decode metadata| Metadata
    Metadata -->|normalize group identifiers| Choices
    CLI -->|resolve local scope| Choices
    Choices -->|validate printable names| Tags
    CLI -->|expand validated dispatch choices| Closure
    Closure -->|retain preset names| Tags
    CLI -->|format declarations| Listing
    Listing -->|collect local groups| Choices
    Listing -->|bound output bytes| Limits
    style CLI fill:#c8e6c9,stroke:#2e7d32
    style Metadata fill:#c8e6c9,stroke:#2e7d32
    style Choices fill:#c8e6c9,stroke:#2e7d32
    style Tags fill:#c8e6c9,stroke:#2e7d32
    style Closure fill:#c8e6c9,stroke:#2e7d32
    style Listing fill:#c8e6c9,stroke:#2e7d32
    style Source fill:#f5f5f5,stroke:#9e9e9e
    style Limits fill:#f5f5f5,stroke:#9e9e9e
```


```mermaid
---
title: Components — Evaluation Evidence
---
flowchart LR
    subgraph Capture [Native Observation]
        Emit[codex_agent.Bridge.emit]
        Projection[codex_agent.observation]
    end
    subgraph Effective [Evaluation Selection]
        Score[score._names]
        Presets[workflow.effective_presets]
    end
    Emit -->|project events before capture| Projection
    Score -->|resolve declaration names| Presets
    style Emit fill:#c8e6c9,stroke:#2e7d32
    style Projection fill:#c8e6c9,stroke:#2e7d32
    style Score fill:#c8e6c9,stroke:#2e7d32
    style Presets fill:#c8e6c9,stroke:#2e7d32
```

### Declaration Reading

- **Decoded settings.**
  [Preset and Conversion](https://github.com/m2ux/prosiform/blob/2e49afdf359f0aad9419bb1d47352f9eaf60f3f9/src/prosiform/metadata.py#L111) carry local group identity and captured dispatch resolutions. A choice mapping supplies its group and statement; a string belongs to the unnamed group.
- **One metadata reader.**
  [read_declaration](https://github.com/m2ux/prosiform/blob/2e49afdf359f0aad9419bb1d47352f9eaf60f3f9/src/prosiform/cli.py#L1680) serves both declaration probes and listing, through the existing bounded, rooted source access. Listing never parses the document body.

### Local Selection

- **Pure resolution.**
  [resolve](https://github.com/m2ux/prosiform/blob/2e49afdf359f0aad9419bb1d47352f9eaf60f3f9/src/prosiform/choice_groups.py#L246) accepts declarations, title tokens and relevant groups. It returns selected presets and facts identifying each group's selected member, origin and request.
- **Explicit responsibility.**
  [local_choices](https://github.com/m2ux/prosiform/blob/2e49afdf359f0aad9419bb1d47352f9eaf60f3f9/src/prosiform/cli.py#L968) determines which groups affect the selected content. The pure service performs no source reads, preset-setting union or publication.
- **Complete identifiers.**
  [tags](https://github.com/m2ux/prosiform/blob/2e49afdf359f0aad9419bb1d47352f9eaf60f3f9/src/prosiform/tags.py#L1) distinguishes ordinary names from bare and named requests. Group identifiers are local to their declaring document.

### References And Inspection

- **Captured choices.**
  [dispatch_choices](https://github.com/m2ux/prosiform/blob/2e49afdf359f0aad9419bb1d47352f9eaf60f3f9/src/prosiform/cli.py#L3322) retains validated resolutions by target fragment and authored tags. Closure expands the one open group while preserving fixed selections.
- **Independent presentation.**
  [listing.render](https://github.com/m2ux/prosiform/blob/2e49afdf359f0aad9419bb1d47352f9eaf60f3f9/src/prosiform/listing.py#L39) lists declared roles and settings. It checks complete UTF-8 output size before allocating alignment padding.

### Native Observation And Evaluation

- **Native receipts.**
  [Bridge.notice](https://github.com/m2ux/prosiform/blob/2e49afdf359f0aad9419bb1d47352f9eaf60f3f9/evals/diagram-following/codex_agent.py#L759) reads effective child configuration. [summarize](https://github.com/m2ux/prosiform/blob/2e49afdf359f0aad9419bb1d47352f9eaf60f3f9/evals/diagram-following/codex_agent.py#L302) correlates distinct child turns in raw-call order and counts latest cumulative usage once per thread.
- **Protected capture.**
  [observation](https://github.com/m2ux/prosiform/blob/2e49afdf359f0aad9419bb1d47352f9eaf60f3f9/evals/diagram-following/codex_agent.py#L203) filters provider frames and opaque payloads before event persistence. Automatic native attachment supplies actual child tool, turn and usage receipts.
- **Effective picks.**
  [score._names](https://github.com/m2ux/prosiform/blob/2e49afdf359f0aad9419bb1d47352f9eaf60f3f9/evals/diagram-following/score.py#L597) calls [workflow.effective_presets](https://github.com/m2ux/prosiform/blob/2e49afdf359f0aad9419bb1d47352f9eaf60f3f9/evals/diagram-following/workflow.py#L712), which resolves ordered entry selections through compiler-owned choice rules.

## Behaviour

Three measured call paths show request validation, informational listing and native event projection.

### Validate A Dispatch Request

A dispatch supplies its fixed choices and its open request; the local service validates that request against the target's relevant groups.

```mermaid
---
title: Sequence — Validate A Dispatch Request
---
sequenceDiagram
    participant Driver as cli.dispatch_choices
    participant Scope as cli.local_choices
    participant Groups as choice_groups.resolve
    participant Requests as choice_groups._requests
    Driver->>Scope: Target, tags and entry mapping
    Scope->>Groups: Declarations and relevant groups
    Groups->>Requests: Validate local requests
    Requests-->>Groups: Requested groups or refusal
    Groups-->>Scope: Selected presets and group facts
    Scope-->>Driver: Validated local resolution
```

- **Bounded publication.**
  Entry and deferred requests can leave several groups open. A picking dispatch leaves one relevant group open and retains every fixed choice; its brief must be independent of that open group.

### Render A Preset Listing

The informational invocation validates one document and formats its declarations through a separate rendering path.

```mermaid
---
title: Sequence — Render A Preset Listing
---
sequenceDiagram
    participant Entry as cli.execute
    participant Inspect as cli.list_presets
    participant Render as listing.render
    participant Section as listing.render.section
    participant Rows as listing.rows
    Entry->>Inspect: One document path
    Inspect->>Render: Decoded declarations and budgets
    Render->>Section: One declared role
    Section->>Rows: Presets in declaration order
    Rows-->>Section: Prefix, padding count and settings
    Section-->>Render: Bounded output lines
    Render-->>Inspect: Complete listing text
    Inspect-->>Entry: Informational success
```

- **No build selection.**
  The listing names default settings, groups, ordinary presets and stubs. It follows no body link and creates no output folder.
- **Observable refusals.**
  Multiple documents, fragments, published links and entry picks are invalid listing requests. Missing declarations and output-budget crossings retain explicit diagnostics.

### Project Native Observations

The retained call path applies supported-field projection before a bridge event is captured.

```mermaid
---
title: Sequence — Project Native Observations
---
sequenceDiagram
    participant Emit as codex_agent.Bridge.emit
    participant Projection as codex_agent.observation
    participant Fields as codex_agent.selected
    Emit->>Projection: Native event
    Projection->>Fields: Supported fields
    Fields-->>Projection: Selected values
    Projection-->>Emit: Projected record or omission
```

## What Changed

### Compiler

- **Independent choices.**
  Relevant groups resolve separately under one local service, with ordinary presets and entry stubs retaining their scope.
- **Stable bindings.**
  Entry picks, dispatch variants, briefs and deferrals retain the choices their references select. Group facts are available for the later ledger feature.

### Authoring And Inspection

- **Executable examples.**
  Public component/test and harness/profile examples exercise fixed, named, bare and deferred selections, including a recorded-data stand-in.
- **Direct discovery.**
  Authors can inspect declarations through the listing command before selecting a build. [PR Changes](https://github.com/m2ux/prosiform/pull/896) links each delivering task.

### Native Evaluation

- **Observable child work.**
  Supported V2 events retain actual child work, fresh-history requests, completed replies and partial failure facts while protected payloads stay outside capture.
- **Current entry semantics.**
  Evaluation handles repeated and named picks. Its native feature proof and generic encrypted-target verdict remain separately visible.

## Reading Order

1. **[cli.execute](https://github.com/m2ux/prosiform/blob/2e49afdf359f0aad9419bb1d47352f9eaf60f3f9/src/prosiform/cli.py#L5120)** — the informational and build entry paths.
2. **[metadata](https://github.com/m2ux/prosiform/blob/2e49afdf359f0aad9419bb1d47352f9eaf60f3f9/src/prosiform/metadata.py#L111)** — decoded group and selection data.
3. **[choice_groups](https://github.com/m2ux/prosiform/blob/2e49afdf359f0aad9419bb1d47352f9eaf60f3f9/src/prosiform/choice_groups.py#L1)** — the pure selection contract and validation phases.
4. **[cli.local_choices](https://github.com/m2ux/prosiform/blob/2e49afdf359f0aad9419bb1d47352f9eaf60f3f9/src/prosiform/cli.py#L968)** — source relevance and the traversal integration.
5. **[closure](https://github.com/m2ux/prosiform/blob/2e49afdf359f0aad9419bb1d47352f9eaf60f3f9/src/prosiform/closure.py#L562)** — expansion of the captured open group.
6. **[listing](https://github.com/m2ux/prosiform/blob/2e49afdf359f0aad9419bb1d47352f9eaf60f3f9/src/prosiform/listing.py#L1)** — declaration presentation and bounded alignment.
7. **[public examples](https://github.com/m2ux/prosiform/blob/2e49afdf359f0aad9419bb1d47352f9eaf60f3f9/example/local-choice-groups/README.md#L1)** — complete author-facing combinations and links to their corpus evidence.

8. **[native bridge](https://github.com/m2ux/prosiform/blob/2e49afdf359f0aad9419bb1d47352f9eaf60f3f9/evals/diagram-following/codex_agent.py#L809)** — the native loop, automatic child observations and projected output.
9. **[evaluation scorer](https://github.com/m2ux/prosiform/blob/2e49afdf359f0aad9419bb1d47352f9eaf60f3f9/evals/diagram-following/score.py#L597)** — effective entry selections and the retained generic verdict.
10. **[workflow facts](https://github.com/m2ux/prosiform/blob/2e49afdf359f0aad9419bb1d47352f9eaf60f3f9/evals/diagram-following/workflow.py#L712)** — ordered compiler-owned choice resolution.

## Risks And Watch Points

- **Discovery cost.**
  Selected-content discovery can revisit a context. Source and budget controls establish the tested boundaries; they do not establish throughput or a global traversal-work ceiling.
- **Evidence scope.**
  Compiler checks and source reviews establish their recorded observations. The passing caller/child pair follows prebuilt bundles; named-selector CLI processing has separate real-CLI coverage. One pair establishes no general reliability or efficiency trend. Encrypted handoff plaintext and native dollar cost remain unavailable.
- **Graph limits.**
  The exact-head index reports truncated process exploration and unresolved receiver types. The diagrams use returned call relationships and ordered paths; missing graph edges or flows are not evidence that a path is absent.

## References

- **R1.** [Measured graph](../2026-11-29-867-i20-delivery/e01-graph.json) — all 336 changed-symbol contexts, 97 exact process-ID traces and three ordered diagram paths at the review head.
- **R2.** [Choice contract](https://github.com/m2ux/prosiform/blob/25b9048ed3bb710ee428c76492fa15ce772732c0/artifacts/planning/2026-11-26-prosiform-preset-architecture/choice-groups-contract.md) — admitted local identity and request rules.
- **R3.** [Listing contract](https://github.com/m2ux/prosiform/blob/3fac11a24c2fdc9c0231f6d0878a0e0452e07522/artifacts/planning/2026-10-17-prosiform-v1/design.md#preset-listing) — metadata-only inspection and resource boundaries.

- **R4.** [Native outcome](../2026-11-29-870-i20-e01-w07-native-child-transport-and/w09-outcome/report.md) — exact source/bundle identities, actual child receipts, cache accounting and independent adjudication.
