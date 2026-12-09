# Specimen: A Fork Bar Linking Its Flow (#976)

The diagram carries the whole flow. A Mermaid fork bar is the fan-out and carries the click to the flow, a join bar is the gather, and the edge into the fork names what each sub-agent is given. Neither bar carries a label or a mark, and no prose states the dispatch.

- [`source/guide.md`](source/guide.md) draws the flow; [`source/classify.md`](source/classify.md) is the flow the fork fans out.
- [`compiled/`](compiled/guide.bundles/guide.bundle.md) is pf 0.43.0's output: the fork's click is an ordinary link, so the bundle carries `Classify` as a section and the click points at it. The agent reads the fan-out from the fork; pf needs nothing for this form.
