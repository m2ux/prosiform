# [F47] Documentation Structure: Change List

> Delivery session of 2026-12-03, pull request [#930](https://github.com/m2ux/prosiform/pull/930).

## Applied

- Folded work, F47 #927: `checks/tests/test_authoring.py` reads the preset-key statement on `docs/writing/frontmatter.md`, its owner, in the linked form the page writes.
- Folded work, F47 #927: `docs/maintaining/diagram-renderer.md` and `docs/maintaining/output-budget.md` take three repointed links and no other change.
- Folded work, F47 #927: `invocation.md` drops "Halt and surface its diagnostic", which `checks/invocation.py` does not require and the guide states.
- Folded work, F47 #927: `make prose` reads `README.md` for design revisions beside the pages under `docs/` and `invocation.md`.

## Held

- Folded work, F47 #927: the dispatch hand-over figure shows an agent handing a sub-agent a bundle's path, which the guide also states. Recommended: keep the figure, since the plan requires it.
- Folded work, F47 #927: the design's output-name and pick-heading sections at the pinned revision differ from the build. Recommended: move the pin when the branch takes `main` in after #916.
- Folded work, F47 #927: `fixtures/README.md` links the design at `c394f23`, outside the pages `make prose` reads. Recommended: leave it, or widen the check in a change of its own.
- Folded work, F47 #927: the classification figure on `docs/writing/operators.md` holds eleven nodes, carried from the old References page, above the nine the writing rules give a figure. Recommended: redraw it in two figures.
- Folded work, F47 #927: the pages hold 50,347 words against 32,160. Recommended: accept, or name the pages to trim.
