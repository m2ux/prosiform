# I22 acceptance verification

The initiative landed through [E00](https://github.com/m2ux/prosiform/pull/1006), [E01](https://github.com/m2ux/prosiform/pull/1009) and [E02](https://github.com/m2ux/prosiform/pull/1012). Verification ran against the [final merge into main](https://github.com/m2ux/prosiform/commit/15fc7f278d4cf49bc052194a16fd23beb670c046).

| Criterion | Verification |
| --- | --- |
| AC1 | The import corpus checked wildcard declaration order and exact-name equivalence. The executable example built the nested YAML and inline configurations and compared the bundle bytes. |
| AC2 | Field-equivalence controls exercised layout, choice, stub, brief, level, model map and substitution fields. Listing tests checked the effective choice and stub roles. |
| AC3 | The import corpus checked unmatched selectors, malformed declarations, cycles and conflicts. A separate rerun of the paired example reported E_INVALID_USAGE at policy.yaml with worker.md as a related location. The two previously published bundles, ledger and digest retained their SHA-256 values. |
| AC4 | The documented nested example ran through the installed command. Invocation, links and conformance checks passed. |
| AC5 | The prose and layout checks passed. The [selector review](../2026-12-12-1006-import-selectors-wildcards-and/review-cycle.md) and [effective-preset review](../2026-12-12-1009-effective-presets-yaml-fields/review-cycle.md) record the example and diagram checks. |
| AC6 | The nested explanation fixture checked all three selector groups, the composed level and its physical origin. Focused tests checked the response, UTF-8 output, limits and absence of bundle publication. |

The [E02 review](../2026-12-12-1012-preset-explanation-import-matches-and-effective-values/review-cycle.md) records the regression and the final review pass. [GitHub Checks](https://github.com/m2ux/prosiform/actions/runs/48995652824) ran on the merge commit.

Local make check passed on the merge commit with 2,481 product tests, 1,689 harness tests and 1,004 corpus fixtures.
