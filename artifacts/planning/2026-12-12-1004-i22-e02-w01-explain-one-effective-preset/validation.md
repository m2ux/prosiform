# Preset explanation validation

Verified [W01](https://github.com/m2ux/prosiform/commit/e45c36d7ddcb10e8cf8e67a8b4288d0eb4077295) against [merged E01](https://github.com/m2ux/prosiform/commit/d17e68a29ad7240a3a93787f2a650db41a164a04).

## Effective fields

The nested wildcard fixture returned three ordered selector groups and one physical level origin. The selector locations are line 5 column 31 in review.md and lines 3 and 6 column 19 in shared.yaml. A standalone comparison matched the [expected response](../2026-12-12-i22-yaml-preset-composition/explanation.md) and found no published files.

A check run dispatched the same review preset from an entry mapping judgement to opus. The ledger recorded judgement and opus for the dispatched bundle. The explanation stops at the declared level, before activation.

## Inspection scope

All 34 focused tests and 16 listing fixtures passed. Independent CLI probes checked both argument orders for ten conflicting options, five budget crossings, exact byte success, whitespace-sensitive keys and sorted origins. Each refused invocation left stdout empty.

An unrelated default with run scope initially blocked inspection. The regression now verifies that inspection of another key succeeds, inspection of that default and ordinary listing refuse it, and a malformed sibling declaration still fails the document shape check.

## Invocation guide

The example ran from the documented fixture directory. The authoring harness checks the exact document and preset in the response and verifies that no bundle directory appears. All 35 invocation statements matched the candidate. Prose and link checks passed.

## Repository checks

The complete make check run passed with 2,480 product tests, 1,689 harness tests and 1,004 fixtures. The separate merged E01 corpus passed all 1,003 fixtures using the candidate executable.
