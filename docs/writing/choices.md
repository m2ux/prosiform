# Choices

Presets that exclude one another, and how one of them is chosen.

## Why

Selected [**presets**](../glossary.md#sources) add up, so none can say that a piece of work is an epic or a task, never both. An [**alternative**](../glossary.md#sources) is a preset of a set from which exactly one member applies.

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

*A run on the sources of [no-pick-of-an-alternative-fails](../../fixtures/inclusion/no-pick-of-an-alternative-fails), whose own guide names no alternative.*

## The basics

- **A preset holding `choice` is an alternative.**
  Its [**choice line**](../glossary.md#sources) states when to choose it ([Frontmatter](frontmatter.md#choice)).
- **Alternatives form a choice group.**
  A [**local choice group**](../glossary.md#sources) is a set of alternatives one document declares, of which one member applies. Those whose `choice` is a plain string form the document's unnamed choice group.
- **A link's title selects an alternative by name.**
  A title may name one alternative of each choice group beside any number of ordinary presets, as `"epic, checks"` does ([Presets](presets.md#title-grammar)).
- **A choice may be left open.**
  A [**pick token**](../glossary.md#references), `?`, in a link's title does so. A run of the published link takes the answer, its [**pick**](../glossary.md#sources), as `--pick`.
- **`default` is never an alternative.**

## In depth

### Choice groups

A document may declare several choice groups:

```yaml
Codex:
  choice: {group: Harness, states: Run Codex.}
Fixture:
  choice: {group: Profile, states: Use fixtures.}
Claude:
  choice: {group: ' harness ', states: Run Claude.}
```

*Three presets of the `workflow.md` of [a-dispatch-leaves-one-group-to-the-pick](../../fixtures/choice-groups/a-dispatch-leaves-one-group-to-the-pick): `Harness` and `' harness '` name one choice group.*

- The `group` inside `choice` names a choice group. The preset's own `group` field names a [**layout group**](../glossary.md#selection-and-arrangement), and neither reads the other.
- A choice group belongs to one document. Its name selects no source and no preset of another document, and two documents declaring one name declare two choice groups, each counted on its own.
- A choice group's name grants no reach and loads nothing. An alternative does what its own fields state, and its `subst` pairs keep the substitution scope its preset declares.
- The run trims the whitespace around a name and compares the complete name with Unicode case folding. Whitespace and punctuation inside it are kept.
- A name is one nonblank line of printable characters. Slashes, backslashes, colons and hashes are literal. Commas, question marks, control characters and the operator marks `↳`, `→`, `⇉`, `⫽` and `¬` are reserved.
- The unnamed choice group has no name to write: one declared as `unnamed` is an ordinary named one.

Each relevant choice group takes exactly one member:

- A choice group is relevant where one of its alternatives routes a link the selected content writes, through a [**routing pair**](../glossary.md#sources) ([Substitution](substitution.md#lookup-order)), or changes the bundle's layout by a `group` pair.
- A link to a section no alternative routes or places bundles under `default` alone.
- Layout alone is not relevant to a composed copy: a `group` pair places no section a [**composition directive**](../glossary.md#references) composes ([Composition](composition.md#presets-and-substitution)).
- A choice group of the run's entry holding an alternative with run [substitution scope](substitution.md#scope) always needs one member, even where no link uses its pairs or its `pairs` list is empty.
- The run counts over the union of the references carrying a document into one bundle, so two links choosing different alternatives of one choice group are refused.
- A section a directive composes, a [brief](briefs.md) and a generated target bundle each count their own choice groups.
- Several selected members of one choice group fail, even where it is not relevant.
- One diagnostic lists each choice group missing a member or holding several, in declared order, with each alternative and its choice line.

### The pick token

- `?group` requests one choice group by its complete name, compared as choice group names are: `?HARNESS` requests `harness`, and `?har` names another. No blank follows the `?`, so `? harness` is malformed.
- A bare `?` opens each relevant choice group no alternative in the title fixes, the unnamed one among them.
- Repeated requests count once, and a bare request beside a named one opens what either opens.
- A request stands beside fixed alternatives: `"codex, ?profile"` fixes the harness and opens the profile.
- A pick token is accepted on a `¬` [**deferral**](../glossary.md#references), a `¬↳` deferred directive, a `⇉` dispatch and the run's entry written as a link. A diagram link's tooltip carries one under the same rules ([Diagram Links](diagram-links.md#operators-and-titles)).

```mermaid
flowchart TD
  Group["a relevant choice group"] --> Named{"does the title name<br/>one of its alternatives?"}
  Named -- yes --> Fixed["fixed: that alternative<br/>is in force"]
  Named -- no --> Entry{"is this the run's entry?"}
  Entry -- yes --> Pick["answered by --pick<br/>when the entry is run"]
  Entry -- no --> Token{"does the title carry<br/>a pick token for it?"}
  Token -- no --> Refused["refused: no member<br/>is in force"]
  Token -- "yes, on a deferral" --> Pick
  Token -- "yes, on a ⇉ dispatch" --> Each["the target is bundled once<br/>for each alternative"]
```

*Figure 1. How a Choice Group Is Settled.*

- A refused request's diagnostic names the choice group and its alternatives or its fixed member.
- A deferral's published title keeps the fixed alternatives, the ordinary names and every request as written. The run's names follow them ([Presets](presets.md#what-a-deferral-carries)).
- A deferral's requests are checked when it is published, against what the later run's entry selects: the deferred target, its fragment, the names its author wrote and the names the title carries. This run's [**stub**](../glossary.md#sources) pairs take no part, and the content the deferral withholds is not read.
- A dispatch's requests are checked under this run's substitution mapping.

### Picks at the entry

Each relevant group left open at the entry accepts `--pick ALTERNATIVE` ([Invocation](../../invocation.md#options)). A plain path or a link can be used for the first call and again with the picks.

- Each `--pick` names one complete alternative, compared as a title's names are, and answers that alternative's choice group. The order of several picks decides nothing, and a pick may be given on the link's first run.
- [Diagnostics](../running/diagnostics.md#entry-choices-required) describes the response for unanswered requests.
- Every fixed and picked alternative joins the entry's selection and the bundle's file name ([Bundles](../running/bundles.md#derived-names)).
- The [preset listing](../../invocation.md#preset-listing) prints a document's choice groups and alternatives.

The run checks an entry's choices in a fixed order, and the first fault found ends the check:

1. The pick tokens of the title, in the lexical order of their trimmed, case-folded spelling.
2. The picks, in command-line order.
3. The count of members in each choice group, and the one open choice group a picking dispatch may leave.
4. The agreement of the selected presets on layout and routing ([Presets](presets.md#layering)).

Steps 1 and 2 report one fault each. Step 3 reports conflicts between selections. An entry whose choices can be answered by picks lists the groups it needs.

The run checks the bundles each selection builds against the output byte limit and the rules for derived names. A partial selection may need another pick to reach a valid route. The prompt offers groups together when every combination of the listed alternatives has a valid completion. When no single group can start every viable route, the prompt lists the next picks together in one unnamed menu.

If every completion fails, the run reports the failure. The search has its own limit on trial selections. When that limit ends the search early, the prompt asks for one next pick and identifies alternatives whose completion is unchecked.

### A picking dispatch

A `⇉` link whose title carries a pick token is a picking dispatch. `[⇉ Choose](workflow.md "Codex, ?")`, written in a `Plan` section, fixes the harness of the `workflow.md` under [Choice groups](#choice-groups) and publishes:

```markdown
## Plan

[Choose](#choose "Codex, ?").

### Choose

[⇉ Choose](workflow-Codex%2BFixture.bundle.md) — Use fixtures.
[⇉ Choose](workflow-Codex%2BProduction.bundle.md) — Use production.
```

*From [a-dispatch-leaves-one-group-to-the-pick](../../fixtures/choice-groups/a-dispatch-leaves-one-group-to-the-pick).*

- An alternative in the title fixes every relevant choice group but one. A dispatch leaving two open is refused, with a remedy for each.
- The run bundles the target once for each alternative of the open choice group, in declared order. Each bundle keeps every fixed alternative and ordinary preset the title names.
- The link's text heads the pick sub-section ([Dispatch](dispatch.md#generated-headings)). It holds one dispatch line for each alternative: the link to its bundle, an em dash, and its choice line.
- A line names its model ([Models](models.md#where-the-model-is-published)), and a brief stands around the lines ([Briefs](briefs.md#a-brief-on-a-picking-dispatch)).
- The sub-section stands one heading level below the section writing the link. It is placed as a [dispatch-set sub-section](dispatch.md#dispatch-sets) is, and after it. Pick sub-sections and lifted [brief](briefs.md#where-a-brief-stands) sub-sections then stand in the order their first links are written.
- The link is published where its author wrote it, pointing at the sub-section, without its mark and with its title as authored.
- A dispatch with no pick token is counted as any link is.

### Independent choices in practice

The [worker](../../example/local-choice-groups/worker.md) of the [local-choice-groups example](../../example/local-choice-groups/README.md) declares the choice groups `component` and `test`. Its [entry.md](../../example/local-choice-groups/entry.md) dispatches the four pairings, writes a picking dispatch and defers a link leaving both open. Its `recorded` stub is no third choice group ([Substitution](substitution.md#stubs)). [workflow.md](../../example/local-choice-groups/harness-profiles/workflow.md) routes two harnesses and two profiles the same way.

## What is refused

[Frontmatter](frontmatter.md#choice) states the refusal of a malformed `choice`.

| Situation | Code | What to change |
| --- | --- | --- |
| A relevant choice group of a source reached by a link has no member in force or valid request | `E_ALTERNATIVE_UNRESOLVED` | Name one of its alternatives in the title. |
| A choice group has several members in force, in one title or across links to its document | `E_ALTERNATIVE_UNRESOLVED` | Name one, alike in every link. |
| A picking dispatch leaves several choice groups open | `E_ALTERNATIVE_UNRESOLVED` | Fix all but one in the title. |
| A pick token stands in the title of an ordinary link, a `↳` directive, a `→` link or a `⫽` link | `E_UNSUPPORTED_CONSTRUCT` | Name the alternative, or write a deferral or a `⇉` dispatch. |
| A pick token in a source is malformed, or names a choice group the target does not declare, one not relevant to the selected content, or one the same title fixes, as `"codex, ?harness"` does | `E_UNSUPPORTED_CONSTRUCT` | Request a relevant open choice group by its complete name. |
| A bare `?` in a source opens nothing: every relevant choice group is fixed, or the target declares none | `E_UNSUPPORTED_CONSTRUCT` | Remove the token. |
| A pick token of the entry's title has one of those faults | `E_INVALID_USAGE` | Correct the token. |
| A `--pick` names an ordinary preset, a stub, no preset, or a member of a fixed or irrelevant choice group | `E_INVALID_USAGE` | Name an alternative of an open entry group. |
| A `--pick` holds a comma-separated list, or is a second pick for one choice group | `E_INVALID_USAGE` | Give one `--pick` for each open entry group. |
| A pick sub-section would stand past H6 | `E_HEADING_DEPTH_OVERFLOW` | Dispatch from a shallower section. |

## Contract

The design states these rules in [Presets](https://github.com/m2ux/prosiform/blob/23aa0aed7a7aec42a3f1a3096d73dd6450e7c300/artifacts/planning/2026-10-17-prosiform-v1/design.md#presets), [Local choice groups](https://github.com/m2ux/prosiform/blob/23aa0aed7a7aec42a3f1a3096d73dd6450e7c300/artifacts/planning/2026-10-17-prosiform-v1/design.md#local-choice-groups) and [Link classification and resource handling](https://github.com/m2ux/prosiform/blob/23aa0aed7a7aec42a3f1a3096d73dd6450e7c300/artifacts/planning/2026-10-17-prosiform-v1/design.md#link-classification-and-resource-handling). These fixtures hold a build to them:
[`fixtures/choice-groups`](../../fixtures/choice-groups),
[`fixtures/public-choice-examples`](../../fixtures/public-choice-examples),
[one-alternative-in-each-group-bundles](../../fixtures/choice-groups/one-alternative-in-each-group-bundles),
[two-alternatives-of-one-group-are-refused](../../fixtures/choice-groups/two-alternatives-of-one-group-are-refused),
[an-entry-awaits-a-harness-choice](../../fixtures/choice-groups/an-entry-awaits-a-harness-choice),
[carrying-references-cannot-fix-two-members-of-one-group](../../fixtures/choice-groups/carrying-references-cannot-fix-two-members-of-one-group),
[a-link-to-a-section-no-alternative-routes-needs-no-pick](../../fixtures/inclusion/a-link-to-a-section-no-alternative-routes-needs-no-pick),
[a-section-writing-a-routed-link-needs-a-pick](../../fixtures/inclusion/a-section-writing-a-routed-link-needs-a-pick),
[a-group-with-only-layout-is-relevant-for-inclusion](../../fixtures/choice-groups/a-group-with-only-layout-is-relevant-for-inclusion),
[a-layout-group-does-not-place-a-composed-copy](../../fixtures/choice-groups/a-layout-group-does-not-place-a-composed-copy),
[two-composed-copies-have-independent-groups](../../fixtures/choice-groups/two-composed-copies-have-independent-groups),
[equal-group-names-in-linked-documents-do-not-propagate](../../fixtures/choice-groups/equal-group-names-in-linked-documents-do-not-propagate),
[a-literal-complete-group-name-is-selected](../../fixtures/choice-groups/a-literal-complete-group-name-is-selected),
[unnamed-and-named-groups-resolve-together](../../fixtures/choice-groups/unnamed-and-named-groups-resolve-together),
[a-bare-and-named-entry-request-union](../../fixtures/choice-groups/a-bare-and-named-entry-request-union),
[a-named-selector-keeps-the-other-group-fixed](../../fixtures/choice-groups/a-named-selector-keeps-the-other-group-fixed),
[an-ordinary-link-selector-is-refused](../../fixtures/choice-groups/an-ordinary-link-selector-is-refused),
[a-parallel-dispatch-selector-is-refused](../../fixtures/choice-groups/a-parallel-dispatch-selector-is-refused),
[an-exhausted-source-bare-selector-is-refused](../../fixtures/choice-groups/an-exhausted-source-bare-selector-is-refused),
[a-deferral-preserves-a-fixed-and-an-open-group](../../fixtures/choice-groups/a-deferral-preserves-a-fixed-and-an-open-group),
[a-deferral-preserves-two-named-selectors](../../fixtures/choice-groups/a-deferral-preserves-two-named-selectors),
[a-deferral-keeps-later-entry-relevance-beside-a-current-stub](../../fixtures/choice-groups/a-deferral-keeps-later-entry-relevance-beside-a-current-stub),
[an-entry-names-one-pick-for-each-open-group](../../fixtures/choice-groups/an-entry-names-one-pick-for-each-open-group),
[a-comma-list-is-an-invalid-pick](../../fixtures/choice-groups/a-comma-list-is-an-invalid-pick),
[two-picks-naming-one-group-are-refused](../../fixtures/choice-groups/two-picks-naming-one-group-are-refused),
[a-pick-must-name-an-alternative-at-a-path-entry](../../fixtures/cli/a-pick-must-name-an-alternative-at-a-path-entry),
[a-malformed-selector-preempts-an-invalid-pick](../../fixtures/choice-groups/a-malformed-selector-preempts-an-invalid-pick),
[an-invalid-pick-preempts-missing-groups](../../fixtures/choice-groups/an-invalid-pick-preempts-missing-groups),
[missing-groups-are-reported-together](../../fixtures/choice-groups/missing-groups-are-reported-together),
[a-named-dispatch-keeps-one-group-open](../../fixtures/choice-groups/a-named-dispatch-keeps-one-group-open),
and [a-dispatch-leaving-two-groups-open-is-refused](../../fixtures/choice-groups/a-dispatch-leaving-two-groups-open-is-refused).

## Next

[Substitution](substitution.md)
