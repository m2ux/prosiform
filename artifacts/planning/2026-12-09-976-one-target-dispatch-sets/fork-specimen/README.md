# Specimen: A Fork Bar as the Parallel Dispatch (#976)

The diagram carries the whole flow. A Mermaid fork bar is the fan-out, a join bar is the gather, and the edge into the fork names what each sub-agent is given. The fork bar's link is the dispatch, so it needs no `⫽` mark and the step needs no prose.

- [`source/guide.md`](source/guide.md) draws the flow; [`source/classify.md`](source/classify.md) is the dispatched flow.
- [`today/`](today/guide.bundles/guide.bundle.md) is compiled by pf 0.43.0: the fork's link is an ordinary link, so `classify.md` is inlined as material to read.
- [`proposed/`](proposed/guide.bundles) is **hand-written**: the fork's link points at `classify.bundle.md`, which pf writes as a bundle of its own. Its bytes are pf's real output for the same node labelled `⫽ Classify the finding`, with the mark removed from the label.

Rendered by Mermaid 11.16, the fork bar is itself the link; its label is not drawn.

## What the form needs from prosiform

- **The fork shape is an operator.** A flowchart node whose shape is `fork` and which links a local document dispatches it as a `⫽` link does: the target gets a bundle of its own and the link points at its file.
- **The guide names it.** A hand-written guide line, beside the `⫽` entry:

  ```text
  A flowchart fork bar linking a bundle dispatches it as ⫽ does: give
  its file path to its own sub-agent once for each value its incoming
  edge carries. The join bar after it is where all answers return.
  ```

- **The join needs nothing.** It carries no link; it marks where the answers, failures among them, return together.
