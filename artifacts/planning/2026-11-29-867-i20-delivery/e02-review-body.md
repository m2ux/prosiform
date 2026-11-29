## Overview

Authors can select one profile at the compilation entry and supply its settings to every generated child bundle. Production configuration, trial overrides and local mappings have separate roles, with invalid activation rejected before output is published.

## Changes

### Scoped Metadata

- **Validate canonical settings.**
  Substitution declares ordered pairs with document or run scope; maintained sources and examples use that grammar.

### Shared Configuration

- **Bind the entry profile.**
  The selected configuration reaches inclusion, composition, briefs and transitive child bundles with explicit precedence and declaration origins.
- **Account for run usage.**
  Unused selected profiles remain valid and unused pairs warn once across the bundle set.

### Entry Ownership

- **Guard activation.**
  The initial compilation reference owns run selection; later, cached and same-source references refuse activation with source locations.
- **Keep deferred runs explicit.**
  Deferred workflows establish their own configuration, while deferred setting links retain their selected concrete target.

### Preset Inspection

- **Expose declared scope.**
  Inspection reports document/run settings, including empty declarations, without selecting presets, following targets or publishing bundles.
- **Show executable bindings.**
  The guide links independent harness/profile sources and byte-checked root/child snapshots with reproducible commands.

### Authoring Contract

- **State the binding rules.**
  The governing contract and maintained rule descriptions identify scope, ownership, matching and the separate configuration and trial layers.

## References

- **R1.** [Entry-owned scoped substitution](https://github.com/m2ux/prosiform/pull/900) — Canonical metadata, maintained inputs, transport, activation guards and observing checks.

- **R2.** [Scope guide and preset inspection](https://github.com/m2ux/prosiform/pull/902) — Declared scope, public examples and inspection without bundling.
