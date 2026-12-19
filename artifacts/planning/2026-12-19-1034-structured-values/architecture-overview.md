# Architecture Overview — Structured values

> [Prosiform PR #1034](https://github.com/m2ux/prosiform/pull/1034) · 2026-12-19

## Summary

The structured reader turns bounded YAML and JSON captures into typed values. A pointer names exact mapping keys and produces a subtree with its source capture.

## Structure

The selection layer uses the shared reference grammar for URI components and no-follow access for source reads. Its parsed value cache sits above the byte capture, so selection and access keep their own resource accounting.

```mermaid
flowchart LR
    Select["data_selection"]
    Grammar["closure"]
    Read["structured"]
    Capture["source"]
    Access["access"]
    Limits["limits"]
    Select -->|URI decoding| Grammar
    Select -->|typed parse| Read
    Select -->|captured bytes| Capture
    Select -->|file count| Limits
    Capture -->|lexical walk| Access
    Capture -->|byte allowance| Limits
```

## Behaviour

The selector receives an effective target, the configured limits and the consumer's captures.

```mermaid
sequenceDiagram
    participant S as Selections
    participant C as SourceReads
    participant A as access
    participant P as structured
    participant K as lookup
    S->>C: read canonical path and authored walk
    C->>A: open and verify walk
    A-->>C: file identity and bounded data
    C-->>S: captured bytes and identity
    S->>P: parse when the value is absent from the cache
    P-->>S: exact typed value
    S->>K: follow decoded mapping keys
    K-->>S: selected subtree
```

- **Reference.** `target` classifies a pointer and decodes its fragment using the closure grammar.
- **Capture.** `SourceReads.read` verifies each occurrence's walk, reuses a matching capture, and applies the byte allowance.
- **Selection.** `Selections` applies the file budget and traverses an exact ordered key path.

## What Changed

- **Typed source reads.** The reader preserves exact numeric tokens and attaches source coordinates to refusals.
- **Canonical selection.** Repeated access shares captured bytes while the authored walk remains available.

## Reading Order

1. [Pointer and selector](https://github.com/m2ux/prosiform/blob/b27afb84de88b088b472c3e079bdd9f16746c39a/src/prosiform/data_selection.py#L57) shows how a link becomes a typed selection.
2. [Capture storage](https://github.com/m2ux/prosiform/blob/b27afb84de88b088b472c3e079bdd9f16746c39a/src/prosiform/source.py#L275) shows where access and byte budgets apply.
3. [Structured reader](https://github.com/m2ux/prosiform/blob/b27afb84de88b088b472c3e079bdd9f16746c39a/src/prosiform/structured.py#L86) shows the file format and parse boundaries.

## Risks and Watch Points

- **Capture reuse.** The same canonical source can have multiple lexical walks. Each walk is validated before the selector reuses bytes.
- **Value identity.** The mapping traversal distinguishes an absent key, a present null, and selection of an entire list.

## References

- [Reader verification](../2026-12-19-1026-i23-e00-w01-read-lossless-yaml-and/verification.md)
- [Pointer and capture verification](../2026-12-19-1026-i23-e00-w02-resolve-exact-pointers-against/verification.md)
