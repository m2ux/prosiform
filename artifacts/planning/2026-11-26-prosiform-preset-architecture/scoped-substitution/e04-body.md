## Overview

An entry or local preset can explicitly reuse pure settings from a named preset in another captured source without importing its body or changing the receiving role. Effective origins remain visible in the build ledger.

## Problem

- Repeated entry maps and substitution settings have separate owners across source files.
- Reuse must preserve the declaring source's path meaning and the distinction between ordinary local routing, entry level maps and explicit entry stubs.

## Proposal

- **A narrow import declaration.**
  The proposed imports list names a source-relative `.yaml` settings file, whose top-level keys are its preset names, and an exact preset name, selecting exactly one named preset declaration by the existing complete-name normalization.
- **No body and no default.**
  An import reads only the target's own levels, substitutions and pure imports, and counts that declaration as selected; no implicit default or body is selected.
- **Pure settings and local roles.**
  Imported declarations contain only levels, substitution pairs and pure imports. The receiver owns subst.scope; an import cannot broaden it. The receiving preset owns its existing choice, stub, brief, group and capability role.
- **Existing reach.**
  Imported levels affect dispatch only where the entry-map rules permit them; substitutions retain the receiving preset's document or run scope. An import cannot activate a run mapping outside the entry.
- **Explicit origins.**
  Keys resolve from their original declaring source and substitutes keep the existing key-relative meaning. Existing selected-over-default layering remains explicit.
- **Explicit conflicts.**
  Equal contributions coalesce with every origin recorded; incompatible values in one flattened preset fail with both origins. Missing sources or presets, impure targets and cycles refuse the build.
- **Integrate existing group choices and listing.**
  Imported pure settings retain the receiving group's role. The import wiring extends the existing preset listing with imported declarations and their origins.
- **Ordinary accounting.**
  A source read only for an import counts toward the budgets. An imported substitution warns as unused once, where no importing document names its key.

## Work Breakdown

| Task | Description | Coverage | Depends on | Joins | Lane | Done |
| --- | --- | --- | --- | --- | --- | --- |
| [W00](https://github.com/m2ux/prosiform/commit/aaf5317a5014739da27617ee4e9775f9bcba3a16) | Pure import contract and controls | AC1 | [E03:W00](https://github.com/m2ux/prosiform/issues/868) | | | ✓ |
| [W01](https://github.com/m2ux/prosiform/pull/915) | Pure capture and direct levels | AC2 | W00 | | | ✓ |
| [W02](https://github.com/m2ux/prosiform/pull/917) | Nested origins refusals and ledger | AC3, AC4, AC6 | W01, [E03:W02](https://github.com/m2ux/prosiform/issues/868), [E02:W04](https://github.com/m2ux/prosiform/issues/894) | | | ✓ |
| [W03](https://github.com/m2ux/prosiform/pull/919) | Public reuse example and equivalence | AC5 | W02 | | | ✓ |
| W04 | YAML settings files as import targets | AC7, AC8 | W03 | | | |

## Acceptance Criteria

- [x] **AC1.** The pure import contract fixes the supported fields, exact target selection, lexical origins and conflict and cycle boundary against frozen controls, as the contract review shows.
- [x] **AC2.** The pure capture service returns only the exact normalized named preset metadata with its captured source identity, as direct-level and purity tests show.
- [x] **AC3.** Nested levels and substitutions retain lexical origins and receiving-role scope, with missing, impure, cyclic or conflicting imports refusing publication, as the origin and scope corpus and negative fixtures show.
- [x] **AC4.** The ledger traces imported settings to the captured declarations that contributed them, as ledger and import integration tests and `make check` show.
- [x] **AC5.** The documented reusable-settings example bundles to the same Markdown as its inline-settings control, as the paired example check and documentation checks show.

- [x] **AC6.** Preset listing identifies imported declarations and their origins without bundling, as import-listing corpus fixtures show.
- [ ] **AC7.** An import target is a `.yaml` settings file whose top-level keys name its presets, as the import corpus fixtures show.
- [ ] **AC8.** An import naming a file other than a `.yaml` settings file, or a preset named `default`, is refused at the import entry, as negative import fixtures show.

## References

- **R1.** [Planning record](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture) — the import design, valid and invalid matrix and work items.
- **R2.** [Key-relative Substitutes](https://github.com/m2ux/prosiform/issues/830) — the existing path-origin contract that imports preserve.
- **R3.** [Entry Stubs](https://github.com/m2ux/prosiform/issues/833) — explicit run-scoped fixture substitutions retain their current role.
- **R4.** [Capability Levels](https://github.com/m2ux/prosiform/issues/827) — the entry alone supplies the run's level map.

