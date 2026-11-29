# Local Choice Groups

Two independent selections belong to one document: a component and a test, or a harness and a profile. Each relevant group needs one member. Ordinary presets remain additive; a recorded-data stub belongs to the entry alone.

## Component And Test

[entry.md](entry.md) dispatches all four alpha/beta × small/large combinations of [Check Component](worker.md). Its alpha test dispatch leaves only the test group open. Each worker answers complete with the selected component and test names. The grouped preset controls layout independently of either choice.

From this repository's root:

```bash
cd example/local-choice-groups
pf entry.md
pf '[Check](worker.md "alpha, small, grouped")'
pf '[Check](worker.md "?, grouped")' --pick beta --pick large
pf '[Check](worker.md "alpha, ?test, grouped")' --pick large
```

The bare request opens both relevant groups. Named ?component and ?test requests identify those groups explicitly. One complete alternative name answers each requested group; the order of the two picks is immaterial. Choosing alpha and beta together fails, as does choosing alpha without a test.

## Recorded Data

The entry's recorded stub redirects the component slot to [recorded data](recorded-data.md) in every dispatched bundle. The worker declares choices and ordinary routing; the entry owns trial material.

```bash
cd example/local-choice-groups
pf '[Checks](entry.md "recorded")'
```

The run reports W_SUBST_USED when it uses the stub. Its child bundles retain the selected component/test preset names, while the component definition contains the recorded data. The stub is not a third choice group.

## Harness And Profile

[harness-profiles/entry.md](harness-profiles/entry.md) dispatches Codex/Claude × fixture/production pairings. Every pairing is independent. The example contains synthetic instructions, not an agent launcher or production configuration.

```bash
cd example/local-choice-groups/harness-profiles
pf entry.md
pf '[Run](workflow.md "?harness, ?profile")' --pick claude --pick production
pf '[Run](workflow.md "codex, ?profile")' --pick fixture
```

[workflow.md](harness-profiles/workflow.md) declares explicit routing pairs: codex selects [harness-codex.md](harness-profiles/harness-codex.md), claude selects [harness-claude.md](harness-profiles/harness-claude.md), fixture selects [profiles/fixture.md](harness-profiles/profiles/fixture.md), and production selects [profiles/production.md](harness-profiles/profiles/production.md). Each substitution is local to links written by workflow.md. A group name loads nothing and inspects no SKILL.md. A linked document's own presets remain local to it; run-scoped profile transport is a separate capability.

## Dispatch And Deferral

An entry can answer multiple open groups with repeatable --pick. A picking dispatch can leave one group open: the compiled parent shows that group's choice lines and one child link per alternative, with fixed selections retained. Both entries demonstrate this beside fixed pairings. A dispatch leaving two groups open is refused; it produces no Cartesian dispatch set.

The Contract briefs are declared by default and contain no open-group-dependent reference. The parent receives each brief around its dispatch links; each child receives its complete selected definitions. Operational instructions remain authored Markdown.

The Later Entry links defer both groups. Their compiled links preserve the selectors for a later invocation from the bundle's folder.

## Executable Evidence

[public-choice-examples](../../fixtures/public-choice-examples/) holds exact copies of these declaring source files, invocation manifests, and expected bundles for every pairing, entry form, recorded run and refusal control. The authoring check verifies source-byte correspondence. The corpus runner owns behavior checks. These deterministic builds establish routing and bundle contents; native agent performance belongs to the later observation task.
