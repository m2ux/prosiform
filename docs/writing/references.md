# References

Following a link is the whole of what a bundler does. A procedure says "adhering to the rules file", and the question is what that link means for the output: does the rules file travel inside the bundle, or is the sentence left as written?

Every link inside a source is a **reference**, and the run answers that question for each one before it bundles anything. Here one procedure carries four kinds of link, and only the first survives as a link into the bundle:

![modes/review.md and modes/rules.md on the left. On the right, the bundle: the first link rewritten to #tests, and the image, remote address and link to library/guide.md, which declares nothing, carried exactly as written.](../images/references.svg)

*The first link resolved and was rewritten. The other three are text, carried byte for byte, and the run warned once that the bundle names a resource.*

## Classification

A reference is a **dependency** when it carries no scheme and no authority and names a Markdown document, or a section of one, whose leading frontmatter declares `prosiform`. A dependency is followed, its content bundled, and the link rewritten to the destination the bundle gives its target, as [Destinations](../internals/destinations.md) states. A composition directive is a dependency whose target lands beneath the section writing it, as [Composition](composition.md) states.

The question is asked of the target, not of the source that links it. Where either file sits decides nothing, so one document reached by two sources is one answer, and a link may name a declaring document anywhere, even above the working directory.

A `subst` pair of the writing document's presets is asked first, on the identity the reference normalized to, as [The substitution mapping](../internals/selection.md#the-substitution-mapping) states: a reference a pair redirects is a dependency on the substitute, whatever its authored path names.

Everything else is carried as text and never opened:

| Reference | What happens |
| --- | --- |
| A link to a remote address | emitted as authored; no scheme is fetched or judged |
| A link to a document that declares nothing | emitted as authored; its frontmatter is read and nothing more, so it adds no content, no group and nothing to any source budget |
| A link to a document that does not exist | emitted as authored; nothing states the bundle answers for it |
| An image, whatever it names | emitted as authored; image syntax embeds, so a document named that way is not bundleable |
| A link to a non-Markdown file | emitted as authored |

A bundle carrying an image or a link to a non-Markdown file is still a successful run, and warns once with `W_RESOURCE_PORTABILITY` that a resource it names may not be found where the bundle is read.

```mermaid
flowchart TD
  Ref["a reference in selected content"] --> Scheme{"carries a scheme<br/>or an authority?"}
  Scheme -- yes --> Text["text: carried as authored, never opened"]
  Scheme -- no --> Mapped{"a subst key of the writing<br/>document names its identity?"}
  Mapped -- yes --> Sub["substitute: resolved from<br/>the key's document"]
  Mapped -- no --> Declares{"names a Markdown document<br/>that declares prosiform?"}
  Declares -- no --> Text
  Declares -- yes --> Dep["dependency: followed,<br/>bundled, rewritten"]
  Sub --> Dep
```

*Figure 1. A Subst Key Is Asked First, Then the Target's Declaration Decides What a Reference Becomes.*

## Selection by reference

Each inline or reference-style Markdown link occurrence supplies its own comma-separated preset names through its parsed title, preamble and operator-marked links among them. [Selection](../internals/selection.md#presets-in-force) defines complete-name matching and layering over the target's `default`. Substitution retains those tags and matches them against the substitute's own declarations. A diagram link's title is its quoted tooltip, as [Diagram links](#diagram-links) states. Image and external-reference titles supply no selection. A local link's title names presets alone, so a tag in it stating operator marks, marks alone or marks opening it before a blank, as `"⇉ fast"`, is refused with `E_UNSUPPORTED_CONSTRUCT`, naming the link and the line its block opens on: the marks open the link's text. A bare `?` or named `?group` token among those names selects no preset and leaves the pick to an agent, as [The pick token](#the-pick-token) states.

A reference with no fragment, or an empty one, selects the whole document: its body with its preamble, less frontmatter. A reference with a fragment selects one section — a document-level heading and its subsections, ending before the next heading of equal or higher level.

Only a heading names a section. A fragment is looked up in the original document's own heading index, exactly as spelled, so `#Run` and `#run` name different things. A fragment naming no heading in its document fails with `E_TARGET_NOT_FOUND`, one naming a heading nested inside a list or a block quote with `E_NESTED_SECTION_TARGET`, and one naming a slug two headings of the document share with `E_AMBIGUOUS_SOURCE_HEADING`. Each is reported ahead of a failure of the alternatives or presets the run's references pick and select, since the run selects every document before it reads their presets.

## Operators

An operator is a mark opening a link's text, followed by a space. A diagram link's text is the text of the element it is drawn on, as [Diagram links](#diagram-links) states. It states how the target is bundled, in place of the default.

| Mark | Name | States |
| --- | --- | --- |
| `¬` | **deferral** | the target is bundled by a run of its own |
| `⇉` | **dispatch** | a sub-agent follows the target |
| `⫽` | **parallel dispatch** | a sub-agent follows the target alongside the other `⫽` links of its section |
| `↳` | **composition** | the target's section is placed beneath the section writing the link |

An operator withholds what the link would otherwise add: the target contributes no content, no dependency through that link, and no group membership. Its target must still exist and must still name the heading it names, because a bundle an agent will follow is one that can succeed.

A mark on its own changes nothing but the link's own text. Placing one on the same link turns it into a dispatch, and the run publishes a second bundle rather than carrying the rules file:

![modes/review.md, rules.md and protocols/publish.md on the left. On the right, two bundles: the entry's, with a dispatch link to ../protocols/publish.bundle.md, and that bundle on its own holding Publish.](../images/dispatch.svg)

*The link keeps its mark and points at the bundle to follow, and `publish.md` contributes no content to the bundle that linked it.*

A mark followed directly by text opens no operator. `[⇉Sync](sync.md)` is an ordinary link whose text happens to begin with an arrow, and the mark stays in the published text.

Symbols are written together, and the one blank stands between the last of them and the link's text. A deferral combines with the [composition](composition.md) mark alone, so `[¬↳ Outputs](call.md#outputs)` is a deferred composition. A dispatch is bundled up front on its own, so `[¬⇉ Rules](rules.md)` states a dispatch no bundle publishes and is refused. A dispatch mark written against the composition mark, as in `[⇉↳ Outputs](call.md#outputs)`, is refused too: a dispatch sends the target to a sub-agent and a composition places it inline, so the two contradict. A blank between two symbols — `[¬ ⇉ Rules](rules.md)` or `[¬ ↳ Outputs](call.md#outputs)` — states no one operation and is refused, and so are two dispatch marks, `[⇉⫽ Rules](rules.md)`, which state two ways for one sub-agent to run. A link labelled with an arrow, `[→](call.md#outputs)` or `[¬→](call.md#outputs)`, is refused: composition is written with `↳`. An operator naming anything but a Markdown document or section that declares `prosiform` is refused on the same ground, and one naming a document that does not exist fails with `E_TARGET_NOT_FOUND`.

The published link carries its text without the marks and the blank after them, but a dispatch to a bundle file, which carries the dispatch mark and one blank. A deferral publishes its target's path from the folder the bundle is written into, so the bundle alone states where the target is, wherever its reader stands, and the link runs as written from that folder. A dispatch publishes a link to its target's bundle file, and a parallel set a link to its dispatch-set sub-section, which [Dispatch](dispatch.md) covers. Neither is rewritten to a destination inside the bundle, even where another reference carried the target into it: what one author withheld, another author's reference does not change.

```mermaid
flowchart TD
  Text["link text opens with marks"] --> Space{"a space follows<br/>the marks?"}
  Space -- no --> Plain["an ordinary link:<br/>the mark is text"]
  Space -- yes --> Second{"another symbol<br/>follows the space?"}
  Second -- "yes: ¬ ⇉ or ¬ ↳" --> Refused["refused: symbols<br/>are written together"]
  Second -- no --> Combined{"the marks written<br/>together"}
  Combined -- "¬⇉, ¬⫽, ⇉↳, ⫽↳ or ⇉⫽" --> Contradicts["refused: the marks<br/>cannot be carried out together"]
  Combined -- "¬, ⇉, ⫽, ↳ or ¬↳" --> Operator["an operator"]
  Operator --> Target{"names a Markdown document<br/>or section that declares?"}
  Target -- no --> RefusedToo["refused"]
  Target -- yes --> Withheld["withheld from this bundle,<br/>bundled as the mark states"]
```

*Figure 2. How a Mark at the Start of Link Text Is Read, and Where It Is Refused.*

## The pick token

Bare `?` and named `?group` tokens among a link's title tags are [pick tokens](../glossary.md#references). A named request identifies one complete normalized local choice group, as [Sources](sources.md#frontmatter) defines it: `?HARNESS` requests `harness`, while `?har` names a different group and `? harness` is malformed. A bare request opens every otherwise unresolved relevant group, the unnamed group among them, excluding groups fixed by explicit alternatives. Repeated equivalent requests and bare/named requests union by group. An exhausted bare request is invalid.

Requests are accepted on `¬` and `¬↳` deferrals, a `⇉` picking dispatch, and a command-line link entry. An ordinary link, immediate composition and a `⫽` dispatch-set member refuse them. The outer operator of a command-line entry is ignored; its title still supplies requests. A diagram link's tooltip supplies the same title grammar.

A named request must identify a declared relevant group that its title has left unfixed. Unknown, irrelevant, fixed and malformed requests are distinct refusals, naming the group and its alternatives or fixed member. Thus `codex, ?profile` fixes one group and opens another, while `codex, ?harness` contradicts a fixed harness group. Invalid requests in source titles fail with `E_UNSUPPORTED_CONSTRUCT`, exit 1, at the writing link; the same entry defects fail with `E_INVALID_USAGE`, exit 2. Each refusal publishes nothing.

A deferral may leave several groups open. Its published title retains authored fixed alternatives, ordinary tags and every bare or named request, then carries the run's allowed names under [Selection](../internals/selection.md#presets-in-force). Its relevance is validated when published against the later entry's target, fragment, authored selections and carry-eligible names, excluding the current caller's entry-stub pairs. Dispatch relevance uses the current entry map. Withheld content supplies no runtime observation, and a later caller answers the already validated request.

An entry supplies one repeatable `--pick ALTERNATIVE` for each requested group, using one complete alternative name per occurrence. Ordinary presets, stubs, unknown names, comma-separated lists, members of fixed or unrequested groups, and duplicate answers to one group are invalid usage. Relevant groups left unrequested need an explicit title selection. Missing choices use `E_ALTERNATIVE_UNRESOLVED`, exit 2, with one accepted remedy for each affected group. A valid entry can supply all picks on its first run. [Dispatch](dispatch.md#where-the-links-point) limits a picking dispatch to one open group and preserves every fixed binding in its children.

The design's [Local choice groups](https://github.com/m2ux/prosiform/blob/25b9048ed3bb710ee428c76492fa15ce772732c0/artifacts/planning/2026-10-17-prosiform-v1/design.md#local-choice-groups) section states the full request and diagnostic contract.

The [executable two-axis example](../../example/local-choice-groups/README.md#harness-and-profile) supplies both entry forms: `?harness, ?profile` with two picks, and `codex, ?profile` with one. Its [entry](../../example/local-choice-groups/harness-profiles/entry.md) also defers both requests and dispatches one open group while keeping the other fixed.

## Diagram links

Inside a fenced block whose info string opens with `mermaid`, the destinations a diagram's link lines name are references. Each is counted against the link budget and followed like any other.

The lines are:

- `click <node> href "<destination>"`, in any diagram, and `click <node> "<destination>"`, in any diagram but a Gantt chart
- `link <class> "<destination>"` in a class diagram
- `link <actor>: <label> @ <destination>` in a sequence diagram, whose destination is the trimmed text after the first `@`
- `links <actor>: {…}` in a sequence diagram, whose each string value is one destination

The diagram's type is the word its text opens on, once front matter, `%%{…}%%` directives and `%%` comments are set aside. A line beginning `link` in any other diagram is carried as written. Keywords match in any letter case. A line may hold several statements, each ended by a `;` outside a quoted string, as Mermaid reads them, and each `click` or class `link` statement among them is followed.

Two details follow from how Mermaid renders a link. A sequence diagram's destinations spell their fragment `#35;<slug>`, because Mermaid's sequence lexer reads a bare `#` as opening a comment. A Gantt task's `click` binds a click handler rather than drawing an HTML `<a>` element, so the rewritten destination is what the click opens.

A click naming a callback, a destination naming a document that declares nothing, a destination naming no document, and a C4 diagram's `$link` are carried as written and open nothing. A `links` value that is an array, or that holds a value that is no string, is refused: Mermaid renders the first as a menu whose entries are named by their positions, and the second as a link opening nothing.

A Kanban ticket's link and an HTML `<a>` element Mermaid draws in a label are links Mermaid renders and the reader does not follow; one naming a local Markdown document is refused, so its author writes it as a `click`. Mermaid draws no `<a>` element in a `click` tooltip or a class diagram's `link` tooltip, nor in a sequence, pie, timeline, journey, Gantt, quadrant, Git, XY, Sankey, packet, radar, treemap or C4 diagram, whose labels it draws as text, so an `<a>` element written there is carried as written.

A `click` line or a class diagram `link` line is drawn on a diagram element, whose text is the diagram link's text, as a Markdown link's text is its own; the quoted tooltip written after its destination is its title. A flowchart node's text is what its shape writes between its brackets, as `Intake[⇉ Intake]` or `Intake(["⇉ Intake"])`, or the `label` of its `@{…}` metadata, read without its quotes or a Markdown string's backticks; Mermaid draws the last text a node is given, and that is the text read. A class's text is the label its `class` statement declares, as `class Intake["⇉ Intake"]`. Marks opening that text, followed by a blank, state the link's operator as [Operators](#operators) states for a link's text, the combinations it accepts accepted and those it refuses refused, and a mark followed directly by text, as in `Intake[⇉Intake]`, opens none. A node no shape gives text, and a class declaring no label, is drawn with its name, an identifier rather than text, so a link on one carries no operator, and neither does a link in any other diagram. The tooltip is the link's title, whose tags select presets as [Selection by reference](#selection-by-reference) states, the [pick token](#the-pick-token) among them. It states no operator, so a tooltip tag stating operator marks, as `"⇉"`, `"¬ ?"` or the `⇉` of `"⇉, checks"`, is refused with `E_UNSUPPORTED_CONSTRUCT`, naming the link and its line: the marks belong at the start of the element's text. So `Intake[⇉ Intake]` beside `click Intake href "activities/intake.md"` is a dispatch, `Intake[¬ Intake]` beside `click Intake "activities/intake.md" "?"` a deferral leaving the pick to the agent, and `Intake[Intake]` beside `click Intake "activities/intake.md" "checks"` an ordinary link selecting `checks`. A diagnostic names a diagram link by its keyword and node, as `click Intake`.

Mermaid keeps one link for each element, from the last line naming it, so a `click` or class diagram `link` naming an element an earlier line names, a `click` and a `link` naming one class among them, is refused with `E_UNSUPPORTED_CONSTRUCT` wherever either points, naming its own line and the earlier one: what `pf` bundles is what a reader of the rendered diagram opens.

Mermaid's gantt grammar reads a Gantt task's `click` destination only after `href`, and nothing after it, and draws no chart from any other form, so a Gantt `click` written any other way, carrying a tooltip, a link target or a `;`, or naming its destination without `href`, opens nothing and states no operator and no title: one naming a local Markdown document is refused with `E_UNSUPPORTED_CONSTRUCT`, naming its line, and one naming a remote address is carried as written.

A diagram link carrying no tooltip carries no title and selects `default` alone, and so do a sequence diagram's `link` and `links`, which carry none and, drawn on no element, carry no operator either; diagram labels supply no preset tags. The destination is published as its operator publishes a link's destination. A local composition label follows [Composition](composition.md), and a local dispatch label follows [Dispatch briefs](dispatch.md#briefs); a label pointing directly at a worker bundle retains its dispatch mark. The tooltip and the remaining fence content retain their source text, but for the run's names a deferral's tooltip gains, written as a tooltip of their own after the destination where the line carries none.
