# I20 E01 W00 — Named Pick Contract

> Engineering-only delivery · Created 2026-11-29

## Executive Summary

Scrutinise the proposed named local-group selectors and retain their exact source/result controls before admitting the group contract. This task changes the planning-records branch and takes no product pull request.

The source reference is main cbcfd090ae48b4df6e62edd5913aada151c1cd2a, with the existing frozen 0.36.0 controls retained. Ledger/import implementation and native trial runs are outside this unit. Contract admission distinguishes the currently executable build from future implementation obligations. The main README-pinned design at 119c12e2e223cf32d18b71186ba274d8da75c8d2 supplies the admitted base; the separate ledger contract and its delivered evidence retain their bytes for later admission.

## Artifacts

| Artifact | What it holds |
| --- | --- |
| [w00.md](w00.md) | Reserved task scope, declared files and review/check requirements |
| [todos.md](todos.md) | Unit progress |
| [validation.json](validation.json) | Exact public-source, expected-binding, frozen-control and current-compiler checks |
| [review.md](review.md) | Independent review findings, resolutions and review-method evidence |
| [review-01.json](review-01.json) | First completed cross-family review receipt and findings |
| [review-02.json](review-02.json) | Second completed cross-family review receipt and findings |
| [review-03.json](review-03.json) | Cross-family PASS on corrected group and filename wording |
| [Group contract](../2026-11-26-prosiform-preset-architecture/choice-groups-contract.md) | Local choice-group rules admitted after scrutiny |
| [Group matrix](../2026-11-26-prosiform-preset-architecture/choice-groups-matrix.md) | Frozen historical controls and future implementation cases |
| [Specimen scrutiny](../2026-11-26-prosiform-preset-architecture/specimens/named-selectors/README.md) | Public synthetic sources, actual support and admission ruling |

## Links

| Resource | Link |
| --- | --- |
| Epic | https://github.com/m2ux/prosiform/issues/870 |
| Initiative | https://github.com/m2ux/prosiform/issues/867 |

## Scope And Verification

AC1 is evidenced by the completed public specimen scrutiny before contract authoring, independent local component/test and harness/profile axes, all four expected pairings and named/fixed/open request forms. The written contract and matrix define implementation obligations; no future expected file is compiler output. The current 0.37.0 check refuses the mapping. W00 runs no native behavior observation and establishes no release acceptance. Cross-family document review passed after its findings were resolved, as the retained receipts show. The coordinator records the pushed commit and final tracker readback.

## Applied Plan Changes

- Register the new contract and matrix in the parent planning record, adding its README.md to the declared files. This keeps artifact navigation and scrutiny status current without expanding behavior.
- Use the current main README-pinned admitted design as the group contract base. The separate ledger contract, matrix and delivered evidence remain available for their admission row.

- Align the working design's preset filename qualifier with current released public docs and code. This resolves preexisting design/source drift in the touched group-identity contract; it changes no product algorithm or frozen snapshot.
