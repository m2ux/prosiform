# Documentation Index Tables — December 2026

> Hotfix · Created 2026-12-04

## Executive Summary

The documentation index uses Page and Answers columns throughout. Section headings group the pages, and the reading-path diagram identifies the introductory topics. The root README recommends MarkSpec for reading the project’s linked Markdown files.

The table edit preserves each page link and answer. A direct comparison verifies the scope, and the repository checks cover documentation reachability and table declarations.

## Artifacts

| Artifact | What it holds |
| --- | --- |
| [Agent review](agent-review.json) | Reviewed revisions, criteria and findings |

## Links

| Resource | Link |
| --- | --- |
| Hotfix | [Issue #948](https://github.com/m2ux/prosiform/issues/948) |
| Delivery | [Pull request #950](https://github.com/m2ux/prosiform/pull/950) |

## Validation

### README comparison

Compared the hotfix head with its target after dropping the middle cell from each target table row. The files matched exactly. Counted seven Page and Answers headers and checked that every row had two cells. `git diff --check` passed. This covers AC1 and the preservation part of AC2.

### Repository checks

`make prose tables` passed at the reviewed head. The prose check verified that every documentation page is reachable from the index. The table check accounted for 26 commands and eight declarations. This covers documentation reachability for AC2.

### MarkSpec recommendation

The root README adds one sentence beside the documentation links. The focused prose check for `README.md` passed, and GitHub returned the canonical MarkSpec repository linked by the sentence. This covers AC3.
