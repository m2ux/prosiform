# E00 Review-Fix Cycle

[PR #1006](https://github.com/m2ux/prosiform/pull/1006) was reviewed against main at 9daaccdabb99b7c8d488d5a1657b08efdf517625. The cycle ended after two of the allowed five passes.

## Pass 1

The reviewed head was [0649139802b4](https://github.com/m2ux/prosiform/commit/0649139802b4365f27cc85ba6a0595c5ac0921eb). Checks covered the resolver, its build and listing callers, the corpus, and the authoring examples.

| Finding | Fix |
| --- | --- |
| The ledger excerpt combined the new import budget with an older build version and bundle hash. The documented example produced different values. | [7ec886650](https://github.com/m2ux/prosiform/commit/7ec886650) records the values the example emits on the current build. |
| The wildcard grammar test accepted two legal candidates in one catalog and checked only success. The test could pass after losing the zero-length match. | [c5ee72a9c](https://github.com/m2ux/prosiform/commit/c5ee72a9c914a01900e1e41b2719a21227e08c56) tests the empty and nonempty matches independently. |

## Pass 2

The review checked the fixes at [c5ee72a9c](https://github.com/m2ux/prosiform/commit/c5ee72a9c914a01900e1e41b2719a21227e08c56) and found no remaining defect. Each displayed ledger line matched the emitted example in order. The zero-length case failed when the test harness required a nonempty match. Both parameters passed with the actual matcher. A bounded reference comparison agreed on 150,040 small name and wildcard combinations.

The full Git diff supplied changed paths and GitNexus supplied targeted caller and program-dependence evidence. The bulk comparison limit is recorded in the preceding review. [Exact-head GitHub Checks](https://github.com/m2ux/prosiform/actions/runs/48966073314) records the integration run.

The committed head passed make check with 2,399 build tests, 1,689 check-harness tests and 1,004 corpus fixtures.
