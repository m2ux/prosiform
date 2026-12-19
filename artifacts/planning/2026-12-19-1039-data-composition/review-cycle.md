# E02 bounded review cycle

The review covered [PR #1039](https://github.com/m2ux/prosiform/pull/1039) against `i23/main` at `0c6d38ee305664626285a01bd98dba5e58ee0cc5`.

## Pass 1

Reviewed [783610d](https://github.com/m2ux/prosiform/commit/783610dfc65cb494177c7ec107278627585a1b3c). Independent reviews examined source selection and routing, bundle construction, and candidate validation. [590869a](https://github.com/m2ux/prosiform/commit/590869adaf9ce28037689311c483bce9be46ea43) addressed the following findings.

| Finding | Verification |
| --- | --- |
| Grouped preamble data links escaped the authored link count. | A two-occurrence bundle refuses `links=1` and succeeds at `links=2`. |
| Structured selections escaped the dependency depth limit. | Tests place a data link in a section reached by both short and long Markdown routes and verify the exact depth boundary. |
| Replaced headings could hide a missing selected link. | Builds and check mode refuse the missing destination for a selected heading. A partial selection leaves an unselected title outside the bundle. |
| Local data substitutions did not make their choice group relevant. | Bare entry prompts, explicit picks resolve the typed value, and picking dispatch builds both variants. |
| An overlap within one paragraph reported both uses at its opening line. | Both authored line and column positions appear in diagnostics for either occurrence order, including same-line Unicode text. |
| The candidate audit accepted swapped complete reusable literals under the wrong headings. | A candidate with swapped records and fence text fails destination integrity. |

## Pass 2

Reviewed [590869a](https://github.com/m2ux/prosiform/commit/590869adaf9ce28037689311c483bce9be46ea43). The source review and independent replays identified further selection-context gaps. [987f748](https://github.com/m2ux/prosiform/commit/987f748ac76c571fa72c65ef400c25530e7a62b4) addressed the following findings.

| Finding | Verification |
| --- | --- |
| A default or fixed preset could shadow the file swaps of a group that still prompted for a choice. | A governed exact key resolves without a pick. An exact alternative that changes the result still prompts, accepts picks, and supplies dispatch variants. |
| Copied headings and lifted brief headings could hide missing Markdown or structured targets. | Build and check replays refuse missing targets and accept available data under the copy's selected preset. |
| A shorter route to an unrelated section could appear in a data failure and shorten downstream dependency chains. | Ordinary and copied sections report the selecting route for missing keys and depth refusals. The transitive case refuses three hops and succeeds at four. |

## Pass 3

Reviewed [987f748](https://github.com/m2ux/prosiform/commit/987f748ac76c571fa72c65ef400c25530e7a62b4). The independent replays confirmed the pass 2 fixes and found further variants. [d862a9f](https://github.com/m2ux/prosiform/commit/d862a9f4d1fdeb1fbe4c3c77ef6c4433793eb6e8) addressed the following findings.

| Finding | Verification |
| --- | --- |
| A grouped preamble title matching its filename could hide a data reference. | A missing target is refused even when the empty preamble is pruned. The valid control retains the selected literal and the expected pruned layout. |
| A shallow ungrouped section could shorten a dependency in a preamble selected only through a longer grouped route. | The mixed case refuses `depth=2` with the grouping chain and succeeds at `depth=3`. |
| A missing Markdown target in a deep ordinary or copied section could report the chain for a different section. | Both cases report the route that actually selected the section. |

## Pass 4

Reviewed [d862a9f](https://github.com/m2ux/prosiform/commit/d862a9f4d1fdeb1fbe4c3c77ef6c4433793eb6e8). Both independent reviewers reproduced the corrected routes and found no further source defect. The full corpus found an older expected chain that skipped the appendix containing the broken link. [6ee0dfd](https://github.com/m2ux/prosiform/commit/6ee0dfd0eedca0f7c30ed02ddc43208b5bcfabcb) updates the fixture to assert the complete authored route through that appendix.

## Pass 5

Reviewed [6ee0dfd](https://github.com/m2ux/prosiform/commit/6ee0dfd0eedca0f7c30ed02ddc43208b5bcfabcb). Both independent reviewers verified the corrected route and the unselected sibling control. The complete local check suite passed 2,669 product tests, 1,734 harness tests, and 1,049 corpus fixtures. All four acceptance replays passed in normal build and check mode. See the [GitHub Checks run](https://github.com/m2ux/prosiform/actions/runs/50483664816) for the same commit.
