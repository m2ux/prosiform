# Overlapping structured selection verification

Compiler revision 8d544d7fe8c88bacef93a73d1c17da848f74259a starts from the verified W03 merge, c45c2fc9abf11a39cd3530f534fde2bc07592244.

## T1. Located conflicts

The conflict fixture reports the child and ancestor reference sites and the requested and effective targets for a Boolean and number disagreement. The independent replay found both sites in either authored order and both compilation modes. It checked missing descendants against null, array differences, and adjacent exact large numbers. Refusals preserved the previous output. Focused product tests also covered the same authored reference in two copies and verified that previously published bundle and ledger bytes survived failure.

## T2. Consistent placement

The agreement fixture retained each inline and reusable selection, including an ancestor's sibling values, mapping order, and exact number spelling. The independent replay verified agreement across authored order, equivalent number spellings, escaped pointer tokens, and the independence of separate child bundles. A focused depth test compared 1,100 nested arrays at the configured source limit.

## Full checks

The committed revision passed make check with 2,645 product tests, 1,732 harness tests, and all 1,047 corpus fixtures. Installation smoke, documentation links, contract conformance and corpus independence passed.

## Delivery

[GitHub Checks](https://github.com/m2ux/prosiform/actions/runs/50473422997) passed at the verified task head. [PR #1042](https://github.com/m2ux/prosiform/pull/1042) merged into i23/e02/main as f6bb7b830cab4c70e71b661ef23e5e5a8ca42911. The merge tree equals the tested task tree.
