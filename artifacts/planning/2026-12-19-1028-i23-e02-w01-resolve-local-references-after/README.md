# Resolve local references after substitution

> Prosiform Python · Created 2026-12-19

## Executive Summary

Selected local references resolve against the effective preset. Structured selections share a reusable literal destination, and unresolved local targets report the authored site.

## Artifacts

| Artifact | What it holds |
| --- | --- |
| [Work item](w01.md) | Reference and rendering scope and tests for AC1 through AC3 |
| [File inventory](w01.files.json) | Source, tests, contract and corpus |
| [Verification](verification.md) | Tested revision and acceptance observations |

## Links

- [Epic #1028](https://github.com/m2ux/prosiform/issues/1028)
- [Initiative plan](../2026-12-19-i23-structured-keys/README.md)
- [E00 integration #1034](https://github.com/m2ux/prosiform/pull/1034)
- [E01 integration #1035](https://github.com/m2ux/prosiform/pull/1035)

## Verified base

Both prerequisite epics are closed as completed. Their heads are ancestors of 47109a0089aac3d2c6251e62ee3cac63ad2fa8ec on i23/main. The combined revision passed make check with 2,618 product tests, 1,692 harness tests, and all 1,007 corpus fixtures.
