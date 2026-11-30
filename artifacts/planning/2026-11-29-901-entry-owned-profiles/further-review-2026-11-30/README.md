# E02 Further Review — November 2026

> Review evidence · Created 2026-11-30

## Executive Summary

This pass reviews the E02 integration at 916ed6a55300d1cf7c2f1cde6e18a8508b0b5f85, using connected source and fresh public synthetic CLI cases. It finds incorrect choice relevance and inconsistent selector validation order.

The source is unchanged. The record retains both expected and observed outcomes, actual sources and bundles, and the evidence needed to reproduce each finding.

## Artifacts

| Artifact | What it holds |
| --- | --- |
| [verification.json](verification.json) | Confirmed publication bytes, live status, reopened AC4 and blocked handoff gate |
| [cases/configuration-exact-over-trial-whole/entry-fixture+trial.bundles/entry-fixture+trial.bundle.md](cases/configuration-exact-over-trial-whole/entry-fixture+trial.bundles/entry-fixture+trial.bundle.md) | Source, actual output or receipt for a named CLI case |
| [cases/configuration-exact-over-trial-whole/entry.md](cases/configuration-exact-over-trial-whole/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/configuration-exact-over-trial-whole/fixture.md](cases/configuration-exact-over-trial-whole/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/configuration-exact-over-trial-whole/production.md](cases/configuration-exact-over-trial-whole/production.md) | Source, actual output or receipt for a named CLI case |
| [cases/defer-setting-fixed/entry-fixture.bundles/entry-fixture.bundle.md](cases/defer-setting-fixed/entry-fixture.bundles/entry-fixture.bundle.md) | Source, actual output or receipt for a named CLI case |
| [cases/defer-setting-fixed/entry.md](cases/defer-setting-fixed/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/defer-setting-fixed/fixture.md](cases/defer-setting-fixed/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/defer-setting-fixed/production.md](cases/defer-setting-fixed/production.md) | Source, actual output or receipt for a named CLI case |
| [cases/defer-setting-picked/entry-fixture.bundles/entry-fixture.bundle.md](cases/defer-setting-picked/entry-fixture.bundles/entry-fixture.bundle.md) | Source, actual output or receipt for a named CLI case |
| [cases/defer-setting-picked/entry.md](cases/defer-setting-picked/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/defer-setting-picked/fixture.md](cases/defer-setting-picked/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/defer-setting-picked/production.md](cases/defer-setting-picked/production.md) | Source, actual output or receipt for a named CLI case |
| [cases/exact-local-choice-fixed/a.md](cases/exact-local-choice-fixed/a.md) | Source, actual output or receipt for a named CLI case |
| [cases/exact-local-choice-fixed/b.md](cases/exact-local-choice-fixed/b.md) | Source, actual output or receipt for a named CLI case |
| [cases/exact-local-choice-fixed/entry-a+fixture.bundles/entry-a+fixture.bundle.md](cases/exact-local-choice-fixed/entry-a+fixture.bundles/entry-a+fixture.bundle.md) | Source, actual output or receipt for a named CLI case |
| [cases/exact-local-choice-fixed/entry.md](cases/exact-local-choice-fixed/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/exact-local-choice-fixed/fixture.md](cases/exact-local-choice-fixed/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/exact-local-choice-fixed/production.md](cases/exact-local-choice-fixed/production.md) | Source, actual output or receipt for a named CLI case |
| [cases/exact-local-choice-missing/a.md](cases/exact-local-choice-missing/a.md) | Source, actual output or receipt for a named CLI case |
| [cases/exact-local-choice-missing/b.md](cases/exact-local-choice-missing/b.md) | Source, actual output or receipt for a named CLI case |
| [cases/exact-local-choice-missing/entry-fixture.bundles/entry-fixture.bundle.md](cases/exact-local-choice-missing/entry-fixture.bundles/entry-fixture.bundle.md) | Source, actual output or receipt for a named CLI case |
| [cases/exact-local-choice-missing/entry.md](cases/exact-local-choice-missing/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/exact-local-choice-missing/fixture.md](cases/exact-local-choice-missing/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/exact-local-choice-missing/production.md](cases/exact-local-choice-missing/production.md) | Source, actual output or receipt for a named CLI case |
| [cases/exact-local-choice-requested/a.md](cases/exact-local-choice-requested/a.md) | Source, actual output or receipt for a named CLI case |
| [cases/exact-local-choice-requested/b.md](cases/exact-local-choice-requested/b.md) | Source, actual output or receipt for a named CLI case |
| [cases/exact-local-choice-requested/entry.md](cases/exact-local-choice-requested/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/exact-local-choice-requested/fixture.md](cases/exact-local-choice-requested/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/exact-local-choice-requested/production.md](cases/exact-local-choice-requested/production.md) | Source, actual output or receipt for a named CLI case |
| [cases/fresh-production-entry/entry.md](cases/fresh-production-entry/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/fresh-production-entry/entry__child-production.bundles/entry__child-production.bundle.md](cases/fresh-production-entry/entry__child-production.bundles/entry__child-production.bundle.md) | Source, actual output or receipt for a named CLI case |
| [cases/fresh-production-entry/fixture.md](cases/fresh-production-entry/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/fresh-production-entry/production.md](cases/fresh-production-entry/production.md) | Source, actual output or receipt for a named CLI case |
| [cases/local-choice-without-run-map/a.md](cases/local-choice-without-run-map/a.md) | Source, actual output or receipt for a named CLI case |
| [cases/local-choice-without-run-map/b.md](cases/local-choice-without-run-map/b.md) | Source, actual output or receipt for a named CLI case |
| [cases/local-choice-without-run-map/entry.md](cases/local-choice-without-run-map/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/local-choice-without-run-map/fixture.md](cases/local-choice-without-run-map/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/local-choice-without-run-map/production.md](cases/local-choice-without-run-map/production.md) | Source, actual output or receipt for a named CLI case |
| [cases/nested-config-name-inert/child.md](cases/nested-config-name-inert/child.md) | Source, actual output or receipt for a named CLI case |
| [cases/nested-config-name-inert/entry-fixture.bundles/entry-fixture.bundle.md](cases/nested-config-name-inert/entry-fixture.bundles/entry-fixture.bundle.md) | Source, actual output or receipt for a named CLI case |
| [cases/nested-config-name-inert/entry.md](cases/nested-config-name-inert/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/nested-config-name-inert/fixture.md](cases/nested-config-name-inert/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/nested-config-name-inert/production.md](cases/nested-config-name-inert/production.md) | Source, actual output or receipt for a named CLI case |
| [cases/nested-picked-config-refused/child.md](cases/nested-picked-config-refused/child.md) | Source, actual output or receipt for a named CLI case |
| [cases/nested-picked-config-refused/entry.md](cases/nested-picked-config-refused/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/nested-picked-config-refused/fixture.md](cases/nested-picked-config-refused/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/nested-picked-config-refused/production.md](cases/nested-picked-config-refused/production.md) | Source, actual output or receipt for a named CLI case |
| [cases/rewritten-local-choice-fixed/a.md](cases/rewritten-local-choice-fixed/a.md) | Source, actual output or receipt for a named CLI case |
| [cases/rewritten-local-choice-fixed/b.md](cases/rewritten-local-choice-fixed/b.md) | Source, actual output or receipt for a named CLI case |
| [cases/rewritten-local-choice-fixed/entry.md](cases/rewritten-local-choice-fixed/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/rewritten-local-choice-fixed/fixture.md](cases/rewritten-local-choice-fixed/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/rewritten-local-choice-fixed/production.md](cases/rewritten-local-choice-fixed/production.md) | Source, actual output or receipt for a named CLI case |
| [cases/rewritten-local-choice-fixed-a/a.md](cases/rewritten-local-choice-fixed-a/a.md) | Source, actual output or receipt for a named CLI case |
| [cases/rewritten-local-choice-fixed-a/b.md](cases/rewritten-local-choice-fixed-a/b.md) | Source, actual output or receipt for a named CLI case |
| [cases/rewritten-local-choice-fixed-a/entry-a+fixture.bundles/entry-a+fixture.bundle.md](cases/rewritten-local-choice-fixed-a/entry-a+fixture.bundles/entry-a+fixture.bundle.md) | Source, actual output or receipt for a named CLI case |
| [cases/rewritten-local-choice-fixed-a/entry.md](cases/rewritten-local-choice-fixed-a/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/rewritten-local-choice-fixed-a/fixture.md](cases/rewritten-local-choice-fixed-a/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/rewritten-local-choice-fixed-a/production.md](cases/rewritten-local-choice-fixed-a/production.md) | Source, actual output or receipt for a named CLI case |
| [cases/rewritten-local-choice-fixed-b/a.md](cases/rewritten-local-choice-fixed-b/a.md) | Source, actual output or receipt for a named CLI case |
| [cases/rewritten-local-choice-fixed-b/b.md](cases/rewritten-local-choice-fixed-b/b.md) | Source, actual output or receipt for a named CLI case |
| [cases/rewritten-local-choice-fixed-b/entry-b+fixture.bundles/entry-b+fixture.bundle.md](cases/rewritten-local-choice-fixed-b/entry-b+fixture.bundles/entry-b+fixture.bundle.md) | Source, actual output or receipt for a named CLI case |
| [cases/rewritten-local-choice-fixed-b/entry.md](cases/rewritten-local-choice-fixed-b/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/rewritten-local-choice-fixed-b/fixture.md](cases/rewritten-local-choice-fixed-b/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/rewritten-local-choice-fixed-b/production.md](cases/rewritten-local-choice-fixed-b/production.md) | Source, actual output or receipt for a named CLI case |
| [cases/rewritten-local-choice-picked/a.md](cases/rewritten-local-choice-picked/a.md) | Source, actual output or receipt for a named CLI case |
| [cases/rewritten-local-choice-picked/b.md](cases/rewritten-local-choice-picked/b.md) | Source, actual output or receipt for a named CLI case |
| [cases/rewritten-local-choice-picked/entry.md](cases/rewritten-local-choice-picked/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/rewritten-local-choice-picked/fixture.md](cases/rewritten-local-choice-picked/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/rewritten-local-choice-picked/production.md](cases/rewritten-local-choice-picked/production.md) | Source, actual output or receipt for a named CLI case |
| [cases/same-source-fresh-defer/entry.md](cases/same-source-fresh-defer/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/same-source-fresh-defer/entry__root-fixture.bundles/entry__root-fixture.bundle.md](cases/same-source-fresh-defer/entry__root-fixture.bundles/entry__root-fixture.bundle.md) | Source, actual output or receipt for a named CLI case |
| [cases/same-source-fresh-defer/fixture.md](cases/same-source-fresh-defer/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/same-source-fresh-defer/production.md](cases/same-source-fresh-defer/production.md) | Source, actual output or receipt for a named CLI case |
| [cases/selector-priority-document/entry.md](cases/selector-priority-document/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/selector-priority-document/fixture.md](cases/selector-priority-document/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/selector-priority-document/production.md](cases/selector-priority-document/production.md) | Source, actual output or receipt for a named CLI case |
| [cases/selector-priority-run/entry.md](cases/selector-priority-run/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/selector-priority-run/fixture.md](cases/selector-priority-run/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/selector-priority-run/production.md](cases/selector-priority-run/production.md) | Source, actual output or receipt for a named CLI case |
| [cases/self-compose/entry.md](cases/self-compose/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/self-compose/entry__root-fixture.bundles/entry__root-fixture.bundle.md](cases/self-compose/entry__root-fixture.bundles/entry__root-fixture.bundle.md) | Source, actual output or receipt for a named CLI case |
| [cases/self-compose/fixture.md](cases/self-compose/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/self-compose/production.md](cases/self-compose/production.md) | Source, actual output or receipt for a named CLI case |
| [cases/self-compose-reject-production/entry.md](cases/self-compose-reject-production/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/self-compose-reject-production/fixture.md](cases/self-compose-reject-production/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/self-compose-reject-production/production.md](cases/self-compose-reject-production/production.md) | Source, actual output or receipt for a named CLI case |
| [cases/self-dispatch/entry.md](cases/self-dispatch/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/self-dispatch/entry__root-fixture.bundles/entry__child.bundle.md](cases/self-dispatch/entry__root-fixture.bundles/entry__child.bundle.md) | Source, actual output or receipt for a named CLI case |
| [cases/self-dispatch/entry__root-fixture.bundles/entry__root-fixture.bundle.md](cases/self-dispatch/entry__root-fixture.bundles/entry__root-fixture.bundle.md) | Source, actual output or receipt for a named CLI case |
| [cases/self-dispatch/fixture.md](cases/self-dispatch/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/self-dispatch/production.md](cases/self-dispatch/production.md) | Source, actual output or receipt for a named CLI case |
| [cases/self-dispatch-reject-production/entry.md](cases/self-dispatch-reject-production/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/self-dispatch-reject-production/fixture.md](cases/self-dispatch-reject-production/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/self-dispatch-reject-production/production.md](cases/self-dispatch-reject-production/production.md) | Source, actual output or receipt for a named CLI case |
| [cases/self-include/entry.md](cases/self-include/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/self-include/entry__root-fixture.bundles/entry__root-fixture.bundle.md](cases/self-include/entry__root-fixture.bundles/entry__root-fixture.bundle.md) | Source, actual output or receipt for a named CLI case |
| [cases/self-include/fixture.md](cases/self-include/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/self-include/production.md](cases/self-include/production.md) | Source, actual output or receipt for a named CLI case |
| [cases/self-include-reject-production/entry.md](cases/self-include-reject-production/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/self-include-reject-production/fixture.md](cases/self-include-reject-production/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/self-include-reject-production/production.md](cases/self-include-reject-production/production.md) | Source, actual output or receipt for a named CLI case |
| [cases/two-hop-dispatch-fixed/child.md](cases/two-hop-dispatch-fixed/child.md) | Source, actual output or receipt for a named CLI case |
| [cases/two-hop-dispatch-fixed/entry-fixture.bundles/child.bundle.md](cases/two-hop-dispatch-fixed/entry-fixture.bundles/child.bundle.md) | Source, actual output or receipt for a named CLI case |
| [cases/two-hop-dispatch-fixed/entry-fixture.bundles/entry-fixture.bundle.md](cases/two-hop-dispatch-fixed/entry-fixture.bundles/entry-fixture.bundle.md) | Source, actual output or receipt for a named CLI case |
| [cases/two-hop-dispatch-fixed/entry-fixture.bundles/grandchild.bundle.md](cases/two-hop-dispatch-fixed/entry-fixture.bundles/grandchild.bundle.md) | Source, actual output or receipt for a named CLI case |
| [cases/two-hop-dispatch-fixed/entry.md](cases/two-hop-dispatch-fixed/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/two-hop-dispatch-fixed/fixture.md](cases/two-hop-dispatch-fixed/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/two-hop-dispatch-fixed/grandchild.md](cases/two-hop-dispatch-fixed/grandchild.md) | Source, actual output or receipt for a named CLI case |
| [cases/two-hop-dispatch-fixed/production.md](cases/two-hop-dispatch-fixed/production.md) | Source, actual output or receipt for a named CLI case |
| [cases/two-hop-dispatch-picked/child.md](cases/two-hop-dispatch-picked/child.md) | Source, actual output or receipt for a named CLI case |
| [cases/two-hop-dispatch-picked/entry-fixture.bundles/child.bundle.md](cases/two-hop-dispatch-picked/entry-fixture.bundles/child.bundle.md) | Source, actual output or receipt for a named CLI case |
| [cases/two-hop-dispatch-picked/entry-fixture.bundles/entry-fixture.bundle.md](cases/two-hop-dispatch-picked/entry-fixture.bundles/entry-fixture.bundle.md) | Source, actual output or receipt for a named CLI case |
| [cases/two-hop-dispatch-picked/entry-fixture.bundles/grandchild.bundle.md](cases/two-hop-dispatch-picked/entry-fixture.bundles/grandchild.bundle.md) | Source, actual output or receipt for a named CLI case |
| [cases/two-hop-dispatch-picked/entry.md](cases/two-hop-dispatch-picked/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/two-hop-dispatch-picked/fixture.md](cases/two-hop-dispatch-picked/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/two-hop-dispatch-picked/grandchild.md](cases/two-hop-dispatch-picked/grandchild.md) | Source, actual output or receipt for a named CLI case |
| [cases/two-hop-dispatch-picked/production.md](cases/two-hop-dispatch-picked/production.md) | Source, actual output or receipt for a named CLI case |
| [cases/unused-run-setting-fixed/entry-fixture.bundles/entry-fixture.bundle.md](cases/unused-run-setting-fixed/entry-fixture.bundles/entry-fixture.bundle.md) | Source, actual output or receipt for a named CLI case |
| [cases/unused-run-setting-fixed/entry.md](cases/unused-run-setting-fixed/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/unused-run-setting-fixed/fixture.md](cases/unused-run-setting-fixed/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/unused-run-setting-fixed/production.md](cases/unused-run-setting-fixed/production.md) | Source, actual output or receipt for a named CLI case |
| [cases/unused-run-setting-picked/entry-fixture.bundles/entry-fixture.bundle.md](cases/unused-run-setting-picked/entry-fixture.bundles/entry-fixture.bundle.md) | Source, actual output or receipt for a named CLI case |
| [cases/unused-run-setting-picked/entry.md](cases/unused-run-setting-picked/entry.md) | Source, actual output or receipt for a named CLI case |
| [cases/unused-run-setting-picked/fixture.md](cases/unused-run-setting-picked/fixture.md) | Source, actual output or receipt for a named CLI case |
| [cases/unused-run-setting-picked/production.md](cases/unused-run-setting-picked/production.md) | Source, actual output or receipt for a named CLI case |
| [existing-ci.json](existing-ci.json) | Review method, report or source-bound verification evidence |
| [probes.py](probes.py) | Review method, report or source-bound verification evidence |
| [report.md](report.md) | Review method, report or source-bound verification evidence |
| [results.json](results.json) | Review method, report or source-bound verification evidence |
| [source-identity.json](source-identity.json) | Review method, report or source-bound verification evidence |

## Links

| Resource | Link |
| --- | --- |
| Epic | https://github.com/m2ux/prosiform/issues/894 |
| Pull request | https://github.com/m2ux/prosiform/pull/901 |
