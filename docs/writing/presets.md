# Presets

Named settings a document declares, and how a link's title selects them.

## Why

One guide wants a rules file under its checks, another beside its drafts. A [**preset**](../glossary.md#sources) names one such arrangement, and each link reaching the document selects presets by its title.

## Example

Two documents each declare a `checks` preset joining the [**layout group**](../glossary.md#selection-and-arrangement) `reviews`:

```yaml
---
prosiform:
  checks:
    group: {reviews: 1}
---
```

The guide titles one of its two links:

```markdown
## Checks

Follow [the rules](rules.md "checks").

## Checklist

Read [the notes](notes.md).
```

The bundle places `rules.md` under `Reviews`, and `notes.md` keeps its own heading:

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

*From [a-link-title-selects-its-preset](../../fixtures/inclusion/a-link-title-selects-its-preset), beneath the bundle's opening. The run warns that no link selects the `checks` preset of `notes.md`.*

## The basics

- **A document declares its presets.**
  Each key under `prosiform` names one ([Frontmatter](frontmatter.md)).
- **`default` always applies.**
  It is in force wherever its document is bundled. Selected presets layer over it: a setting one states holds over `default`'s, and every other `default` setting stays.
- **A link's title selects presets by name.**
  `[Plan](guide.md#plan "checks,draft")` selects `checks` and `draft` of `guide.md`, and nothing of any document beyond it.
- **Each link selects for itself.**
  Two links reaching one document may put different presets of it in force.
- **A preset governs its own document.**
  It decides where that document stands in the bundle, and where the links it writes lead.
- **The run's entry selects as a link does.**
  A plain path, as `pf guide.md#plan`, selects no named preset.

## In depth

### Title grammar

A link's optional quoted title is read as preset names in four steps:

1. Split the title on literal commas.
2. Trim the Unicode whitespace around each token.
3. Drop each empty token and each repeated one.
4. Match each token against the complete names of the target's presets, in any letter case.

- A name matches whole: `Checklist` does not match `checks`, and the token `Checks and Draft` names one preset.
- No escape, quoting or shell quote keeps a comma inside a name.
- An unmatched token raises nothing, and the token `default` adds nothing.
- Matching presets apply in the order their document declares them, whatever the token order.
- Every link selects by the title it resolves to: inline, reference-style, in a preamble, or opening with an operator mark. A diagram link's title is its tooltip ([Diagram Links](diagram-links.md#operators-and-titles)).
- The run's entry, written as a link, selects by its title, and the operator marks opening its text are ignored.
- A heading, a link's visible text, an image's title and the title of a link to a remote address select nothing.
- A token beginning with `?` is a [**pick token**](../glossary.md#references) and no name ([Choices](choices.md#the-pick-token)).
- A token stating operator marks, alone or before a blank as `"⇉ fast"`, is refused. The diagnostic names the link and the line its block opens on.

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

A guide linking it as `[the rules](rules.md "checks")` selects `checks` above `default`:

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

*Output of `pf guide.md` on the guide, the document above and its two step documents, beneath the bundle's opening.*

```mermaid
flowchart LR
  Title["link title: checks"] -- "selects by name" --> Checks["preset checks<br/>group: checks at depth 1<br/>steps.md leads to strict-steps.md"]
  Default["preset default<br/>group: rules at depth 2"] -- "always applies" --> Force["in force for this link<br/>group: checks at depth 1<br/>steps.md leads to strict-steps.md"]
  Checks -- "holds over default" --> Force
```

*Figure 1. A Named Preset Holds Over `default` for the Link Selecting It.*

- A selected `subst` pair names the [**substitute**](../glossary.md#references) for its key over `default`'s, and the other pairs of `default` stay in force.
- Several selected presets union their settings and agree wherever two state one field, as [Substitution](substitution.md#lookup-order), [Briefs](briefs.md) and [Models](models.md#the-level-map) state for their fields.
- Two selected presets stating different `group` pairs are refused, and the diagnostic names both declarations.
- A preset holding `choice` is an [**alternative**](../glossary.md#sources): selected by name and counted besides ([Choices](choices.md#choice-groups)).

### Group pairs

A `group` pair joins its document to a layout group at a depth ([Hierarchy](hierarchy.md#where-a-group-stands)).

- A link places the document under the one `group` pair its selection puts in force.
- Two links selecting different pairs place the document in each layout group, its selected content emitted once in each. The document declares a preset for each pair.
- A document whose presets in force state no `group` pair keeps a division of its own, under its file heading.
- A `group` pair places no composed section ([Composition](composition.md#presets-and-substitution)).

### Unused presets

The run warns of a named preset no reference selects, naming the document and the preset, and publishes. A preset counts as selected once any reference reaching its document selects it, in any bundle of the run. Four kinds never raise the warning:

- `default`
- an alternative no reference picked
- a [**stub**](../glossary.md#sources) nothing selected
- a preset of a document reached only through a deferral, which the run bundling the deferral reads

### What a deferral carries

A later run bundles a [**deferral**](../glossary.md#references) from the link as published, whose title carries the names this run was given:

- The names of this run's entry title follow the tags the author wrote.
- A name the title already states is not repeated.
- A name matching a preset of the deferred target other than a stub is not carried.
- A pick token the author wrote stays, and one of this run's entry title is not carried.
- The `subst` pairs this run's entry put in force are not carried ([Substitution](substitution.md#scope)).

An entry writing two deferrals is bundled under `pf '[Entry](entry.md "recorded")'`:

```markdown
Later, [¬ review the stage](stage.md "checks") and [¬ run it again](stage.md#steps).
```

Both titles gain `recorded`:

```markdown
Later, [review the stage](../stage.md "checks, recorded") and [run it again](../stage.md#steps "recorded").
```

*From [a-deferral-carries-the-runs-names](../../fixtures/deferral/a-deferral-carries-the-runs-names).*

A deferring diagram link carries the names in its tooltip, and gains one after its destination where it has none. A deferred directive carries them on its `↳` line ([Composition](composition.md#deferred-directives)). [Operators](operators.md#what-each-mark-publishes) states everything else a deferral publishes.

## What is refused

The last row is a warning: the run publishes.

| Situation | Code | What to change |
| --- | --- | --- |
| A token of a link's title states operator marks, as `"⇉ fast"` | `E_UNSUPPORTED_CONSTRUCT` | Write the marks at the start of the link's text. |
| A token of the entry's title states operator marks | `E_INVALID_USAGE` | Remove the marks from the title. |
| Presets one title selects state different `group` pairs | `E_INVALID_USAGE` | Select one preset, or state one pair in both. |
| No reference selects a named preset | `W_PRESET_UNUSED` | Select it in a link's title, or remove it. |

## Contract

The design's [Presets](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#presets) section states these rules. These fixtures hold a build to them:

- [a-link-title-selects-its-preset](../../fixtures/inclusion/a-link-title-selects-its-preset)
- [a-link-title-selecting-two-complete-preset-names](../../fixtures/inclusion/a-link-title-selecting-two-complete-preset-names)
- [unknown-preset-names-select-default](../../fixtures/cli/unknown-preset-names-select-default)
- [an-empty-preset-list-selects-default](../../fixtures/cli/an-empty-preset-list-selects-default)
- [a-click-tooltip-selects-presets-as-a-link-title](../../fixtures/reference/a-click-tooltip-selects-presets-as-a-link-title)
- [resource-titles-supply-no-preset-selection](../../fixtures/resource/resource-titles-supply-no-preset-selection)
- [a-click-tooltip-tag-of-operator-marks-beside-other-tags-is-refused](../../fixtures/dispatch/a-click-tooltip-tag-of-operator-marks-beside-other-tags-is-refused)
- [default-applies-in-every-section](../../fixtures/inclusion/default-applies-in-every-section)
- [a-section-matching-no-preset-selects-default](../../fixtures/inclusion/a-section-matching-no-preset-selects-default)
- [an-entry-name-reads-its-documents-presets](../../fixtures/inclusion/an-entry-name-reads-its-documents-presets)
- [a-whole-document-entry-selects-default](../../fixtures/inclusion/a-whole-document-entry-selects-default)
- [a-link-entry-opening-with-the-dispatch-mark-ignores-it](../../fixtures/cli/a-link-entry-opening-with-the-dispatch-mark-ignores-it)
- [two-presets-stating-two-groups-are-refused](../../fixtures/inclusion/two-presets-stating-two-groups-are-refused)
- [two-presets-disagreeing-are-refused](../../fixtures/inclusion/two-presets-disagreeing-are-refused)
- [a-preset-governs-its-own-document](../../fixtures/inclusion/a-preset-governs-its-own-document)
- [a-dependencys-preset-comes-from-itself](../../fixtures/inclusion/a-dependencys-preset-comes-from-itself)
- [one-document-two-presets](../../fixtures/inclusion/one-document-two-presets)
- [a-deferral-carries-the-runs-names](../../fixtures/deferral/a-deferral-carries-the-runs-names)
- [a-deferral-carries-no-pair-of-the-entry](../../fixtures/deferral/a-deferral-carries-no-pair-of-the-entry)
- [an-unused-preset-warns](../../fixtures/inclusion/an-unused-preset-warns)
- [an-unpicked-alternative-raises-no-warning](../../fixtures/inclusion/an-unpicked-alternative-raises-no-warning)
- [a-run-naming-no-stub-raises-no-warning-for-it](../../fixtures/inclusion/a-run-naming-no-stub-raises-no-warning-for-it)
- [a-deferred-target-keeps-its-preset](../../fixtures/inclusion/a-deferred-target-keeps-its-preset)

## Next

[Choices](choices.md)
