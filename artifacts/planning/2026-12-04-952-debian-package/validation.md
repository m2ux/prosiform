# Debian packaging integration validation

The seven changed paths at `9da163cbbd0c1a39eb86c7b40a3ca18a5223b017` match the files tested in W01 and W02. The integration target is `eebbfed9c02aeeab02b069776c490030435aef75`. [Integration PR #952](https://github.com/m2ux/prosiform/pull/952)

| Criterion | Evidence |
| --- | --- |
| AC1 | The package built from the reviewed wheel installed and removed cleanly with apt on Debian 13 and Ubuntu 26.04. All 988 corpus fixtures and the fresh bundle passed on both. [Builder verification](../2026-12-04-947-i21-e02-w01-build-and-test-an/validation.md) |
| AC2 | The hosted workflow tests the exact package set. Focused tests reject missing, extra and mismatched assets and verify a partial draft can resume. [Publication checks](../2026-12-04-947-i21-e02-w02-publish-the-checked-wheel/validation.md) |
| AC3 | The install walkthrough verifies either selected download against the shared manifest and exercises the apt path and Debian wheel prerequisite. [Install walkthrough](../2026-12-04-947-i21-e02-w02-publish-the-checked-wheel/validation.md#install-guide-walkthrough) |

## Integration rehearsal artifact

An independent download of the integration rehearsal verified both packages against the shared checksum manifest. [Release Python run](https://github.com/m2ux/prosiform/actions/runs/47377066692)

Linux and macOS passed wheel installation. Debian 13 and Ubuntu 26.04 passed apt installation, the fresh bundle and package removal. Full Checks passed on the same head. [Checks run](https://github.com/m2ux/prosiform/actions/runs/47377066384)

| Artifact | SHA-256 |
| --- | --- |
| `prosiform-0.40.1-py3-none-any.whl` | `d1b26f1a0a7cff893d077331ff03c6d81f1706c864dd0b4e40f121193305f595` |
| `prosiform_0.40.1-1_all.deb` | `46089e11d61ea000c7c0e5b58cb4e623d81b8a39e9d885a92375bd4283485baf` |
