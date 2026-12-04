# Models

Which model each dispatched stage starts on.

## Why

A workflow's stages ask different things of a model: some read and record, others weigh evidence and judge. A stage states the [**capability level**](../glossary.md#sources) its work needs, and the run's entry maps each to a model. Each [**dispatch**](../glossary.md#references) of the stage is then published with that model.

## Example

The entry, `guide.md`, maps two capability levels and dispatches three stages:

```markdown
---
prosiform:
  default:
    levels:
      retrieval: haiku
      judgement: opus
---

# Guide

1. [⇉ Gather the Facts](gather.md), then
2. [⇉ Record](record.md).
3. [⇉ Decide](decide.md)
```

`gather.md` states the capability level its work needs in its [**frontmatter**](../glossary.md#sources):

```yaml
prosiform:
  default:
    level: retrieval
```

`decide.md` states `level: judgement` beside a [**brief**](../glossary.md#sources), and `record.md` states no capability level:

```markdown
# Guide

1. [⇉ Gather the Facts](gather.bundle.md) on haiku, then
2. [⇉ Record](record.bundle.md).
3. [Decide](#decide)

## Decide

Write the case down first.

[⇉ Decide](decide.bundle.md) on opus
```

*From [a-dispatch-to-a-target-with-a-level-names-its-model](../../fixtures/dispatch/a-dispatch-to-a-target-with-a-level-names-its-model).*

## The basics

- **A stage states its capability level.**
  A [**preset**](../glossary.md#sources) of the stage's document holds `level`, one word the workflow chooses.
- **The entry maps each capability level to a model.**
  A preset of the entry holds `levels`. The map the entry puts in force is the run's [**level map**](../glossary.md#sources). [Frontmatter](frontmatter.md#level-and-levels) states the shape of both fields.
- **A dispatch names its target's model.**
  Where a dispatch's [**target**](../glossary.md#references) states a capability level, the run publishes `on` and the model after the link. A target stating none gains nothing.
- **Every capability level in use needs a model.**
  A dispatch whose target states a capability level the level map names no model for fails the run. The [**diagnostic**](../glossary.md#checking-and-delivery) names the capability level and the dispatch.
- **The entry states no capability level of its own.**
  The operator's own session follows the entry's [**bundle**](../glossary.md#day-one-terms), so `pf` applies no model there. A `level` in force for the entry fails the run.

## In depth

### The level map

The entry below declares a second preset, `trial`, that maps `judgement` to another model:

```yaml
prosiform:
  default:
    levels:
      retrieval: haiku
      judgement: opus
  trial:
    levels:
      judgement: haiku
```

Run as `pf '[Guide](guide.md "trial")'`, it publishes both of its stages on one model:

```markdown
1. [⇉ Gather](gather.bundle.md) on haiku
2. [⇉ Decide](decide.bundle.md) on haiku
```

*From [an-entry-title-tag-selecting-levels-changes-the-models](../../fixtures/dispatch/an-entry-title-tag-selecting-levels-changes-the-models).*

- The level map is the `levels` the presets the run's entry puts in force state. A `levels` any other document declares is not read.
- Every dispatch of the run resolves against it, in every bundle, [**dispatched bundles**](../glossary.md#references) among them, as a [**stub**](../glossary.md#sources) is selected for the whole run ([Substitution](substitution.md#stubs)).
- A selected named preset's map layers over the map of `default`, one capability level at a time ([Presets](presets.md#layering)).
- Two presets the entry selects that map one capability level to different models fail the run, and the diagnostic names both.
- Each map is an entry selection of its own, so each run writes into a [**run folder**](../glossary.md#day-one-terms) named by its selection, here `guide.bundles` and `guide-trial.bundles` ([Bundles](../running/bundles.md#derived-names)).
- A target's capability level is the `level` the presets in force for its dispatch state. A selected named preset's `level` holds over `default`'s, as a [brief](briefs.md#the-basics) in a named preset does.
- A dispatch link the run does not publish has its capability level left unresolved.
- A [**deferral**](../glossary.md#references) is bundled by a run of its own, whose entry is the deferred target. A deferred stage therefore states no capability level, and that run reads its own entry's map.

### Where the model is published

A [**dispatch set**](../glossary.md#references)'s lines and a pick sub-section's lines each name their own model:

```markdown
### ⫽ Dispatch Set

[⇉ Gather](gather.bundle.md) on haiku
[⇉ Decide](decide.bundle.md) on opus
```

```markdown
### Kind

[⇉ Kind](kind-Epic.bundle.md) on opus — Lists its tasks.
[⇉ Kind](kind-Task.bundle.md) on haiku — One pull request's worth of work.
```

*From [a-set-member-and-a-pick-line-name-their-models](../../fixtures/dispatch/a-set-member-and-a-pick-line-name-their-models).*

A diagram names each model in a comment beneath its link line. Its third stage states no capability level:

```text
flowchart LR
  G["⇉ Gather"] --> D["⇉ Decide"] --> P["⇉ Plain"]
  click G "stages/gather.bundle.md"
  %% G on haiku
  click D "stages/decide-deep.bundle.md" "deep"
  %% D on opus
  click P "stages/plain.bundle.md"
```

*From [a-diagram-dispatch-names-its-model-in-a-comment](../../fixtures/dispatch/a-diagram-dispatch-names-its-model-in-a-comment).*

- Where its target states a capability level, the run writes `on` and the model after each of these:
  - a `⇉` link pointing at a bundle file, a reference-style one published inline among them
  - a line of a [`⫽ Dispatch Set` sub-section](dispatch.md#dispatch-sets)
  - a line of a [pick sub-section](choices.md#a-picking-dispatch)
  - the dispatch line a [lifted brief](briefs.md#where-a-brief-stands) holds
- A pick line names its own [**alternative**](../glossary.md#sources)'s model, before the em dash and the [**choice line**](../glossary.md#sources).
- A [diagram link](diagram-links.md)'s line holds a node, a destination and a tooltip alone. Its model stands on a Mermaid comment line beneath it, naming the node. The comment opens with the indent and the block markers its link line opens with.
- A bundle's path follows its source ([Bundles](../running/bundles.md#derived-names)): the diagram's stages sit in a `stages` folder, and so do their bundles.
- The model is a dispatch setting: the dispatched bundle itself states no model.
- A run's [**ledger**](../glossary.md#the-act-and-the-artifact) records each dispatched bundle's capability level and model ([Ledger](../running/ledger.md#what-the-ledger-records)).

## What is refused

[Frontmatter](frontmatter.md#level-and-levels) states the refusal of a `level` or `levels` of the wrong shape.

| Situation | Code | What to change |
| --- | --- | --- |
| A dispatch's target states a capability level the level map names no model for | `E_LEVEL_UNMAPPED` | Map it in the entry's `levels`, or change the target's `level`. |
| A `level` is in force for the run's entry | `E_LEVEL_ON_ENTRY` | Take `level` out of the presets the entry puts in force. |
| Two presets the entry selects map one capability level to different models | `E_INVALID_USAGE` | Select one preset, or map it alike in both. |
| Two presets one dispatch selects state different capability levels | `E_INVALID_USAGE` | Select one of the two presets. |

## Contract

The design states these rules under *Dispatch models* in [Link classification and resource handling](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#link-classification-and-resource-handling), and the fields in [Conversion metadata](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#conversion-metadata). These fixtures under [`fixtures/dispatch`](../../fixtures/dispatch) hold a build to them:

- [a-dispatch-below-a-dispatch-takes-the-entry-s-map](../../fixtures/dispatch/a-dispatch-below-a-dispatch-takes-the-entry-s-map)
- [an-unmapped-level-fails](../../fixtures/dispatch/an-unmapped-level-fails)
- [a-level-on-the-entry-fails](../../fixtures/dispatch/a-level-on-the-entry-fails)
- [an-unmapped-level-in-an-unselected-heading-publishes](../../fixtures/dispatch/an-unmapped-level-in-an-unselected-heading-publishes)
- [a-shortcut-reference-dispatch-names-its-model](../../fixtures/dispatch/a-shortcut-reference-dispatch-names-its-model)

## Next

[Diagram Links](diagram-links.md)
