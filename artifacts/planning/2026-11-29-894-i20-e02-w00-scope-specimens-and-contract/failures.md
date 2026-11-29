# Preserved Failures And Boundaries

## Method Corrections

- The first runner stopped with StopIteration while locating a root bundle: it searched for a slash inside a basename. The lookup uses the entry basename prefix. The compiler had completed successfully; this is an evidence-reader error.
- [The first relevance method](failed-method-v1.py) inspected only keyword arguments, while cli.local_choices passes alternatives positionally. [Its missing-profile source](observations/candidate-missing-profile/source/entry.md) compiled successfully and emitted [root](observations/candidate-missing-profile/source/bundles/fixture/entry-codex.bundles/entry-codex.bundle.md) and [child](observations/candidate-missing-profile/source/bundles/fixture/entry-codex.bundles/child.bundle.md) with the logical value. [The result](observations/candidate-missing-profile/result.json) remains retained. The corrected method's [refusal](observations/candidate-missing-profile-v2/result.json) is a separate observation.
- [The first composition source](observations/candidate-transitive-reach/source/entry.md) targeted a top-level title. [Its failure](observations/candidate-transitive-reach/stderr) is E_UNSUPPORTED_CONSTRUCT with no output. [The valid source](observations/candidate-transitive-reach-v2/source/child.md) gives the composed section a parent heading; its three bundles are separate observations.
- The direct fragment-only-key helper probe bypassed cli.stated_once. It returned a directory and disagreed with the hand-written expectation. [Primitive results](primitive-results.json) retain the mismatch and [actual source refusal](observations/nested-fragment-key/stderr) resolves it: keys require document names. This is no product defect or new W03 work.

## Candidate Limits

- The adapter projects scrutinised valid nested objects; it does not validate the proposed schema. Shape acceptance and refusal expectations remain authored requirements.
- The corrected adapter marks declared run alternatives relevant and captures fixed named entry choices. It does not implement command-line pick-time map capture or exact declaration reach/provenance.
- [Cached explicit activation](observations/candidate-cached-run-activation/result.json) succeeds in this candidate although the proposed entry boundary requires refusal. Its emitted bundle remains evidence of an unsupported negative boundary.
- The accepted compiler refuses even an inactive included stub before a later explicit reference can reach cache lookup. This baseline refusal does not prove the new cached-activation guard.
- Candidate run pairs still enter writer-local warning accounting and emit W_SUBST_UNUSED after their child mapping succeeds. Production diagnostics, three separate map layers and equal-origin retention remain W03 obligations.

## Frozen Reproduction

The original 33 observations and their source/output hashes remain fixed. The final executed method is retained under its receipt SHA256 filename. The first relevance method is retained directly; the initial transitive-failure generator is reconstructed from its captured edits and labelled as reconstructed, with no runtime method hash claimed for that older receipt.

The final reproduction method refuses an existing observation tree before writing. Use its --fresh-root option with an unused destination. A separate fresh reproduction contains 31 active observations; its status, source hashes and emitted bundle hashes match their frozen originals. The two superseded failed probes stay in the original set and are not regenerated. [Validation](validation.json) checks the overwrite guard and all reproduction identities.

The primitive method also refuses an existing receipt and accepts an explicit --fresh-root destination. [Primitive provenance](primitive-method-provenance.json) binds the unmodified original receipt to its exact retained executed source. The [fresh primitive receipt](primitive-reproduction/primitive-results.json) retains identical observations under the guarded method. Validation summaries are derived checks and may be regenerated; original compiler and primitive receipts remain fixed.

Frozen generated YAML sources retain a blank after the prosiform colon before a line break. The full diff whitespace check reports those source bytes; authored prose and methods pass a whitespace check that excludes raw observation snapshots. Rewriting those bytes would change the observed source hashes.

All compiler failures publish no bundle set. Successful candidate output establishes compiler-seam feasibility alone. No native inference, application service or private classifier data is involved.
