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

W00–W04 are delivered. AC1–AC7 and AC9 are verified. Task PRs #900 and #902 merge into i20/e02/main; the current product revision is 74f1b7ce1ae4989ee89c5aa0139e467052055567. The [guide/inspection handoff](https://github.com/m2ux/prosiform/blob/e24980d5d7bf3e7ce8bdbfe03398011efe3ccdb0/artifacts/planning/2026-11-29-894-i20-e02-w04-scope-guide-and-preset/handoff.md) records full checks, current independent review/CI, declared-scope inspection and faithful source/bundle examples.

W05 retains two source-bound native creations that failed the isolation readback gate before inference; AC8 remains unchecked. A separately gated readOnly follow-up admits exactly two additional public synthetic consuming contexts, with unchanged model/provider/consumer semantics, refreshed accepted source/compiler/bundles, confined host read/write tools and actual input-before-output receipts. Aggregate W05 cap: four created contexts and at most two inference turns; no additional retry or probe. The follow-up pins the E02 composition integration correction at 916ed6a55300d1cf7c2f1cde6e18a8508b0b5f85, including refreshed compiler module hashes and all four synthetic combinations. Launch waits for required product checks, published protocol, live checkpoint readback and the exact source-bound release. No private classifier trial or fixture-board effect is included. E02 stays In Progress and epic PR #901 stays draft until the evidence and final integration review are complete.

## Work Breakdown

| Task | Description | Coverage | Depends on | Joins | Lane | Done |
| --- | --- | --- | --- | --- | --- | --- |
| [W00](https://github.com/m2ux/prosiform/commit/527e67b14e684af501d3334cdf3040319d9394da) | Scope specimens and contract | AC1 | [E01:W02](https://github.com/m2ux/prosiform/issues/870) | | | ✓ |
| [W01](https://github.com/m2ux/prosiform/pull/900) | Nested substitution metadata | AC2 | W00 | W02, W03 | | ✓ |
| [W02](https://github.com/m2ux/prosiform/pull/900) | Maintained source and corpus shape | AC3 | W00 | W01, W03 | | ✓ |
| [W03](https://github.com/m2ux/prosiform/pull/900) | Entry mapping and child transport | AC4, AC5, AC9 | W00 | W01, W02 | | ✓ |
| [W04](https://github.com/m2ux/prosiform/pull/902) | Scope guide and preset listing | AC6, AC7 | W01, W02, W03, [E01:W04](https://github.com/m2ux/prosiform/issues/870) | | | ✓ |
| [W05](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-11-29-894-i20-e02-w05-bounded-profile-consumption-evidence/) | Bounded profile consumption evidence | AC8 | W04 | | | |

## Acceptance Criteria

- [x] **AC1.** The nested substitution form and entry-scope boundary are accepted from source and expected-result specimens before contract admission, as the scrutiny record shows.
- [x] **AC2.** Metadata accepts the canonical nested substitution settings and refuses invalid shapes or scope values, as metadata tests and corpus fixtures show.
- [x] **AC3.** Maintained sources use canonical substitution settings with their established document and trial outcomes preserved, as the source inventory, paired hashes and full repository checks show.
- [x] **AC4.** Entry-owned configuration and trial mappings govern their bundle set under the declared path, fragment, precedence and reach rules, as the four-way binding and dispatch/deferral regression fixtures show.
- [x] **AC5.** Invalid run or trial-stub activation or conflicting contributions publish no result and identify their declarations, as the negative scope matrix shows.
- [x] **AC6.** The public contract and guide describe the emitted declaration, selection and field-specific binding behavior, as executable example, diagnostic and link checks show.
- [x] **AC7.** Preset inspection identifies declared substitution scope without bundling, as listing fixtures show.
- [ ] **AC8.** A representative changed profile-consumption path has reproducible source-bound observation evidence, as the predeclared bounded observation record shows.

- [x] **AC9.** Unselected trial-stub declarations in included sources are inert, as inclusion and matching-name fixtures show.

## References

- **R1.** [Scope design](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/design.md) — syntax, precedence, entry ownership and deferral boundary.
- **R2.** [Specimen matrix](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/matrix.md) — positive and refused controls and their observing checks.
- **R3.** [Substitution transport](https://github.com/m2ux/prosiform/blob/cbcfd090ae48b4df6e62edd5913aada151c1cd2a/src/prosiform/closure.py#L238) — existing map and fragment semantics.
- **R4.** [Dispatched bundle transport](https://github.com/m2ux/prosiform/blob/cbcfd090ae48b4df6e62edd5913aada151c1cd2a/src/prosiform/cli.py#L4674) — existing run mapping carried to child builds.

- **R5.** [Stub declaration issue](https://github.com/m2ux/prosiform/issues/893) — source requirements for inactive declarations, entry activation and preserved trial behavior.
