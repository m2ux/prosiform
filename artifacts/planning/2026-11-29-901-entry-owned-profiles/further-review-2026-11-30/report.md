# Further Review — E02

> Source and acceptance review · 2026-11-30 · PR #901

E02 has two open findings at 916ed6a55300d1cf7c2f1cde6e18a8508b0b5f85. PR #901 is draft, the epic is In Progress and AC4 is reopened. The implementation is unchanged.

## What This Change Does

The compiler binds a profile at the entry and transports its substitutions through the generated bundle set. Harness selection remains independent, with explicit scope, precedence and activation rules.

## Must Fix

### 1. Local Choices Disagree With Actual Substitution — F2, P2

The profile maps a whole document, settings.md, to fixture.md. A local choice maps the more-specific settings.md#board to a.md#board or b.md#board. The exact local key takes precedence under Substitution.redirect, and selecting a produces 111111.

However, cli.routed first redirects the authored link through the broad profile mapping, then compares the resulting fixture.md#board identity with the local choice's settings.md#board key. It declares the local choice irrelevant. Omitting that choice publishes 810001 successfully, while requesting it with ?detail and --pick a fails with E_INVALID_USAGE.

The reverse case also fails: a local alternative mapping fixture.md#board cannot affect an authored settings.md#board link, because each link redirects once. Both fixed alternatives produce the same 810001 body, but omitting this ineffective choice fails with E_ALTERNATIVE_UNRESOLVED.

- **Owner:** [cli.routed](https://github.com/m2ux/prosiform/blob/916ed6a55300d1cf7c2f1cde6e18a8508b0b5f85/src/prosiform/cli.py#L975), especially the entry-only redirect used to calculate choice relevance.
- **Precedence owner:** [Substitution.redirect](https://github.com/m2ux/prosiform/blob/916ed6a55300d1cf7c2f1cde6e18a8508b0b5f85/src/prosiform/closure.py#L379).
- **Smallest complete correction:** Determine relevance using authored link identities and the same key specificity and layer priority as substitution lookup. An alternative that wins lookup affects the choice; a key reached only after the one permitted redirect does not.
- **If retained:** Valid requested choices fail, meaningful choices can be omitted silently, and ineffective choices are demanded.

| Case | Expected | Observed |
| --- | --- | --- |
| [Missing exact choice](cases/exact-local-choice-missing/entry.md) | Refuse the missing detail choice | Exit 0; board 810001 |
| [Requested exact choice](cases/exact-local-choice-requested/entry.md) | Select a; board 111111 | Exit 2; detail called irrelevant |
| [Fixed exact choice](cases/exact-local-choice-fixed/entry.md) | Board 111111 | Exit 0; board 111111 |
| [Ineffective rewritten choice omitted](cases/rewritten-local-choice-fixed/entry.md) | Exit 0; board 810001 | Exit 2; detail demanded |
| [Fixed rewritten a](cases/rewritten-local-choice-fixed-a/entry.md) / [b](cases/rewritten-local-choice-fixed-b/entry.md) | Both board 810001 | Both exit 0; identical bundle bodies |

The actual [missing-choice bundle](cases/exact-local-choice-missing/entry-fixture.bundles/entry-fixture.bundle.md) and [fixed-choice bundle](cases/exact-local-choice-fixed/entry-a+fixture.bundles/entry-a+fixture.bundle.md) retain the different values. Requested-choice refusal facts are in [results.json](results.json).

## Should Fix

### 2. Run Conflicts Precede Invalid Selectors — F3, P3

An entry selects two ordinary run presets with conflicting mappings and also names ?missing. The documented ordering validates selector requests before preset-union conflicts. cli.staked combines the run pairs before request validation unless several fixed alternatives trigger its special check.

The [run-scoped case](cases/selector-priority-run/entry.md) reports the mapping conflict first. The otherwise identical [document-scoped control](cases/selector-priority-document/entry.md) reports the unknown selector first, as documented. Both refuse publication, so this finding concerns diagnostic order rather than an invalid published bundle.

- **Owner:** [cli.staked](https://github.com/m2ux/prosiform/blob/916ed6a55300d1cf7c2f1cde6e18a8508b0b5f85/src/prosiform/cli.py#L2799), before entry_pairs combines contributions.
- **Smallest complete correction:** Validate selectors and picks before reporting run-layer union conflicts; retain the declared request, cardinality and union ordering.
- **If retained:** The diagnostic and its remedy depend on substitution scope, and an invalid selector is obscured by a later validation phase.

## Verification

- All 24 imported compiler module files match the reviewed Git objects, and the product worktrees are clean.
- The 27 fresh CLI cases cover same-file inclusion, composition and dispatch; explicit activation refusals; same-file fresh deferral; fixed and picked profiles; deferred fields; unused settings; transitive dispatch; precedence; local-choice relevance and diagnostic order.
- Twenty-two expectations hold. Five counterexamples establish the two findings above; the raw status, diagnostics and emitted bundle hashes remain in results.json.
- The two fixed rewritten-choice bundles have identical bodies, directly confirming that the demanded choice cannot affect this content.
- Existing exact-head GitHub CI is successful. The existing compiler, corpus, deterministic harness and native-consumption results remain source-bound evidence for their original coverage; these additional cases are absent from that coverage.
- Source migrations, graph measurements and native receipts from the original integration review are reused with attribution. This pass starts no model context and repeats no full suite.

## Verdict

Fix findings 1 and 2 on PR #901 before its next handoff. No implementation change is included in this review.
