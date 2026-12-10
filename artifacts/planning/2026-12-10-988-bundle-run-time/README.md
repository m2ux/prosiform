# Bundle Run Time

[Issue #988](https://github.com/m2ux/prosiform/issues/988) · [PR #990](https://github.com/m2ux/prosiform/pull/990) · [Hot-fix #989](https://github.com/m2ux/prosiform/issues/989)

The reviewed Prosiform head is [`1fcd162f5a78`](https://github.com/m2ux/prosiform/commit/1fcd162f5a78c4087a6bfc5d71c9c0449509c1e9), against `main` at [`a61c115222ad`](https://github.com/m2ux/prosiform/commit/a61c115222adcf053927f8fb3ac11355efec0228).

## Prosiform checks

The build tests (2376), every corpus fixture (992), lint, formatting and type checking over `src/prosiform`, `src/tests`, `checks` and `evals` passed with the branch's `pf`.

- A workflow of about 115 KB that dispatches 31 bundles produces bundles and a ledger byte-identical to v0.44.0's, in 7.8 s of CPU against 10.3 s.
- [`agent-review.json`](agent-review.json) records five review passes and the findings each fixed.

## Review fixes

Five review passes, each by a fresh reviewer given the diff alone.

- **Indexed parses everywhere.** Candidate validation's reparse of each emitted bundle took the full-scan region path. `profile.parse` returns a `SourceTokens`, so every parse carries the index.
- **One parse type.** Once every parse was indexed, the plain-list fallbacks in `source.index`, `regions`, `section` and `uses` had no caller. Those readers take `SourceTokens`, and callers holding a whole document are typed so; a slice of a parse reaches only `within` and `inlines`.
- **Parse docstring.** It names `SourceTokens` as what a parse returns and leaves the read-only token rule to that class's own docstring.

## Arising issues

- [#989](https://github.com/m2ux/prosiform/issues/989): traversal repeated across a run's bundles and entry-choice trial graphs, the larger remaining cost.
