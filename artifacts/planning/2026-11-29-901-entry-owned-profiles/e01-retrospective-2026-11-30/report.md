# E01 Retrospective Review

**One surviving defect is fixed in E02 at [80695c2fb](https://github.com/m2ux/prosiform/commit/80695c2fb7a5b6059ad3f6550153becc57e324a2). Two historical E01 defects reproduce but already have their corrections in E02. No finding remains open.**

## Review Method

Read E01 [#870](https://github.com/m2ux/prosiform/issues/870), its ten task rows, thirteen acceptance criteria, approved choice-group contract/matrix, and the complete behavioral changeset from cbcfd090 to 2e49afdf. Inspect connected compiler owners and callers, local cardinality and request phases, carried/composed scopes, dispatch/deferral/brief transport, metadata-only listing, effective evaluation selection and native observation transport. Read the accepted native outcome and its independent adjudication separately from deterministic claims.

The delivered E01 tree equals merged dd5a4817. Re-run the historical compiler in an isolated worktree, preserving its list-based substitution grammar. Current probes use E02's approved scope-bearing grammar. This separates historical defects from effects of the later run-profile feature.

## Findings

| Finding | Observation | Disposition |
| --- | --- | --- |
| Historical F2: effective exact local choice | An E01 trial replacing a whole document hides a required exact local alternative from relevance. A valid named pick is incorrectly refused as irrelevant | Reproduced on E01; already fixed in E02 by [4f41e2bd](https://github.com/m2ux/prosiform/commit/4f41e2bd6610b59f00f4c972c4d8b1199aee8d94) |
| Historical F3: diagnostic phase ordering | An E01 conflict between two trial maps is reported before an invalid selector | Reproduced on E01; already fixed in E02 by [770bea2b](https://github.com/m2ux/prosiform/commit/770bea2b35360f69200f1a40e3eb6e433c63b93f) |
| F4: picked run-profile relevance | At E02 770bea2b, a fixed profile succeeds while the same profile supplied with --pick incorrectly requires a shadowed local choice. Explicitly requesting that shadowed group can also be accepted, or hide the first selector failure | Fixed at [80695c2fb](https://github.com/m2ux/prosiform/commit/80695c2fb7a5b6059ad3f6550153becc57e324a2) on i20/e02/main |

F4 is in the E01 selection path as extended by E02 run configuration; E01 did not support that later scope. The repair projects valid picks independently in each run-affecting group using the existing choice resolver, then prepares the entry map before full relevance validation. The full resolver retains responsibility for selector, pick and cardinality diagnostics. The evaluation caller consumes that same corrected map owner.

## Sources And Bundles

| Case | Source | Bundle or refusal |
| --- | --- | --- |
| Historical exact local choice | [E01 source](specimens/e01-retrospective/exact-local-choice/entry.md) | [Original/current observations](inherited-probes.json) |
| Corrected exact local choice | [E02 source](specimens/e02-main/exact-local-choice/entry.md) | [Actual bundle](specimens/e02-main/exact-local-choice/entry-a+trial.bundles/entry-a+trial.bundle.md) |
| Picked profile over a whole local key | [Source](https://github.com/m2ux/prosiform/blob/80695c2fb7a5b6059ad3f6550153becc57e324a2/fixtures/run-substitution-scope/picked-run-whole-key-shadows-local-choice/source/entry.md) | [Verified bundle](https://github.com/m2ux/prosiform/blob/80695c2fb7a5b6059ad3f6550153becc57e324a2/fixtures/run-substitution-scope/picked-run-whole-key-shadows-local-choice/expected/entry-fixture.bundle.md) |
| Picked profile over an exact key | [Source](https://github.com/m2ux/prosiform/blob/80695c2fb7a5b6059ad3f6550153becc57e324a2/fixtures/run-substitution-scope/picked-run-exact-key-shadows-local-choice/source/entry.md) | [Verified bundle](https://github.com/m2ux/prosiform/blob/80695c2fb7a5b6059ad3f6550153becc57e324a2/fixtures/run-substitution-scope/picked-run-exact-key-shadows-local-choice/expected/entry-fixture.bundle.md) |
| Shadowed request | [Source](https://github.com/m2ux/prosiform/blob/80695c2fb7a5b6059ad3f6550153becc57e324a2/fixtures/run-substitution-refusals/picked-run-profile-shadowed-request/source/entry.md) | [Refusal contract](https://github.com/m2ux/prosiform/blob/80695c2fb7a5b6059ad3f6550153becc57e324a2/fixtures/run-substitution-refusals/picked-run-profile-shadowed-request/manifest.toml) |
| Selector before invalid pick | [Source](https://github.com/m2ux/prosiform/blob/80695c2fb7a5b6059ad3f6550153becc57e324a2/fixtures/run-substitution-refusals/picked-run-profile-selector-before-invalid-pick/source/entry.md) | [Refusal contract](https://github.com/m2ux/prosiform/blob/80695c2fb7a5b6059ad3f6550153becc57e324a2/fixtures/run-substitution-refusals/picked-run-profile-selector-before-invalid-pick/manifest.toml) |

## Verification

- Historical E01: all 822 corpus fixtures, 78 focused resolver/listing tests and all 904 deterministic evaluation tests pass. Two newly constructed historical defects reproduce outside that original corpus.
- Repaired E02: 2,192 compiler tests, 1,487 harness checks, 914 corpus fixtures and all 906 deterministic evaluation tests pass. All required offline checks and online references across 463 documents pass.
- All four new valid regression manifests fail on 770bea2b and pass on 80695c2fb. Diagnostic message constraints distinguish ordering failures that share an error code.
- Sixty name/selector cases across historical/current builds, twelve multi-group projection cases, and all 27 retained further-review probes pass. Missing unrelated groups, reordered picks, bare requests, case folding, surplus/duplicate picks and fixed/unknown requests are covered.
- All compiler module bytes match their committed source. Exact-head GitHub Checks succeeds. [Current graph measurement](graph-method.md) records 141 contexts and 337 ordered steps across 66 affected reported processes, with truncation limits explicit.
- Fresh compilation of the four frozen harness/profile combinations produces all eight accepted native input bundles byte-for-byte. Earlier native consumption remains attributed to source 916ed6a and engineering d171e672. **No new model context is started.**

## Evidence Boundaries

E01's accepted native pair demonstrated actual selection and consumption of prebuilt bundles, not native --pick parsing. The original public receipts preserve their opaque-handoff, launcher-timing and missing-dollar-cost limits. Native outcome attribution and prior failed attempts remain intact; this review makes no new runtime-performance claim.

The first historical evaluation invocation found the older global pf through PATH despite the configured corpus build. Its nine tool-identity failures remain in the retained log; explicitly binding PATH and PYTHONPATH yields 904 passes. The initial negative manifests incorrectly declared an empty bundle list; corrected valid manifests then produce all four expected failures on the original E02 head. Neither preparation failure counts as a product regression.

No additional defect was established in local group identity, dispatch cardinality, brief independence, metadata-only listing, observation projection or child-turn attribution within this review. Static graph and bounded probes are not an exhaustive proof.
