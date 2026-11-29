# Product Baseline

## Source And Result

Current origin/main and the prepared i20/e01/main base are cbcfd090ae48b4df6e62edd5913aada151c1cd2a, pf 0.37.0. The preexisting epic base at 8cedda4cc06b0486168addc05f057161192a22a6 fast-forwarded to that released source. The user main checkout and its unrelated untracked file are preserved.

The complete make check target passed against the isolated source build: 2,114 source tests, 1,266 check-harness tests and 711/711 corpus fixtures, plus locked dependencies, lint, format, types, reachability, installed-entry smoke, layout, tables, online links, vocabulary, invocation, conformance, independence and release checks. The build has no release tag at this source head.

Baseline conformance reports 74 existing uncovered clauses and the baseline's residual unobserved claims. A passing baseline check is not a claim that those gaps are closed. Later units must observe their own changed clauses and report their own source-bound results.

## Reproduction

Use the locked development environment and set PROSIFORM_BUILD to the tested checkout's uv run --project src --frozen pf command before make check. Every task uses its own editable environment, not an environment pointing at this base checkout. No native behavioral session ran for this baseline.
