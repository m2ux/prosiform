# Second Review Fix Validation

> Fix pull request [#911](https://github.com/m2ux/prosiform/pull/911) into `i20/e03/main`, cut from `0aebef80899901a689e2463163d38cb71b9ca0f6`; tested head `3d5ffc3a5a7775a340a35d225c6c47bbe06020a0`.

Each finding of the second agent review of [#905](https://github.com/m2ux/prosiform/pull/905), the test holding its fix, and the result. Every named test fails at `0aebef8` and passes at the tested head.

## Findings 1 and 2

A dispatch row took its level from the link's own tags and looked it up in the run's level map, so a picking dispatch whose document default level the run maps no model for failed `--ledger` with `E_UNEXPECTED_INTERNAL_ERROR`, and a picking dispatch always wrote the document default. One mechanism, fixed once: `ledger.shared_level` reads the selection of each bundle the dispatch reaches, each alternative's for a picking dispatch, and the row carries the level and model only where every one shares a level.

| Test | Result |
| --- | --- |
| `src/tests/test_ledger.py::test_a_picking_dispatch_writes_the_level_its_alternatives_share`, cases unmapped default, differing, shared and default | Pass: the row carries `light` where both alternatives state it, none where `alpha` states `light` and `beta` holds the `judgement` default, and the default where neither states one; each alternative's bundle row matches its `on <model>` dispatch line. |
| `src/tests/test_ledger.py::test_a_ledger_leaves_a_run_over_an_unmapped_default_level_unchanged` | Pass: the review's `t1` shape gives the same status, stdout, stderr and bundle bytes with `--ledger` as without, and `-c --ledger` the same status and stderr as `-c`, its stdout the published ledger byte for byte. |
| Corpus fixture `fixtures/ledger/a-picking-dispatch-records-the-level-its-alternatives-share` | Pass at the tested head; at `0aebef8` the run fails with `E_UNEXPECTED_INTERNAL_ERROR` and writes no ledger. |

## Finding 3

`ledger.placements` puts a dispatch's target at its dispatching link: after the last source a link its writer writes before it places, read through `dispatch.links_in`, or after its writer where none does. Copies of one link routed to different targets stand at its slot in dispatch order, a case the cross-family review raised.

| Test | Result |
| --- | --- |
| `src/tests/test_ledger.py::test_sources_stand_where_the_references_naming_them_are_written` | Pass: the review's `t2` tree gives `entry.md`, `a.md`, `w.md`, `b.md`, `c.md`. |
| `src/tests/test_ledger.py::test_copies_of_one_dispatch_routed_apart_keep_their_targets_in_order` | Pass: a section composed under presets routing its dispatch to `x.md` and `y.md` gives `entry.md`, `lib.md`, `x.md`, `y.md`. |

## Finding 4

A brief row's `target` is the dispatch's reference, its section included, as the dispatch row writes it.

| Test | Result |
| --- | --- |
| `src/tests/test_ledger.py::test_a_brief_row_names_the_dispatched_section` | Pass: the review's `t9` tree writes `task.md#work`. |

## Finding 5

`--ledger` beside `-C`, `-v` or `-h` is refused with `E_INVALID_USAGE`, exit 2, as `ledger-contract.md` states. The design's options table and `E_INVALID_USAGE` list state it at [`d7e8924`](https://github.com/m2ux/prosiform/commit/d7e89248c882b6b424ad742063d0ae3e183cc3cc); `pf -h` and the `invocation.md` options table say it, and the product pages pin that revision.

| Test | Result |
| --- | --- |
| `src/tests/test_cli.py::test_a_ledger_beside_no_build_or_named_twice_is_invalid_usage` | Pass: `--ledger` with an entry beside `-v`, `-C`, `-h`, all three, and `-c` with `-v` each exit 2 naming the option, with nothing on stdout and no bundle. |

## Fixtures and Example

No existing fixture or example ledger changes. No corpus ledger fixture holds an unbriefed dispatch written before a further reference, a picking dispatch whose alternatives state their own levels, or a brief dispatched to a section, so each expected ledger already stated the corrected order and rows. One fixture is added, `a-picking-dispatch-records-the-level-its-alternatives-share`, holding both the shared and the differing case.

## Whole-Corpus Sweep

Every corpus fixture whose invocation builds was run with and without `--ledger`, comparing exit status, stderr and every file written beside the ledger: 895 identical. The 12 that differ name no entry and are refused as `--ledger` without one, as designed.

## Make Check

| Check | Result |
| --- | --- |
| `make check` with `PROSIFORM_BUILD` naming the fix worktree's build, at the tested head | Pass: 2318 and 1523 tests, 930 corpus fixtures |
| CI at `3d5ffc3`, the tested head | [Pass](https://github.com/m2ux/prosiform/actions/runs/46431229675/job/141891240195) |

## Cross-Family Review

`codex exec review` against `origin/i20/e03/main`, read-only, raised two findings, both accepted and fixed in `3d5ffc3`: routed copies of one dispatch placed in reverse order, and a writer-link cache evaluated on every dispatch.
