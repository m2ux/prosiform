# Imported source permission verification

Revision 8f941d01f6f89726e118373e5628b2531ef2eac6.

## T1. Imports and limits

Nested imports retained each file's physical declaration and permitted relative parent segments under the existing path rules. The nested wildcard fixture accepted 14 import steps and refused 13. The conflicting scope fixture refused the receiving preset with both declarations located.

## T2. Explanation

The explanation cases distinguished an imported path from a local file with the same name, listed every contributing origin, and opened no data file. The focused metadata, import and listing suites passed 385 tests.

## T3. Listing regression

All 1,007 corpus fixtures passed, including the existing listing fixtures and the three new structured-source fixtures. Ruff lint and format, strict mypy, contract conformance and corpus independence passed.
