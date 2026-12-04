# Prosiform 0.40.2 release rehearsal

The release PR declares 0.40.2 in the Python package and lock. Its candidate commit is `0e5424f4d044b50f43fd44354c79cacc00cbbc68`, based on the Debian workflow merge `7b75df6b840a0122729c4f0508d0d2894e2e50d9`. [Release PR #954](https://github.com/m2ux/prosiform/pull/954)

## Version decision

The compiler source and fixture tree match the previous stable release apart from the package and lock version declarations. `make corpus` from `contract/v0.40.1`, with `PROSIFORM_BUILD` set to the candidate's absolute `pf` executable, passed all 988 fixtures with zero failures, awaited fixtures or unexpected passes. The [versioning rules](https://github.com/m2ux/prosiform/blob/7b75df6b840a0122729c4f0508d0d2894e2e50d9/docs/maintaining/versioning.md#what-the-numbers-mean) select a patch release. [Previous contract](https://github.com/m2ux/prosiform/tree/contract/v0.40.1)

## Local package checks

The lock check passed. The local wheel and Debian package both matched their shared manifest. The wheel installed and bundled an example from a fresh environment. On Debian 13 and Ubuntu 26.04, apt installed the Debian package, the installed `pf` reported `0.40.2 (prosiform-markdown)`, the guide bundle matched the expected bytes, and package removal cleared the launcher and private libraries.

## Hosted rehearsal

An independent download of the hosted `python-packages` artifact verified both packages against `SHA256SUMS.txt`. The Debian control record reports package `prosiform`, version `0.40.2-1`, architecture `all` and dependency `python3 (>= 3.13)`. [Release Python run](https://github.com/m2ux/prosiform/actions/runs/47378662490)

Linux and macOS passed wheel smoke. Debian 13 and Ubuntu 26.04 passed apt installation, fresh bundling and removal. The publication job was skipped. The independently downloaded wheel also passed the clean-install smoke outside the checkout. Full Checks passed on the same candidate head. [Checks run](https://github.com/m2ux/prosiform/actions/runs/47378662519)

| Rehearsed package | SHA-256 |
| --- | --- |
| `prosiform-0.40.2-py3-none-any.whl` | `c2a4cac9342c148610cfe4273c2b73b215cdbb7ee7876d7ce6dc97c34222a6d1` |
| `prosiform_0.40.2-1_all.deb` | `11e768b5675fc68fe54c2e76ec7b4673aac6cc56df592287f1a80085f801cff7` |

## Maintainer review

The release PR is ready for maintainer review and merge. A passing Checks run on that merge and the authorized push of its paired tags start public publication. The E03 pilot finishes after readback and installation from the public downloads. [Release PR #954](https://github.com/m2ux/prosiform/pull/954)
