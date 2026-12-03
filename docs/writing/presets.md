# Presets

Named settings a document declares, and how a link's title selects them.

## Why

One document often serves several readers: one guide wants a rules file under its checks, and another wants it beside its drafts. A [**preset**](../glossary.md#sources) states one such arrangement under a name, in the document it arranges. Each link reaching the document chooses, by its title, which presets apply to it.

## Example

Two documents each declare a preset named `checks`, which joins the [**layout group**](../glossary.md#selection-and-arrangement) `reviews`:

```yaml
---
prosiform:
  checks:
    group: {reviews: 1}
---
```

The guide links both documents, and gives the first link alone a title:

```markdown
## Checks

Follow [the rules](rules.md "checks").

## Checklist

Read [the notes](notes.md).
```

The bundle places `rules.md` under `Reviews`, and `notes.md` keeps a heading of its own:

```markdown
# Guide

## Checks

Follow [the rules](#rules "checks").

## Checklist

Read [the notes](#notes).

## Reviews

### Rules

Every rule the guide follows.

# Notes

Every note the guide keeps.
```

*From [a-link-title-selects-its-preset](../../fixtures/inclusion/a-link-title-selects-its-preset), shown beneath the bundle's opening. The heading `Checklist` selects nothing, and the run warns that no link selects the `checks` preset of `notes.md`.*

## The basics

- **A document declares its presets.**
  Each key under `prosiform` in a document's frontmatter names one preset. [Frontmatter](frontmatter.md) states the fields a preset holds.
- **`default` always applies.**
  A document's `default` preset is in force wherever the document is bundled. A document whose links select no preset is bundled under `default` alone.
- **A link's title selects presets by name.**
  `[Plan](guide.md#plan "checks,draft")` selects the `checks` and `draft` presets of `guide.md`. The title is a comma-separated list of complete preset names.
- **Selected presets layer over `default`.**
  A setting a selected preset states holds over the one `default` states. Every other `default` setting stays in force.
- **Each link selects for itself.**
  Two links reaching one document may put different presets of it in force. A title reaches the document its link names and no further, so that document's own links select for the documents they name.
- **A preset governs its own document.**
  Its settings decide where the declaring document stands in the bundle, and where the links that document writes lead.
- **The run's entry selects as a link does.**
  `pf '[Plan](guide.md#plan "checks,draft")'` selects what that link selects in a source. A plain path, as in `pf guide.md#plan`, selects no named preset.

## In depth

### Title grammar

A link's title is its optional quoted title attribute, the `"checks,draft"` of `[Plan](guide.md#plan "checks,draft")`. A link's title is read as preset names in four steps:

1. Split the title on literal commas.
2. Trim the Unicode whitespace around each token.
3. Drop each empty token and each repeated one.
4. Match each token against the complete names of the target's presets, in any letter case.

Four things follow from the steps:

- **Names match whole.**
  `checks` matches the preset `checks`. `Checklist` does not, and the single token `Checks and Draft` names one preset, not two.
- **A comma always splits.**
  The list has no escape and no quoting for a comma inside a name. Shell quotes keep one argument together and change nothing of the list.
- **An unmatched token is ignored.**
  A token naming no preset of the target selects nothing and raises nothing. The token `default` adds nothing, since `default` is in force already.
- **Token order decides nothing.**
  Matching presets apply in the order their document declares them.

Every link supplies its own title:

- An inline link and a reference-style link each select by the title they resolve to.
- A link in a preamble, and a link whose text opens with an operator mark, select by their titles as any other link does.
- A diagram link's title is its quoted tooltip, as [Diagram Links](diagram-links.md#operators-and-titles) states.
- The run's entry, written as a link, selects by its title too. The operator marks opening its text are ignored.
- A heading and a link's visible text select nothing. Neither does the title of an image, or of a link to a remote address.

A title names presets alone, and two kinds of token are no name:

- A token beginning with `?` is a [**pick token**](../glossary.md#references). It requests a choice and names no preset, as [Choices](choices.md#the-pick-token) states.
- A token stating operator marks, alone or before a blank as in `"⇉ fast"`, is refused. The marks open the link's text, and the diagnostic names the link and the line its block opens on.

### Layering

A document may state one field in `default` and again in a named preset:

```markdown
---
prosiform:
  default:
    group: {rules: 2}
  checks:
    group: {checks: 1}
    subst: {pairs: [{steps.md: strict-steps.md}]}
---
# Rules

## Order

Work through [the steps](steps.md).
```

A guide linking that document as `[the rules](rules.md "checks")` selects `checks` above `default`:

```markdown
# Guide

## Review

Follow [the rules](#rules "checks").

## Checks

### Rules

#### Order

Work through [the steps](#strict-steps).

# Strict Steps

The steps a check holds to.
```

*Output of `pf guide.md` on the guide, the document above and its two step documents, shown beneath the bundle's opening.*

The document joins the layout group `checks` at depth 1, and its link to `steps.md` leads to `strict-steps.md`. The same link with no title applies `default` alone: the document joins `rules` at depth 2, and its link leads to `steps.md`.

```mermaid
flowchart LR
  Title["link title: checks"] -- "selects by name" --> Checks["preset checks<br/>group: checks at depth 1<br/>steps.md leads to strict-steps.md"]
  Default["preset default<br/>group: rules at depth 2"] -- "always applies" --> Force["in force for this link<br/>group: checks at depth 1<br/>steps.md leads to strict-steps.md"]
  Checks -- "holds over default" --> Force
```

*Figure 1. A Named Preset's Settings Hold Over Those `default` States for the Link That Selects It.*

- **A selected `group` pair holds over `default`'s.**
  The document stands where the selected pair places it.
- **A selected `subst` pair holds over `default`'s for its key.**
  The [**substitute**](../glossary.md#references) a selected preset names for a key replaces the one `default` names for that key. The other pairs of `default` stay in force.
- **Several selected presets union their settings.**
  They agree wherever two of them state one field. Two stating different `group` pairs are refused, and the diagnostic names both declarations. [Substitution](substitution.md#lookup-order), [Briefs](briefs.md) and [Models](models.md#the-level-map) state the agreement their fields need.
- **An alternative is selected by name and counted besides.**
  A preset holding `choice` is an [**alternative**](../glossary.md#sources). A document declaring alternatives may need one of them in force where its links select none, as [Choices](choices.md#choice-groups) states.

### Group pairs

A `group` pair joins its document to a layout group at a depth, as [Hierarchy](hierarchy.md#the-basics) states. The link decides which pair applies:

- **One link, one pair.**
  A link places the document under the one `group` pair its selection puts in force.
- **Two links may place one document twice.**
  Two links selecting different pairs place the document in each of their layout groups. Its selected content is emitted once in each.
- **No pair, no shared group.**
  A document whose presets in force state no `group` pair keeps a division of its own, under its file heading.
- **A second placement takes a second preset.**
  A link needing the document elsewhere selects another preset, which the document declares with the other pair.

[Hierarchy](hierarchy.md#where-a-group-stands) states where a layout group stands, the depth its members agree on, and what nesting spends. A `group` pair places no composed section, as [Composition](composition.md#presets-and-substitution) states.

### Unused presets

A named preset no reference selects governs nothing. The run warns, naming the document and the preset, and publishes. A preset counts as selected once any reference reaching its document selects it, in any bundle of the run.

Four kinds of preset never raise the warning:

- `default`, which is in force wherever its document is bundled.
- An alternative no reference picked. A set of alternatives leaves all but one unpicked wherever its document is bundled.
- A [**stub**](../glossary.md#sources) nothing selected. Only a trial selects the material a stub binds.
- A preset of a document reached only through a deferral. The run that bundles the deferral reads that document's presets.

### What a deferral carries

A [**deferral**](../glossary.md#references) is bundled by a later run, whose entry is the deferred link as published. That run needs the names this run was given, so the published title carries them:

- **The run's names follow the author's.**
  A deferred link is published with the names of this run's entry title after the tags its author wrote.
- **A name is written once.**
  A name the title already states is not repeated.
- **A name selecting more than a stub is left out.**
  A name matching a preset of the deferred target other than a stub is not carried. The later run's entry title would select that preset, where this run selected none.
- **Pick tokens stay as authored.**
  A pick token the author wrote stays in the title. A pick token of this run's entry title is not carried.
- **Names travel, pairs do not.**
  The `subst` pairs this run's entry put in force reach this run alone, as [Substitution](substitution.md#scope) states.

An entry writes two deferrals, and is bundled under `pf '[Entry](entry.md "recorded")'`:

```markdown
Later, [¬ review the stage](stage.md "checks") and [¬ run it again](stage.md#steps).
```

Both are published with `recorded` added to their titles:

```markdown
Later, [review the stage](../stage.md "checks, recorded") and [run it again](../stage.md#steps "recorded").
```

*From [a-deferral-carries-the-runs-names](../../fixtures/deferral/a-deferral-carries-the-runs-names).*

The run that bundles either link selects the `recorded` stub of `stage.md` in its turn. A deferring diagram link carries the names in its tooltip, and gains a tooltip after its destination where it has none. A deferred directive carries them on its `↳` line, as [Composition](composition.md#deferred-directives) states. [Operators](operators.md#what-each-mark-publishes) states everything else a deferral publishes.

## What is refused

The last row is a warning: the run publishes.

| Situation | Code | What to change |
| --- | --- | --- |
| A token of a link's title states operator marks, as `"⇉ fast"` | `E_UNSUPPORTED_CONSTRUCT` | Write the marks at the start of the link's text, and keep the title for preset names. |
| A token of the entry's title states operator marks | `E_INVALID_USAGE` | Remove the marks from the title. |
| Presets one title selects state different `group` pairs | `E_INVALID_USAGE` | Select one of the presets, or state one pair in both. |
| No reference selects a named preset | `W_PRESET_UNUSED` | Name the preset in the title of a link reaching its document, or remove the preset. |

## Contract

The design's [Presets](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#presets) section states these rules in full. Each row names one of its rules and the fixtures holding a build to it.

| Design rule | Fixtures |
| --- | --- |
| *Selection by tags* | [a-link-title-selects-its-preset](../../fixtures/inclusion/a-link-title-selects-its-preset), [a-link-title-selecting-two-complete-preset-names](../../fixtures/inclusion/a-link-title-selecting-two-complete-preset-names), [unknown-preset-names-select-default](../../fixtures/cli/unknown-preset-names-select-default), [an-empty-preset-list-selects-default](../../fixtures/cli/an-empty-preset-list-selects-default) |
| *Selection belongs to the link* | [a-click-tooltip-selects-presets-as-a-link-title](../../fixtures/reference/a-click-tooltip-selects-presets-as-a-link-title), [resource-titles-supply-no-preset-selection](../../fixtures/resource/resource-titles-supply-no-preset-selection), [a-click-tooltip-tag-of-operator-marks-beside-other-tags-is-refused](../../fixtures/dispatch/a-click-tooltip-tag-of-operator-marks-beside-other-tags-is-refused) |
| *`default` always applies* | [default-applies-in-every-section](../../fixtures/inclusion/default-applies-in-every-section), [a-section-matching-no-preset-selects-default](../../fixtures/inclusion/a-section-matching-no-preset-selects-default) |
| *A command-line entry selects as a link does* | [an-entry-name-reads-its-documents-presets](../../fixtures/inclusion/an-entry-name-reads-its-documents-presets), [a-whole-document-entry-selects-default](../../fixtures/inclusion/a-whole-document-entry-selects-default), [a-link-entry-opening-with-the-dispatch-mark-ignores-it](../../fixtures/cli/a-link-entry-opening-with-the-dispatch-mark-ignores-it) |
| *Selected presets union* | [two-presets-stating-two-groups-are-refused](../../fixtures/inclusion/two-presets-stating-two-groups-are-refused), [two-presets-disagreeing-are-refused](../../fixtures/inclusion/two-presets-disagreeing-are-refused) |
| *What a selection governs* | [a-preset-governs-its-own-document](../../fixtures/inclusion/a-preset-governs-its-own-document), [a-dependencys-preset-comes-from-itself](../../fixtures/inclusion/a-dependencys-preset-comes-from-itself) |
| *A document in several groups* | [one-document-two-presets](../../fixtures/inclusion/one-document-two-presets) |
| *A deferral carries the run's names* | [a-deferral-carries-the-runs-names](../../fixtures/deferral/a-deferral-carries-the-runs-names), [a-deferral-carries-no-pair-of-the-entry](../../fixtures/deferral/a-deferral-carries-no-pair-of-the-entry) |
| *A preset nothing selected warns* | [an-unused-preset-warns](../../fixtures/inclusion/an-unused-preset-warns), [an-unpicked-alternative-raises-no-warning](../../fixtures/inclusion/an-unpicked-alternative-raises-no-warning), [a-run-naming-no-stub-raises-no-warning-for-it](../../fixtures/inclusion/a-run-naming-no-stub-raises-no-warning-for-it), [a-deferred-target-keeps-its-preset](../../fixtures/inclusion/a-deferred-target-keeps-its-preset) |

## Next

[Choices](choices.md)
