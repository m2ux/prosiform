# Specimen: Fork Bar Linking Parallel Semantics (#976)

The diagram carries the whole flow. The fork bar carries no label and links [`parallel.md`](source/parallel.md), which states what a fork means and nothing else. Each branch after the fork is an ordinary `⇉` dispatch, the join bar is bare, and the edge into the fork names what each branch is given.

- [`source/guide.md`](source/guide.md) draws the flow; [`source/parallel.md`](source/parallel.md) states the fork's semantics; [`source/classify.md`](source/classify.md) is the dispatched flow.
- [`compiled/`](compiled/guide.bundles/guide.bundle.md) is pf 0.43.0's output: the fork's click points at the `Parallel` section the bundle carries, and the dispatch's click at [`classify.bundle.md`](compiled/guide.bundles/classify.bundle.md). pf needs nothing for this form.
