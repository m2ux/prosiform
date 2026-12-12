# Architecture Overview — Effective YAML Presets

> architecture-overview · [m2ux/prosiform#1009](https://github.com/m2ux/prosiform/pull/1009) · 2026-12-12

## Summary

A Markdown preset composes its own fields with contributions from one or more YAML settings files. The compiler applies those fields in the receiving document and retains their declaration origins. Build, listing and deferral discovery share the composition rules.

## Structure

The command paths lead to the same resolver. The resolver composes each preset and hands the effective fields to the receiving-document validators. Traversals share the invocation's YAML snapshots and count each traversal's own input and import work.

~~~mermaid
flowchart LR
    subgraph CLI [Command paths]
        Listing[Preset listing]
        Traversal[Build and discovery]
    end
    subgraph Import [Preset imports]
        Resolver[Import resolver]
        Merge[Field composition]
    end
    subgraph Metadata [Preset metadata]
        Receiving[Receiving preset checks]
    end
    Listing -->|flatten declarations| Resolver
    Traversal -->|flatten declarations| Resolver
    Resolver -->|combine field origins| Merge
    Resolver -->|validate effective roles| Receiving
    style Listing fill:#c8e6c9,stroke:#2e7d32
    style Traversal fill:#c8e6c9,stroke:#2e7d32
    style Resolver fill:#c8e6c9,stroke:#2e7d32
    style Merge fill:#c8e6c9,stroke:#2e7d32
    style Receiving fill:#c8e6c9,stroke:#2e7d32
~~~

### Command Paths

- **Listing and build.**
  [Listing](https://github.com/m2ux/prosiform/blob/2bb156c51f432f872c6a896943cff70ad6ad008b/src/prosiform/cli.py#L1924) supplies the declaration and accounts for each distinct YAML source. [Traversal](https://github.com/m2ux/prosiform/blob/2bb156c51f432f872c6a896943cff70ad6ad008b/src/prosiform/cli.py#L3940) supplies the invocation's snapshots and the current traversal's budget.
- **Raw and effective declarations.**
  [Choice discovery](https://github.com/m2ux/prosiform/blob/2bb156c51f432f872c6a896943cff70ad6ad008b/src/prosiform/cli.py#L3802) reads effective roles while passing the raw declaration into any new traversal.

### Preset Imports

- **Settings declarations.**
  [The parser](https://github.com/m2ux/prosiform/blob/2bb156c51f432f872c6a896943cff70ad6ad008b/src/prosiform/metadata.py#L1167) reads each entry in `use` as one YAML file mapped to its ordered selectors.

- **Compatible contributions.**
  [Field composition](https://github.com/m2ux/prosiform/blob/2bb156c51f432f872c6a896943cff70ad6ad008b/src/prosiform/imports.py#L726) keeps the physical origins behind a compatible value and reports conflicts before checking the receiver.
- **Receiving rules.**
  [Receiving validation](https://github.com/m2ux/prosiform/blob/2bb156c51f432f872c6a896943cff70ad6ad008b/src/prosiform/metadata.py#L297) applies Markdown preset restrictions to composed roles. The receiving document supplies the brief heading and local name.

## Behaviour

### Resolve One Listing

The listing asks the resolver to compose a named Markdown document's settings. This graph slice follows resolution to the settings target.

~~~mermaid
sequenceDiagram
    participant Listing as Preset listing
    participant Resolver as Import resolver
    Listing->>Resolver: Flatten declarations
    Resolver->>Resolver: Resolve each preset
    Resolver->>Resolver: Walk import edges
    Resolver->>Resolver: Capture the settings target
~~~

- **Combine fields and assess the receiver.**
  [Flattening](https://github.com/m2ux/prosiform/blob/2bb156c51f432f872c6a896943cff70ad6ad008b/src/prosiform/imports.py#L494) combines reached contributions and checks the resulting roles.
- **Count settings bytes.**
  [Target capture](https://github.com/m2ux/prosiform/blob/2bb156c51f432f872c6a896943cff70ad6ad008b/src/prosiform/imports.py#L518) enforces the consuming traversal's budgets before it accepts the captured data. Listing finishes its source recheck before writing JSON.

## What Changed

- **Deferral titles.**
  A plain deferral reads YAML when an effective role can change the names the title carries. Choice discovery replays those same target imports. A choice-aware deferral resolves the effective choices in the later entry's context.
- **Ledger and examples.**
  Reached settings sources appear as metadata, including discovery-only reads. The [runnable example](https://github.com/m2ux/prosiform/blob/2bb156c51f432f872c6a896943cff70ad6ad008b/example/preset-imports/README.md) imports a model map at the entry and a brief and substitution pair at the worker.

## Reading Order

1. [Preset metadata](https://github.com/m2ux/prosiform/blob/2bb156c51f432f872c6a896943cff70ad6ad008b/src/prosiform/metadata.py#L297) for receiver restrictions and declaration origins.
2. [Import resolution](https://github.com/m2ux/prosiform/blob/2bb156c51f432f872c6a896943cff70ad6ad008b/src/prosiform/imports.py#L494) for composition, snapshots and budgets.
3. [Bundle traversal](https://github.com/m2ux/prosiform/blob/2bb156c51f432f872c6a896943cff70ad6ad008b/src/prosiform/cli.py#L3940) for where discovery reuses raw declarations and effective roles.
4. [Preset authoring guide](https://github.com/m2ux/prosiform/blob/2bb156c51f432f872c6a896943cff70ad6ad008b/docs/writing/presets.md#shared-settings) for the source form and executable example.

## Risks and Watch Points

- **Conflict order.**
  The default-preset control checks a conflict in build and check mode and verifies that both preserve the previously published files.
- **Capture and carriage boundaries.**
  The handoff control mutates a YAML snapshot between traversals. Deferral controls check when an inline or discovered role settles the published title.

## References

- **R1.** [Composition and discovery evidence](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-12-12-1003-i22-e01-w01-resolve-imported-fields-during/validation.md).
- **R2.** [Authoring evidence](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-12-12-1003-i22-e01-w03-publish-composition-and-diagnostic/validation.md).
- **R3.** [Integrated change summary](https://github.com/m2ux/prosiform/pull/1009).
