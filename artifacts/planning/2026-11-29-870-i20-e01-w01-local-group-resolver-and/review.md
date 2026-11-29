# Joined Unit Source Review

## Source Review Status

Complete complementary static reviews ran on public product commit 6517ce6941f072eadda5ea7d2376a0f356bfba52. [Pass A](review-A-low.json) returned PASS; [Pass B](review-B-low.json) requested two missing corpus observations and alignment of three active guide pins. No compiler correctness defect with a public counterexample was asserted. The bounded closure delta at c0851e9de1f180f3b3aeb78aca0cbd64b29081fb retains byte-identical compiler and source-test trees, proved by [the equivalence inventory](review-core-equivalence.json). The [complete closure delta review](review-closure.json) returned PASS on the current head. The required cross-family source review is complete: A supplies the full compiler/caller review; B supplies the full remaining corpus/docs/tests review; the closure resolves all three B findings without a compiler or source-test change.

## Inputs And Isolation

[Immutable input identities](review-inputs.json) bind the public product, W00 contract/matrix and observation map. [Public-source proof](public-source-proof.json) records anonymous HTTPS availability and byte equality. The model is explicitly requested as claude-sonnet-5-5. Each process uses an empty scratch working directory, safe/restricted mode, no tools, strict empty MCP configuration and no session persistence. All supplied source paths are public repository paths.

## Retained Attempts

- Automatic approval review rejected the initial launch before execution because external source-disclosure authorization had not been established. [Its receipt](review-approval-01.json) preserves the earlier exact input identity; no provider result is claimed.
- After public publication and anonymous byte verification, the same-destination request was execution-approved. Its full high-effort review exceeded 180 seconds with zero response bytes. The two complete medium-effort partitions likewise exceeded their 180-second bounds with zero output. No model result, token usage or cost receipt is available for those attempts.
- A source-free health check returned READY in 627 ms, using actual claude-sonnet-5-5, firstParty, with zero thinking tokens and USD 0.002336 reported. [The health receipt](review-client-health.json) establishes client/service availability, not source-review acceptance. The CLI version is 2.1.312 (Claude Code).
- [Attempt history](review-attempts.json) retains effort, bounds, exact input hashes, outcomes and missing-receipt limits. No timeout is counted as a pass.

## Review Focus

The independent review examines local identity, first-selector and ordered-pick phases, per-group aggregation before preset conflicts, exact dispatch-context transport, direct proof versus self-selected content, deferred future responsibility, current budget ceilings and captured-input integrity. This is static source review; no native caller/child trial or W05 arm is consumed.


## Findings And Bounded Closure

1. B's whole-document dispatch coverage gap is addressed by `a-whole-document-dispatch-needs-its-relevant-choice`. The original whole target followed by a picking target carries the default brief and routed Notes. It observes the admitted target-cardinality refusal at the first link, while existing copy/brief checks retain their original purposes.
2. B's ordinary-only entry uncertainty is addressed by `an-ordinary-entry-pick-without-alternatives-is-refused`, using the exact former input. The local contract intentionally refuses an exhausted bare request before validating an ordinary pick; successful ordinary presets remain observed separately.
3. B's active pin inconsistency is addressed in docs/README.md, hierarchy.md and composition.md. Historical frozen pins and evidence remain intact.

A's remaining points are explicitly uncertainties rather than established defects: repeated discovery cost under per-traversal ceilings, the dispatch-record invariant behind exact cache lookup, and pre-existing whitespace stub matching. Current Limits owns immutable ceilings and each traversal counts its distinct selected sources; group tests and corpus observe the admitted supplied-ceiling/context boundaries without claiming a global work budget. Current dispatch records are populated by dispatch_choices before compose and keyed by target fragment/authored tags; the carried/copy and P17a cases observe supported contexts. Ordinary/stub key grammar is preserved. Root inspection resolves A's profile operator uncertainty: profile.marked_tag delegates to marks.marked, whose operators exclude question mark; selector/group validation owns question-prefixed tokens and operator-bearing group names. R12/R21 and entry controls observe those boundaries. No runtime or native observation is inferred from either review.


## Accepted Review Evidence

Actual provider/model for A, B and closure: firstParty / claude-sonnet-5-5. Each completed in one turn with no tool, web or subagent calls. A completed in 181,477 ms (USD 0.2514202), B in 174,226 ms (USD 0.2574902), closure in 16,378 ms (USD 0.1254). These are actual reported receipts; timeout attempts have no provider usage/cost receipt and are not assigned zero cost.

The closure input is 63,330 bytes, SHA256 55916ba6f8abf85ac9c491f361556a4788d6cb93c7c4929697dfbc9654aa638f. [Anonymous immutable public proof](review-closure-proof.json) verifies all 19 supplied source/evidence files against git bytes. It covers every one of the 13 changed paths from reviewed 6517 to accepted c085; the original complete A/B partition covers every one of the 706 preceding changed paths. No source scope is omitted or inferred from aggregate test counts.

The closure reviewer states that diagnostic substrings, clause names and actual execution require runtime evidence. Exact-head make check-all independently provides that evidence: the two new cases pass, all 795 corpus cases pass, conformance reports zero stale declarations, and GitHub [Checks](ci-checks.json) also succeeds on c0851e9de1f180f3b3aeb78aca0cbd64b29081fb. The review claims static correctness scrutiny, not native agent behavior or exhaustive Unicode/permutation coverage.
