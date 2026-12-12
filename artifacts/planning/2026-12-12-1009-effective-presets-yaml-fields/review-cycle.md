# E01 Review-Fix Cycle

[PR #1009](https://github.com/m2ux/prosiform/pull/1009) was reviewed against [main at 489c1c756](https://github.com/m2ux/prosiform/commit/489c1c756a9c5e07872e9dc5cb3c030835f1c861). Two passes closed the original findings. A third pass reviewed the approved authoring syntax.

## Pass 1

The review covered the integration after both task pulls merged, at [100da35d9](https://github.com/m2ux/prosiform/commit/100da35d9f66c0583747a1940c5e639583bbe622). It inspected the complete diff, the receiving-preset checks, choice discovery callers, YAML capture controls, the corpus changes and the authored example.

| Finding | Fix |
| --- | --- |
| The plain deferral read imports from a receiver whose inline stub or choice already settled the published title. An absent settings file stopped the current run. | [1382e8011](https://github.com/m2ux/prosiform/commit/1382e8011) limits targeted import resolution to candidates whose authored roles leave carriage open. |
| A separate empty Markdown substitution mapping caused an imported stub to require run scope. The stub's declaration had no substitution mapping and the resulting preset had no pairs. | [cd67c89cd](https://github.com/m2ux/prosiform/commit/cd67c89cddb17247ae8689784d90b3ed21d44683) keeps the explicit-scope rule for authored stub mappings and effective pairs. |

## Pass 2

The review found no remaining defect at [cd67c89cd](https://github.com/m2ux/prosiform/commit/cd67c89cddb17247ae8689784d90b3ed21d44683). It rechecked both fixed paths, the 207 focused tests, and the existing cases where a YAML-authored role changes carriage. An independent build emitted the known-stub title and its ledger with the absent settings file unread. A check-mode run accepted the imported stub with an empty unscoped mapping from the receiver.

The exact runtime still differs from the E00 corpus in seven expected fixtures. Six exercise former YAML role refusals, and one applies the older one-byte budget to a listing that now accounts for reached YAML. Against release 0.46.0 the same seven differences accompany the 21 E00 ledger changes. The [task comparison](../2026-12-12-1003-i22-e01-w01-resolve-imported-fields-during/validation.md#prior-corpus) records the expected causes.

Git supplied the complete diff. GitNexus supplied caller, ordered flow and program-dependence evidence at the pinned revision. The bulk change mapping exceeded the time bound. The full diff and targeted graph queries covered the affected source and callers.

[Exact-head GitHub Checks](https://github.com/m2ux/prosiform/actions/runs/48970338740) records the integration run.

At that revision, make check passed with 2,445 product tests, 1,688 check-harness tests and 1,003 current fixtures.

## Pass 3

The follow-up review covered the approved `use` syntax at [7f485681d](https://github.com/m2ux/prosiform/commit/7f485681de9b728d104f436de93aaeb99c6baf44). It traced the parser from `_preset`, checked both Markdown and YAML declarations, and checked that file and selector order, normalized duplicate rejection, lexical paths and declaration locations still hold. The previous field name and the two-key entry shape both receive a metadata refusal. No issue remained in the change.

All 218 focused tests passed. A direct run with two selectors from each of two YAML files built paired bundles and verified its ledger. Full make check passed with 2,447 product tests, 1,688 check-harness tests and all 1,003 current fixtures. All 52 changed results on the preceding E01 corpus use the retired authored field. [GitHub Checks](https://github.com/m2ux/prosiform/actions/runs/48983010400) records this revision's CI.

## Follow-up Review Cycle

### Pass 1

The review started at [7f485681d](https://github.com/m2ux/prosiform/commit/7f485681de9b728d104f436de93aaeb99c6baf44). It covered the YAML field parser, composition and origins, import and capture budgets, deferral discovery, the authoring example and the model-map contract.

A plain deferral whose choice is fixed by a link within the later entry started a second traversal. That traversal resolved every import on its entry. An unrelated file entered the current ledger if present, and an absent file could prevent discovery from reaching the link that fixes the choice. [7c51eaf29](https://github.com/m2ux/prosiform/commit/7c51eaf29bf0d433777d1b093b7312b36281ca3b) reuses the same set of admitted target imports in the second traversal and retains traversal-local accounting.

The model guide also describes how the entry's effective map can come through `use` and governs dispatches in downstream bundles. [2bb156c51](https://github.com/m2ux/prosiform/commit/2bb156c51f432f872c6a896943cff70ad6ad008b)

### Pass 2

No remaining issue was found at [2bb156c51](https://github.com/m2ux/prosiform/commit/2bb156c51f432f872c6a896943cff70ad6ad008b). The two regression cases check that a relevant imported stub still supplies the published title while an unrelated YAML file stays unread, whether present or absent. The 225 focused tests passed. The exact-head make check passed with 2,449 product tests, 1,688 check-harness tests and 1,003 corpus fixtures.

The complete Git diff and targeted GitNexus caller queries supplied the review surface. The full graph comparison exceeded its time bound. [GitHub Checks](https://github.com/m2ux/prosiform/actions/runs/48984640652) records the exact revision's CI.
