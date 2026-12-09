# Specimen: Fork and Join Around a Dispatch (#976)

The diagram carries the whole flow. A Mermaid fork bar is the fan-out, a join bar is the gather, and the edge into the fork names what each sub-agent is given. The bars carry no label and no link; the node between them carries an ordinary `⇉` dispatch link. No `⫽` and no prose state the dispatch.

- [`source/guide.md`](source/guide.md) draws the flow; [`source/classify.md`](source/classify.md) is the dispatched flow.
- [`compiled/`](compiled/guide.bundles) is pf 0.43.0's output: the click points at `classify.bundle.md`, which pf writes as a bundle of its own. pf needs nothing for this form; the agent reads the fan-out from the diagram.
