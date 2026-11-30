## Overview

Authors can **select one profile at the compilation entry** and use its settings throughout the generated bundle set. Harness and profile choices stay independent, so either harness can use the fixture or production profile.

This gives production configuration an explicit run scope alongside document-local mappings and trial overrides. The compiler preserves field-specific links, precedence and declaration origins, rejects conflicting or nested activation, and warns once for unused run settings. Preset inspection exposes declared scope without building output. Public examples and actual native consumers demonstrate the resulting source-to-bundle bindings.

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
  The initial compilation reference owns run selection; later, cached and same-source references refuse activation with source locations. Untagged composed copies consume the captured configuration without reopening profile selection.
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

### Choice Resolution

- **Resolve picked run profiles.**
  Fixed and picked profile selections prepare the same entry-map context before local relevance and full request validation.
- **Use effective precedence.**
  Local choice relevance uses the shared substitution lookup on authored links, with isolated candidate records.
- **Validate selection before conflicts.**
  Entry and deferred requests retain their own selector, pick and cardinality diagnostics before run-layer union conflicts.

## References

- **R1.** [Entry-owned scoped substitution](https://github.com/m2ux/prosiform/pull/900) — Canonical metadata, maintained inputs, transport, activation guards and observing checks.

- **R2.** [Scope guide and preset inspection](https://github.com/m2ux/prosiform/pull/902) — Declared scope, public examples and inspection without bundling.

- **R3.** [Architecture Overview](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-29-901-entry-owned-profiles/architecture-overview.md) — measured structure, ordered flows and reading order.
- **R4.** [Agent Review](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-29-901-entry-owned-profiles/agent-review.json) — exact-head integration and acceptance review, including the corrected composition case.
- **R5.** [Native Consumption Evidence](https://github.com/m2ux/prosiform/blob/d171e6728e7e6973d2d11ef654a329d24f0fcf4d/artifacts/planning/2026-11-29-894-i20-e02-w05-bounded-profile-consumption-evidence/README.md) — selected input reads, typed results, usage and retained setup failures.

- **R6.** [Further Review](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-29-901-entry-owned-profiles/further-review-2026-11-30/report.md) — retained choice-relevance and selector-order counterexamples with actual source and bundle specimens.

- **R7.** [Review Repairs](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-29-901-entry-owned-profiles/repair-2026-11-30/result.md) — fixes, observing regressions, final checks and byte-identical native-input bridge.

- **R8.** [E01 Retrospective](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-29-901-entry-owned-profiles/e01-retrospective-2026-11-30/report.md) — plan-to-changeset review, inherited defects and the picked-profile correction with fresh checks.
