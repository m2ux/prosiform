## Overview

An author can select a shared substitution map for a complete bundle set, reuse narrowly scoped preset settings and select independent local alternatives through named pick tokens, while an operator can inspect the exact effective sources and configuration behind every published bundle. The goal the reviews test against is reproducible, local configuration with readable authored policy, observable selection results and forms accepted from specimen files.

## Problem

Effective configuration is spread across sources, and nothing published relates, reuses, groups or checks it.

- **Effective configuration is reconstructed by hand.**
  Sources, preset selections, substitutions and dispatched bundles are individually inspectable, but no published result relates them or lets a later reader check them.
- **Shared settings are repeated across entries.**
  A named preset governs its declaring document, so entry model maps and repeated substitution settings have separate copies.
- **Independent exclusive choices lack local identities.**
  A document's alternatives form one exclusive set, so separate component and test choices cannot each require one member.
- **A document's choices are learned from a refusal.**
  The alternatives a document declares are listed only when a build fails for want of one.
- **Proposed forms are judged from prose.**
  New metadata and output are described before any file shows an author's source or an operator's result.

## Proposal

- **Specimens before contract.**
  Each proposed form is written as source and expected-output files, marked real or hand-written, and ruled on before its contract text exists.
- **A build ledger.**
  An explicit option publishes one YAML ledger beside the bundle set, naming effective selections, source origins, dispatch configuration and the invocation, with authored Markdown unchanged.
- **A checkable result.**
  A second option holds a published set to its ledger, and the ledger to a digest written with it, so a changed source, bundle or ledger is reported.
- **Pure explicit imports.**
  A preset imports a named source's levels and substitutions, retaining their lexical origins and the receiving preset's scope, with explicit conflict and cycle refusals.
- **Shared configuration.**
  A selected entry preset can bind a shared profile file through explicit run-scoped substitutions. Other presets retain document scope.
- **Canonical substitution settings.**
  Substitutions use a mapping with scope and pairs. Maintained sources and fixtures use that shape; frozen historical controls retain their recorded bytes.
- **Choices first.**
  Deliver local choices, scoped substitutions, ledger and imports in that priority order. The initial specimen scrutiny is complete. Later features own their integration with delivered choices.
- **Named local choices.**
  Alternatives name local exclusive groups, so component/test and harness/profile selections remain independent. Tokens such as ?harness and ?profile request those groups explicitly; fixed and open selections compose without combined presets.
- **A listing without a build.**
  One option prints a document's presets, grouped alternatives and imports, publishing nothing.
- **One observable contract.**
  Frozen build specimens, public documentation and bounded source-bound observations distinguish accepted output, refusal and actual execution.

## Work Breakdown

| Epic | Description | Coverage | Depends on | Done |
| --- | --- | --- | --- | --- |
| [E00](https://github.com/m2ux/prosiform/issues/890) | Design Specimens | AC5 | | ✓ |
| [E01](https://github.com/m2ux/prosiform/issues/870) | Local Choice Groups | AC1, AC2, AC3, AC4, AC5, AC7 | [E00](https://github.com/m2ux/prosiform/issues/890) | ✓ |
| [E02](https://github.com/m2ux/prosiform/issues/894) | Scoped Substitutions | AC2, AC3, AC4, AC5, AC8, AC9 | [E00](https://github.com/m2ux/prosiform/issues/890) | |
| [E03](https://github.com/m2ux/prosiform/issues/868) | Build Ledger | AC1, AC3, AC4, AC5, AC6 | [E00](https://github.com/m2ux/prosiform/issues/890) | |
| [E04](https://github.com/m2ux/prosiform/issues/869) | Preset Imports | AC1, AC2, AC3, AC4, AC5, AC7 | [E00](https://github.com/m2ux/prosiform/issues/890) | |

## Acceptance Criteria

- [ ] **AC1.** A published build's effective source bindings, local selections and invocation can be reconstructed from its ledger with the authored bundle text unchanged, as the ledger corpus and end-to-end checks show.
- [ ] **AC2.** Reused settings and named local selections retain their declared scope and source-relative meaning through dispatch and deferral, as the preset-scope and named-selector corpus shows.
- [ ] **AC3.** Invalid configuration publishes no partial result and identifies the conflicting or incomplete declaration, as the refusal and publication fixtures show.
- [ ] **AC4.** Public usage examples agree with the delivered configuration contract and preserve their authored outcomes, as `make check` and the bounded changed-behavior record show.
- [ ] **AC5.** The delivered configuration contract states only forms accepted from specimen files, as the planning record's rulings and the contract's clauses show.
- [ ] **AC6.** A published bundle set whose sources or bundles differ from its ledger, or whose ledger differs from its digest, is reported by one command, as the verification fixtures show.
- [ ] **AC7.** A document's presets, grouped alternatives and imports can be read without bundling it, as the listing fixtures show.

- [ ] **AC8.** A selected entry profile determines the configuration sections reached by every dispatched bundle, as the scoped-substitution corpus shows.
- [ ] **AC9.** Maintained sources express substitutions through nested scope and pairs settings, as metadata and corpus checks show.

## Non-Goals

- It defines no generic preset inheritance or persistent context between independent compilations.
- It changes no authored Contract, operation or result policy through metadata imports.
- It adds no inline-brief behavior or model-capability guarantee.
- It embeds no permissions, secrets, runtime sessions or capacity settings in presets.
- It implements no structured model or effort descriptor and no focused reviewer mode.
- It changes no Rust build's frozen contract target and evaluates no private application data.

## References

- **R1.** **Source.** [Confirmed goal and boundary](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/scope.md) — the feature scope this plan makes true.
- **R2.** [Planning record](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture) — the design, specimen sets, work items and review.
- **R3.** [Source metadata at 0.36.0](https://github.com/m2ux/prosiform/blob/8cedda4cc06b0486168addc05f057161192a22a6/docs/sources.md#frontmatter) — the fixed baseline fields.
- **R4.** [Design Patterns](https://github.com/m2ux/prosiform/issues/526) — the existing documentation-only catalogue; this plan owns bundler changes rather than its pattern pages.
- **R5.** [Production Build](https://github.com/m2ux/prosiform/issues/532) — the independent frozen-contract Rust implementation.
