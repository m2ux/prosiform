# I20 E01 W06 — Matched Pick Execution

> Engineering delivery unit · Created 2026-11-29

## Executive Summary

Observe one matched control/candidate pick using the reviewed instrument and public synthetic inputs for [E01 #870](https://github.com/m2ux/prosiform/issues/870). The final product source is 741b4b3bfa07093342494a9effc0949c0d99bc16. Compiler checks and exact-head GitHub CI pass.

The original control stopped on expired evaluation credentials before a workflow read. Its one failed root and unknown usage remain recorded in [W05](../2026-11-29-870-i20-e01-w05-bounded-changed-pick-mechanism/README.md). This separately planned unit has its own four-context allocation, a fresh auth-only copy of the current host login, and an explicit coordinator release. Private classifier trials stay paused.

The [actual control](outcome.md) fails the required child protocol; the candidate does not start. W06 uses two actual contexts and 383,822 observed tokens. AC10 remains unmet.

## Artifacts

| Artifact | What it holds |
| --- | --- |
| [w06.md](w06.md) | Scope and declared outputs |
| [todos.md](todos.md) | Execution steps |
| [validation.json](validation.json) | Final source, projection and accounting integrity checks |
| [adjudication.md](adjudication.md) | Review verdict and both wording dispositions |
| [review.json](review.json) | Actual different-family result adjudication |
| [review-proof.json](review-proof.json) | Anonymous immutable corrected public input verification |
| [review-attempt.json](review-attempt.json) | Bounded model, input, cost and no-tools receipt |
| [publication.md](publication.md) | Initial publication and corrective projection history |
| [outcome.md](outcome.md) | Actual control failure, ownership mismatch and bounded claims |
| [outcome.json](outcome.json) | Raw-event-derived context, usage and source-bound facts |
| [matched-v1/freeze.json](matched-v1/freeze.json) | Fresh source/client/compiler/model freeze |
| [matched-v1/inputs/control/bundle-set/workflow.md](matched-v1/inputs/control/bundle-set/workflow.md) | Frozen control source and linked files |
| [matched-v1/inputs/candidate/bundle-set/workflow.md](matched-v1/inputs/candidate/bundle-set/workflow.md) | Frozen candidate source and linked files |
| [matched-v1/bundles/control/workflow.bundle.md](matched-v1/bundles/control/workflow.bundle.md) | Compiled control caller |
| [matched-v1/bundles/candidate/workflow.bundle.md](matched-v1/bundles/candidate/workflow.bundle.md) | Compiled candidate caller |
| [matched-v1/bundles/candidate/worker__check-alpha+small.bundle.md](matched-v1/bundles/candidate/worker__check-alpha+small.bundle.md) | Self-contained selected child bytes, identical across arms |
| [matched-v1/equivalence.json](matched-v1/equivalence.json) | Exact equivalence to reviewed v4 material |
| [matched-v1/config-preflight.json](matched-v1/config-preflight.json) | Native V1 config-only readback |
| [matched-v1/auth-freshness.json](matched-v1/auth-freshness.json) | Freshness metadata without credential material |
| [matched-v1/release.json](matched-v1/release.json) | Separate explicit W06 allocation |
| [matched-v1/attempt.json](matched-v1/attempt.json) | Create-only execution marker |
| [matched-v1/pair.json](matched-v1/pair.json) | Full control gate and candidate stop |
| [matched-v1/native/control/transcript.jsonl](matched-v1/native/control/transcript.jsonl) | Observation projection of native events; original SHA and omission manifest retained |
| [matched-v1/native/control/session.json](matched-v1/native/control/session.json) | Unchanged owner session/scorer receipt |
| [matched-v1/execution/control.json](matched-v1/execution/control.json) | Invoked compiler and configuration audit |
| [matched-v1/publication-projection.json](matched-v1/publication-projection.json) | Original local SHA, omission counts and exact observation-equivalence proof |
| [matched-v1/credential-scan.json](matched-v1/credential-scan.json) | Publication credential screening |

## Links

- [Initiative](https://github.com/m2ux/prosiform/issues/867)
- [Epic](https://github.com/m2ux/prosiform/issues/870)
- [Reviewed source freeze](../2026-11-29-870-i20-e01-w05-bounded-changed-pick-mechanism/final-v1/freeze.json)
