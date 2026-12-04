# Prosiform 0.40.0

[Release PR #934](https://github.com/m2ux/prosiform/pull/934) declares `0.40.0` in the Python package and lock. The release candidate is `240601f1350b51517b01940413f5489eb0782e15` from main at `60709626d9bbe62f516cc87089ba0b3291c48011`.

## Current checks

`make check` passed on the candidate with the locked release environment and `PROSIFORM_BUILD` naming its `pf`. All 2,397 compiler tests, 1,614 harness tests and 988 current corpus fixtures passed. The harness reported one skip. The release-tag checker ran on the untagged candidate. [Check log](required-checks.log)

All 906 deterministic diagram-following harness tests passed on the same candidate. [Harness log](evaluation.log)

## Compatibility and version

The `contract/v0.39.0` corpus ran against this candidate. Of 943 fixtures, 883 passed and 60 failed. Every reported difference concerned published bundle paths or contents. The release preserves source subfolders in bundle sets and rebases links against the containing bundle. It also adds pure YAML preset import coverage. The pre-1.0 version policy moves the minor for an observable contract change. [Previous corpus](previous-corpus.log) · [Versioning policy](https://github.com/m2ux/prosiform/blob/60709626d9bbe62f516cc87089ba0b3291c48011/docs/maintaining/versioning.md) · [Bundle layout](https://github.com/m2ux/prosiform/pull/924) · [Preset imports](https://github.com/m2ux/prosiform/pull/916)

## Installed build

The release wheel installed into a fresh Python 3.13 environment and reports `pf 0.40.0 (prosiform-markdown)`. All 26 installed Python modules and the packaged glossary match the candidate source bytes. The installed command lists the example's YAML import and its level origin, and checks the example without publishing bundles.

The SHA-256 of the tested `prosiform-0.40.0-py3-none-any.whl` is `48e37136da103c4f797fc695557d6a60ac36d155ab688d4c8d32b6b581342c1a`.

## Published release

PR #934 merged to main at `e81c58d226ea774404b2a408b4ce47fc76b51bd0`. Its tree matches the tested candidate. `make releases` on that merge verified the reported Python version and the paired contract version before both tags were pushed together. The remote lists both annotated tags on the merge. [Python tag](https://github.com/m2ux/prosiform/tree/python/v0.40.0) · [Contract tag](https://github.com/m2ux/prosiform/tree/contract/v0.40.0) · [Merge CI](https://github.com/m2ux/prosiform/actions/runs/47338271467)
