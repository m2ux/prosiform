# W02 validation

The final task head is [e0726fd0a](https://github.com/m2ux/prosiform/commit/e0726fd0adbe0c2be5d2c9f057c694abe95d7ced). It changes the macOS runner and its workflow assertion from the first tested revision [97677a6bc](https://github.com/m2ux/prosiform/commit/97677a6bc8b1726dcf02d4f08e57370a851366c8). [Task PR #942](https://github.com/m2ux/prosiform/pull/942)

## Publication and workflow gates

The 11 focused release publication tests passed on both revisions. Ruff, formatting, strict mypy and YAML job checks passed on the initial revision, and Ruff passed on the updated test. The focused tests cover exact-SHA main Checks selection, both smoke jobs as publication prerequisites, notes baselines, incomplete drafts, divergent assets, tag changes, and published reruns.

A read-only production API check for the 0.40.0 main merge selected the passing Checks run for that exact revision. Publication cases used the controlled GitHub endpoint in the tests. [Historical exact-SHA Checks](https://github.com/m2ux/prosiform/actions/runs/47338271467)

## Hosted wheel rehearsal

The first hosted run passed Linux smoke. Its macOS job stayed queued without an assigned runner. The revised read-only run built the wheel, passed smoke on both Linux and macOS 15 Intel, and skipped the publication job. The pinned macOS image was drawn from MarkSpec’s successful release. [First rehearsal](https://github.com/m2ux/prosiform/actions/runs/47348324271) · [Revised rehearsal](https://github.com/m2ux/prosiform/actions/runs/47349127785) · [MarkSpec run](https://github.com/m2ux/markspec/actions/runs/47340384315)

An independent download verified the revised artifact manifest against `prosiform-0.40.0-py3-none-any.whl`, digest `48e37136da103c4f797fc695557d6a60ac36d155ab688d4c8d32b6b581342c1a`. Its manifest matched the one from the first rehearsal.

## Repository checks

`make check` exited 0 at the initial revision with 2,397 compiler tests, 1,634 checker tests, 988 corpus fixtures, the installed-package smoke check, and online links checked across 487 documents. [Initial GitHub Checks](https://github.com/m2ux/prosiform/actions/runs/47348324325) · [Revised GitHub Checks](https://github.com/m2ux/prosiform/actions/runs/47349127790)
