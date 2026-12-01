# [F45] Bundle Directory Layout: Preserve Source Subfolders

> Compiler hot-fix · Created 2026-12-01

## Executive Summary

Prosiform preserves source directories inside each bundle set. A file such as `topic/guide.md` compiles to `topic/guide.bundle.md` under the run folder.

The directory layout makes bundles easier to find and keeps source paths distinguished from underscored names. Dispatch links, deferrals and the ledger use the published locations.

## Artifacts

| Artifact | Contents |
| --- | --- |
| [Verification](verification.md) | Tested revisions, validation results and a public before-and-after specimen |
| [Issue body](issue.md) | Retrospective scope, design and acceptance criteria |

## Links

| Resource | URL |
| --- | --- |
| Hot-fix | [F45 #923](https://github.com/m2ux/prosiform/issues/923) |
| Pull request | [#924](https://github.com/m2ux/prosiform/pull/924) |
| Tested change | [Commit `00101e96e`](https://github.com/m2ux/prosiform/commit/00101e96e747a7b6bc0bc4d690eeeca8d0c4697d) |
