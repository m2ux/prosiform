# YAML Settings Files as Import Targets — December 2026

> Task delivery · Created 2026-12-02

## Executive Summary

This record holds the delivery of I20:E04:W04: an import target is a `.yaml` settings file mapping preset names to pure settings, and a Markdown document is not a target. The test-only `imports.capture` path is removed, each of its cases restated against the resolution the build runs.

A target holds settings alone, so the Markdown wrapper (frontmatter fences, the `prosiform:` key, a body no bundle carries) was ceremony; the user's ruling of 2026-12-02 makes the YAML file the one target kind before the Preset Imports epic merges.

## Artifacts

| Artifact | What it holds |
| --- | --- |
| [w04.md](w04.md) | The W04 work item: the contract amendment, the file shape and refusals, declared files and tests |
| [Validation](validation.md) | Exact task-head checks and coverage for AC7 and AC8 |

## Links

| Resource | Link |
| --- | --- |
| Epic | [I20:E04 Preset Imports](https://github.com/m2ux/prosiform/issues/869) |
| Initiative | [I20 Preset Configuration](https://github.com/m2ux/prosiform/issues/867) |
| Planned work item | [w04.md](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/e04/w04.md) |
| Ruling | [YAML Import Targets, 2026-12-02](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/decisions.md#yaml-import-targets-2026-12-02) |
| Prior fix | [#926](https://github.com/m2ux/prosiform/pull/926) — every source crossing a budget reported as a source |
| Task pull request | [#931](https://github.com/m2ux/prosiform/pull/931) |
| Epic review | [#916](https://github.com/m2ux/prosiform/pull/916) |
