# [F47] Documentation Structure: Concepts Introduced in Layers, Each Rule in One Home

> Documentation hot-fix · Created 2026-12-02

## Executive Summary

The documentation under `docs/` is restructured for a skill author: concepts arrive in six rungs, pages sit in folders named for the reader's task, and each rule is stated on one page. Seventeen pages become 27, each built on one template.

A review of the pages at `main` against the design found dense prose, rules restated across pages, terms used before they are introduced, and seven statements that have drifted from the build. A `make prose` check holds the countable writing limits once the restructure lands.

## Artifacts

| Artifact | Contents |
| --- | --- |
| [Structure](structure.md) | The user's decisions, reading rungs, page map, page template, writing rules, owner table, diagram list, drifted statements and baseline measurements |
| [Issue body](issue.md) | Scope, design and acceptance criteria as raised |
| [F47](f47.md) | The work item: the files the delivery changes, its layers and the checks it runs |
| [Verification](verification.md) | Each check run at the tested revision with its result, the before-and-after measurements, and the rules removed on purpose |
| [Markers](markers.md) | The marker of each owner-table rule with its search result |
| [Drifted](drifted.md) | Each drifted statement beside the fixture that settles it |
| [Guide search](guide-search.md) | The search for the guide's sentences across the pages |
| [Walk](walk.md) | The pages a fresh agent opened and the run it made |
| [Retention](retention.md) | Each rule of the old writing and running pages and where it stands |
| [Retention, internals](retention-internals.md) | Each rule of the old architecture, selection, destinations and validation pages and where it stands |
| [Baseline as counted](baseline-measured.md) | The 17 pages at the base commit, counted by the prose check |
| [After](after-measured.md) | The pages at the tested revision, counted by the prose check |
| [Agent review](agent-review.json) | The review record of the delivering pull request's head |
| [Change list](changes.md) | Each plan change the delivery session applied and each it held |

## Links

| Resource | URL |
| --- | --- |
| Hot-fix | [F47 #927](https://github.com/m2ux/prosiform/issues/927) |
| Delivering pull request | [#930](https://github.com/m2ux/prosiform/pull/930) |
| Reviewed documentation | [`main` at `cc91bb167`](https://github.com/m2ux/prosiform/tree/cc91bb167a498819309cd7e76b2630c73b7af7c3/docs) |
| Reviewed design | [`engineering` at `aaf5317a5`](https://github.com/m2ux/prosiform/blob/aaf5317a5/artifacts/planning/2026-10-17-prosiform-v1/design.md) |
