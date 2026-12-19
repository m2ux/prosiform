# Pointer and capture verification

Revision 5060d9787acd976ac9fdfe30b673a8633123f822.

## T1. Exact pointers

Focused tests selected typed subtrees through exact mapping keys, including empty names, Unicode, percent encoding, and the JSON Pointer escape order. Selection retained the difference between null and a missing key.

## T2. Shared capture

The capture checks observed one physical read and one source allocation per canonical input, including repeated spellings and a file already captured for settings. Each use validated its authored walk.

## T3. Refusal boundaries

Located parser refusals, unsupported traversal, identity changes, disallowed paths, and source limits held in the focused suite. All 268 focused cases passed. Ruff, strict mypy, reachability and layout checks passed.

## Full checks

The committed task passed make check with 2,579 product tests, 1,689 harness tests, and 1,004 corpus fixtures. The installation smoke and online link checks passed.

## Delivery

[GitHub Checks](https://github.com/m2ux/prosiform/actions/runs/50462079292) passed at the verified task head. [PR #1036](https://github.com/m2ux/prosiform/pull/1036) merged as b27afb84de88b088b472c3e079bdd9f16746c39a. The merge tree equals the tested task tree.
