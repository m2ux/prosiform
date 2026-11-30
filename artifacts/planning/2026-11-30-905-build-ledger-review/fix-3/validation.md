# Re-Review Fix Validation

> Fix pull request [#912](https://github.com/m2ux/prosiform/pull/912) into `i20/e03/main`, cut from `afc862faa5956f82fa18c719231cfd9cd9becdd6`; tested head `b3f5c8fd5925d7dfc2e1664810f6cfce34daad44`.

This record covers the fix for N1, the nonblocking defect in the ledger's source order that the re-review of [#911](https://github.com/m2ux/prosiform/pull/911) found. It lists the fixtures that hold the fix and the results.

## N1

The build inserted a dispatch's target right after the source that wrote the link. A dispatch written by a source the entry references therefore stood ahead of a later reference in the entry itself.

The order now follows the Order clause of the design at [`d7e8924`](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#build-ledger) directly. `ledger.ordered_sources` places the entry first. It then reads each placed source in turn: the source's links in source order, across every bundle that carries the source. Each link's targets stand at the first link naming them.

What a link places:

- **A dispatching link** places the targets its bundle dispatches to.
- **A deferring link** places nothing.
- **Any other link** places the source `closure.inside` resolves it to, where the bundle carries that source. Resolution uses the mapping of the link's region, as `cli.Bundled.mapping` builds it.

`written_links` reads the regions each bundle carries of a source. It skips preambles, which are context only. It also reads the headings the bundle replaces with generated structure, which `replaced_headings` finds:

- a title the file heading or a member heading absorbs
- a composed copy's opening heading

A source no link places follows in the order its bundles carry it. If a written link and its record ever part, the order changes but the run never fails. This replaces the earlier `list.index` lookup, as the re-review asked.

| Tree | Order |
| --- | --- |
| `u3` | `entry.md`, `r.md`, `q.md`, `d.md`, `z.md` |
| `u1` | `entry.md`, `lib.md`, `real.md`, `boss.md`, `q.md`, `x.md`, `t.md`, `work.md`, `y.md`, `deep.md`, `z.md`, `helper.md` |
| `u4` | `entry.md`, `inc.md`, `alpha.md`, `beta.md`, `gamma.md` |
| `t2` | `entry.md`, `a.md`, `w.md`, `b.md`, `c.md` |
| `t9` | `entry.md`, `task.md` |

| Fixture | At `afc862f` | At the tested head |
| --- | --- | --- |
| `fixtures/ledger/a-dispatch-a-referenced-source-writes-follows-the-entry-s-own` (`u3`) | Fail | Pass |
| `fixtures/ledger/sources-stand-in-the-order-the-run-reads-each-placed-source` (`u1`) | Fail | Pass |

The ordering cases are corpus fixtures, not build tests. `AGENTS.md` assigns any case a source tree and an invocation can state to the corpus.

## Fixtures and Example

One existing expected ledger changes, in `fixtures/ledger/links-from-two-sources-to-one-bundle-are-two-rows`. Its entry names `guide.md#steps` before it dispatches `task.md`, so the Order clause places `guide.md` first. The expected ledger listed `task.md` first.

No other fixture's expected ledger changes, and neither does the example's.

## Cross-Family Review

`codex exec review` ran against `origin/i20/e03/main`, read-only, after each round of fixes. Every finding was accepted and fixed. A fixture holds each fix and fails before it. The eighth pass, at the tested head, found no actionable defect.

| Finding | Fix | Fixture |
| --- | --- | --- |
| An entry declaring only frontmatter was recorded as `content` | A source is `content` only where some bundle carries lines of it | `a-source-carrying-no-lines-is-metadata` |
| The ordering cases were held only by a build test | Moved to the corpus | The two N1 fixtures |
| Traversal deduplicated a link under a shared section title and lost its origin | Each written link is resolved as its bundle resolved it, with no reliance on what traversal kept | `a-source-two-sources-name-stands-at-the-first-reading` |
| A deferral placed a target that another reference carried | A withholding link places only through its dispatch | `a-deferral-places-no-source` |
| Composed copies routing one link differently kept only the first route | Each copy's resolution counts, in the order the bundle carries the copies | `composed-copies-place-what-each-routes-a-link-to` |
| A preamble's links placed sources | Preambles are not read for placing links | `a-preamble-link-places-no-source` |
| A link in an absorbed title was never read | The absorbed title is read | `a-link-in-an-absorbed-title-places-its-source-first` |
| A title the selection did not include was read; a title after a lead paragraph was missed; a composed copy's opening heading was missed | The title is read only where a generated heading answers its fragment, and it is located through `bundle.document_title`; a composed copy's opening heading is read too | `an-unselected-title-places-no-source`, `a-title-after-a-lead-places-its-source-first`, `a-composed-opening-heading-places-its-source-first` |
| A grouped member's absorbed title was missed; a copy's opening heading went unread when a normal inclusion carried the same heading | Member-overview headings count as title holders; each copy is checked against its own ranges | `a-link-in-a-member-s-absorbed-title-places-its-source-first`, `a-composed-copy-s-opening-heading-routes-beside-the-carried-one` |

## Whole-Corpus Sweep

Every corpus fixture whose invocation builds was run with and without `--ledger`. The sweep compared exit status, stderr and every file written beside the ledger:

- 895 fixtures gave identical results.
- 12 differ. None of them names an entry, so `--ledger` is refused for them, as designed.

## Make Check

| Check | Result |
| --- | --- |
| `make check`, with `PROSIFORM_BUILD` naming the fix worktree's build, at the tested head | Pass: 2318 and 1549 tests; 943 corpus fixtures |
| CI at the tested head | [Pass](https://github.com/m2ux/prosiform/actions/runs/46456274999/job/141980027126) |
