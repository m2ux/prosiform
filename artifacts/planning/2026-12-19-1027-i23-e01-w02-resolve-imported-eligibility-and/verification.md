# Imported source permission verification

Revision 8f941d01f6f89726e118373e5628b2531ef2eac6.

## T1. Imports and limits

Nested imports retained each file's physical declaration and permitted relative parent segments under the existing path rules. The nested wildcard fixture accepted 14 import steps and refused 13. The conflicting scope fixture refused the receiving preset with both declarations located.

## T2. Explanation

The explanation cases distinguished an imported path from a local file with the same name, listed every contributing origin, and opened no data file. The focused metadata, import and listing suites passed 385 tests.

## T3. Listing regression

All 1,007 corpus fixtures passed, including the existing listing fixtures and the three new structured-source fixtures. Ruff lint and format, strict mypy, contract conformance and corpus independence passed.

## Full checks

The committed task passed make check with 2,520 product tests, 1,692 harness tests, and 1,007 corpus fixtures. The installation smoke and online link checks passed.

## Delivery

[GitHub Checks](https://github.com/m2ux/prosiform/actions/runs/50462081348) passed at the verified task head. [PR #1037](https://github.com/m2ux/prosiform/pull/1037) merged as d4d1b3e0ba00a10b606b276aa2301735f1776d90. The merge tree equals the tested task tree.
