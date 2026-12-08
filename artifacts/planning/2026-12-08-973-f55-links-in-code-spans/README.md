# F55 Links in Backtick Spans

[Hotfix #973](https://github.com/m2ux/prosiform/issues/973) · [PR #974](https://github.com/m2ux/prosiform/pull/974)

The reviewed Prosiform head is [`196a6c6d2eb0`](https://github.com/m2ux/prosiform/commit/196a6c6d2eb02661197d498105abdb76e156dd88).

## Prosiform checks

`make -j3 check` passed with the locked environment and the hotfix's console entry point. It passed 2,408 build tests, 1,717 harness tests, and all 1,022 corpus fixtures. The installed-wheel smoke check, lint, formatting, type checking, documentation, and conformance checks passed.

- [Review command fixture](https://github.com/m2ux/prosiform/blob/196a6c6d2eb02661197d498105abdb76e156dd88/fixtures/traversal/a-link-in-a-code-example/expected/guide.bundle.md) shows both definitions bundled, the command destinations rewritten, and a fenced example carried literally.
- [Reference-style fixture](https://github.com/m2ux/prosiform/blob/196a6c6d2eb02661197d498105abdb76e156dd88/fixtures/literal-bracket/brackets-in-examples-stay-as-written/expected/guide.bundle.md) shows a multiline command span and a quoted command with a link title continued on a second line.
- [Missing heading fixture](https://github.com/m2ux/prosiform/blob/196a6c6d2eb02661197d498105abdb76e156dd88/fixtures/reference/a-reference-naming-no-heading-of-a-declaring-document/manifest.toml) requires the normal missing-target diagnostic from a link in a code span.

## Review fixes

- **Heading fragments.** A link to the original heading fragment resolves. The published heading renders the Markdown link and the rewritten reference uses the fragment of its displayed text. The review command fixture also covers a literal code span inside a link label.
- **Multiline delimiters.** The reference-style fixture checks that single and double backticks in a published title remain part of the title within the original inline span.
- **HTML attributes.** The review command fixture includes a genuine command link adjacent to an HTML attribute containing link-shaped text. Only the command link supplies a destination.

## Follow-up review

Five review passes found and resolved regressions in heading publication and the order of inline scanning. The final pass replayed 49 focused compiler cases on the final code and found no unresolved issues.

- The [review command fixture](https://github.com/m2ux/prosiform/blob/196a6c6d2eb02661197d498105abdb76e156dd88/fixtures/traversal/a-link-in-a-code-example/expected/guide.bundle.md) covers padded spans, literal emphasis and hashes, a multiline link label, and a backtick in an HTML attribute beside a genuine command link.
- The [resource fixture](https://github.com/m2ux/prosiform/blob/196a6c6d2eb02661197d498105abdb76e156dd88/fixtures/traversal/resources-are-not-dependencies/expected/guide.bundle.md) covers an image caption with a code-span link inside an HTML anchor. The caption's link resolves through its own inline context.

## Classifier fixture workflow

The hotfix was checked with the classifier's Codex fixture workflow at `c432c62d1394`. Its review bundle contains the Classifier Folder section and the Finding Roster template. The review command uses both bundle fragments.

```markdown
`cd '[<classifier folder>](#classifier-folder)' && python3 scripts/review.py --roster '[<roster>](#template-1)'`
```

The classifier's `test_compiled_review_amend_confirm_commands_from_fresh_bundle_directory` passed with the hotfix's `pf`. It resolves the command placeholders and runs review, amend, and confirm from their bundle folders against local fixture data and mocked GitHub metadata.

The workflow also emitted its dispatch-depth warning for the downstream classification branch.
