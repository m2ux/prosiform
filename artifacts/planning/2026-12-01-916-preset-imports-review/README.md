# Preset Imports Review — December 2026

> Integration review · Created 2026-12-01

## Executive Summary

This record explains and reviews Prosiform I20 E04, preset imports, as [PR #916](https://github.com/m2ux/prosiform/pull/916) carries it into `main`. A preset imports reusable levels and substitution pairs from a named declaration in a YAML settings file. Both bundling and preset listing use the same resolver.

The architecture overview and current review cover head `03e581e82b39f78f0bcbb341729924c0c0423435` against `65bac1019d001924b13c518ae254a429197bbed7`. [W04 PR #931](https://github.com/m2ux/prosiform/pull/931) supplies the YAML targets. [PR #932](https://github.com/m2ux/prosiform/pull/932) validates receiving substitutions in the preset listing and names YAML declarations in conflicts. The tested fix tree and current epic tree are identical.

## Earlier reviews

The independent review at `c1d778b766ff0172680f211d72123fb2a1aa0ad2` found three nonblocking defects:

- an imported preset warned as unused across bundles;
- the preset listing read import targets whole;
- an imported pair refusal named the wrong chain.

PRs #921 and #922 address the findings under the contract at those review heads. PR #925 brings in F45's source-folder bundle layout, which the review at `12cfbedee18764106766014566fb7d750422f2f4` verifies against the import example. PR #926 holds a target over budget to the diagnostic shape for any source. The review records retain the evidence for each revision.

## Artifacts

| Artifact | What it holds |
| --- | --- |
| [architecture-overview.md](architecture-overview.md) | Measured structure, the run and listing flows, and the reading order for the review head |
| [graph-measurements.json](graph-measurements.json) | Exact-head GitNexus call contexts and ordered traces |
| [agent-review.json](agent-review.json) | Current review of the exact head and earlier reviews with their fix evidence |
| [fix-1/validation.md](fix-1/validation.md) | Each finding's fix, the fixtures that hold it and their results, for fix pull request #921 |
| [fix-3/validation.md](fix-3/validation.md) | The import-target budget diagnostic fix from the further review, and every source crossing `files` reported the same way, with fixtures, sweeps and results, for fix pull request #926 |
| [fix-4/validation.md](fix-4/validation.md) | Listing and conflict diagnostic regressions verified for fix pull request #932 |

## Links

| Resource | Link |
| --- | --- |
| Epic | https://github.com/m2ux/prosiform/issues/869 |
| Review pull request | https://github.com/m2ux/prosiform/pull/916 |
| Fix pull requests | https://github.com/m2ux/prosiform/pull/921, https://github.com/m2ux/prosiform/pull/922, https://github.com/m2ux/prosiform/pull/926, https://github.com/m2ux/prosiform/pull/932 |
| Main merge | https://github.com/m2ux/prosiform/pull/925 |
| YAML target validation | [W04 test evidence](../2026-12-02-869-i20-e04-w04-yaml-settings-files-as/validation.md) |
