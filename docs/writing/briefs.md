# Briefs

What a dispatched document tells the agent that dispatches it.

## Why

A [**dispatch**](../glossary.md#references) hands a document to a sub-agent as a [**bundle**](../glossary.md#day-one-terms) of its own, so the bundle writing the link carries none of it. Some of that document is meant for the agent doing the dispatching: an input to write down, a check to run first. A [**brief**](../glossary.md#sources) is the part a document names for that agent, and the run carries it into the dispatching bundle, around the dispatch.

## Example

`investigate.md` names its `Given` [**section**](../glossary.md#day-one-terms) as its brief:

```markdown
---
prosiform:
  default:
    brief: "#given"
---
# Investigate

## Given

Write the case number to the case file before you dispatch.

## Steps

1. Read the case file.
```

`guide.md` dispatches it from one step of its `Plan` section:

```markdown
## Plan

Look first, then hand it over.

1. [⇉ Investigate](investigate.md)
2. Finish.

### Notes

Plan notes.
```

The entry's bundle carries the brief in a sub-section of `Plan`, and the step points at it:

```markdown
## Plan

Look first, then hand it over.

1. [Investigate](#investigate)
2. Finish.

### Investigate

Write the case number to the case file before you dispatch.

[⇉ Investigate](investigate.bundle.md)

### Notes

Plan notes.
```

*From [a-dispatch-to-a-target-declaring-a-brief-is-lifted-into-a-sub-section](../../fixtures/dispatch-brief/a-dispatch-to-a-target-declaring-a-brief-is-lifted-into-a-sub-section).*

The run also writes `investigate.bundle.md`, which carries `Given` and `Steps` as `investigate.md` wrote them.

## The basics

- **A preset names the brief.**
  A [**preset**](../glossary.md#sources) of the dispatch's [**target**](../glossary.md#references) holds `brief`, a fragment naming one section of the target's own document, as `brief: "#given"`. [Frontmatter](frontmatter.md#brief) states the field's shape.
- **A dispatch carries the brief its presets put in force.**
  A brief in `default` is carried by every dispatch of the target. A brief in a named preset is carried by a dispatch whose link title selects that preset, and it holds over the brief `default` names.
- **The dispatch is lifted into a sub-section.**
  The sub-section stands one heading level below the section writing the link, and the link's text heads it. It holds the brief, and the dispatch line naming the target's bundle file.
- **The link points at the sub-section.**
  It is published where its author wrote it, without its mark and with its title as authored.
- **The target's own bundle is unchanged.**
  It carries the brief's section as it carries any other.
- **A dispatch with no brief in force is an ordinary dispatch.**
  It publishes as [Operators](operators.md#what-each-mark-publishes) states.
- **A brief belongs to a dispatch alone.**
  A `brief` in force for a link that is no dispatch has no effect.
- **The guide tells an agent what to do with a brief.**
  `pf` prints the [**guide**](../glossary.md#the-act-and-the-artifact) for the agent following a bundle, as [Invocation](../../invocation.md#guide) states. This page states what the run writes.

## In depth

### Where a brief stands

A brief may hold child sections and [**composition directives**](../glossary.md#references). Here the `Given` section of `investigate.md` composes a section of `rules.md` and holds a child section, `Case`:

```markdown
## Given

Write the case number to the case file, then [↳ Tests](rules.md#tests).

### Case

The case number is on the ticket.
```

The dispatching bundle places both beneath the dispatch line:

```markdown
### Investigate

Write the case number to the case file, then [Tests](#rules).

[⇉ Investigate](investigate.bundle.md)

#### Tests

##### Rules

Run the tests.

#### Case

The case number is on the ticket.
```

*From [a-brief-s-sections-follow-its-dispatch-line](../../fixtures/dispatch-brief/a-brief-s-sections-follow-its-dispatch-line).*

- **The sub-section's body runs in one order.**
  First comes the brief's lead content, the content above its first heading. Then comes the dispatch line. Then come the brief's child sections and the sections its directives compose, each one heading level below the sub-section.
- **The dispatch line stands under no heading the brief emits.**
  Its reader therefore meets the brief's lead content first.
- **The brief's own heading gives way.**
  The sub-section's heading, the link's text, stands in its place.
- **The sub-section has a fixed place in its section.**
  It follows the section's own content and its [**destination sections**](../glossary.md#selection-and-arrangement), which [Composition](composition.md#where-it-lands) places there. It precedes the section's child sections. It follows the section's [**dispatch-set sub-section**](../glossary.md#references). Lifted sub-sections and [pick sub-sections](choices.md#a-picking-dispatch) then stand in the order their first links are written.
- **Links alike share one sub-section.**
  Two `⇉` links in one section with the same text and the same [effective selection](dispatch.md#what-a-dispatch-changes) share one sub-section and one copy of the brief. So do two naming one target with the same title tags, under the first one's text, as they share one [**destination**](../glossary.md#addressing).
- **A dispatch set of one is a single dispatch.**
  A `⫽` link whose [**set**](../glossary.md#references) names one effective selection is lifted as a `⇉` link is.
- **A diagram link is lifted too.**
  A dispatching diagram link whose target has a brief in force points at the sub-section. Its node or class label drops the dispatch mark, as [Diagram Links](diagram-links.md#operators-and-titles) states.
- **A lifted heading may read like an authored one.**
  [Dispatch](dispatch.md#generated-headings) states how both publish.

### How a brief is bundled

- **A brief is bundled as a composition is.**
  The run bundles it as a `↳` composition of its section, under the presets its dispatch selects. [Composition](composition.md#composed-content) states what a composed section carries.
- **Its links are followed.**
  The targets they name join the dispatching bundle's [**closure**](../glossary.md#references). The links resolve through the `subst` pairs of the presets the dispatch selects, layered over the target's `default`. [Composition](composition.md#presets-and-substitution) states that rule for a [**contribution**](../glossary.md#selection-and-arrangement).
- **Each dispatch carries its own copy.**
  Every dispatch of a briefed target carries a complete copy of the brief. The copies are alike in content but for the links each dispatch's own presets route. A copy's headings take the heading level the copy stands at.
- **Each copy counts its own choices.**
  [Choices](choices.md#choice-groups) states how each copy counts the [**alternatives**](../glossary.md#sources) in force for it.
- **A link to the brief's own child stays in the copy.**
  A link the brief writes to one of its own child sections points at that child in the same copy.
- **A region composed more than once shares its dispatches.**
  A region a `↳` composition copies more than once is the exception. A later copy points its dispatches at the places the first copy gave them, where they name the targets the first copy's dispatches name. A copy whose presets route them elsewhere places its own.
- **Two copies cannot route one briefed dispatch apart.**
  Each route carries its own brief around its own dispatch line, so the two need a sub-section each. Both take their heading from the one link text the copies share, so one heading would name two bundles. The run refuses it.

### Dispatches a brief writes

- **A dispatch a brief writes is a dispatch of its own.**
  It has a bundle of its own and publishes where the brief writes it. It is never a member of a dispatch set around the brief.
- **Its own brief is lifted by the same rules.**
  That sub-section stands one heading level below the one holding the outer brief, after the outer brief.
- **Each section of a brief places its own dispatches.**
  The `⫽` links of the brief's lead content form one dispatch set, and those of each child section form another, as [Dispatch](dispatch.md#dispatch-sets) states for any section.
- **A loop of briefs is refused.**
  A brief whose dispatches carry briefs leading back to it would be lifted inside itself without end. The run publishes nothing. Its [**diagnostic**](../glossary.md#checking-and-delivery) names the chain, as `guide.md`, `a.md`, `b.md`, `a.md`, and the dispatch closing it.
- **A brief cannot compose the section that dispatches it.**
  The run refuses it as it refuses a loop of briefs.
- **The loop is found before any heading level is fitted.**
  The run walks the dispatches each brief writes before it fits a sub-section to a heading level. A loop through briefs is therefore reported as a cycle wherever it starts. A section a brief composes past H6 still fails as [Composition](composition.md#what-is-refused) states.

### Briefs in a dispatch set

`guide.md` writes a dispatch set of two. `investigate.md` declares a brief and `review.md` declares none:

```markdown
## Plan

Start both.

- [⫽ Investigate](investigate.md)
- [⫽ Review](review.md)
```

Each member takes a sub-section of its own under the dispatch set's heading:

```markdown
## Plan

Start both.

- [Investigate](#⫽-dispatch-set)
- [Review](#⫽-dispatch-set)

### ⫽ Dispatch Set

#### Investigate

Write the case number to the case file before you dispatch.

[⇉ Investigate](investigate.bundle.md)

#### Review

[⇉ Review](review.bundle.md)
```

*From [a-set-publishes-each-briefed-member-as-its-brief-and-its-line](../../fixtures/dispatch-brief/a-set-publishes-each-briefed-member-as-its-brief-and-its-line).*

- **One briefed member lifts every member.**
  In a dispatch-set sub-section holding a member that carries a brief, every member is lifted into a sub-section of its own. Each stands one heading level below the dispatch set's heading, is headed by its link text, and keeps the dispatch set's written order.
- **A briefed member holds its brief around its line.**
  Its sub-section holds the brief's lead content, then the member's own dispatch line, then the brief's sections one heading level further down.
- **A member carrying no brief holds its line alone.**
  Its sub-section holds its dispatch line and nothing else.
- **Each line stays with its brief.**
  No dispatch line stands beneath another member's headings.
- **A dispatch set with no briefed member lists bare lines.**
  [Dispatch](dispatch.md#dispatch-sets) states that form.

### A brief on a picking dispatch

A [picking dispatch](choices.md#a-picking-dispatch) leaves one [**choice group**](../glossary.md#sources) open, and its section gains a pick sub-section listing one line for each alternative of that choice group. `stage.md` declares a brief in `default` beside two alternatives:

```yaml
prosiform:
  default:
    brief: "#given"
  Task:
    choice: One pull request's worth of work.
    group: {task: 2}
  Epic:
    choice: Lists its tasks in a Work Breakdown table.
    group: {epic: 2}
```

`guide.md` writes `[⇉ Stage](stage.md "?")` in its `Plan` section, and the brief's lead content stands above the pick lines:

```markdown
## Plan

1. [Stage](#stage "?")

### Stage

Name the work before you dispatch.

[⇉ Stage](stage-Task.bundle.md) — One pull request's worth of work.
[⇉ Stage](stage-Epic.bundle.md) — Lists its tasks in a Work Breakdown table.
```

*From [a-picking-dispatch-carries-its-brief-around-its-pick-lines](../../fixtures/dispatch-brief/a-picking-dispatch-carries-its-brief-around-its-pick-lines).*

- **The brief stands around the pick lines.**
  Its lead content stands above them and its child sections beneath them, in the pick sub-section.
- **The brief is declared outside the alternatives.**
  It is declared in `default` or in an ordinary preset. A brief any alternative declares is refused, an alternative of a choice group the link's title fixes among them.
- **The brief is bundled with no member of the open choice group.**
  It bundles under the fixed alternatives and the ordinary presets the link's title names. Its content and its routing are therefore independent of the choice still to be made.
- **A brief that needs the open choice group is refused.**
  A brief writing a link that each alternative of the open choice group routes is one such brief.

Two examples show a brief that depends on no choice group:

- **Component and test.**
  The [component and test entry](../../example/local-choice-groups/entry.md) carries a `Contract` brief around the lines of a test choice, with the component fixed. The four bundles it dispatches with both alternatives selected keep complete component and test definitions.
- **Harness and profile.**
  The [harness and profile entry](../../example/local-choice-groups/harness-profiles/entry.md) shows the same with either choice group open. Neither dispatch opens both.

The [example's README](../../example/local-choice-groups/README.md#dispatch-and-deferral) links the sources and the byte-checked bundles.

## What is refused

A `brief` value that is no fragment of its own document is refused where it is declared, as [Frontmatter](frontmatter.md#brief) states.

| Situation | Code | What to change |
| --- | --- | --- |
| Two presets one dispatch selects name different briefs; the refusal names both presets | `E_INVALID_USAGE` | Select one of the two presets, or name one brief in both. |
| The brief in force names a heading its document lacks | `E_TARGET_NOT_FOUND` | Name a heading the target's document carries. |
| The brief in force writes a fragment no reference decodes | `E_INVALID_CONVERSION_METADATA` | Write the fragment as a link to that heading writes it. |
| A lifted sub-section, or a heading a brief emits, would stand past H6 | `E_HEADING_DEPTH_OVERFLOW` | Write the dispatch in a shallower section, or flatten the brief. |
| Two briefed dispatches write one link text for different effective selections | `E_HEADING_COLLISION` | Give each dispatch a text of its own. |
| Two copies of a composed region route one briefed dispatch to different targets | `E_HEADING_COLLISION` | Route the dispatch alike in both copies, or write it outside the composed region. |
| A brief composes a section titled as one of its own child sections | `E_HEADING_COLLISION` | Rename the child section, or compose a section with another title. |
| A brief's dispatches carry briefs leading back to it | `E_DISPATCH_CYCLE` | Take one dispatch on the chain out of its brief. |
| A brief composes the section holding the dispatch that carries it | `E_DISPATCH_CYCLE` | Compose a section that does not hold the dispatch. |
| A brief on a picking dispatch needs a member of the open choice group | `E_ALTERNATIVE_UNRESOLVED` | Make the brief independent of that choice group. |
| A brief on a picking dispatch is declared by an alternative | `E_ALTERNATIVE_UNRESOLVED` | Declare the brief in `default` or in an ordinary preset. |

## Contract

The contract design states these rules under Dispatch briefs in [Link classification and resource handling](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#link-classification-and-resource-handling). It states the `brief` field in [Conversion metadata](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#conversion-metadata).

The fixtures under [`fixtures/dispatch-brief`](../../fixtures/dispatch-brief) hold a build to them. Beside the four quoted above:

- **Selection.**
  [a-brief-in-a-named-preset-is-carried-by-the-dispatch-selecting-it](../../fixtures/dispatch-brief/a-brief-in-a-named-preset-is-carried-by-the-dispatch-selecting-it) and [a-set-of-one-briefed-target-is-lifted-as-a-dispatch](../../fixtures/dispatch-brief/a-set-of-one-briefed-target-is-lifted-as-a-dispatch).
- **Copies.**
  [each-brief-follows-its-own-dispatch-s-presets](../../fixtures/dispatch-brief/each-brief-follows-its-own-dispatch-s-presets), [one-brief-dispatched-at-two-depths-is-copied-at-each](../../fixtures/dispatch-brief/one-brief-dispatched-at-two-depths-is-copied-at-each) and [a-brief-s-links-to-its-own-children-point-at-its-copy](../../fixtures/dispatch-brief/a-brief-s-links-to-its-own-children-point-at-its-copy).
- **Links followed.**
  [a-brief-s-links-are-followed-into-the-dispatching-bundle](../../fixtures/dispatch-brief/a-brief-s-links-are-followed-into-the-dispatching-bundle).
- **Dispatches a brief writes.**
  [a-briefed-set-member-s-brief-dispatches-inside-the-member](../../fixtures/dispatch-brief/a-briefed-set-member-s-brief-dispatches-inside-the-member), [a-brief-s-sections-each-place-their-own-dispatches](../../fixtures/dispatch-brief/a-brief-s-sections-each-place-their-own-dispatches) and [a-cycle-of-briefs-is-refused](../../fixtures/dispatch-brief/a-cycle-of-briefs-is-refused).
- **Diagrams.**
  [a-click-dispatch-to-a-target-declaring-a-brief-points-at-its-sub-section](../../fixtures/dispatch-brief/a-click-dispatch-to-a-target-declaring-a-brief-points-at-its-sub-section).
- **Picking dispatches.**
  [a-brief-retains-fixed-groups](../../fixtures/choice-groups/a-brief-retains-fixed-groups), [an-open-group-dependent-brief-is-refused](../../fixtures/choice-groups/an-open-group-dependent-brief-is-refused) and [an-alternative-declared-brief-is-refused](../../fixtures/choice-groups/an-alternative-declared-brief-is-refused).

## Next

[Models](models.md)
