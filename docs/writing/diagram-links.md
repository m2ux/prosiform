# Diagram Links

How a Mermaid diagram's links join the bundle.

## Why

A workflow is often drawn as a diagram whose nodes stand for its documents. `pf` reads a Mermaid diagram's link lines as links, so a node leads into the [**bundle**](../glossary.md#day-one-terms) as a link in prose does.

## Example

`guide.md` holds a `mermaid` block with two link lines, the second on a node opening with the dispatch mark:

```text
flowchart LR
    Rules[Rules] --> Intake[⇉ Intake]
    click Rules "rules.md"
    click Intake href "intake.md" "checks"
```

`intake.md` declares a preset named `checks`. Run as `pf -o out guide.md`, the entry's bundle carries the block with both destinations changed:

```text
flowchart LR
    Rules[Rules] --> Intake[⇉ Intake]
    click Rules "#rules"
    click Intake href "intake-checks.bundle.md" "checks"
```

The entry's bundle carries `rules.md` under the heading `Rules`. `intake.md` has a bundle of its own, under the preset the tooltip selects.

## The basics

- **A link line's destination is a reference.**
  Inside a fenced block whose info string opens with `mermaid`, the run follows each destination a link line names as it follows any [**reference**](../glossary.md#day-one-terms).
- **The destination changes and the rest is kept.**
  The run [**rewrites**](../glossary.md#addressing) the destination's characters, as it does for a Markdown link. The rest of the block keeps its source text, but for what [What is carried as written](#what-is-carried-as-written) lists.
- **`click` is the common line.**
  `click <node> href "<destination>"` is read in every diagram. [Link lines](#link-lines) lists the other forms.
- **The element's text is the link's text.**
  A `click` line or a class diagram's `link` line is drawn on a diagram element. Marks opening that element's text state the link's [**operator**](../glossary.md#references).
- **The tooltip is the link's title.**
  The tags of the quoted tooltip after the destination select [**presets**](../glossary.md#sources). A link carrying no tooltip selects `default` alone: a diagram's labels supply no preset tags.
- **One element carries one link.**
  A second link line naming the element is refused.
- **Each link counts against the `links` budget.**
  [Invocation](../../invocation.md#budgets) states the budget.
- **A diagnostic names a diagram link by its keyword and node.**
  A [**diagnostic**](../glossary.md#checking-and-delivery) on the link above reads `click Intake`.

## In depth

### Link lines

| Line | Diagram | Its destination |
| --- | --- | --- |
| `click <node> href "<destination>"` | any diagram | the quoted text after `href` |
| `click <node> "<destination>"` | any diagram but a Gantt chart | the first quoted text |
| `link <class> "<destination>"` | a class diagram | the quoted text |
| `link <actor>: <label> @ <destination>` | a sequence diagram | the trimmed text after the first `@` |
| `links <actor>: {…}` | a sequence diagram | each string value of the object |

- The diagram's type is the word its text opens on, once front matter, `%%{…}%%` directives and `%%` comments are set aside.
- A line beginning `link` outside a class diagram and a sequence diagram is carried as written.
- Keywords match in any letter case, and keep the case their author wrote.
- One line may hold several statements, each ending at a `;` outside a quoted string. The run follows each `click` statement and each class diagram `link` statement among them.
- A sequence diagram's destinations spell their fragment `#35;<slug>`, since Mermaid's sequence lexer reads a bare `#` as opening a comment.
- A sequence line is read as Mermaid reads it: a `link` destination ends at the first `;`, and a `links` key written twice names its last value alone.
- A Gantt `click` has one form, `click <task> href "<destination>"`, which states no operator and no title. The rewritten destination is what the click opens.
- A Gantt `click` in any other form opens nothing in Mermaid. One naming a local Markdown document is refused, and the diagnostic names its line. One naming a remote address is carried as written.
- Mermaid keeps one link for each element, from the last line naming it. A second line is refused wherever either points, a `click` and a `link` naming one class among them. The diagnostic names its own line and the earlier one.
- A `links` value is one object of strings.

### Operators and titles

| Element | Link line | Read as |
| --- | --- | --- |
| `Intake[⇉ Intake]` | `click Intake href "activities/intake.md"` | a dispatch |
| `Intake[¬ Intake]` | `click Intake "activities/intake.md" "?"` | a deferral leaving the pick to the agent |
| `Intake[Intake]` | `click Intake "activities/intake.md" "checks"` | an ordinary link selecting `checks` |

- A flowchart node's text is the text between its shape's brackets, as `Intake[⇉ Intake]` or `Intake(["⇉ Intake"])`, or the `label` of its `@{…}` metadata. It is read without its quotes or a Markdown string's backticks. The last text a node is given is the text read.
- A class's text is the label its `class` statement declares, as `class Intake["⇉ Intake"]`.
- Marks followed by a blank are read as [Operators](operators.md#combinations) states for a link's text, with the same combinations accepted and refused. A mark followed directly by text, as in `Intake[⇉Intake]`, opens no operator.
- A node no shape gives text, and a class declaring no label, is drawn with its name. A link on one carries no operator, and neither does a link in any other diagram.
- The tooltip is read as a link title: [Presets](presets.md#title-grammar) states how its tags select presets, and [Choices](choices.md#the-pick-token) the [**pick token**](../glossary.md#references) it may carry.
- A tooltip tag stating operator marks is refused, as `"⇉"`, `"¬ ?"` or the `⇉` of `"⇉, checks"`. The diagnostic names the link and its line.
- A sequence diagram's `link` and `links` lines carry no tooltip and are drawn on no element. They carry no title and no operator, and select `default` alone.
- A destination is published as [Operators](operators.md#what-each-mark-publishes) states for its mark.
- An element pointing into its own bundle drops its marks. A composing element does, pointing at its [**contribution**](../glossary.md#selection-and-arrangement) ([Composition](composition.md#where-it-lands)). So does a dispatching element pointing at a sub-section of the same bundle: a [dispatch set's](dispatch.md#dispatch-sets), a [brief's](briefs.md#where-a-brief-stands) or a [picking dispatch's](choices.md#a-picking-dispatch).
- An element pointing at a bundle file keeps its `⇉`, which marks a link to a dispatched bundle.
- A deferring element keeps its text as written, and its link points at the deferred document's path.

### What is carried as written

The tooltip and the rest of the block keep their source text, with three exceptions:

- the text of an element that drops its marks ([Operators and titles](#operators-and-titles))
- the run's names a deferring link's tooltip gains ([Presets](presets.md#what-a-deferral-carries)); with no tooltip, they are written as one, after the destination
- the comment naming a dispatch's model ([Models](models.md#where-the-model-is-published))

Each of these is carried as written and opens nothing:

- a `click` naming a callback
- a destination naming a document that declares nothing, or naming no document
- a C4 diagram's `$link`

A Kanban ticket's link, and an `<a>` element Mermaid draws in a label, are not followed. One naming a local Markdown document is refused, so its author writes it as a `click`. One naming a remote address is carried as written.

An `<a>` element Mermaid draws as text is carried as written. Mermaid draws none in a `click` tooltip or a class diagram's `link` tooltip. It draws none in a sequence, pie, timeline, journey, Gantt, quadrant, Git, XY, Sankey, packet, radar, treemap or C4 diagram.

## What is refused

| Situation | Code | What to change |
| --- | --- | --- |
| A `click` or class diagram `link` line names an element an earlier line already links | `E_UNSUPPORTED_CONSTRUCT` | Keep one link line for the element. |
| A tooltip tag states operator marks | `E_UNSUPPORTED_CONSTRUCT` | Write the marks at the start of the element's text. |
| An element's text opens with marks, or its operator names a target, that [Operators](operators.md#combinations) refuses | `E_UNSUPPORTED_CONSTRUCT` | Write a combination and a target Operators accepts. |
| A Gantt `click` naming a local Markdown document carries a tooltip, a link target or a `;`, or names its destination without `href` | `E_UNSUPPORTED_CONSTRUCT` | Write `click <task> href "<destination>"` and nothing after it. |
| A `links` value is an array, or holds a value that is no string | `E_UNSUPPORTED_CONSTRUCT` | Write one object whose every value is a string. |
| A Kanban ticket's link, or an `<a>` element in a node label, names a local Markdown document | `E_UNSUPPORTED_CONSTRUCT` | Write the link as a `click` line. |
| The run's links, diagram links among them, cross the `links` budget | `E_RESOURCE_LIMIT` | Raise `links` with `--budget` ([Invocation](../../invocation.md#budgets)). |

## Contract

The design states these rules under *Examples* in [Link classification and resource handling](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#link-classification-and-resource-handling), and how a title selects in [Presets](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#presets). These fixtures hold a build to them:

- [a-diagram-click-destination](../../fixtures/rewriting/a-diagram-click-destination)
- [a-flowchart-click-in-each-form](../../fixtures/rewriting/a-flowchart-click-in-each-form)
- [a-class-diagram-link-destination](../../fixtures/rewriting/a-class-diagram-link-destination)
- [a-sequence-diagram-link-and-links-line-destinations](../../fixtures/rewriting/a-sequence-diagram-link-and-links-line-destinations)
- [a-gantt-diagram-click-destination](../../fixtures/rewriting/a-gantt-diagram-click-destination)
- [a-diagram-link-keyword-in-any-case](../../fixtures/rewriting/a-diagram-link-keyword-in-any-case)
- [every-click-on-one-diagram-line](../../fixtures/rewriting/every-click-on-one-diagram-line)
- [a-sequence-diagram-destination-ending-at-a-semicolon](../../fixtures/rewriting/a-sequence-diagram-destination-ending-at-a-semicolon)
- [a-sequence-diagram-links-line-repeating-a-key](../../fixtures/rewriting/a-sequence-diagram-links-line-repeating-a-key)
- [a-click-on-a-node-whose-text-opens-with-the-dispatch-mark-dispatches](../../fixtures/dispatch/a-click-on-a-node-whose-text-opens-with-the-dispatch-mark-dispatches)
- [a-click-on-a-node-whose-text-opens-with-the-deferral-mark-defers](../../fixtures/deferral/a-click-on-a-node-whose-text-opens-with-the-deferral-mark-defers)
- [a-class-diagram-link-reads-its-class-label-and-a-class-with-none-carries-no-operator](../../fixtures/reference/a-class-diagram-link-reads-its-class-label-and-a-class-with-none-carries-no-operator)
- [a-click-tooltip-selects-presets-as-a-link-title](../../fixtures/reference/a-click-tooltip-selects-presets-as-a-link-title)
- [a-click-tooltip-of-the-dispatch-mark-is-refused](../../fixtures/dispatch/a-click-tooltip-of-the-dispatch-mark-is-refused)
- [local-diagram-labels-follow-their-published-destinations](../../fixtures/composition/local-diagram-labels-follow-their-published-destinations)
- [a-click-on-a-node-whose-text-opens-with-the-parallel-mark-joins-its-set](../../fixtures/parallel-dispatch/a-click-on-a-node-whose-text-opens-with-the-parallel-mark-joins-its-set)
- [a-diagram-mark-identifies-a-bundle-handoff-rather-than-a-local-section](../../fixtures/dispatch-brief/a-diagram-mark-identifies-a-bundle-handoff-rather-than-a-local-section)
- [a-click-naming-no-diagram-destination-is-text](../../fixtures/reference/a-click-naming-no-diagram-destination-is-text)
- [diagram-links-outside-the-forms-read](../../fixtures/reference/diagram-links-outside-the-forms-read)
- [a-link-line-in-another-diagram-is-text](../../fixtures/reference/a-link-line-in-another-diagram-is-text)
- [an-html-link-a-renderer-draws-as-no-link-is-text](../../fixtures/reference/an-html-link-a-renderer-draws-as-no-link-is-text)
- [a-second-click-on-one-node-is-refused](../../fixtures/reference/a-second-click-on-one-node-is-refused)
- [a-links-value-that-is-an-array](../../fixtures/reference/a-links-value-that-is-an-array)
- [a-kanban-ticket-naming-a-local-document](../../fixtures/reference/a-kanban-ticket-naming-a-local-document)
- [a-gantt-click-carrying-a-tooltip-is-refused](../../fixtures/reference/a-gantt-click-carrying-a-tooltip-is-refused)
- [a-link-budget-crossed-by-diagram-clicks](../../fixtures/limits/a-link-budget-crossed-by-diagram-clicks)

## Next

[Frontmatter](frontmatter.md)
