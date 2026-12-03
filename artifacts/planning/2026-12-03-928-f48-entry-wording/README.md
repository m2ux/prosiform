# [F48] Entry Wording: The Build Names the Run's Entry, Never a Compilation

> Hot-fix · Created 2026-12-03

## Executive Summary

The build, the manifest schema, an example and an evaluation name the run's entry and the act of bundling in the glossary's words. A remedy reading "select the preset on the compilation entry" reads "select the preset on the run's entry", the phrase its own message states.

The glossary names the act bundling and avoids "compile", and the design names the run's entry. One diagnostic naming its entry two ways sends a reader looking for a term no page defines.

## Artifacts

| Artifact | What it holds |
| --- | --- |
| [Work item](f48.md) | The eleven places the wording changes, the design of each replacement and the checks the work requires |
| [Verification](verification.md) | The tested revision, each check's procedure and result, and the eleven places as they read |
| [Required checks](make-check.log) | The whole output of `make check` at the tested revision |
| [Evaluation harness](eval-harness.log) | The output of `make eval-harness` at the tested revision |
| [Agent review](agent-review.json) | The review record of the delivering pull request's head: its scope, criteria, validation and findings |
| [Change list](change-list.md) | The plan changes the delivery session applied and held |

## Links

| Resource | Link |
| --- | --- |
| Hot-fix | [F48 #928](https://github.com/m2ux/prosiform/issues/928) |
| Pull request | [#929](https://github.com/m2ux/prosiform/pull/929) |
| Design wording | [Commit `dabde6d02`](https://github.com/m2ux/prosiform/commit/dabde6d02) |
