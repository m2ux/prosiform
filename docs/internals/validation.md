# Validation

The checks a run holds its own output to before it publishes.

An agent follows a bundle as if it were correct, and cannot notice a broken link, a dropped section or two headings sharing one name. So the run checks its own work and publishes nothing unless every check passes. That check is [**validation**](../glossary.md#checking-and-delivery), and no run skips it.

A bundle that is built and not yet published is a [**candidate**](../glossary.md#the-act-and-the-artifact). [Diagnostics](../running/diagnostics.md) shows what a refused run reports.

## The invariants

While it builds a bundle, the run records its [**provenance**](../glossary.md#checking-and-delivery): which source region produced which span of output. Validation compares the finished candidate with that record, and not with its surface syntax alone.

Each property validation establishes is an [**invariant**](../glossary.md#checking-and-delivery). A candidate is held to every one.

| Invariant | Holds when |
| --- | --- |
| Resolution | every supported reference resolves to a known document or section |
| Target integrity | every rewritten link reaches the destination its own target was assigned, not one whose slug coincides |
| One member per destination | each destination answers one member of a layout group, so no two members share a destination |
| Uniqueness | each destination occurs once and resolves in the renderer that reads the bundle |
| Boundaries | combining sections has absorbed nothing into an unintended container |
| Preservation | selected wording and code survive the declared transformations unchanged, a [command block's](../writing/sources.md#command-blocks) compaction among them |
| No new content | the bundle carries no link and no link-reference definition its sources did not write, so literal bracketed text becomes no link |
| Coverage | each selected region appears exactly once, and the closure is complete |
| Expansion | the only unselected content emitted is a required structural ancestor's heading |
| Group isolation | each layout group opens on one heading at the level it stands at, and each source sits beneath its own group's heading |
| Outline | each selected heading keeps its ancestor chain and relative depth |
| Depth | no emitted heading exceeds H6 |

Coverage is checked against provenance ranges, not by counting strings, so repeated identical prose in different regions is not duplication. Neither a file heading nor a structural ancestor counts as selected body content.

The invariants establish named syntax, reference and coverage properties. They do not establish that an instruction was obeyed.

What an author's sources can break is refused while the bundle is built, under the codes [Diagnostics](../running/diagnostics.md#error-codes) lists. Once the candidate is built, only Boundaries is an author's to break, and any other failure is a defect of the build.

| Situation | Code |
| --- | --- |
| The reparse finds a region inside the container the region above it opens. The diagnostic names the regions either side and the container that absorbed one. | `E_UNSAFE_BUNDLE_BOUNDARY` |
| The candidate fails any other invariant. | `E_UNEXPECTED_INTERNAL_ERROR` |

Design rules: [Validation and failure contract](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#validation-and-failure-contract) and [Post-bundling invariants](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#post-bundling-invariants). Fixtures:

- [repeated identical prose in two regions](../../fixtures/candidate-validation/repeated-identical-prose-in-two-regions)
- [a nested list and the list below it](../../fixtures/boundary/a-nested-list-and-the-list-below-it)
- [a run that fails in itself](../../fixtures/diagnostics/a-run-that-fails-in-itself)

## Two modes

Source validation and candidate validation share one grammar and differ in policy.

- **Source mode** enforces the declaration rules, resolves fragments against one document's headings and checks the self-references a source owns. A source fragment names one heading and carries no ordinal.
- **Candidate mode** accepts the generated headings, shifted heading levels and structural ancestors. It checks destinations, coverage and boundaries against the recorded provenance.

The candidate is never fed back through source frontmatter stripping or dependency discovery.

After validation the run rechecks each source's hash, so a source that changed mid-run ends the run too.

```mermaid
flowchart TD
  S1["capture each source once"] --> S2["discover the closure"]
  S2 --> S3["consolidate and place"]
  S3 --> S4["assign every destination"]
  S4 --> S5["build the candidate"]
  S5 --> S6["validate against provenance"]
  S6 --> S7["recheck each source's hash"]
  S7 --> S8["publish the whole set"]
  S6 -. "a failure writes nothing" .-> Fail["diagnostics on stderr"]
  S7 -. "a source changed" .-> Fail
```

*Figure 1. The Steps in Order, and the Two That End the Run Before Anything Is Written.*

Design rule: [Source and candidate validation modes](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#source-and-candidate-validation-modes).

## The corpus

The corpus under [`fixtures/`](../../fixtures/README.md) is the behavioural contract. Each fixture declares a source tree, an invocation and an expected result. It names no language, package or module, so it binds any implementation.

A fixture asking for a ledger declares the ledger its run writes, and the runner holds that ledger to the [ledger schema](../../fixtures/ledger.schema.json) published beside the corpus.

A fixture may declare behaviour the build does not meet, marked `awaiting` the work that delivers it, as [A fixture awaiting its work](../../fixtures/README.md#a-fixture-awaiting-its-work) states. The corpus stays green, and the change that delivers the work fails until the marker goes.

## Next

[Fixtures](../../fixtures/README.md): the corpus that holds a build to the contract, family by family.
