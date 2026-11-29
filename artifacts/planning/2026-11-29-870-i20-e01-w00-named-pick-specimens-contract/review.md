# W00 Independent Review

## Method And Boundaries

The cross-family reviewer is Claude Sonnet, with the actual model identity retained in each result. Each successful pass receives only supplied public contract, matrix and synthetic specimen texts. Safe/restricted modes, an empty tool list, strict empty MCP configuration, no session persistence and an explicit system prompt prevent file/tool retrieval. Every pass is bounded to USD 3 and 120 seconds; the initial unsuccessful high-effort attempt was bounded to 180 seconds. These are document reviews, not native caller/child trials.

| Attempt | Input SHA-256 | Result |
| --- | --- | --- |
| Initial | abbb8d98128c6ef0ce4832c153f2e831ce76b1d42b9b44d39e04af73ba86413f | Timeout, exit 124, zero response bytes; no review or cost receipt available. |
| [Review 1](review-01.json) | 10868af8d56e03ef88e09d38ee2a3e1fd45985fe11f90ee282fe8bcefaa3dcc2 | Actual claude-sonnet-5-5; REQUEST CHANGES; one turn; zero spawned agents or web requests; USD 0.055122. |
| [Review 2](review-02.json) | 54d65a58b25f023d55657d4f70266bc041d9189f67068e22518c66600d7dd8d2 | Actual claude-sonnet-5-5; earlier findings resolved, four precision findings; one turn; zero spawned agents or web requests; USD 0.101246. |
| [Closure review](review-03.json) | cda59f06c2694393e793b5a2387076488ce02b138c35fc710fcadb4e17a8ca72 | Actual claude-sonnet-5-5; PASS; one turn; zero spawned agents or web requests; USD 0.100108. |

## Findings And Resolutions

- The independent coordinator removed unnecessary letter/digit and path-punctuation restrictions. Group identity uses existing complete-name semantics; path punctuation is literal.
- Exhausted bare requests now have explicit source/entry codes. Source deferrals validate at publication in the later-entry context, while dispatch uses the current entry map; caller stub pairs do not reach the later run.
- Layout-only relevance and composed-copy layout irrelevance have explicit matrix cases.
- Invalid selectors precede invalid picks; both precede all missing/conflicting groups. Mixed requested and unrequested missing groups share one ordered report with separate accepted remedies.
- Same-group cardinality precedes selected-preset union conflicts, preserving the existing same-group unresolved code; valid independent-group routing/layout conflicts keep invalid-usage treatment.
- Selector error ordering uses the trimmed Unicode-case-folded raw token, even for malformed input. This is diagnostic order only. Effective filename identity keeps matched declaration spelling, Unicode code-point order and individually percent-encoded names joined with +, as current public docs/bundles.md and cli.selection_name state.
- Each alternative names one group. Normalized alternative-name collisions and comma-containing alternative names are malformed metadata; ordinary preset-name grammar retains its admitted rules. The coordinator explicitly approved these rules because picks must map to one group and names must round-trip through one title token.
- Invalid irrelevant requests are rejected before dispatch open-group counting. Bare requests cover only unresolved relevant groups. Every fixed binding and brief independence remain explicit.
- Historical hash verification is complete; the matrix owns future obligations and the delivery record owns completed checks and review status.

The main README-pinned design at 119c12e2 specified a preexisting hash-based preset qualifier, while current public source cbcfd090 (docs/bundles.md, Derived names; cli.selection_name) and released 0.37.0 use declared-spelling names sorted by Unicode code point and individually percent-encoded. Under the coordinator's scoped alignment decision, the working design's Automatic output names subsection and corresponding conformance wording now state the current public rule. The pinned commit and frozen controls retain their hashes. No product algorithm changes.

The closure review returned PASS with no unresolved contradiction. Its nonblocking note distinguishes one open group for a picking dispatch from zero open groups for a fixed dispatch; the contract already defines both cases. The actual receipt is retained in review-03.json. Product implementation and native acceptance remain outside this result.
