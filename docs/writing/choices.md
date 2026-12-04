# Choices

Presets that exclude one another, and how one of them is chosen.

## Why

A piece of work is an epic or a task, never both. Selected [**presets**](../glossary.md#sources) add up, so an ordinary one cannot say so. An [**alternative**](../glossary.md#sources) is a preset of a set from which exactly one member applies.

## Example

`work-kind.md` declares three alternatives, each routing its one link to a different body:

```markdown
---
prosiform:
  initiative:
    choice: States a goal and lists its epics.
    subst: {pairs: [{body.md: initiative-body.md}]}
  epic:
    choice: Lists its tasks in a Work Breakdown table.
    subst: {pairs: [{body.md: epic-body.md}]}
  task:
    choice: One pull request's worth of work.
    subst: {pairs: [{body.md: task-body.md}]}
---
# Work Kind

Populate [the body](body.md).
```

A guide names one alternative in its link's title:

```markdown
## Plan

Populate [the body](work-kind.md "epic").
```

The bundle carries the epic's body alone:

```markdown
# Guide

## Plan

Populate [the body](#work-kind "epic").

# Work Kind

Populate [the body](#epic-body).

# Epic Body

An epic lists its tasks.
```

*Output of `pf` on that guide, beneath the bundle's opening. The sources are those of [no-pick-of-an-alternative-fails](../../fixtures/inclusion/no-pick-of-an-alternative-fails), whose guide names no alternative and is refused.*

## The basics

- **A preset holding `choice` is an alternative.**
  Its [**choice line**](../glossary.md#sources) states when to choose it ([Frontmatter](frontmatter.md#choice)).
- **Alternatives form a choice group.**
  A [**local choice group**](../glossary.md#sources) is a set of alternatives one document declares, of which one member applies. Those whose `choice` is a plain string form the document's unnamed choice group.
- **A link's title selects an alternative by name.**
  It does so as it selects any preset ([Presets](presets.md#title-grammar)). A title may name one alternative of each choice group beside any number of ordinary presets, as `"epic, checks"` does.
- **Each choice group that matters takes exactly one member.**
  None is refused, and so are two.
- **A choice may be left open.**
  A [**pick token**](../glossary.md#references), `?`, in a link's title does so. A run of the published link takes the answer, its [**pick**](../glossary.md#sources), as `--pick`.
- **`default` is never an alternative.**
  It is in force wherever its document is bundled.

## In depth

### Choice groups

A document may declare several choice groups, each named by the `group` its alternatives' `choice` mappings state:

```yaml
prosiform:
  Codex:
    choice: {group: Harness, states: Run Codex.}
    subst: {pairs: [{harness.md: codex.md}]}
  Fixture:
    choice: {group: Profile, states: Use fixtures.}
    subst: {pairs: [{profile.md: fixture.md}]}
  Claude:
    choice: {group: ' harness ', states: Run Claude.}
    subst: {pairs: [{harness.md: claude.md}]}
  Production:
    choice: {group: profile, states: Use production.}
    subst: {pairs: [{profile.md: production.md}]}
```

*The `workflow.md` of [a-dispatch-leaves-one-group-to-the-pick](../../fixtures/choice-groups/a-dispatch-leaves-one-group-to-the-pick). `Harness` and `' harness '` name one choice group.*

- The `group` inside `choice` names a choice group. The preset's own `group` field names a [**layout group**](../glossary.md#selection-and-arrangement), and neither reads the other.
- A choice group belongs to one document. Its name selects no source and no preset of another document, and two documents declaring one name declare two choice groups, each counted on its own.
- A choice group's name grants no reach and loads nothing. An alternative does what its own fields state, and its `subst` pairs keep the substitution scope its preset declares.
- The run trims the whitespace around a name and compares the complete name with Unicode case folding. Whitespace and punctuation inside it are kept.
- A name is one nonblank line of printable characters. Slashes, backslashes, colons and hashes are literal. Commas, question marks, control characters and the operator marks `↳`, `⇉`, `⫽` and `¬` are reserved.
- The unnamed choice group has no name to write: one declared as `unnamed` is an ordinary named one.

A choice group is counted where it is relevant:

- It is relevant where one of its alternatives routes a link the selected content writes, through a [**routing pair**](../glossary.md#sources) ([Substitution](substitution.md#lookup-order)), or changes the bundle's layout by a `group` pair.
- A link to a section no alternative routes or places bundles under `default` alone.
- Layout alone is not relevant to a composed copy: a `group` pair places no section a [**composition directive**](../glossary.md#references) composes ([Composition](composition.md#presets-and-substitution)).
- A choice group of the run's entry holding an alternative with run [substitution scope](substitution.md#scope) always needs one member. That holds where no link uses its pairs, and where its `pairs` list is empty.

One member is counted for each choice group:

- The run counts over the union of the references carrying a document into one bundle. Two links choosing different alternatives of one choice group are refused.
- A section a directive composes, a [brief](briefs.md) and a dispatched bundle each count their own choice groups.
- Several selected members of one choice group fail, even where it is not relevant.
- One diagnostic lists each choice group missing a member or holding several, in declared order, with each alternative and its choice line.

### The pick token

- `?group` requests one choice group by its complete name, compared as choice group names are: `?HARNESS` requests `harness`, and `?har` names another. No blank follows the `?`, so `? harness` is malformed.
- A bare `?` opens each relevant choice group no alternative in the title fixes, the unnamed one among them.
- Repeated requests count once, and a bare request beside a named one opens what either opens.
- A request stands beside fixed alternatives: `"codex, ?profile"` fixes the harness and opens the profile.

A pick token is accepted where a later reader can answer it:

| Link | A pick token in its title |
| --- | --- |
| A `¬` [**deferral**](../glossary.md#references), and a `¬↳` deferred directive | Accepted, and kept in the published link. |
| A `⇉` dispatch | Accepted for one choice group ([A picking dispatch](#a-picking-dispatch)). |
| The run's entry, written as a link | Accepted, and answered by `--pick`. |
| An ordinary link, and a `↳` directive | Refused. |
| A `⫽` dispatch-set member | Refused: the run bundles every member. |

```mermaid
flowchart TD
  Group["a relevant choice group<br/>of a link's target"] --> Named{"does the title name<br/>one of its alternatives?"}
  Named -- yes --> Fixed["fixed: that alternative<br/>is in force"]
  Named -- no --> Token{"does the title carry<br/>a pick token for it?"}
  Token -- no --> Refused["refused: no member<br/>is in force"]
  Token -- "yes, on a deferral or the run's entry" --> Pick["answered by --pick<br/>when the link is run"]
  Token -- "yes, on a ⇉ dispatch" --> Each["the target is bundled once<br/>for each alternative"]
```

*Figure 1. Fixed by the Title, Answered by a Pick, or Bundled for Each Member.*

A diagram link's tooltip carries pick tokens under the same rules ([Diagram Links](diagram-links.md#operators-and-titles)).

A faulty request is refused, as [What is refused](#what-is-refused) lists. The diagnostic names the choice group and its alternatives or its fixed member.

Requests are checked where they are written:

- A deferral's published title keeps the fixed alternatives, the ordinary names and every request as written. The run's names follow them ([Presets](presets.md#what-a-deferral-carries)).
- A deferral's requests are checked when it is published, against what the later run's entry selects: the deferred target, its fragment, the names its author wrote and the names the title carries. This run's [**stub**](../glossary.md#sources) pairs take no part, and the content the deferral withholds is not read.
- A dispatch's requests are checked under this run's substitution mapping.

### Picks at the entry

`--pick ALTERNATIVE` answers a pick token in the entry's title. Here a bundle's deferral carrying a bare `?` is run from the bundle's folder:

```text
$ cd fixtures/deferral/the-pick-token-command-lists-the-kind-routers-alternatives/source
$ pf modes/plan.md
$ cd modes_plan.bundles/modes
$ pf '[Populate the body](../../work-kind.md#populate-body "?")'
E_ALTERNATIVE_UNRESOLVED: missing alternative for choice group (initiative: States a goal and lists its epics.; epic: Lists its tasks in a Work Breakdown table.; task: One pull request's worth of work.)
  reference: ../../work-kind.md#populate-body
  resolved: ../../work-kind.md
  source: ../../work-kind.md
  chain: ../../work-kind.md#populate-body
  remedy: Select one alternative for choice group (initiative: States a goal and lists its epics.; epic: Lists its tasks in a Work Breakdown table.; task: One pull request's worth of work.) with one --pick.
$ pf '[Populate the body](../../work-kind.md#populate-body "?")' --pick epic
```

*A run of the sources of [the-pick-token-command-lists-the-kind-routers-alternatives](../../fixtures/deferral/the-pick-token-command-lists-the-kind-routers-alternatives). The run naming `epic` publishes the bundle [the-epic-pick-bundles-the-kind-router](../../fixtures/deferral/the-epic-pick-bundles-the-kind-router) holds.*

- Each `--pick` names one complete alternative, compared as a title's names are, and answers that alternative's choice group. The order of several picks decides nothing, and a pick may be given on the link's first run.
- A requested choice group with no pick is refused. The diagnostic lists its alternatives, and nothing is published.
- A relevant choice group no token requests needs an alternative in the title.
- Every fixed and picked alternative joins the entry's selection and the bundle's file name ([Bundles](../running/bundles.md#derived-names)).

The run checks an entry's choices in a fixed order, and the first fault found ends the check:

1. The pick tokens of the title, in the lexical order of their trimmed, case-folded spelling.
2. The picks, in command-line order.
3. The count of members in each choice group, and the one open choice group a picking dispatch may leave.
4. The agreement of the selected presets on layout and routing ([Presets](presets.md#layering)).

Steps 1 and 2 report one fault each. Step 3 reports every choice group at fault in one diagnostic, each with its own remedy: a pick for a requested one, a title name for any other.

[Invocation](../../invocation.md#options) states the option. Its [preset listing](../../invocation.md#preset-listing) prints a document's choice groups and alternatives.

### A picking dispatch

A `⇉` link whose title carries a pick token is a picking dispatch. Here `guide.md` fixes the harness of the `workflow.md` under [Choice groups](#choice-groups) and leaves its profile open:

```markdown
## Plan

[⇉ Choose](workflow.md "Codex, ?").
```

The run bundles `workflow.md` once for each profile, and the section gains a pick sub-section:

```markdown
## Plan

[Choose](#choose "Codex, ?").

### Choose

[⇉ Choose](workflow-Codex%2BFixture.bundle.md) — Use fixtures.
[⇉ Choose](workflow-Codex%2BProduction.bundle.md) — Use production.
```

*From [a-dispatch-leaves-one-group-to-the-pick](../../fixtures/choice-groups/a-dispatch-leaves-one-group-to-the-pick).*

- An alternative in the title fixes every relevant choice group but one. A dispatch leaving two open is refused, with a remedy for each, since the run bundles no pairing of them.
- The run bundles the target once for each alternative of the open choice group, in declared order. Each bundle keeps every fixed alternative and ordinary preset the title names.
- The link's text heads the pick sub-section. It holds one dispatch line for each alternative: the link to its bundle, an em dash, and its choice line.
- The sub-section stands one heading level below the section writing the link, and is refused past H6. It is placed as a [dispatch-set sub-section](dispatch.md#dispatch-sets) is, and after it. Pick sub-sections and lifted [brief](briefs.md#where-a-brief-stands) sub-sections then stand in the order their first links are written.
- The link is published where its author wrote it, pointing at the sub-section, without its mark and with its title as authored.
- A dispatch with no pick token is counted as any link is.

[Briefs](briefs.md#a-brief-on-a-picking-dispatch) states where a brief stands in a pick sub-section, and [Models](models.md#where-the-model-is-published) what a pick line states of its model. A pick sub-section's heading may read like an authored one ([Dispatch](dispatch.md#generated-headings)).

### Independent choices in practice

The [worker](../../example/local-choice-groups/worker.md) of the [local-choice-groups example](../../example/local-choice-groups/README.md) declares the choice groups `component` and `test`, and an ordinary layout preset `grouped`. Run in `example/local-choice-groups`, each command publishes one bundle:

```text
pf '[Check](worker.md "alpha, small, grouped")'
pf '[Check](worker.md "?, grouped")' --pick beta --pick large
pf '[Check](worker.md "alpha, ?test, grouped")' --pick large
```

The last two write `worker-beta+grouped+large.bundle.md` and `worker-alpha+grouped+large.bundle.md`. The title `"alpha, grouped"` is refused, since it leaves `test` with no member and requests none.

[entry.md](../../example/local-choice-groups/entry.md) dispatches the four pairings, writes a picking dispatch and defers a link leaving both open. Its `recorded` stub is no third choice group ([Substitution](substitution.md#stubs)). [workflow.md](../../example/local-choice-groups/harness-profiles/workflow.md) routes two harnesses and two profiles the same way.

## What is refused

[Frontmatter](frontmatter.md#choice) states the refusal of a malformed `choice`.

| Situation | Code | What to change |
| --- | --- | --- |
| A relevant choice group has no member in force, in a source or at the entry | `E_ALTERNATIVE_UNRESOLVED` | Name one of its alternatives in the link's title. |
| A choice group has several members in force, in one title or across links to its document | `E_ALTERNATIVE_UNRESOLVED` | Name one alternative, alike in every link. |
| A requested choice group of the entry has no `--pick` | `E_ALTERNATIVE_UNRESOLVED` | Give one `--pick` naming a listed alternative. |
| A picking dispatch leaves several choice groups open | `E_ALTERNATIVE_UNRESOLVED` | Fix all but one in the title. |
| A pick token stands in the title of an ordinary link, a `↳` directive or a `⫽` link | `E_UNSUPPORTED_CONSTRUCT` | Name the alternative, or write a deferral or a `⇉` dispatch. |
| A pick token in a source is malformed, or names a choice group the target does not declare, one not relevant to the selected content, or one the same title fixes, as `"codex, ?harness"` does | `E_UNSUPPORTED_CONSTRUCT` | Request a relevant open choice group by its complete name. |
| A bare `?` in a source opens nothing: every relevant choice group is fixed, or the target declares none | `E_UNSUPPORTED_CONSTRUCT` | Remove the token. |
| A pick token of the entry's title has one of those faults | `E_INVALID_USAGE` | Correct the token. |
| A `--pick` names an ordinary preset, a stub, no preset, or a member of a choice group the title fixes or does not request | `E_INVALID_USAGE` | Name an alternative of a requested choice group. |
| A `--pick` holds a comma-separated list, or is a second pick for one choice group | `E_INVALID_USAGE` | Give one `--pick` for each requested choice group. |
| `--pick` stands beside a plain path, or a title carrying no pick token | `E_INVALID_USAGE` | Carry `?` in the entry's title, or remove `--pick`. |
| A pick sub-section would stand past H6 | `E_HEADING_DEPTH_OVERFLOW` | Dispatch from a shallower section. |

## Contract

The design states these rules in [Presets](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#presets), [Local choice groups](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#local-choice-groups) and [Link classification and resource handling](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#link-classification-and-resource-handling). These fixtures hold a build to them, the second folder byte-checking the example:

- [`fixtures/choice-groups`](../../fixtures/choice-groups)
- [`fixtures/public-choice-examples`](../../fixtures/public-choice-examples)
- [one-alternative-in-each-group-bundles](../../fixtures/choice-groups/one-alternative-in-each-group-bundles)
- [two-alternatives-of-one-group-are-refused](../../fixtures/choice-groups/two-alternatives-of-one-group-are-refused)
- [a-missing-harness-choice-is-refused](../../fixtures/choice-groups/a-missing-harness-choice-is-refused)
- [carrying-references-cannot-fix-two-members-of-one-group](../../fixtures/choice-groups/carrying-references-cannot-fix-two-members-of-one-group)
- [a-link-to-a-section-no-alternative-routes-needs-no-pick](../../fixtures/inclusion/a-link-to-a-section-no-alternative-routes-needs-no-pick)
- [a-section-writing-a-routed-link-needs-a-pick](../../fixtures/inclusion/a-section-writing-a-routed-link-needs-a-pick)
- [a-group-with-only-layout-is-relevant-for-inclusion](../../fixtures/choice-groups/a-group-with-only-layout-is-relevant-for-inclusion)
- [a-layout-group-does-not-place-a-composed-copy](../../fixtures/choice-groups/a-layout-group-does-not-place-a-composed-copy)
- [two-composed-copies-have-independent-groups](../../fixtures/choice-groups/two-composed-copies-have-independent-groups)
- [equal-group-names-in-linked-documents-do-not-propagate](../../fixtures/choice-groups/equal-group-names-in-linked-documents-do-not-propagate)
- [a-literal-complete-group-name-is-selected](../../fixtures/choice-groups/a-literal-complete-group-name-is-selected)
- [unnamed-and-named-groups-resolve-together](../../fixtures/choice-groups/unnamed-and-named-groups-resolve-together)
- [a-bare-and-named-entry-request-union](../../fixtures/choice-groups/a-bare-and-named-entry-request-union)
- [a-named-selector-keeps-the-other-group-fixed](../../fixtures/choice-groups/a-named-selector-keeps-the-other-group-fixed)
- [an-ordinary-link-selector-is-refused](../../fixtures/choice-groups/an-ordinary-link-selector-is-refused)
- [a-parallel-dispatch-selector-is-refused](../../fixtures/choice-groups/a-parallel-dispatch-selector-is-refused)
- [an-exhausted-source-bare-selector-is-refused](../../fixtures/choice-groups/an-exhausted-source-bare-selector-is-refused)
- [a-deferral-preserves-a-fixed-and-an-open-group](../../fixtures/choice-groups/a-deferral-preserves-a-fixed-and-an-open-group)
- [a-deferral-preserves-two-named-selectors](../../fixtures/choice-groups/a-deferral-preserves-two-named-selectors)
- [a-deferral-keeps-later-entry-relevance-beside-a-current-stub](../../fixtures/choice-groups/a-deferral-keeps-later-entry-relevance-beside-a-current-stub)
- [an-entry-names-one-pick-for-each-open-group](../../fixtures/choice-groups/an-entry-names-one-pick-for-each-open-group)
- [a-comma-list-is-an-invalid-pick](../../fixtures/choice-groups/a-comma-list-is-an-invalid-pick)
- [two-picks-naming-one-group-are-refused](../../fixtures/choice-groups/two-picks-naming-one-group-are-refused)
- [a-pick-beside-a-plain-path-is-invalid-usage](../../fixtures/cli/a-pick-beside-a-plain-path-is-invalid-usage)
- [a-malformed-selector-preempts-an-invalid-pick](../../fixtures/choice-groups/a-malformed-selector-preempts-an-invalid-pick)
- [an-invalid-pick-preempts-missing-groups](../../fixtures/choice-groups/an-invalid-pick-preempts-missing-groups)
- [missing-groups-are-reported-together](../../fixtures/choice-groups/missing-groups-are-reported-together)
- [a-named-dispatch-keeps-one-group-open](../../fixtures/choice-groups/a-named-dispatch-keeps-one-group-open)
- [a-dispatch-leaving-two-groups-open-is-refused](../../fixtures/choice-groups/a-dispatch-leaving-two-groups-open-is-refused)

## Next

[Substitution](substitution.md)
