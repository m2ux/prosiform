# Integration validation

[PR #956](https://github.com/m2ux/prosiform/pull/956) head `634a81b05d76ed3fe1d2093c930051ca88f09191` targets `main` at `492bbe24b2c6481eaeb23406546f2bb8a61f5ecf`. The integration tree carries the reviewed implementation from #955 and the reviewed guide from #957.

| Criterion | Evidence |
| --- | --- |
| AC1 | The isolated `python/v0.40.3-rc.1` rehearsal passed all 988 corpus fixtures. The wheel and CLI reported `0.40.3rc1`, and the Debian package carried apt version `0.40.3~rc.1-1`. Both packages installed and produced fresh bundled output. The Debian package installed and removed cleanly on Debian 13 and Ubuntu 26.04. |
| AC2 | The focused tests require the exact dispatch attempt and a successful corpus step. They refuse missing checks, wrong branch or source, a skipped step and a stale receipt on retry. |
| AC3 | The controlled GitHub endpoint promoted the checked assets as a prerelease, kept the stable release Latest and selected the lower stable comparison tag. GitHub's public Latest endpoint reported stable `python/v0.40.2` during integration review. |
| AC4 | The candidate walkthrough followed the runbook from candidate branch through release asset verification and the reviewed stable cut. The guide passed layout, table, vocabulary, prose, invocation and link checks across 487 linked documents. |

[Candidate rehearsal and test results](../2026-12-04-938-i21-e04-w01-publish-verified-prerelease-packages/validation.md) · [Maintainer guide walkthrough](../2026-12-04-938-i21-e04-w02-document-candidates-and-the/validation.md) · [Current stable release](https://github.com/m2ux/prosiform/releases/tag/python/v0.40.2)

## Hosted integration

The full Checks run and the stable package build passed. The read-only release rehearsal passed Linux and macOS wheel installation and Debian 13 and Ubuntu 26.04 apt installation and removal. Both independently downloaded integration packages matched the manifest.

| Package | SHA-256 |
| --- | --- |
| `prosiform-0.40.2-py3-none-any.whl` | `ca480a057b74e93d8d5320bf3c387c57eb3ad0b241aea7c947c9f10f16d6f282` |
| `prosiform_0.40.2-1_all.deb` | `44bc0f96efeefe58a5c7ec500d44206d9020ce17f88f7c085e1aa5be96bd609b` |

[Integration Checks](https://github.com/m2ux/prosiform/actions/runs/47385257664) · [Integration release rehearsal](https://github.com/m2ux/prosiform/actions/runs/47385257646)
