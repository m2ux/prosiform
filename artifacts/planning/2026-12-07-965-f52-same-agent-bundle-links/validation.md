# Same-agent bundle link validation

Implementation revision `7c04130a79b868526d9441dee88f76daede8afb1`, targeting Prosiform `main`.

## Compiler and ledger

The prose link and Mermaid node select the same stage section. The entry publishes both as plain links to the one generated stage file. The selected harness routes both links to the Codex stage, and the selected profile supplies settings inside that stage. Both the entry and the stage reach one verification bundle. The ledger records each link, its authoring source, and its generated destination. From the fixture's source directory, `pf --verify` accepted the published set. [Prose and graph fixture](https://github.com/m2ux/prosiform/tree/7c04130a79b868526d9441dee88f76daede8afb1/fixtures/same-agent-links/prose-and-graph)

A cycle containing a same-agent link and a dispatch returns `E_DISPATCH_CYCLE` before publication. [Cycle fixture](https://github.com/m2ux/prosiform/tree/7c04130a79b868526d9441dee88f76daede8afb1/fixtures/same-agent-links/a-cycle-is-refused)

## Native agent evaluation

Each fresh Codex session received the generated bundle set and an instruction to follow its entry to completion. Only the linked stage supplied the unique receipt the agent had to write. A pass required an ordered entry read and stage read, the exact receipt bytes, one agent thread, and no compiling invocation.

| Entry | Passed | Sessions |
| --- | --- | --- |
| Markdown prose | 3 | 3 |
| Mermaid node | 3 | 3 |

All six used Codex `gpt-6.1-sol` at medium reasoning. The final revision regenerated all six input bundle sets byte for byte. These results cover one stage reached from each authoring form, with three independent sessions per form. [Eval runner and usage](https://github.com/m2ux/prosiform/blob/7c04130a79b868526d9441dee88f76daede8afb1/evals/diagram-following/README.md#same-agent-bundle-links)

## Review fixes

Revision `490c1932182f3f41b60393bab5b0f6d6d7ecabbd` publishes a bold prose label and a Mermaid node as plain links to one stage from a grouped introduction. The ledger records both links and verifies the generated set. [Grouped introduction fixture](https://github.com/m2ux/prosiform/tree/490c1932182f3f41b60393bab5b0f6d6d7ecabbd/fixtures/same-agent-links/grouped-introduction)

A dispatch and a same-agent link may share the same target. With each link order, a dispatch whose capability level lacks a model returns `E_LEVEL_UNMAPPED`. [Dispatch validation fixture](https://github.com/m2ux/prosiform/tree/490c1932182f3f41b60393bab5b0f6d6d7ecabbd/fixtures/same-agent-links/a-dispatch-after-a-follow-validates-its-model)

The review revision regenerated all six native evaluation bundle sets byte for byte. The local repository checks passed, including all 992 corpus fixtures.

## Final review fixes

Revision `28dd1e75a09fbffac6eaf243f8cf1fe32543cec1` publishes Markdown links from the parsed label. A character reference can supply the same-agent mark, and an image inside the label keeps its authored markup. A label with only an arrow and an image keeps its arrow and ordinary destination. [Encoded and image label fixture](https://github.com/m2ux/prosiform/tree/28dd1e75a09fbffac6eaf243f8cf1fe32543cec1/fixtures/same-agent-links/encoded-and-image-labels)

A deferral and same-agent mark separated by a blank in a grouped introduction returns `E_UNSUPPORTED_CONSTRUCT` before publication. A self-dispatch retains `W_DISPATCH_SELF` in either link order when a same-agent link shares its stage. [Mixed operator fixture](https://github.com/m2ux/prosiform/tree/28dd1e75a09fbffac6eaf243f8cf1fe32543cec1/fixtures/same-agent-links/grouped-introduction-refuses-mixed-marks) and [Self-dispatch fixture](https://github.com/m2ux/prosiform/tree/28dd1e75a09fbffac6eaf243f8cf1fe32543cec1/fixtures/same-agent-links/follow-before-self-dispatch)

All 995 corpus fixtures passed. The rebuilt bundles match the six native evaluation inputs byte for byte.
