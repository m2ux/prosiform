# Architecture Overview — Source declarations

> [Prosiform PR #1035](https://github.com/m2ux/prosiform/pull/1035) · 2026-12-19

## Summary

A preset records eligible structured files and the physical site of each declaration. Import resolution carries that information into the receiving preset and its explanation.

## Structure

Metadata validates path and scope declarations using the common reference grammar. The import resolver combines their contributions and the listing layer projects the effective fields.

```mermaid
flowchart LR
    Metadata["metadata"]
    Grammar["closure"]
    Imports["imports"]
    CLI["cli"]
    Listing["listing"]
    Metadata -->|path grammar| Grammar
    Imports -->|effective declaration| Metadata
    CLI -->|explain selected preset| Listing
    Listing -->|declared fields and origins| Metadata
```

## Behaviour

The resolver combines declaration contributions for each receiving preset.

```mermaid
sequenceDiagram
    participant R as Resolver.preset
    participant C as combined
    participant A as accumulate
    participant M as merged
    R->>C: combine the receiving preset
    C->>A: record each field and its origins
    A-->>C: contributions grouped by canonical identity
    C->>M: coalesce equivalent contributions
    M-->>C: ordered values and origin chains
    C-->>R: effective DataDeclaration
```

The preset explanation reads the effective fields from that declaration. It writes each path and its origins without reading the declared data.

## What Changed

- **Eligible sources.** Precise authored paths, default document scope and explicit run scope become preset metadata.
- **Imported declarations.** The resolver retains where a path is declared and the import route that carries it.
- **Explanation and validation.** The explanation exposes each origin. Activation checks reject a run-scoped declaration when selected off the run entry.

## Reading Order

1. [Path validation](https://github.com/m2ux/prosiform/blob/d4d1b3e0ba00a10b606b276aa2301735f1776d90/src/prosiform/metadata.py#L1104) shows how authored paths keep their physical base.
2. [Import combination](https://github.com/m2ux/prosiform/blob/d4d1b3e0ba00a10b606b276aa2301735f1776d90/src/prosiform/imports.py#L747) shows how paths and scope contributions are merged.
3. [Explanation](https://github.com/m2ux/prosiform/blob/d4d1b3e0ba00a10b606b276aa2301735f1776d90/src/prosiform/listing.py#L101) shows how effective fields reach a caller.

## Risks and Watch Points

- **Origin identity.** Paths resolve from the physical declaration. Equal canonical paths retain the related declarations.
- **Scope boundaries.** An omitted scope contributes document scope to the same conflict check as an explicit scope.

## References

- [Declaration verification](../2026-12-19-1027-i23-e01-w01-parse-file-declarations-and/verification.md)
- [Imported source permission verification](../2026-12-19-1027-i23-e01-w02-resolve-imported-eligibility-and/verification.md)
