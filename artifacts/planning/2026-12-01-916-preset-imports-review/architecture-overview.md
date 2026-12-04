# Architecture Overview — Preset Imports

> Architecture overview · [m2ux/prosiform#916](https://github.com/m2ux/prosiform/pull/916) · 2026-12-04

## Summary

A document preset can import levels and substitution pairs from a named preset in a shared YAML settings file. Bundling and preset listing use one resolver. Captured sources and declaration origins make reused values visible in the published ledger.

## Structure

The command prepares the document's presets before selection. The resolver follows import entries to bounded source reads and combines the selected values in each receiving preset. The ledger records the YAML capture and its contributing presets as build evidence.

```mermaid
flowchart LR
    Bundle["cli.traverse"]
    List["cli.list_presets"]
    Resolver["imports.Resolver"]
    Read["imports.read"]
    Paths["closure.inside"]
    Source["access.read_source"]
    Decode["imports.declared"]
    YAML["metadata.settings"]

    Bundle -->|"flatten presets"| Resolver
    List -->|"flatten presets"| Resolver
    Resolver -->|"locate import"| Paths
    Resolver -->|"capture target"| Read
    Read -->|"read within limit"| Source
    Read -->|"decode declarations"| Decode
    Decode -->|"parse settings"| YAML
```

The resolver and reader edges come from the indexed contexts for `flatten`, `target`, `located`, `read` and `declared`. The ledger's projection is described below.

### Source capture

- **Import location.**
  [`located`](https://github.com/m2ux/prosiform/blob/03e581e82b39f78f0bcbb341729924c0c0423435/src/prosiform/imports.py#L145) resolves the path relative to the file naming it. The settings extension and reserved name are held at the import entry.
- **Settings decoder.**
  [`settings`](https://github.com/m2ux/prosiform/blob/03e581e82b39f78f0bcbb341729924c0c0423435/src/prosiform/metadata.py#L687) parses one mapping and locates each top-level preset in the YAML file. The existing YAML reader holds the same duplicate-key and nesting rules.
- **Bounded input.**
  [`read`](https://github.com/m2ux/prosiform/blob/03e581e82b39f78f0bcbb341729924c0c0423435/src/prosiform/imports.py#L190) captures the target's bytes and holds them to the source limits. The build includes the capture in [publication rechecks](https://github.com/m2ux/prosiform/blob/03e581e82b39f78f0bcbb341729924c0c0423435/src/prosiform/cli.py#L1986).

### Effective settings

- **Preset resolution.**
  [`Resolver`](https://github.com/m2ux/prosiform/blob/03e581e82b39f78f0bcbb341729924c0c0423435/src/prosiform/imports.py#L407) walks nested imports by source and preset identity, verifies each selected declaration and combines its values with those of the receiver.
- **Scope and origins.**
  [`combined`](https://github.com/m2ux/prosiform/blob/03e581e82b39f78f0bcbb341729924c0c0423435/src/prosiform/imports.py#L556) preserves the chain of importing presets. Substitution keys resolve from the file declaring the pair, and the receiving preset determines where the pair applies.
- **Listing and ledger.**
  [`list_presets`](https://github.com/m2ux/prosiform/blob/03e581e82b39f78f0bcbb341729924c0c0423435/src/prosiform/cli.py#L1831) validates receiving substitutions before flattening. [`listing.details`](https://github.com/m2ux/prosiform/blob/03e581e82b39f78f0bcbb341729924c0c0423435/src/prosiform/listing.py#L24) prints declarations and effective settings with their origins. [`ledger.originated`](https://github.com/m2ux/prosiform/blob/03e581e82b39f78f0bcbb341729924c0c0423435/src/prosiform/ledger.py#L435) writes the effective declarations and the importing presets.

## Behaviour

The measured listing trace reaches the same resolver that bundling calls. The target reader has its own bounded-read trace.

### Import path refusal

When a listed document requests an unsupported import path, the resolver reports the refusal before publishing listing text.

```mermaid
sequenceDiagram
    participant CLI as cli.list_presets
    participant Resolver as imports.Resolver
    participant Path as imports.located
    participant Diagnostic as imports.refusal

    CLI->>Resolver: flatten document presets
    Resolver->>Resolver: resolve receiving preset
    Resolver->>Resolver: find named target
    Resolver->>Path: resolve import entry
    Path->>Diagnostic: create diagnostic at entry
```

- **Read the trace.**
  The indexed steps are `list_presets`, `flatten`, `preset`, `target`, `located` and `refusal`.
- **Follow the valid-path branch.**
  The separate location trace passes from `located` through `inside` and `resolve` to decode the path segment. Both branches retain the path as authored for diagnostic reference.

### Target read

After path resolution, the target reader uses the ceiling for the current invocation.

```mermaid
sequenceDiagram
    participant Resolver as imports.Resolver
    participant Reader as imports.read
    participant Limits as limits.Limits

    Resolver->>Reader: read the settings target
    Reader->>Limits: obtain byte ceiling
```

- **Read the trace.**
  The indexed steps are `target`, `read` and `Limits.of`. The reader context also shows calls to `read_source`, `declared` and `capture_of`.
- **Return effective values.**
  One cached target can supply several named presets. The resolver flattens only the settings that the selected preset supplies through its declared imports.

## What Changed

### Bundling and listing

- **Shared YAML declarations.**
  A settings file maps preset names to settings. The receiving Markdown preset owns the role and substitution scope.
- **One read and resolution path.**
  The compiler and listing load the same settings through the resolver. The compiler's source accounting includes those bytes in the run and the ledger.

### Observability

- **Source and chain reporting.**
  The build pins a YAML source by digest. The ledger names the declaring preset and each importing preset leading to it.
- **Corpus and author guide.**
  The paired example checks identical bundle bytes, and the import and listing fixtures exercise selection, refusals and budgets under the YAML contract.

## Reading Order

1. [`metadata.settings`](https://github.com/m2ux/prosiform/blob/03e581e82b39f78f0bcbb341729924c0c0423435/src/prosiform/metadata.py#L687) decodes the input shape and reserved-name boundary.
2. [`imports.Resolver`](https://github.com/m2ux/prosiform/blob/03e581e82b39f78f0bcbb341729924c0c0423435/src/prosiform/imports.py#L407) owns the import walk, capture and combination.
3. [`cli.traverse.flattened`](https://github.com/m2ux/prosiform/blob/03e581e82b39f78f0bcbb341729924c0c0423435/src/prosiform/cli.py#L3333) adds import captures to the build.
4. [`cli.list_presets`](https://github.com/m2ux/prosiform/blob/03e581e82b39f78f0bcbb341729924c0c0423435/src/prosiform/cli.py#L1831) shows how the informational command shares that resolver.
5. [`ledger.project`](https://github.com/m2ux/prosiform/blob/03e581e82b39f78f0bcbb341729924c0c0423435/src/prosiform/ledger.py#L739) and [the paired example](https://github.com/m2ux/prosiform/blob/03e581e82b39f78f0bcbb341729924c0c0423435/example/preset-imports/README.md#L1) show what the operator can verify.

## Risks and Watch Points

- **Files remain bounded.**
  Budget regressions are visible in the build and listing fixtures. Any target budget crossing names that source and the chain reaching it.
- **Imports preserve two different path bases.**
  The substitution key starts at the declaring settings file and the value at the key's directory. The nested-origin fixtures check the resulting route.

## References

- [Graph measurements](graph-measurements.json) records the indexed head, compared target, relationships and ordered traces.
- [W04 validation](../2026-12-02-869-i20-e04-w04-yaml-settings-files-as/validation.md) records the passing test plan and exact tested tree.
- [Agent review](agent-review.json) records the review of this head and the earlier findings and fixes.
