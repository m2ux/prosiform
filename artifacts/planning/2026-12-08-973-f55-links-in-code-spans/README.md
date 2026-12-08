# F55 Links in Backtick Spans

[Hotfix #973](https://github.com/m2ux/prosiform/issues/973) · [Draft PR #974](https://github.com/m2ux/prosiform/pull/974)

The tested Prosiform head is [`6293acb9384b`](https://github.com/m2ux/prosiform/commit/6293acb9384b7318710609f43493eafa762c57d3).

## Prosiform checks

`make -j3 check` passed with the locked environment and the hotfix's console entry point. It passed 2,408 build tests, 1,717 harness tests, and all 1,022 corpus fixtures. The installed-wheel smoke check, lint, formatting, type checking, documentation, and conformance checks passed.

- [Review command fixture](https://github.com/m2ux/prosiform/blob/6293acb9384b7318710609f43493eafa762c57d3/fixtures/traversal/a-link-in-a-code-example/expected/guide.bundle.md) shows both command definitions included, the two destinations rewritten, and a fenced example carried literally.
- [Reference-style fixture](https://github.com/m2ux/prosiform/blob/6293acb9384b7318710609f43493eafa762c57d3/fixtures/literal-bracket/brackets-in-examples-stay-as-written/expected/guide.bundle.md) shows an inline link whose title contains backticks safely enclosed in a longer span.
- [Missing heading fixture](https://github.com/m2ux/prosiform/blob/6293acb9384b7318710609f43493eafa762c57d3/fixtures/reference/a-reference-naming-no-heading-of-a-declaring-document/manifest.toml) requires the normal missing-target diagnostic from a link in a code span.

## Classifier fixture workflow

The hotfix compiled the classifier's Codex fixture workflow at `ee7ab93a592e`. Its review bundle contains the Classifier Folder section and the Finding Roster template. The published review command is:

```markdown
`cd '[<classifier folder>](#classifier-folder)' && python3 scripts/review.py --roster '[<roster>](#template-1)'`
```

The classifier's `test_compiled_review_amend_confirm_commands_from_fresh_bundle_directory` passed with the hotfix's `pf`. It resolves the command placeholders and runs review, amend, and confirm from their bundle folders against local fixture data and mocked GitHub metadata.

The workflow also emitted its dispatch-depth warning for the downstream classification branch.
