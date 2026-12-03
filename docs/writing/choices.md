# Choices

Presets that exclude one another, and how one of them is chosen.

## Why

Some settings exclude one another: a piece of work is an epic or a task, never both. An ordinary [**preset**](../glossary.md#sources) cannot say so, because selected presets add up. An [**alternative**](../glossary.md#sources) is a preset that belongs to a set of which exactly one member applies, and the run holds every bundle to that.

## Example

`work-kind.md` declares three alternatives. Each routes the document's one link to a different body:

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

A guide links it and names one alternative in the link's title:

```markdown
## Plan

Populate [the body](work-kind.md "epic").
```

The bundle carries the epic's body and neither of the others:

```markdown
# Guide

## Plan

Populate [the body](#work-kind "epic").

# Work Kind

Populate [the body](#epic-body).

# Epic Body

An epic lists its tasks.
```

*Output of `pf` on that guide, shown beneath the bundle's opening. The sources are those of [no-pick-of-an-alternative-fails](../../fixtures/inclusion/no-pick-of-an-alternative-fails), whose guide names no alternative and is refused.*

## The basics

- **A preset holding `choice` is an alternative.**
  Its `choice` value is its [**choice line**](../glossary.md#sources), one line stating when to choose it. [Frontmatter](frontmatter.md#choice) states the field's shape.
- **Alternatives form a choice group.**
  A [**local choice group**](../glossary.md#sources) is a set of alternatives one document declares, of which one member applies. The alternatives whose `choice` is a plain string form the document's unnamed choice group.
- **A link's title selects an alternative by name.**
  `[the body](work-kind.md "epic")` selects `epic`, as a title selects any preset. [Presets](presets.md#title-grammar) states how a title is read.
- **Each choice group that matters takes exactly one member.**
  A bundle whose content depends on a choice group needs one alternative of it in force. None is refused, and so are two.
- **Ordinary presets still add up.**
  A title may name one alternative of each choice group beside any number of ordinary presets, as `"epic, checks"` does.
- **A choice may be left open.**
  A [**pick token**](../glossary.md#references), `?`, in a link's title leaves the choice open. A run of the published link accepts the answer as `--pick`, and that answer is its [**pick**](../glossary.md#sources).
- **`default` is never an alternative.**
  It is in force wherever its document is bundled, so no link could choose it.

## In depth

### Choice groups

A document may declare several choice groups, each named by its alternatives. Here `workflow.md` declares two, one for a harness and one for a profile:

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

*From [a-dispatch-leaves-one-group-to-the-pick](../../fixtures/choice-groups/a-dispatch-leaves-one-group-to-the-pick). `Harness` and `' harness '` name one choice group.*

- **A mapping names the choice group.**
  In `choice: {group: harness, states: Run Codex.}`, `group` names the choice group and `states` is the choice line.
- **The two `group` fields differ.**
  The `group` inside `choice` names a choice group. The preset's own `group` field names a [**layout group**](../glossary.md#selection-and-arrangement), as [Hierarchy](hierarchy.md#the-basics) states. Neither reads the other.
- **A choice group belongs to one document.**
  Its name selects no source and no preset of another document. Two documents declaring choice groups of one name declare two choice groups, and each is counted on its own.
- **A choice group lends no settings.**
  Its name grants no wider reach and loads nothing. What an alternative does is what its own fields state. The substitution scope of its `subst` pairs is the preset's own, whatever choice group it belongs to.

A choice group name is compared whole:

- **How names match.**
  The run trims the whitespace around a name and compares the complete name with Unicode case folding. Whitespace and punctuation inside the name are kept.
- **What a name may hold.**
  A name is one nonblank line of printable characters. Slashes, backslashes, colons and hashes are literal characters of it.
- **What a name may not hold.**
  Commas, question marks, control characters and the operator marks `↳`, `⇉`, `⫽` and `¬` are reserved.
- **The unnamed choice group has no name to write.**
  A choice group declared as `unnamed` is an ordinary named one.

A choice group is counted only where it matters. The run calls such a choice group relevant:

- **A document's choice group is relevant in two cases.**
  One of its alternatives routes a link the selected content writes, through a [**routing pair**](../glossary.md#sources). Or one of its alternatives changes the layout the bundle carries, by a `group` pair. [Substitution](substitution.md#lookup-order) states how a pair routes a link.
- **A selection that depends on no alternative needs none.**
  A link to a section no alternative routes or places bundles under `default` alone.
- **Layout places no composed copy.**
  A `group` pair places no section a [**composition directive**](../glossary.md#references) composes, as [Composition](composition.md#presets-and-substitution) states. A choice group whose alternatives differ in layout alone is therefore not relevant to a composed copy.
- **A run-scoped alternative of the entry is always relevant.**
  A choice group of the run's entry holding an alternative with run substitution scope supplies the run's configuration. It needs one member even where no link uses its pairs, and even where the member's `pairs` list is empty. [Substitution](substitution.md#scope) states that scope.

One member is counted for each choice group, over all the links that carry the document:

- **Links to one document share one count.**
  The run counts each choice group on the union of the references carrying its document into one bundle. Two links choosing different alternatives of one choice group are refused, because the document's links are written once.
- **Each composed copy counts on its own.**
  A section a directive composes, and a [brief](briefs.md), is a copy of its own. Its choice groups are counted for it alone.
- **Each bundle counts on its own.**
  A dispatched bundle counts its own references.
- **Two members are refused everywhere.**
  Several selected members of one choice group fail, even in a choice group that is not relevant.
- **Every fault is reported together.**
  One diagnostic lists each choice group missing a member or holding several, in the order the document declares them, with each alternative and its choice line.

### The pick token

Two forms of token in a link's title request a pick:

- **`?group` requests one choice group.**
  It names the complete name of one choice group, compared as choice group names are. `?HARNESS` requests `harness`, and `?har` names another choice group. No blank follows the `?`, so `? harness` is malformed.
- **A bare `?` requests every choice group still open.**
  It opens each relevant choice group no alternative in the title fixes, the unnamed one among them.
- **Requests union.**
  Repeated requests for one choice group count once, and a bare request beside a named one opens what either opens.
- **A request stands beside fixed alternatives.**
  `"codex, ?profile"` fixes the harness and opens the profile.

A pick token names no preset. It is accepted where a later reader can answer it:

| Link | A pick token in its title |
| --- | --- |
| A `¬` [**deferral**](../glossary.md#references), and a `¬↳` deferred directive | Accepted. The published link keeps it for the run that bundles the link. |
| A `⇉` dispatch | Accepted for one choice group, as [A picking dispatch](#a-picking-dispatch) states. |
| The run's entry, written as a link | Accepted. `--pick` answers it, as [Picks at the entry](#picks-at-the-entry) states. |
| An ordinary link, and a `↳` directive | Refused. The content is bundled in this run, with no one left to choose. |
| A `⫽` dispatch-set member | Refused. The run bundles every member of a dispatch set. |

```mermaid
flowchart TD
  Group["a relevant choice group<br/>of a link's target"] --> Named{"does the title name<br/>one of its alternatives?"}
  Named -- yes --> Fixed["fixed: that alternative<br/>is in force"]
  Named -- no --> Token{"does the title carry<br/>a pick token for it?"}
  Token -- no --> Refused["refused: no member<br/>is in force"]
  Token -- "yes, on a deferral or the run's entry" --> Pick["answered by --pick<br/>when the link is run"]
  Token -- "yes, on a ⇉ dispatch" --> Each["the target is bundled once<br/>for each alternative"]
```

*Figure 1. A Choice Group Is Fixed by the Title, Answered by a Pick, or Bundled Once for Each Member.*

A diagram link's tooltip is its title, so it carries pick tokens under the same rules, as [Diagram Links](diagram-links.md#operators-and-titles) states.

A named request must name a choice group that its target declares, that is relevant, and that the title leaves open. Four requests are refused, each with a diagnostic naming the choice group and its alternatives or its fixed member:

- A request naming a choice group the target does not declare.
- A request naming a choice group that is not relevant to the selected content.
- A request naming a choice group an alternative in the same title fixes, as `"codex, ?harness"` does.
- A bare request that opens nothing, because every relevant choice group is fixed or the target declares none.

A deferral may leave several choice groups open:

- **The published title keeps the author's tokens.**
  It keeps the fixed alternatives, the ordinary names and every bare or named request as written. The run's names follow them, as [Presets](presets.md#what-a-deferral-carries) states.
- **A deferral's requests are checked when it is published.**
  The run checks them against what the later run's entry selects: the deferred target, its fragment, the names its author wrote and the names the title carries. The pairs of this run's stubs take no part.
- **A dispatch's requests are checked under this run's substitution mapping.**
  A dispatch is bundled by this run, so the pairs the run's entry put in force apply.
- **The later run answers a request already checked.**
  The content a deferral withholds is not read for the choice.

### Picks at the entry

`--pick ALTERNATIVE` answers a pick token in the entry's title. The mode of the kind router publishes a deferral carrying a bare `?`, and its bundle is run from its own folder:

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

*A run of the sources of [the-pick-token-command-lists-the-kind-routers-alternatives](../../fixtures/deferral/the-pick-token-command-lists-the-kind-routers-alternatives). The link is the one `modes/plan.bundle.md` publishes.*

The run with no pick lists each alternative beside its choice line and publishes nothing. The run naming `epic` publishes the bundle [the-epic-pick-bundles-the-kind-router](../../fixtures/deferral/the-epic-pick-bundles-the-kind-router) holds. `--pick` may be given on the first run of the link.

- **One `--pick` answers one requested choice group.**
  Each occurrence names one complete alternative, compared as a title's names are. The alternative's choice group is the one it answers, so the order of several picks decides nothing.
- **Every requested choice group needs its pick.**
  A requested choice group with no pick is refused, and the diagnostic lists its alternatives.
- **A relevant choice group no token requests needs an alternative in the title.**
  `--pick` answers requests alone.
- **A pick is one alternative of a requested choice group.**
  The run refuses a pick naming an ordinary preset, a [**stub**](../glossary.md#sources) or no preset at all. It refuses a comma-separated list, a second pick for one choice group, and a member of a choice group the title fixes or does not request.
- **A pick needs a request.**
  `--pick` beside a plain path, or beside a link whose title carries no pick token, is refused.
- **Picked alternatives are selected presets.**
  Every fixed and picked alternative joins the entry's selection, and so the bundle's file name, as [Bundles](../running/bundles.md#derived-names) states.

The run checks an entry's choices in a fixed order, and the first fault found ends the check:

1. The pick tokens of the title, in the lexical order of their trimmed, case-folded spelling.
2. The picks, in command-line order.
3. The count of members in each choice group, and the one open choice group a picking dispatch may leave.
4. The agreement of the selected presets on layout and routing, as [Presets](presets.md#layering) states.

Steps 1 and 2 report one fault each. Step 3 reports every choice group at fault in one diagnostic, each with its own remedy: a pick for a requested one, a title name for any other.

[Invocation](../../invocation.md#options) states the option beside the others, and [its preset listing](../../invocation.md#preset-listing) prints a document's choice groups with their alternatives.

### A picking dispatch

A `⇉` link whose title carries a pick token is a picking dispatch. Here `guide.md` fixes the harness of the `workflow.md` shown under [Choice groups](#choice-groups) and leaves its profile open:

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

- **One choice group stays open.**
  The title's pick token opens one relevant choice group, and an alternative in the title fixes every other relevant one. A dispatch leaving two open is refused, with a remedy for each choice group. The run publishes no bundle for each pairing.
- **Each member gets a bundle.**
  The run bundles the target once for each alternative of the open choice group, in the order the document declares them. Each bundle keeps every fixed alternative and ordinary preset the title names.
- **The section gains one pick sub-section.**
  The link's text heads it. It holds one dispatch line for each alternative: the link to that alternative's bundle, an em dash, and its choice line.
- **The sub-section has a fixed place.**
  It stands one heading level below the section writing the link. It is placed as a [dispatch-set sub-section](dispatch.md#dispatch-sets) is, and after it. Pick sub-sections and lifted [brief](briefs.md#where-a-brief-stands) sub-sections then stand in the order their first links are written.
- **The link points at the sub-section.**
  It is published where its author wrote it, without its mark and with its title as authored.
- **A dispatch with no pick token is fixed.**
  It follows the count [Choice groups](#choice-groups) states, as any link does.
- **A pick sub-section needs a heading level.**
  One that would stand past H6 is refused.

[Briefs](briefs.md#a-brief-on-a-picking-dispatch) states where a brief stands in a pick sub-section, and [Models](models.md#where-the-model-is-published) what a pick line states of its model. A pick sub-section's heading may read like an authored one, as [Dispatch](dispatch.md#generated-headings) states.

### Independent choices in practice

The [local-choice-groups example](../../example/local-choice-groups/README.md) chooses a component independently of its test. Its [worker](../../example/local-choice-groups/worker.md) declares the choice groups `component` and `test`, and an ordinary preset `grouped` that states layout. Each of these commands publishes one bundle of the worker, run in `example/local-choice-groups`:

```text
pf '[Check](worker.md "alpha, small, grouped")'
pf '[Check](worker.md "?, grouped")' --pick beta --pick large
pf '[Check](worker.md "alpha, ?test, grouped")' --pick large
```

The last two write `worker-beta+grouped+large.bundle.md` and `worker-alpha+grouped+large.bundle.md`, each in a run folder named for it. The title `"alpha, grouped"` is refused, since it leaves `test` with no member and requests none.

- **The entry dispatches every pairing.**
  [entry.md](../../example/local-choice-groups/entry.md) dispatches the four pairings by name, and writes one picking dispatch that fixes `alpha` and leaves `test` open. It defers one link that leaves both open.
- **The entry alone declares the stub.**
  Its `recorded` stub routes the component to recorded data in every bundle of the run, as [Substitution](substitution.md#stubs) states. The stub is no third choice group.
- **A second source pairs a harness with a profile.**
  [workflow.md](../../example/local-choice-groups/harness-profiles/workflow.md) routes two harnesses and two profiles through its own links, and every pairing bundles. Choosing a profile there governs the links that document writes and nothing wider.

## What is refused

A malformed `choice` is refused where it is declared, as [Frontmatter](frontmatter.md#choice) states.

| Situation | Code | What to change |
| --- | --- | --- |
| A relevant choice group has no member in force, in a source or at the entry | `E_ALTERNATIVE_UNRESOLVED` | Name one of its alternatives in the link's title. |
| A choice group has several members in force, in one title or across the links carrying its document into one bundle | `E_ALTERNATIVE_UNRESOLVED` | Name one alternative of the choice group, alike in every link. |
| A requested choice group of the entry has no `--pick` | `E_ALTERNATIVE_UNRESOLVED` | Run the link again with one `--pick` naming an alternative the diagnostic lists. |
| A picking dispatch leaves several choice groups open | `E_ALTERNATIVE_UNRESOLVED` | Name an alternative for all but one of them in the title. |
| A pick token stands in the title of an ordinary link, a `↳` directive or a `⫽` link | `E_UNSUPPORTED_CONSTRUCT` | Name the alternative in the title, or write the link as a deferral or a `⇉` dispatch. |
| A pick token in a source is malformed, names an unknown, fixed or irrelevant choice group, or is a bare `?` opening nothing | `E_UNSUPPORTED_CONSTRUCT` | Request a relevant choice group the title leaves open, by its complete name. |
| A pick token of the entry's title has one of those faults | `E_INVALID_USAGE` | Correct the token as the diagnostic states. |
| A `--pick` names no alternative of a requested choice group, holds a comma, or repeats a choice group | `E_INVALID_USAGE` | Give one `--pick` for each requested choice group, each naming one of its alternatives. |
| `--pick` stands beside a plain path, or a title carrying no pick token | `E_INVALID_USAGE` | Write the entry as a link whose title carries `?`, or remove `--pick`. |
| A pick sub-section would stand past H6 | `E_HEADING_DEPTH_OVERFLOW` | Write the picking dispatch in a shallower section. |

## Contract

The design states these rules in three places:

- [Presets](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#presets), under *Alternatives*, *Exactly one alternative* and *The agent's pick*.
- [Local choice groups](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#local-choice-groups), which states names, requests, picks and the order of the checks.
- [Link classification and resource handling](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#link-classification-and-resource-handling), under *The pick token* and *Dispatch links*.

The fixtures under [`fixtures/choice-groups`](../../fixtures/choice-groups) hold a build to them, and [`fixtures/public-choice-examples`](../../fixtures/public-choice-examples) byte-checks the example. Beside those quoted above:

- **One member for each choice group.**
  [one-alternative-in-each-group-bundles](../../fixtures/choice-groups/one-alternative-in-each-group-bundles), [two-alternatives-of-one-group-are-refused](../../fixtures/choice-groups/two-alternatives-of-one-group-are-refused), [a-missing-harness-choice-is-refused](../../fixtures/choice-groups/a-missing-harness-choice-is-refused) and [carrying-references-cannot-fix-two-members-of-one-group](../../fixtures/choice-groups/carrying-references-cannot-fix-two-members-of-one-group).
- **Relevance.**
  [a-link-to-a-section-no-alternative-routes-needs-no-pick](../../fixtures/inclusion/a-link-to-a-section-no-alternative-routes-needs-no-pick), [a-section-writing-a-routed-link-needs-a-pick](../../fixtures/inclusion/a-section-writing-a-routed-link-needs-a-pick), [a-group-with-only-layout-is-relevant-for-inclusion](../../fixtures/choice-groups/a-group-with-only-layout-is-relevant-for-inclusion) and [a-layout-group-does-not-place-a-composed-copy](../../fixtures/choice-groups/a-layout-group-does-not-place-a-composed-copy).
- **Copies and documents.**
  [two-composed-copies-have-independent-groups](../../fixtures/choice-groups/two-composed-copies-have-independent-groups) and [equal-group-names-in-linked-documents-do-not-propagate](../../fixtures/choice-groups/equal-group-names-in-linked-documents-do-not-propagate).
- **Names.**
  [a-literal-complete-group-name-is-selected](../../fixtures/choice-groups/a-literal-complete-group-name-is-selected) and [unnamed-and-named-groups-resolve-together](../../fixtures/choice-groups/unnamed-and-named-groups-resolve-together).
- **Requests.**
  [a-bare-and-named-entry-request-union](../../fixtures/choice-groups/a-bare-and-named-entry-request-union), [a-named-selector-keeps-the-other-group-fixed](../../fixtures/choice-groups/a-named-selector-keeps-the-other-group-fixed), [an-ordinary-link-selector-is-refused](../../fixtures/choice-groups/an-ordinary-link-selector-is-refused), [a-parallel-dispatch-selector-is-refused](../../fixtures/choice-groups/a-parallel-dispatch-selector-is-refused) and [an-exhausted-source-bare-selector-is-refused](../../fixtures/choice-groups/an-exhausted-source-bare-selector-is-refused).
- **Deferrals.**
  [a-deferral-preserves-a-fixed-and-an-open-group](../../fixtures/choice-groups/a-deferral-preserves-a-fixed-and-an-open-group), [a-deferral-preserves-two-named-selectors](../../fixtures/choice-groups/a-deferral-preserves-two-named-selectors) and [a-deferral-keeps-later-entry-relevance-beside-a-current-stub](../../fixtures/choice-groups/a-deferral-keeps-later-entry-relevance-beside-a-current-stub).
- **Picks.**
  [an-entry-names-one-pick-for-each-open-group](../../fixtures/choice-groups/an-entry-names-one-pick-for-each-open-group), [a-comma-list-is-an-invalid-pick](../../fixtures/choice-groups/a-comma-list-is-an-invalid-pick), [two-picks-naming-one-group-are-refused](../../fixtures/choice-groups/two-picks-naming-one-group-are-refused) and [a-pick-beside-a-plain-path-is-invalid-usage](../../fixtures/cli/a-pick-beside-a-plain-path-is-invalid-usage).
- **Order of the checks.**
  [a-malformed-selector-preempts-an-invalid-pick](../../fixtures/choice-groups/a-malformed-selector-preempts-an-invalid-pick), [an-invalid-pick-preempts-missing-groups](../../fixtures/choice-groups/an-invalid-pick-preempts-missing-groups) and [missing-groups-are-reported-together](../../fixtures/choice-groups/missing-groups-are-reported-together).
- **Picking dispatches.**
  [a-named-dispatch-keeps-one-group-open](../../fixtures/choice-groups/a-named-dispatch-keeps-one-group-open) and [a-dispatch-leaving-two-groups-open-is-refused](../../fixtures/choice-groups/a-dispatch-leaving-two-groups-open-is-refused).

## Next

[Substitution](substitution.md)
