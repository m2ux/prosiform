# Briefs

What a dispatched document tells the agent that dispatches it.

## Why

A [**dispatch**](../glossary.md#references) hands a document to a sub-agent as a [**bundle**](../glossary.md#day-one-terms) of its own. Some of that document is meant for the dispatching agent: an input to write down, a check to run first. A [**brief**](../glossary.md#sources) is the part the run carries into the dispatching bundle, around the dispatch.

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

## The basics

- **A preset names the brief.**
  A [**preset**](../glossary.md#sources) of the dispatch's [**target**](../glossary.md#references) holds `brief`, a fragment naming one section of the target's own document ([Frontmatter](frontmatter.md#brief)).
- **A dispatch carries the brief its presets put in force.**
  A brief in `default` is carried by every dispatch of the target. A brief in a named preset is carried by a dispatch whose link title selects that preset, and holds over `default`'s.
- **The dispatch is lifted into a sub-section.**
  It stands one heading level below the section writing the link, headed by the link's text. It holds the brief, and the dispatch line naming the target's bundle file.
- **The link points at the sub-section.**
  It is published where its author wrote it, without its mark and with its title as authored.
- **The target's own bundle is unchanged.**
  It carries the brief's section as it carries any other.
- **A brief belongs to a dispatch alone.**
  A `brief` in force for a link that is no dispatch has no effect. A dispatch with no brief in force publishes as [Operators](operators.md#what-each-mark-publishes) states.
- **The guide tells an agent what to do with a brief.**
  `pf` prints the [**guide**](../glossary.md#the-act-and-the-artifact) for the agent following a bundle ([Invocation](../../invocation.md#guide)).

## In depth

### Where a brief stands

A brief may hold child sections and [**composition directives**](../glossary.md#references). Here `Given` composes a section of `rules.md` and holds a child section, `Case`:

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

- The sub-section's body runs in one order: the brief's lead content, which stands above its first heading, then the dispatch line. The brief's child sections and the sections its directives compose come last, each one heading level below the sub-section.
- The dispatch line stands under no heading the brief emits.
- The sub-section's heading stands in place of the brief's own.
- The sub-section follows its section's own content and its [**destination sections**](../glossary.md#selection-and-arrangement) ([Composition](composition.md#where-it-lands)), then its [**dispatch-set sub-section**](../glossary.md#references). It precedes the section's child sections. Lifted sub-sections and [pick sub-sections](choices.md#a-picking-dispatch) stand in the order their first links are written.
- Two `⇉` links in one section with the same text and the same [effective selection](dispatch.md#what-a-dispatch-changes) share one sub-section and one copy of the brief. So do two naming one target with the same title tags, under the first one's text, as they share one [**destination**](../glossary.md#addressing).
- A `⫽` link whose [**set**](../glossary.md#references) names one effective selection is lifted as a `⇉` link is.
- A dispatching diagram link whose target has a brief in force points at the sub-section, and its label drops the dispatch mark ([Diagram Links](diagram-links.md#operators-and-titles)).
- A lifted heading may read like an authored one ([Dispatch](dispatch.md#generated-headings)).

### How a brief is bundled

- The run bundles a brief as a `↳` composition of its section, under the presets its dispatch selects ([Composition](composition.md#composed-content)).
- The targets its links name join the dispatching bundle's [**closure**](../glossary.md#references). The links resolve through the `subst` pairs of the presets the dispatch selects, layered over the target's `default`, as a [**contribution**](../glossary.md#selection-and-arrangement)'s do ([Composition](composition.md#presets-and-substitution)).
- Every dispatch of a briefed target carries a complete copy of the brief. The copies are alike but for the links each dispatch's own presets route, and a copy's headings take the heading level the copy stands at.
- Each copy counts the [**alternatives**](../glossary.md#sources) in force for it ([Choices](choices.md#choice-groups)).
- A link the brief writes to one of its own child sections points at that child in the same copy.
- A region a `↳` composition copies more than once shares its dispatches. A later copy points them at the places the first copy gave them, where they name the same targets. A copy whose presets route them elsewhere places its own.
- Two copies routing one briefed dispatch to different targets are refused: one heading would name two bundles.

### Dispatches a brief writes

- A dispatch a brief writes has a bundle of its own and publishes where the brief writes it. It is never a member of a dispatch set around the brief.
- Its own brief is lifted by the same rules, one heading level below the sub-section holding the outer brief, after the outer brief.
- The `⫽` links of the brief's lead content form one dispatch set, and those of each child section form another ([Dispatch](dispatch.md#dispatch-sets)).
- A brief whose dispatches carry briefs leading back to it is refused, as is one composing the section that dispatches it. Its [**diagnostic**](../glossary.md#checking-and-delivery) names the chain, as `guide.md`, `a.md`, `b.md`, `a.md`, and the dispatch closing it.
- The run walks the dispatches each brief writes before it fits a sub-section to a heading level, so a loop is reported as a cycle wherever it starts. A section a brief composes past H6 still fails as [Composition](composition.md#what-is-refused) states.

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

- One member carrying a brief lifts every member of its dispatch-set sub-section into a sub-section of its own. Each stands one heading level below the dispatch set's heading, is headed by its link text, and keeps the written order.
- A briefed member's sub-section holds the brief's lead content, then its own dispatch line, then the brief's sections one heading level further down.
- A member carrying no brief holds its dispatch line alone, so no line stands beneath another member's headings.
- A dispatch set with no briefed member lists bare lines ([Dispatch](dispatch.md#dispatch-sets)).

### A brief on a picking dispatch

A [picking dispatch](choices.md#a-picking-dispatch) leaves one [**choice group**](../glossary.md#sources) open. `stage.md` declares a brief in `default` beside two alternatives:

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

`guide.md` writes `[⇉ Stage](stage.md "?")` in its `Plan` section:

```markdown
## Plan

1. [Stage](#stage "?")

### Stage

Name the work before you dispatch.

[⇉ Stage](stage-Task.bundle.md) — One pull request's worth of work.
[⇉ Stage](stage-Epic.bundle.md) — Lists its tasks in a Work Breakdown table.
```

*From [a-picking-dispatch-carries-its-brief-around-its-pick-lines](../../fixtures/dispatch-brief/a-picking-dispatch-carries-its-brief-around-its-pick-lines).*

- The brief's lead content stands above the pick lines and its child sections beneath them, in the pick sub-section.
- The brief is declared in `default` or in an ordinary preset. A brief any alternative declares is refused, an alternative of a choice group the link's title fixes among them.
- The brief bundles under the fixed alternatives and the ordinary presets the link's title names, with no member of the open choice group.
- A brief that needs the open choice group is refused, as one writing a link that each of its alternatives routes.

In the [local-choice-groups example](../../example/local-choice-groups/README.md#dispatch-and-deferral), the [component and test entry](../../example/local-choice-groups/entry.md) carries a `Contract` brief around the lines of a test choice. The [harness and profile entry](../../example/local-choice-groups/harness-profiles/entry.md) does so with either choice group open.

## What is refused

[Frontmatter](frontmatter.md#brief) states the refusal of a `brief` value that is no fragment of its own document.

| Situation | Code | What to change |
| --- | --- | --- |
| Two presets one dispatch selects name different briefs; the refusal names both presets | `E_INVALID_USAGE` | Select one preset, or name one brief in both. |
| The brief in force names a heading its document lacks | `E_TARGET_NOT_FOUND` | Name a heading the document carries. |
| The brief in force writes a fragment no reference decodes | `E_INVALID_CONVERSION_METADATA` | Write the fragment as a link to that heading writes it. |
| A lifted sub-section, or a heading a brief emits, would stand past H6 | `E_HEADING_DEPTH_OVERFLOW` | Dispatch from a shallower section, or flatten the brief. |
| Two briefed dispatches write one link text for different effective selections | `E_HEADING_COLLISION` | Give each dispatch a text of its own. |
| Two copies of a composed region route one briefed dispatch to different targets | `E_HEADING_COLLISION` | Route it alike in both copies, or write it outside the region. |
| A brief composes a section titled as one of its own child sections | `E_HEADING_COLLISION` | Rename the child, or compose a section titled otherwise. |
| A brief's dispatches carry briefs leading back to it | `E_DISPATCH_CYCLE` | Take one dispatch on the chain out of its brief. |
| A brief composes the section holding the dispatch that carries it | `E_DISPATCH_CYCLE` | Compose a section that does not hold the dispatch. |
| A brief on a picking dispatch needs a member of the open choice group | `E_ALTERNATIVE_UNRESOLVED` | Make the brief independent of that choice group. |
| A brief on a picking dispatch is declared by an alternative | `E_ALTERNATIVE_UNRESOLVED` | Declare it in `default` or an ordinary preset. |

## Contract

The design states these rules under *Dispatch briefs* in [Link classification and resource handling](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#link-classification-and-resource-handling), and the `brief` field in [Conversion metadata](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#conversion-metadata). The fixtures under [`fixtures/dispatch-brief`](../../fixtures/dispatch-brief) hold a build to them, among them:

- [a-brief-in-a-named-preset-is-carried-by-the-dispatch-selecting-it](../../fixtures/dispatch-brief/a-brief-in-a-named-preset-is-carried-by-the-dispatch-selecting-it)
- [a-set-of-one-briefed-target-is-lifted-as-a-dispatch](../../fixtures/dispatch-brief/a-set-of-one-briefed-target-is-lifted-as-a-dispatch)
- [each-brief-follows-its-own-dispatch-s-presets](../../fixtures/dispatch-brief/each-brief-follows-its-own-dispatch-s-presets)
- [one-brief-dispatched-at-two-depths-is-copied-at-each](../../fixtures/dispatch-brief/one-brief-dispatched-at-two-depths-is-copied-at-each)
- [a-brief-s-links-to-its-own-children-point-at-its-copy](../../fixtures/dispatch-brief/a-brief-s-links-to-its-own-children-point-at-its-copy)
- [a-brief-s-links-are-followed-into-the-dispatching-bundle](../../fixtures/dispatch-brief/a-brief-s-links-are-followed-into-the-dispatching-bundle)
- [a-briefed-set-member-s-brief-dispatches-inside-the-member](../../fixtures/dispatch-brief/a-briefed-set-member-s-brief-dispatches-inside-the-member)
- [a-brief-s-sections-each-place-their-own-dispatches](../../fixtures/dispatch-brief/a-brief-s-sections-each-place-their-own-dispatches)
- [a-cycle-of-briefs-is-refused](../../fixtures/dispatch-brief/a-cycle-of-briefs-is-refused)
- [a-click-dispatch-to-a-target-declaring-a-brief-points-at-its-sub-section](../../fixtures/dispatch-brief/a-click-dispatch-to-a-target-declaring-a-brief-points-at-its-sub-section)
- [a-brief-retains-fixed-groups](../../fixtures/choice-groups/a-brief-retains-fixed-groups)
- [an-open-group-dependent-brief-is-refused](../../fixtures/choice-groups/an-open-group-dependent-brief-is-refused)
- [an-alternative-declared-brief-is-refused](../../fixtures/choice-groups/an-alternative-declared-brief-is-refused)

## Next

[Models](models.md)
