# Maintenance guide validation

## Runbook walkthrough

The procedure was checked against the isolated 0.39.1 maintenance merge. It follows the annotated 0.39.0 baseline, the `maintenance/v0.39` target and `release/v0.39.1` PR, the branch-local release tooling and the exact-merge Checks dispatch. The historical line passed all 943 original fixtures. The Linux wheel and both Debian installations reported 0.39.1, the package checksums matched, and controlled promotion compared with 0.39.0 while leaving 0.40.2 Latest. [Maintenance rehearsal](../2026-12-04-939-i21-e05-w01-validate-and-publish-an/validation.md)

The release notes fixture carried a simulated forward-port reference into the generated notes. The guide also records where a later forward-port links the maintenance PR and where to retain the record after publication. The stable and candidate procedures are byte-identical to the base.

## Documentation checks

Layout, tables, vocabulary, prose and invocation checks passed. The link checker resolved every reference across 487 documents. The corrected wording kept the validated links intact. [Guide PR #960](https://github.com/m2ux/prosiform/pull/960)
