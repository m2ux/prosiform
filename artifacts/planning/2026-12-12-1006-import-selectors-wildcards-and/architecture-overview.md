# Architecture Overview — Wildcard Preset Imports

> architecture-overview · [m2ux/prosiform#1006](https://github.com/m2ux/prosiform/pull/1006) · 2026-12-12

## Summary

A grouped import can select one name or a wildcard set within a local YAML file. Builds and listings share the resolver, which tracks each selected declaration and bounds the work it performs. The executable authoring example shows a wildcard followed through a second settings file.

## Structure

The command paths provide one resolver per traversal. The resolver reads setting declarations through the metadata decoder and accounts for each import against the traversal's limits.

~~~mermaid
flowchart LR
    subgraph Command [Command paths]
        CLI[Build and listing]
    end
    subgraph Imports [Preset imports]
        Resolve[Import resolver]
        Selection[Selector matching]
        Compose[Origin composition]
    end
    subgraph Policies [Declarations and limits]
        Decode[YAML metadata]
        Budget[Traversal budgets]
    end
    CLI -->|flatten imports| Resolve
    Resolve -->|read declared presets| Decode
    Resolve -->|expand selectors| Selection
    Resolve -->|merge field origins| Compose
    Resolve -->|check import work| Budget
    style CLI fill:#c8e6c9,stroke:#2e7d32
    style Resolve fill:#c8e6c9,stroke:#2e7d32
    style Selection fill:#c8e6c9,stroke:#2e7d32
    style Compose fill:#c8e6c9,stroke:#2e7d32
    style Decode fill:#c8e6c9,stroke:#2e7d32
    style Budget fill:#c8e6c9,stroke:#2e7d32
~~~

### Preset Resolution

- **Declaration lookup.** [Settings decoding](https://github.com/m2ux/prosiform/blob/c5ee72a9c914a01900e1e41b2719a21227e08c56/src/prosiform/metadata.py#L689) accepts grouped imports and reserves the wildcard character in settings-file preset names. [Selector matching](https://github.com/m2ux/prosiform/blob/c5ee72a9c914a01900e1e41b2719a21227e08c56/src/prosiform/imports.py#L372) indexes exact names and visits wildcard candidates in declaration order.
- **Concrete edges.** [The resolver](https://github.com/m2ux/prosiform/blob/c5ee72a9c914a01900e1e41b2719a21227e08c56/src/prosiform/imports.py#L584) captures each settings file once in the traversal. It checks overlaps and eligibility before following each selected declaration. The [active stack](https://github.com/m2ux/prosiform/blob/c5ee72a9c914a01900e1e41b2719a21227e08c56/src/prosiform/imports.py#L631) locates cycles and holds completed flattened settings.
- **Field origins.** [Composition](https://github.com/m2ux/prosiform/blob/c5ee72a9c914a01900e1e41b2719a21227e08c56/src/prosiform/imports.py#L720) retains each distinct declaration through a nested diamond and preserves first reach of the importing presets.

## Behaviour

### Refuse Import Work at the Selector

The listing uses the same resolver as a build and reports import-work exhaustion at the active selector.

~~~mermaid
sequenceDiagram
    participant CLI as Command listing
    participant Resolve as Import resolver
    CLI->>Resolve: Flatten declared imports
    Resolve->>Resolve: Resolve the preset
    Resolve->>Resolve: Charge import work
    Resolve->>Resolve: Form the located refusal
    Resolve-->>CLI: Refuse the listing
~~~

- **Read declarations.** [The listing entry point](https://github.com/m2ux/prosiform/blob/c5ee72a9c914a01900e1e41b2719a21227e08c56/src/prosiform/cli.py#L1935) reads the Markdown declaration and passes the imports to the resolver.
- **Charge work.** [The counter](https://github.com/m2ux/prosiform/blob/c5ee72a9c914a01900e1e41b2719a21227e08c56/src/prosiform/imports.py#L562) checks the configured limit before selection and composition accumulate results.
- **Report the crossing.** [The command's import error handling](https://github.com/m2ux/prosiform/blob/c5ee72a9c914a01900e1e41b2719a21227e08c56/src/prosiform/cli.py#L1792) publishes the resolver diagnostic and its chain. Source-byte crossings keep their own diagnostic path.

## What Changed

### Import Work

- **Selector order.** Concrete declarations follow the author’s selector list and each YAML file's declaration order. A cached match saves matching work while each edge and imported origin still counts.
- **Budget record.** [The limit declaration](https://github.com/m2ux/prosiform/blob/c5ee72a9c914a01900e1e41b2719a21227e08c56/src/prosiform/limits.py#L48) adds the import-work ceiling to the run's ledger. The other budget values and bundle bytes match the frozen comparison.

### Authoring Evidence

- **Nested settings.** The [shared settings guide](https://github.com/m2ux/prosiform/blob/c5ee72a9c914a01900e1e41b2719a21227e08c56/docs/writing/presets.md#shared-settings) traces a worker wildcard through a shared preset to an exact nested import. The [example ledger](https://github.com/m2ux/prosiform/blob/c5ee72a9c914a01900e1e41b2719a21227e08c56/example/preset-imports/README.md#what-the-ledger-states) records both YAML files and the substitution's declaration.

## Reading Order

1. [Metadata decoding](https://github.com/m2ux/prosiform/blob/c5ee72a9c914a01900e1e41b2719a21227e08c56/src/prosiform/metadata.py#L689) for settings-file shape and reserved names.
2. [Selector matching](https://github.com/m2ux/prosiform/blob/c5ee72a9c914a01900e1e41b2719a21227e08c56/src/prosiform/imports.py#L372) for matching, canonical traversal and budgets.
3. [Import checks](https://github.com/m2ux/prosiform/blob/c5ee72a9c914a01900e1e41b2719a21227e08c56/src/tests/test_preset_imports.py#L531) for exact controls, caching and refusal boundaries.
4. [Executable authoring check](https://github.com/m2ux/prosiform/blob/c5ee72a9c914a01900e1e41b2719a21227e08c56/src/tests/test_example_preset_imports.py#L97) for byte-equivalent bundles and ledger verification.

## Risks and Watch Points

- **Dense catalogs and shared origins.** The budget charges matching, edges and each merged origin before growth. The large catalog and nested control exercise these paths.
- **Declaration identity.** Overlap, normalized ambiguity and cycles are distinguished at their selectors. The refusal checks preserve original locations and publication state.

## References

- **R1.** [W01 acceptance evidence](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-12-12-1002-i22-e00-w01-expand-wildcard-selectors/validation.md) — selector behavior, refusals and budget checks.
- **R2.** [W02 acceptance evidence](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-12-12-1002-i22-e00-w02-document-wildcard-and-nested/validation.md) — the paired example, ledger and documentation checks.
