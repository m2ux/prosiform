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
- **Entry configuration relevance.**
  An explicitly selected run profile is valid without a consumed setting. Unused settings warn once across the bundle set; ordinary writer-local choices retain their selected-content relevance rules.
- **Entry-owned run mappings.**
  A selected named entry preset may state run scope, including a choice alternative. Default presets cannot establish run scope. Included sources may declare inactive run-scoped presets but cannot activate them.
- **Inactive trial declarations.**
  Included sources may declare unselected trial stubs. Only explicit off-entry stub selection raises E_STUB_OFF_ENTRY; matching entry tags leave nested declarations inert, including on cached references.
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

## Delivery Checkpoint

W00–W03 are delivered; AC1–AC5 and AC9 are verified. PR #900 merges the reviewed implementation into i20/e02/main at 46f0ae0b2abe5a52fd2e52b38ba190c98114f60d. The [final evidence](https://github.com/m2ux/prosiform/blob/d6d5b02a9eaaf71a019758d49a461eac2405fa74/artifacts/planning/2026-11-29-894-i20-e02-w01-nested-substitution-metadata/handoff.md) retains 2,192 build tests, 1,472 harness tests, 899 corpus cases, 904 deterministic evaluation checks, current independent review and successful GitHub CI.

The operator-approved unused-profile warning policy is implemented. Source identity, mapping precedence, entry-only activation, cached/same-source guards and failure observations are indexed with the actual source and bundles. W04 guide/listing and W05 bounded observation remain open. E02 stays In Progress while delivery continues.

## Work Breakdown

| Task | Description | Coverage | Depends on | Joins | Lane | Done |
| --- | --- | --- | --- | --- | --- | --- |
| [W00](https://github.com/m2ux/prosiform/commit/527e67b14e684af501d3334cdf3040319d9394da) | Scope specimens and contract | AC1 | [E01:W02](https://github.com/m2ux/prosiform/issues/870) | | | ✓ |
| [W01](https://github.com/m2ux/prosiform/pull/900) | Nested substitution metadata | AC2 | W00 | W02, W03 | | ✓ |
| [W02](https://github.com/m2ux/prosiform/pull/900) | Maintained source and corpus shape | AC3 | W00 | W01, W03 | | ✓ |
| [W03](https://github.com/m2ux/prosiform/pull/900) | Entry mapping and child transport | AC4, AC5, AC9 | W00 | W01, W02 | | ✓ |
| [W04](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/e02/w04.md) | Scope guide and preset listing | AC6, AC7 | W01, W02, W03, [E01:W04](https://github.com/m2ux/prosiform/issues/870) | | | |
| [W05](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/e02/w05.md) | Bounded profile consumption evidence | AC8 | W04 | | | |

## Acceptance Criteria

- [x] **AC1.** The nested substitution form and entry-scope boundary are accepted from source and expected-result specimens before contract admission, as the scrutiny record shows.
- [x] **AC2.** Metadata accepts the canonical nested substitution settings and refuses invalid shapes or scope values, as metadata tests and corpus fixtures show.
- [x] **AC3.** Maintained sources use canonical substitution settings with their established document and trial outcomes preserved, as the source inventory, paired hashes and full repository checks show.
- [x] **AC4.** Entry-owned configuration and trial mappings govern their bundle set under the declared path, fragment, precedence and reach rules, as the four-way binding and dispatch/deferral regression fixtures show.
- [x] **AC5.** Invalid run or trial-stub activation or conflicting contributions publish no result and identify their declarations, as the negative scope matrix shows.
- [ ] **AC6.** The public contract and guide describe the emitted declaration, selection and field-specific binding behavior, as executable example, diagnostic and link checks show.
- [ ] **AC7.** Preset inspection identifies declared substitution scope without bundling, as listing fixtures show.
- [ ] **AC8.** A representative changed profile-consumption path has reproducible source-bound observation evidence, as the predeclared bounded observation record shows.

- [x] **AC9.** Unselected trial-stub declarations in included sources are inert, as inclusion and matching-name fixtures show.

## References

- **R1.** [Scope design](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/design.md) — syntax, precedence, entry ownership and deferral boundary.
- **R2.** [Specimen matrix](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/matrix.md) — positive and refused controls and their observing checks.
- **R3.** [Substitution transport](https://github.com/m2ux/prosiform/blob/cbcfd090ae48b4df6e62edd5913aada151c1cd2a/src/prosiform/closure.py#L238) — existing map and fragment semantics.
- **R4.** [Dispatched bundle transport](https://github.com/m2ux/prosiform/blob/cbcfd090ae48b4df6e62edd5913aada151c1cd2a/src/prosiform/cli.py#L4674) — existing run mapping carried to child builds.

- **R5.** [Stub declaration issue](https://github.com/m2ux/prosiform/issues/893) — source requirements for inactive declarations, entry activation and preserved trial behavior.
