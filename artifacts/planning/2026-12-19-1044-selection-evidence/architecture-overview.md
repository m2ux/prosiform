# Architecture Overview — Selection Evidence

> Prosiform Python · [m2ux/prosiform#1044](https://github.com/m2ux/prosiform/pull/1044) · 2026-12-19

## Summary

The compiler records each structured contribution and its source capture in the receiving bundle’s ledger. Verification checks the ledger evidence before reading sources and compares the original source and bundle bytes. Published output and its ledger are installed together.

## Structure

```mermaid
flowchart LR
    Build[Validate bundles]
    Sources[(Source captures)]
    Project[Project the ledger]
    Ledger[(Ledger and digest)]
    Publish[Publish the complete run]
    Verify[Read and validate the ledger]
    Compare[Compare captured source and bundle bytes]
    Build -->|Structured occurrences and placements| Project
    Sources -->|Raw source digests| Project
    Project -->|Serialized bytes| Ledger
    Build -->|Validated bundle bytes| Publish
    Ledger --> Publish
    Ledger --> Verify
    Verify -->|Validated evidence| Compare
```

- **Projection.** Requested and effective path and key identities remain separate. Each occurrence carries its writer, placement and any applied pair with declaration evidence. [Contribution projection](https://github.com/m2ux/prosiform/blob/35d497ca0faf24eb0b90e587d94fb1d4c8331ede/src/prosiform/ledger.py#L646)
- **Versioning.** Schema 1 covers ordinary runs. A selection in any bundle puts the entire run in schema 2. Check mode and publication use the same serialized ledger. [Ledger projection](https://github.com/m2ux/prosiform/blob/35d497ca0faf24eb0b90e587d94fb1d4c8331ede/src/prosiform/ledger.py#L872)
- **Verification.** The reader checks the ledger’s declared shape and selection relationships. Verification compares the captured files and published bundles using the established source reader. [Ledger reader](https://github.com/m2ux/prosiform/blob/35d497ca0faf24eb0b90e587d94fb1d4c8331ede/src/prosiform/ledger.py#L1451) · [Verification entry](https://github.com/m2ux/prosiform/blob/35d497ca0faf24eb0b90e587d94fb1d4c8331ede/src/prosiform/cli.py#L8001)
- **Publication.** The compiler prepares the complete next set before switching the published folder. A failed build leaves the previous set available. [Publication](https://github.com/m2ux/prosiform/blob/35d497ca0faf24eb0b90e587d94fb1d4c8331ede/src/prosiform/cli.py#L6784)

## Verification Flow

```mermaid
sequenceDiagram
    participant C as pf verify
    participant L as Ledger reader
    participant S as Source reader
    participant B as Bundle reader
    C->>L: Supply ledger after digest comparison
    L->>L: Check version, shape and structured identities
    L-->>C: Validated source and bundle records
    C->>S: Compare original source byte digests
    C->>B: Compare published bundle byte digests
    C-->>C: Report each differing path
```

## Reading Order

1. Follow the receiving bundle’s data records into ledger projection. [ledger.py](https://github.com/m2ux/prosiform/blob/35d497ca0faf24eb0b90e587d94fb1d4c8331ede/src/prosiform/ledger.py#L872)
2. Read the version-specific evidence checks before comparing captured files. [Evidence validation](https://github.com/m2ux/prosiform/blob/35d497ca0faf24eb0b90e587d94fb1d4c8331ede/src/prosiform/ledger.py#L1405)
3. Follow the verification and publication boundaries. [Verification](https://github.com/m2ux/prosiform/blob/35d497ca0faf24eb0b90e587d94fb1d4c8331ede/src/prosiform/cli.py#L8001) · [Publication](https://github.com/m2ux/prosiform/blob/35d497ca0faf24eb0b90e587d94fb1d4c8331ede/src/prosiform/cli.py#L6784)

## References

- [Selection contract](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-12-19-i23-structured-keys/design.md#evidence-and-downstream-work)
- [W01 ledger projection](https://github.com/m2ux/prosiform/pull/1043)
- [W02 verification](https://github.com/m2ux/prosiform/pull/1045)
