# W01 validation

The tested source is Prosiform commit [529f9c806](https://github.com/m2ux/prosiform/commit/529f9c806811c42d78c30e5b23d5c57ef00cd13e), on the W01 task branch. [Task PR #940](https://github.com/m2ux/prosiform/pull/940)

## Release tag gate

The focused run passed 35 release and smoke tests. Publication fixtures cover the selected annotated pair, absent or ambiguous members, a contract tag on another commit, lightweight tags, a different selected tag, and a mismatched build and contract. The untagged repository check passes as part of the normal checks.

## Prebuilt wheel smoke

`uv build --wheel --project src` built `prosiform-0.40.0-py3-none-any.whl` outside the checkout. The supplied wheel’s SHA-256 was `48e37136da103c4f797fc695557d6a60ac36d155ab688d4c8d32b6b581342c1a`.

`checks/smoke.py --wheel <wheel> --expected-version 0.40.0` installed the wheel into a clean Python 3.13 environment. It found `pf` outside the checkout, checked its version and the packaged glossary, and ran the installed bundler against a separate source tree. Repeating with expected version `0.40.1` stopped with exit status 1 and the version mismatch.

## Repository checks

`make check` exited 0 with `PROSIFORM_BUILD` naming the locked `pf` in the W01 worktree. It passed 2,397 compiler tests, 1,623 checker tests, 988 corpus fixtures, the installed-package smoke check, and online link validation for 487 documents. [GitHub Checks](https://github.com/m2ux/prosiform/actions/runs/47346868754)
