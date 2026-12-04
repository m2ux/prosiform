# [F47] Acceptance verification

Verified on 2026-12-04 at [PR #930 revision 6e87b30ef](https://github.com/m2ux/prosiform/tree/6e87b30ef672b835930a5092c093f164ed27f98d). The [initial verification](verification.md) records the preceding checks and the [walk](walk.md) supplies the three-file specimen.

| Criterion | Instrument and observed result |
| --- | --- |
| AC6 | `make prose` verifies that owned documents link to the revision pinned in `README.md`. The fixture README uses that revision. The regression test rejects an older design link in a fixture README outside `docs/`. |
| AC8 | Each of the fourteen textual markers below occurs once, on its owner. The guide is the fifteenth rule in the owner table and is verified under [Guide search](#guide-search). |
| AC12 | `make check` exited `0` with `PROSIFORM_BUILD` set to `uv run --project <checkout>/src --frozen pf`. It passed 2,318 build tests, 1,569 checks tests and 944 corpus fixtures. Every reference in 479 documents resolved. |
| AC14 | The current guide's rule sentences are absent from the 27 pages under `docs/` and `invocation.md`. The Dispatch figure shows the two bundles the run prepares and their separate contexts. |

The recorded walk's three files still produce the entry bundle and the dispatched bundle at this revision. Their published link names `survey.bundle.md`.

## Owner markers

Search each marker with `git grep -n -F` at the reviewed revision across `docs/` and `invocation.md`. Headings and links lead readers to the owning rules. Examples show the specimen's output.

| Rule | Owning page | Marker |
| --- | --- | --- |
| Operator marks and combinations | [docs/writing/operators.md](https://github.com/m2ux/prosiform/blob/6e87b30ef672b835930a5092c093f164ed27f98d/docs/writing/operators.md), line 35 | `Two marks stand with no blank between them` |
| Published links for deferral, dispatch and sets | [docs/writing/operators.md](https://github.com/m2ux/prosiform/blob/6e87b30ef672b835930a5092c093f164ed27f98d/docs/writing/operators.md), line 120 | `A published link carries its text without the marks` |
| Link-title preset grammar | [docs/writing/presets.md](https://github.com/m2ux/prosiform/blob/6e87b30ef672b835930a5092c093f164ed27f98d/docs/writing/presets.md), line 80 | `Split the title on literal commas` |
| Frontmatter field grammar | [docs/writing/frontmatter.md](https://github.com/m2ux/prosiform/blob/6e87b30ef672b835930a5092c093f164ed27f98d/docs/writing/frontmatter.md), line 27 | `and its value is a mapping of that preset's fields` |
| Choice groups, pick tokens and picks | [docs/writing/choices.md](https://github.com/m2ux/prosiform/blob/6e87b30ef672b835930a5092c093f164ed27f98d/docs/writing/choices.md), line 95 | `Each relevant choice group takes exactly one member` |
| Substitution lookup, scope and warnings | [docs/writing/substitution.md](https://github.com/m2ux/prosiform/blob/6e87b30ef672b835930a5092c093f164ed27f98d/docs/writing/substitution.md), line 89 | `The Section Key Before the Document Key, and Trial Pairs First` |
| Link resolution and declaration | [docs/writing/sources.md](https://github.com/m2ux/prosiform/blob/6e87b30ef672b835930a5092c093f164ed27f98d/docs/writing/sources.md), line 26 | `A link resolves from the directory of the file that wrote it` |
| Options, budgets and exit statuses | [invocation.md](https://github.com/m2ux/prosiform/blob/6e87b30ef672b835930a5092c093f164ed27f98d/invocation.md), line 80 | `Every budget holds per bundle` |
| Diagnostic codes and exit statuses | [docs/running/diagnostics.md](https://github.com/m2ux/prosiform/blob/6e87b30ef672b835930a5092c093f164ed27f98d/docs/running/diagnostics.md), line 34 | `a diagnostic without one reports a defect the contract does not define` |
| Bundle opening | [docs/running/bundles.md](https://github.com/m2ux/prosiform/blob/6e87b30ef672b835930a5092c093f164ed27f98d/docs/running/bundles.md), line 42 | `Every bundle opens on the H1 heading` |
| Publication and swap | [docs/running/bundles.md](https://github.com/m2ux/prosiform/blob/6e87b30ef672b835930a5092c093f164ed27f98d/docs/running/bundles.md), line 90 | `It writes the whole set into a fresh folder` |
| Ledger and verification | [docs/running/ledger.md](https://github.com/m2ux/prosiform/blob/6e87b30ef672b835930a5092c093f164ed27f98d/docs/running/ledger.md), line 91 | `The ledger is projected from the run's own records` |
| Group placement | [docs/writing/hierarchy.md](https://github.com/m2ux/prosiform/blob/6e87b30ef672b835930a5092c093f164ed27f98d/docs/writing/hierarchy.md), line 69 | `A merged group stands inside the division of the document whose link placed its first member` |
| Validation invariants | [docs/internals/validation.md](https://github.com/m2ux/prosiform/blob/6e87b30ef672b835930a5092c093f164ed27f98d/docs/internals/validation.md), line 24 | `each selected region appears exactly once` |

## Guide search

The build's bare `pf` command supplies the guide. A normalized text search checked 22 rule sentences and the 77 phrases in the [initial search](guide-search.md) against the Markdown and its rendered text. The sole phrase match was “quoted as one argument” in the glossary's link-entry definition, which describes the command-line argument. Review of the Dispatch, Concepts and Getting Started figures found author examples and bundle output descriptions.
