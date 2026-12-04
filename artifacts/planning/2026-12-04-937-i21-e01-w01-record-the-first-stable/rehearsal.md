# Prosiform 0.40.1 release rehearsal

The release PR declares `0.40.1` in the Python package and lock. The [candidate commit](https://github.com/m2ux/prosiform/commit/50d06f11c521c630b7fdf2311de3cfc4ce1a0bb3) is based on the [stable workflow merge](https://github.com/m2ux/prosiform/commit/723e6a3a5467dfdc19a682a11cefd19c85946b6e). [Release PR #944](https://github.com/m2ux/prosiform/pull/944)

## Version decision

The fixture tree matches `contract/v0.40.0`. `make corpus` from that tag, with `PROSIFORM_BUILD` set to the absolute path of the candidate’s installed `pf` executable, passed all 988 fixtures. The fixture result and the package-only change support a patch release. [Previous contract](https://github.com/m2ux/prosiform/tree/contract/v0.40.0) · [Versioning rules](https://github.com/m2ux/prosiform/blob/723e6a3a5467dfdc19a682a11cefd19c85946b6e/docs/maintaining/versioning.md#what-the-numbers-mean)

The first attempt invoked `uv run` across two checkout environments. Its environment warning was interpreted as fixture diagnostic output. Invoking the installed candidate executable directly gave the clean result above.

## Local verification

`make lock-check` passed. The wheel built locally and installed into a clean Python environment. The installed CLI reported `pf 0.40.1 (prosiform-markdown)` and bundled a fresh guide from outside the checkout.

## Hosted rehearsal

Release Python built the wheel, and its Linux and macOS 15 Intel smoke jobs passed. The read-only pull request run skipped publication. [Release Python run](https://github.com/m2ux/prosiform/actions/runs/47358095228)

The full Checks workflow passed for the same release PR head. [Checks run](https://github.com/m2ux/prosiform/actions/runs/47358095064)

An independent download of the workflow artifact verified `prosiform-0.40.1-py3-none-any.whl` against `SHA256SUMS.txt`. The SHA-256 is `1b1f1656c3bb1de27fab6295072da65dbdd99ef96b7b898f704a4b670888793f`, matching the locally built wheel. The downloaded wheel also passed `checks/smoke.py` in a fresh environment.

The release workflow’s tag and publication refusal cases are covered by the stable workflow validation. [E00 integration evidence](../2026-12-04-941-stable-release-workflow/validation.md)

## Maintainer review

The release PR is ready for maintainer review and merge. Publication starts with the authorized push of the two annotated `v0.40.1` tags on the checked merge. The E01 pilot remains in progress through public asset download and verification. [Release PR #944](https://github.com/m2ux/prosiform/pull/944)
