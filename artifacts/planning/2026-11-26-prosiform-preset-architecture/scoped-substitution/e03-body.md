## Overview

An operator can request a machine-readable ledger alongside the validated bundle set, read it without publishing, and hold a published set to it. The ledger identifies what the bundler selected and why; agent execution and transport receipts remain separate evidence.

## Problem

- Effective source hashes, selected regions, presets, substitutions and dispatch configuration are recorded internally or reconstructed by callers, with no published result contract.
- A structured ledger must share the bundle set's atomic publication and refusal boundary.
- A published set carries nothing a later reader can hold its sources and bundles to.

## Proposal

- **After local choices.**
  The projection consumes delivered local-group selection facts and the effective document/run substitution map. Publication aligns the accepted ledger clauses with the groups-only admitted contract, preserving the completed contract evidence.
- **Explicit output selection.**
  The proposed `--ledger` option adds one YAML ledger inside the run's bundle-set folder. Without the option, the generated Markdown is identical to the frozen baseline.
- **Recorded build facts.** The ledger carries:
  - a schema version, the build and profile identity and the invocation;
  - source-relative paths and hashes, selected regions, effective presets and their origins;
  - substitutions with their declared and effective scopes and origins, brief references, dispatch and deferral targets, levels and resolved model names;
  - the hash of each bundle.
- **Stated exclusions.**
  The ledger asserts no runtime effort, provider observation, delivery or semantic completeness, and records no warning.
- **Atomic publication.**
  The ledger uses the existing capture, provenance and publication paths; a failure publishes neither a partial ledger nor a mixed bundle set.
- **Inspection without publication.**
  A check-mode run with the option writes the same ledger to standard output and publishes nothing.
- **A digest of the ledger.**
  The option writes the ledger's SHA-256 beside it in the standard checksum format, so a change to the ledger itself is reported.
- **Verification.**
  The proposed `--verify` option holds a published ledger to its digest, re-hashes the sources and bundles the ledger names and reports each that differs, under codes of its own.
- **A published schema.**
  A JSON Schema for the ledger sits with the corpus, which holds each fixture's ledger to it.

## Work Breakdown

| Task | Description | Coverage | Depends on | Joins | Lane | Done |
| --- | --- | --- | --- | --- | --- | --- |
| [W00](https://github.com/m2ux/prosiform/commit/fbe054d280ca3eed4b535442a20937707439c5ce) | Ledger contract and frozen controls | AC1 | [E00:W04](https://github.com/m2ux/prosiform/issues/890) |  |  | ✓ |
| [W01](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/e03/w01.md) | Ledger projection and serialization | AC2 | W00, [E02:W03](https://github.com/m2ux/prosiform/issues/894) |  |  |  |
| [W02](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/e03/w02.md) | CLI publication and check mode | AC3, AC4, AC5 | W01 |  |  |  |
| [W03](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/e03/w03.md) | Public ledger contract and example | AC6 | W02 |  |  |  |
| [W04](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/e03/w04.md) | Ledger verification of a published set | AC7 | W03 |  |  |  |

## Acceptance Criteria

- [x] **AC1.** The ledger schema and frozen source and bundle controls state which values are build facts and which are outside the ledger, as the contract and specimen review shows.
- [ ] **AC2.** The requested ledger identifies each output's effective source, selection, dispatch and invocation facts deterministically, as ledger unit and corpus tests show.
- [ ] **AC3.** Enabling ledger output preserves the baseline Markdown bundle bytes, as paired output-hash fixtures show.
- [ ] **AC4.** Ledger and bundle-set publication share the existing complete-or-refused result boundary, as publication and failure tests and `make check` show.
- [ ] **AC5.** A check-mode run with the ledger option writes the ledger to standard output and publishes nothing, as the check-mode fixtures show.
- [ ] **AC6.** The public invocation contract and executable example describe and exercise the delivered ledger, as documentation and corpus checks show.
- [ ] **AC7.** A published set whose source or bundle bytes differ from its `ledger.yaml`, or whose ledger differs from its digest, is reported with the differing path, as the verification fixtures show.

## References

- **R1.** [Planning record](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture) — scope, ledger design, frozen controls and work items.
- **R2.** [Publication and delivery](https://github.com/m2ux/prosiform/blob/8cedda4cc06b0486168addc05f057161192a22a6/docs/bundles.md#publication) — existing publication boundaries.
