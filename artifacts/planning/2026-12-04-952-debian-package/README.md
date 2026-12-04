# Debian package integration — December 2026

> Work Planner epic review · Created 2026-12-04

## Executive Summary

The stable release workflow builds a Debian package from the same wheel it ships, checks both against one manifest, and verifies their installations before promotion. Getting Started covers both formats.

## Artifacts

| Artifact | What it holds |
| --- | --- |
| [Architecture overview](architecture-overview.md) | Package construction, release checks and measured integration diff |
| [Validation](validation.md) | Verified criteria and exact integration rehearsal digests |
| [Agent review](agent-review.json) | Review of the exact integration head and target |

## Links

| Resource | Link |
| --- | --- |
| Epic | [E02 Debian Package](https://github.com/m2ux/prosiform/issues/947) |
| Integration | [PR #952](https://github.com/m2ux/prosiform/pull/952) |
| Builder verification | [Clean apt installation, corpus and removal](../2026-12-04-947-i21-e02-w01-build-and-test-an/validation.md) |
| Workflow verification | [Publication and installation rehearsal](../2026-12-04-947-i21-e02-w02-publish-the-checked-wheel/validation.md) |
| Public pilot | [E03 First Debian Release](https://github.com/m2ux/prosiform/issues/951) |
