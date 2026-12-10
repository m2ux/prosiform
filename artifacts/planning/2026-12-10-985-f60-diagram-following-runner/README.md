# Diagram-Following Runner: Admit Only the Sub-Agent Runs a Harness Records

[Issue #985](https://github.com/m2ux/prosiform/issues/985) · [PR #991](https://github.com/m2ux/prosiform/pull/991)

The reviewed Prosiform head is [`aeb6013c2914`](https://github.com/m2ux/prosiform/commit/aeb6013c291445ea2a4b3b6c3aef8933c45a482a), against `main` at [`5c97cfaff980`](https://github.com/m2ux/prosiform/commit/5c97cfaff980019c413959e4cc3118869c630dec).

## Prosiform checks

- The eval harness tests (939), the build tests (2376), the check tests, lint, formatting and type checking over `src/prosiform`, `src/tests`, `checks` and `evals` passed at the head.
- The pull request's CI `Checks` job passed at the head.
- [`agent-review.json`](agent-review.json) records the review pass and its result.

## Review fixes

One review pass, by a fresh reviewer given the diff alone, found nothing to fix.

## Arising issues

- The stub agent prints a deeper sub-agent's `Bash` calls under its parent's `Agent` call, which the Claude CLI does not. No runner test exercises it on `claude` once `deep-hop-runs` is left out, so it is noted, not filed.
