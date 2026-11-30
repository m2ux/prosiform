# Prosiform 0.38.0 Release

User request: synchronize board 18 and release before I02 resumes. I02 F07 is held at its published plan; no implementation or tests started.

**Component:** main:README.md, main:src/pyproject.toml, main:src/uv.lock. Set src/pyproject.toml and src/uv.lock to 0.38.0;0.37.0 is already used and remains intact. Release branch release/v0.38.0 starts at main 58516ef1deba110d1f755fac482b42cddad787a4 in an isolated worktree. Preserve divergent/dirty main checkouts and historical compilers.

## Procedure

1. Refresh board 18 items, PRs, Development links and completed delivery; synchronize only evidence-supported discrepancies.
2. Verify the previous contract/build tags are 0.36.0, review versioning policy and account for every main merge since that release.
3. Run the0.36.0 corpus against the candidate in a separate historical worktree. Before 1.0, observed incompatibility or new behavior advances the minor; The user confirms0.37 is already used; allocate0.38.0.
4. Record the shipped metadata shape in README, validate the complete required checks and deterministic evaluation harness, and open/merge the release PR after current review and CI pass.
5. On the release merge, create the paired annotated contract/v0.38.0 and python/v0.38.0 tags, run the release-tag check before publishing them, and retain the release branch.
6. Install the exact published Python tag, verify package metadata and module bytes, and resume I02 with the released source identity.

## Release Content

- F43: local inline labels and preserved inline execution semantics.
- I20 E01: independent local choice groups, named/repeated entry picks, bounded dispatch choices and metadata-only preset inspection.
- I20 E02: canonical scope-bearing substitution metadata, run-wide configuration, separate trial/document layers, entry ownership and corrected choice relevance/diagnostic ordering.

## Validation Boundaries

The previous corpus establishes compatibility observations. Current corpus and required guards establish the shipped contract; deterministic harness checks establish test apparatus behavior, not fresh model performance. Existing native receipts retain original source attribution. No new model context, fixture-board mutation or deployment occurs during the release.
