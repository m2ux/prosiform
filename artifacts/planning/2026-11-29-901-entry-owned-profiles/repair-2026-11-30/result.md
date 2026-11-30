# E02 Review Repair Verification

The repair is committed at 770bea2b35360f69200f1a40e3eb6e433c63b93f in existing epic PR #901. F2 and F3 are fixed; original counterexamples and failed setup observations remain in their records.

## Corrections

- **F2 — Local choices follow real lookup.** cli.routed evaluates candidate alternatives against authored destinations using Substitution.redirect. Candidate records are isolated from run-usage accounting. Required exact choices are selectable, ineffective rewritten-only choices are unnecessary, and irrelevant explicit requests are refused.
- **F3 — Selection errors precede union conflicts.** cli.staked retains a conflicting map until selector, pick and cardinality validation completes. The caller's entry/defer role controls the refusal; the deterministic evaluation caller supplies that role too.

## Source and Bundle Specimens

| Case | Source | Bundle or refusal |
| --- | --- | --- |
| Exact local choice requested | [Source](https://github.com/m2ux/prosiform/blob/770bea2b35360f69200f1a40e3eb6e433c63b93f/fixtures/run-substitution-scope/local-exact-choice-request/source/entry.md) | [Bundle](https://github.com/m2ux/prosiform/blob/770bea2b35360f69200f1a40e3eb6e433c63b93f/fixtures/run-substitution-scope/local-exact-choice-request/expected/entry-a+fixture.bundle.md) |
| Rewritten-only choice omitted | [Source](https://github.com/m2ux/prosiform/blob/770bea2b35360f69200f1a40e3eb6e433c63b93f/fixtures/run-substitution-scope/rewritten-local-choice-unused/source/entry.md) | [Bundle](https://github.com/m2ux/prosiform/blob/770bea2b35360f69200f1a40e3eb6e433c63b93f/fixtures/run-substitution-scope/rewritten-local-choice-unused/expected/entry-fixture.bundle.md) |
| Picked profile with irrelevant local choice | [Source](https://github.com/m2ux/prosiform/blob/770bea2b35360f69200f1a40e3eb6e433c63b93f/fixtures/run-substitution-scope/rewritten-local-choice-picked-profile/source/entry.md) | [Bundle](https://github.com/m2ux/prosiform/blob/770bea2b35360f69200f1a40e3eb6e433c63b93f/fixtures/run-substitution-scope/rewritten-local-choice-picked-profile/expected/entry-fixture.bundle.md) |
| Effective choice required | [Source](https://github.com/m2ux/prosiform/blob/770bea2b35360f69200f1a40e3eb6e433c63b93f/fixtures/run-substitution-refusals/local-exact-choice-required/source/entry.md) | [Expected refusal](https://github.com/m2ux/prosiform/blob/770bea2b35360f69200f1a40e3eb6e433c63b93f/fixtures/run-substitution-refusals/local-exact-choice-required/manifest.toml) |
| Ineffective request refused | [Source](https://github.com/m2ux/prosiform/blob/770bea2b35360f69200f1a40e3eb6e433c63b93f/fixtures/run-substitution-refusals/rewritten-local-choice-request/source/entry.md) | [Expected refusal](https://github.com/m2ux/prosiform/blob/770bea2b35360f69200f1a40e3eb6e433c63b93f/fixtures/run-substitution-refusals/rewritten-local-choice-request/manifest.toml) |
| Selector before run conflict | [Source](https://github.com/m2ux/prosiform/blob/770bea2b35360f69200f1a40e3eb6e433c63b93f/fixtures/run-substitution-refusals/selector-before-run-conflict/source/entry.md) | [Expected refusal](https://github.com/m2ux/prosiform/blob/770bea2b35360f69200f1a40e3eb6e433c63b93f/fixtures/run-substitution-refusals/selector-before-run-conflict/manifest.toml) |
| Pick before run conflict | [Source](https://github.com/m2ux/prosiform/blob/770bea2b35360f69200f1a40e3eb6e433c63b93f/fixtures/run-substitution-refusals/pick-before-run-conflict/source/entry.md) | [Expected refusal](https://github.com/m2ux/prosiform/blob/770bea2b35360f69200f1a40e3eb6e433c63b93f/fixtures/run-substitution-refusals/pick-before-run-conflict/manifest.toml) |
| Deferred selector before run conflict | [Source](https://github.com/m2ux/prosiform/blob/770bea2b35360f69200f1a40e3eb6e433c63b93f/fixtures/run-substitution-refusals/deferred-selector-before-run-conflict/source/entry.md) | [Expected refusal](https://github.com/m2ux/prosiform/blob/770bea2b35360f69200f1a40e3eb6e433c63b93f/fixtures/run-substitution-refusals/deferred-selector-before-run-conflict/manifest.toml) |

The three successful regression snapshots retain bytes from independent successful controls recorded before the repair. All eight new fixtures fail against the original reviewed compiler and pass against the repaired compiler; diagnostic text constraints prove ordering where status and code alone would be equal.

## Checks

- All 2192 compiler tests, 1483 harness tests and 910 corpus fixtures pass.
- All 904 deterministic evaluation tests pass in 124.50 seconds. This runs no model context.
- Lock, lint, formatting, types, reachability, installed-wheel smoke, layout, tables, vocabulary, invocation, conformance, independence and release checks pass. Online links resolve across 463 documents.
- All 27 fresh further-review probes pass. Their source files match the original retained inputs; earlier failed observations remain unchanged.
- All 24 imported compiler module files match the committed source objects; the product checkout is clean and exact-head GitHub Checks succeeds.
- The complete 48-path repair delta is reviewed: both changed code owners and their callers, all eight source/manifest cases and three retained snapshots. Entry/cached/same-source ownership, trial/configuration separation, lexical fragments, unused warnings and deferred contexts remain covered.

## Native Evidence Attribution

Fresh compilation of all four frozen harness/profile combinations produces eight bundles identical to the accepted W05 outputs. The actual sources and bundles are retained under native-bridge, and hashes are in native-bridge.json. The accepted native consumers remain attributed to source 916ed6a and engineering commit d171e6728e7e6973d2d11ef654a329d24f0fcf4d. No new native context is started, and no new model-performance result is claimed.

## Retained Preparation Failures

The first invalid-pick fixture omitted a selector, so command-line admission refused it before the intended selection phase. Its source was corrected to request a declared profile group before testing an unavailable pick; the original failed fixture-run log remains. The first formatting check also remains beside the successful complete checks. Neither failure is counted as a successful product regression.

The initial incremental graph result contained an empty identity and was discarded. A complete graph rebuild and exact-ID measurements provide the current overview, with limits recorded in graph-method.md.
