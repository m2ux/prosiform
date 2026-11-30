# Prosiform 0.39.0

[Validation](report.md) and [version decision](version-decision.md) record the release. [Source identity](source-identity.json), [current checks](required-checks.log), [evaluation](evaluation.log), [links](links.log), [previous-corpus observations](previous-corpus.log) and [agent review](agent-review.json) retain the evidence. [Contract](contract-tag-message.txt) and [Python](python-tag-message.txt) tag messages are drafted for the release merge.

## Release State

[PR #914](https://github.com/m2ux/prosiform/pull/914) merged release/v0.39.0 (8cb6208996286f23b1857ebcaf5e15e04b51979c) into main as a2c8d8482bd5fffc1c94e1a56831341d555ddc42, whose tree is identical to the tested release head. Annotated contract/v0.39.0 and python/v0.39.0 name that merge; `make releases` held both on the merge before they were pushed, and merge CI passed. The global pf is installed from python/v0.39.0 and reports 0.39.0, with all 25 installed compiler modules byte-identical to the tag. [Completion](completion.json) and [installation](installed.json) record the evidence.
