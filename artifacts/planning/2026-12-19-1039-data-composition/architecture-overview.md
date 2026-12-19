# Architecture Overview — Data Composition

> architecture-overview · [m2ux/prosiform#1039](https://github.com/m2ux/prosiform/pull/1039) · 2026-12-19

## Summary

The compiler resolves selected local links after preset selection. It emits structured values as shared destinations or inline literals, then validates the resulting bundle and checks that overlapping selections agree.

## Structure

The command layer settles preset and dispatch context. Reference routing applies one pair, source selection reads the eligible value, and composition and candidate validation build and check the output.

```mermaid
flowchart LR
    subgraph Compiler
        Graph[Bundle graph]
        Compose[Bundle composition]
    end
    subgraph Selection
        Routes[Preset substitution]
        Data[Structured selection]
        Captures[(Source captures)]
    end
    subgraph Output
        Literals[Literal placement and overlap]
        Audit[Candidate validation]
    end
    Graph -->|Build entry and children| Compose
    Compose -->|Resolve selected links| Data
    Data -->|Apply one pair| Routes
    Data -->|Read the effective walk| Captures
    Compose -->|Compare and place values| Literals
    Compose -->|Check candidate and destinations| Audit
    style Compose fill:#c8e6c9,stroke:#2e7d32
    style Routes fill:#c8e6c9,stroke:#2e7d32
    style Data fill:#c8e6c9,stroke:#2e7d32
    style Literals fill:#c8e6c9,stroke:#2e7d32
    style Audit fill:#c8e6c9,stroke:#2e7d32
```

### Compiler

- **Bundle graph.**
  Children carry the entry's run permissions along with their own selected writer permissions. [Dispatch construction](https://github.com/m2ux/prosiform/blob/6ee0dfd0eedca0f7c30ed02ddc43208b5bcfabcb/src/prosiform/cli.py#L7600)
- **Bundle composition.**
  The first composition pass establishes source regions and heading positions. The compiler validates effective references, binds structured values, and uses the resulting destinations in the final pass. [Composition](https://github.com/m2ux/prosiform/blob/6ee0dfd0eedca0f7c30ed02ddc43208b5bcfabcb/src/prosiform/cli.py#L6238)

### Selection

- **Preset substitution.**
  Lookup checks exact keys before file swaps, with trial, entry and writer order at each specificity. The applied pair supplies an occurrence record. [Substitution](https://github.com/m2ux/prosiform/blob/6ee0dfd0eedca0f7c30ed02ddc43208b5bcfabcb/src/prosiform/closure.py#L403)
- **Structured selection.**
  Each pointer retains its authored reference and the compiler checks eligibility of both source identities. The lexical walk is checked before a capture can be reused. [Selection](https://github.com/m2ux/prosiform/blob/6ee0dfd0eedca0f7c30ed02ddc43208b5bcfabcb/src/prosiform/cli.py#L5846) · [Capture-backed lookup](https://github.com/m2ux/prosiform/blob/6ee0dfd0eedca0f7c30ed02ddc43208b5bcfabcb/src/prosiform/data_selection.py#L134)

### Output

- **Placement and overlap.**
  Ordinary links share a destination by effective identity. Immediate directives keep caller-specific destinations. Before output, requested pointer paths determine which effective values must agree. [Overlap comparison](https://github.com/m2ux/prosiform/blob/6ee0dfd0eedca0f7c30ed02ddc43208b5bcfabcb/src/prosiform/data_links.py#L53) · [Inline placement](https://github.com/m2ux/prosiform/blob/6ee0dfd0eedca0f7c30ed02ddc43208b5bcfabcb/src/prosiform/composition.py#L780)
- **Candidate validation.**
  The reparsed output must contain each recorded literal and link at its assigned destination. Advisory warnings and refusals carry their source evidence. [Candidate audit](https://github.com/m2ux/prosiform/blob/6ee0dfd0eedca0f7c30ed02ddc43208b5bcfabcb/src/prosiform/candidate.py#L1485)

## Behaviour

### Effective data selection

A selected link asks the active mapping for one effective source, then reads the selected value under the bundle's permitted paths and shared budgets.

```mermaid
sequenceDiagram
    participant C as cli.compose
    participant L as cli.settled_links
    participant R as cli.read_data_link
    participant E as data_selection.effective
    participant S as Substitution.apply
    C->>L: Validate references in selected regions
    L->>R: Supply pointer and selected permissions
    R->>E: Resolve requested identity
    E->>S: Apply exact key or file swap
    S-->>E: Effective reference and applied pair
    E-->>R: Effective pointer
    R-->>L: Located typed contribution
    L-->>C: Contributions and shared capture evidence
```

- **Permission and capture.**
  A declared absent original can resolve through an eligible substitute. Missing effective files, keys and path components produce located refusals in normal builds and check mode.

### Bundle validation

```mermaid
sequenceDiagram
    participant C as cli.compose
    participant O as data_links.check_overlaps
    participant K as data_selection.lookup
    participant V as candidate.validate
    participant A as candidate.contributions
    C->>O: Compare requested paths within the bundle
    O->>K: Walk the effective ancestor at a descendant suffix
    K-->>O: Value to compare
    O-->>C: Agreement or both conflicting sites
    C->>V: Reparse literal output and source links
    V->>A: Validate inline and reusable destinations
    A-->>V: Confirm destination and literal identity
    V-->>C: Validated candidate
```

- **Atomic output.**
  A failure preserves the previous bundle set. Exact type comparison distinguishes null, missing values, Booleans, and numbers.

## What Changed

- **Reference resolution.**
  Effective local Markdown references and structured pointers are validated in the same build and check-mode path.
- **Bundle output.**
  A structured selection has a reusable destination or a caller-specific contribution holding exact fenced JSON.
- **Consistency.**
  The compiler checks permissions, distinct targets, and overlapping requested paths before publishing. [Change list](https://github.com/m2ux/prosiform/pull/1039)

## Reading Order

1. Follow the bundle graph and the two composition passes. [cli.py](https://github.com/m2ux/prosiform/blob/6ee0dfd0eedca0f7c30ed02ddc43208b5bcfabcb/src/prosiform/cli.py#L6238)
2. Read the pair precedence and capture-backed pointer selection. [closure.py](https://github.com/m2ux/prosiform/blob/6ee0dfd0eedca0f7c30ed02ddc43208b5bcfabcb/src/prosiform/closure.py#L403) · [data_selection.py](https://github.com/m2ux/prosiform/blob/6ee0dfd0eedca0f7c30ed02ddc43208b5bcfabcb/src/prosiform/data_selection.py#L134)
3. Inspect overlap comparison and the sections that render per-caller copies. [data_links.py](https://github.com/m2ux/prosiform/blob/6ee0dfd0eedca0f7c30ed02ddc43208b5bcfabcb/src/prosiform/data_links.py#L53) · [composition.py](https://github.com/m2ux/prosiform/blob/6ee0dfd0eedca0f7c30ed02ddc43208b5bcfabcb/src/prosiform/composition.py#L780)
4. Follow the reparsed destination and literal audit. [candidate.py](https://github.com/m2ux/prosiform/blob/6ee0dfd0eedca0f7c30ed02ddc43208b5bcfabcb/src/prosiform/candidate.py#L1485)

## Risks and Watch Points

- **Source scope.**
  The brief and child replay exercises isolated writer permissions, the captured entry's run permissions, and a fresh deferred run.
- **Output consistency.**
  The grouped preamble regression checks diagram rewriting. The mixed target boundary exercises both Markdown composition and structured selection. A focused audit checks linear record visits and preserved mismatch checks.

## References

- [Epic integration PR](https://github.com/m2ux/prosiform/pull/1039)
- [Selection contract](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-12-19-i23-structured-keys/design.md)
