## Overview

An author selects a profile once at the entry, and every dispatched bundle resolves its setting links through that selected file. Each link retains its heading fragment, so a flow receives the configuration section it references. Harness selection remains independent.

## Problem

- **Local mappings stop at their writer.**
  An entry's ordinary substitution redirects its own links but supplies no mapping to child flows.
- **Run-wide substitution has a trial role.**
  Entry stubs already transport mappings across dispatched bundles, but production configuration is not a test stand-in.
- **Scope needs one owner.**
  A run-wide map must be fixed by the entry, with path origins and conflicts observable and nested activation refused.

## Proposal

- **Nested substitution settings.**
  The canonical subst value is a mapping containing scope and pairs. Document is the ordinary default scope; run is explicit. Existing list-shaped values are refused after maintained sources and fixtures adopt the canonical shape.
- **Entry-owned run mappings.**
  A selected named entry preset may state run scope, including a choice alternative. Default presets cannot establish run scope. Included sources may declare inactive run-scoped presets but cannot activate them.
- **Existing transport.**
  Reuse the captured substitution map and dispatched-bundle transport. Keys and values retain existing lexical path and fragment rules; no application configuration reader or new dependency is introduced.
- **Explicit precedence.**
  Exact-section keys are considered before whole-document keys. At the same key, entry trial stubs take precedence over entry configuration, which takes precedence over writer-local pairs. Conflicting contributions within a layer fail with their origins.
- **Limited deferral.**
  A deferred setting link is rewritten to its concrete selected file and fragment. A deferred workflow starts another compilation and establishes its own configuration; preset names alone convey no mapping.
- **One canonical shape.**
  Maintained code, documentation, examples and corpus inputs adopt nested scope and pairs. Frozen historical source and result records retain their bytes. Trial stubs with substitution pairs state run scope explicitly.
- **Source-bound evidence.**
  Synthetic fixtures show all independent harness/profile pairings, scope and refusal boundaries, and the original document/stub controls. A bounded observation checks a representative consuming path after deterministic acceptance.

## Work Breakdown

| Task | Description | Coverage | Depends on | Joins | Lane | Done |
| --- | --- | --- | --- | --- | --- | --- |
| [W00](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/e02/w00.md) | Scope specimens and contract | AC1 | [E01:W02](https://github.com/m2ux/prosiform/issues/870) |  |  |  |
| [W01](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/e02/w01.md) | Nested substitution metadata | AC2 | W00 | W02, W03 |  |  |
| [W02](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/e02/w02.md) | Maintained source and corpus shape | AC3 | W00 | W01, W03 |  |  |
| [W03](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/e02/w03.md) | Entry mapping and child transport | AC4, AC5 | W00 | W01, W02 |  |  |
| [W04](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/e02/w04.md) | Scope guide and preset listing | AC6, AC7 | W01, W02, W03, [E01:W04](https://github.com/m2ux/prosiform/issues/870) |  |  |  |
| [W05](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/e02/w05.md) | Bounded profile consumption evidence | AC8 | W04 |  |  |  |

## Acceptance Criteria

- [ ] **AC1.** The nested substitution form and entry-scope boundary are accepted from source and expected-result specimens before contract admission, as the scrutiny record shows.
- [ ] **AC2.** Metadata accepts the canonical nested substitution settings and refuses invalid shapes or scope values, as metadata tests and corpus fixtures show.
- [ ] **AC3.** Maintained sources use canonical substitution settings with their established document and trial outcomes preserved, as the source inventory, paired hashes and full repository checks show.
- [ ] **AC4.** A selected entry run mapping determines references throughout its bundle set under existing path, fragment and grouping rules, as the four-way binding and transitive-dispatch fixtures show.
- [ ] **AC5.** Invalid run mapping activation or conflicting contributions publish no result and identify their declarations, as the negative scope matrix shows.
- [ ] **AC6.** Public examples produce the documented field-specific bundles through independent named choices, as documentation, link and corpus checks show.
- [ ] **AC7.** Preset inspection identifies declared substitution scope without bundling, as listing fixtures show.
- [ ] **AC8.** A representative changed profile-consumption path has reproducible source-bound observation evidence, as the predeclared bounded observation record shows.

## References

- **R1.** [Scope design](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/design.md) — syntax, precedence, entry ownership and deferral boundary.
- **R2.** [Specimen matrix](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/matrix.md) — positive and refused controls and their observing checks.
- **R3.** [Substitution transport](https://github.com/m2ux/prosiform/blob/cbcfd090ae48b4df6e62edd5913aada151c1cd2a/src/prosiform/closure.py#L238) — existing map and fragment semantics.
- **R4.** [Dispatched bundle transport](https://github.com/m2ux/prosiform/blob/cbcfd090ae48b4df6e62edd5913aada151c1cd2a/src/prosiform/cli.py#L4674) — existing run mapping carried to child builds.
