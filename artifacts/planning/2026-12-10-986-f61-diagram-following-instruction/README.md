# Diagram-Following Instruction: Hand Over the Guide's Line Alone

[Issue #986](https://github.com/m2ux/prosiform/issues/986) · [PR #992](https://github.com/m2ux/prosiform/pull/992)

The reviewed Prosiform head is [`2f9cf72d12ee`](https://github.com/m2ux/prosiform/commit/2f9cf72d12ee4a1dfaed1362c891e79761f1a545), against `main` at [`5c97cfaff980`](https://github.com/m2ux/prosiform/commit/5c97cfaff980019c413959e4cc3118869c630dec). The branch is stacked on [#991](https://github.com/m2ux/prosiform/pull/991) at [`aeb6013c2914`](https://github.com/m2ux/prosiform/commit/aeb6013c291445ea2a4b3b6c3aef8933c45a482a), whose rewrite of a `test_run.py` assertion holds the prompts this change alters; review covered `aeb6013c2914..2f9cf72d12ee`.

## Prosiform checks

- The eval harness tests (939), lint, formatting and type checking over `src/prosiform`, `src/tests`, `checks` and `evals` passed at the head.
- The pull request's CI `Checks` job passed at the head.
- [`agent-review.json`](agent-review.json) records five review passes and the findings each fixed.

## Review fixes

Five review passes, each by a fresh reviewer given the diff alone. The fifth pass's fixes were not reviewed again, as the review stops at five.

- **Stub prompt.** The stub's prompt with no trace sentence ends on its target, and the run test asserting it is named for what it holds.
- **One owner for the trace rule.** The `SUB_AGENT_TRACE` and `TRACES` docstrings and `keep()` state a sub-agent trace as present only where the session's instruction names it; the README states which instructions do.
- **README.** It names every instruction but the bundle-set one as stating the trace, and gives the guide's hand-over rule as the reason the bundle-set one states none.
- **Redundant test.** The test stripping the trace sentence from the shared instruction is gone; the bundle-set dispatch test holds the same claim with the real instruction.

## Arising issues

- The stub agent hands a bundle-set sub-agent the section reference where a session hands the bundle's path. The scorer reads both as one start, so no test fails, but the stub does not exercise the guide's line as written.
- The scorer test `test_a_bundle_set_claude_record_holds_each_hops_runs` builds a Claude stream in which the second and third hops print their own messages, which the Claude CLI does not print for a sub-agent's sub-agent.
