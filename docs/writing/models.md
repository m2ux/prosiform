# Models

Which model each dispatched stage starts on.

## Why

A workflow's stages ask different things of the model that runs them: some read and record, others weigh evidence and judge. A stage states the [**capability level**](../glossary.md#sources) its work needs, and the run's entry maps each capability level to a model. Each [**dispatch**](../glossary.md#references) of the stage is then published with the model its work needs.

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

`decide.md` states `level: judgement` beside a [**brief**](../glossary.md#sources), and `record.md` states no capability level. The entry's bundle names a model after each dispatch line whose stage states one:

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
  A [**preset**](../glossary.md#sources) of the stage's document holds `level`, one word the workflow chooses, as `level: judgement`.
- **The entry maps each capability level to a model.**
  A preset of the entry holds `levels`, as `levels: {retrieval: haiku, judgement: opus}`. The map the entry puts in force is the run's [**level map**](../glossary.md#sources). [Frontmatter](frontmatter.md#level-and-levels) states the shape of both fields.
- **A dispatch names its target's model.**
  Where a dispatch's [**target**](../glossary.md#references) states a capability level, the run publishes `on` and the model after the link, as `on haiku`.
- **A target stating no capability level gains nothing.**
  Its link is published with nothing after it.
- **Every capability level in use needs a model.**
  A dispatch whose target states a capability level the level map names no model for fails the run. The [**diagnostic**](../glossary.md#checking-and-delivery) names the capability level and the dispatch. No dispatch is left to a default the run did not choose.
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

- **The map is read from the entry alone.**
  The level map is the `levels` the presets the run's entry puts in force state. A `levels` any other document declares is not read.
- **Every dispatch of the run resolves against it.**
  That holds in every bundle, [**dispatched bundles**](../glossary.md#references) among them, as a [**stub**](../glossary.md#sources) is selected for the whole run. [Substitution](substitution.md#stubs) states the stub's rule.
- **A named preset layers over `default`.**
  A selected named preset's map layers over the map of `default`, one capability level at a time. A title tag on the entry therefore changes the map as it changes any setting, as [Presets](presets.md#layering) states.
- **Two selected presets must agree.**
  Two presets the entry selects that map one capability level to different models fail the run. The diagnostic names both.
- **Two maps are two entry selections.**
  The map follows from the presets the entry selects. Each run writes its bundles into a [**run folder**](../glossary.md#day-one-terms) named by its own selection, here `guide.bundles` and `guide-trial.bundles`. [Bundles](../running/bundles.md#derived-names) states the names.
- **A target's capability level comes from its dispatch.**
  It is the `level` the presets in force for that dispatch state. A selected named preset's `level` holds over the one `default` states, as a [brief](briefs.md#the-basics) in a named preset does.
- **A deferred stage states no capability level.**
  A [**deferral**](../glossary.md#references) is bundled by a run of its own, whose entry is the deferred target. A deferred stage therefore runs on the operator's session, and that run reads its own entry's map.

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

A diagram names each model in a comment beneath its link line. Its third stage states no capability level, so its line gains no comment:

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

- **The model follows the link.**
  Where its target states a capability level, the run writes `on` and the model after each of these:
  - a `⇉` link pointing at a bundle file
  - a line of a `⫽ Dispatch Set` sub-section, which [Dispatch](dispatch.md#dispatch-sets) states
  - a line of a pick sub-section, which [Choices](choices.md#a-picking-dispatch) states
  - the dispatch line a lifted brief holds, which [Briefs](briefs.md#where-a-brief-stands) states
- **A pick line names its own alternative's model.**
  The model stands before the em dash and the [**choice line**](../glossary.md#sources). [**Alternatives**](../glossary.md#sources) stating different capability levels therefore name different models.
- **A diagram names the model in a comment.**
  A [diagram link](diagram-links.md)'s line holds a node, a destination and a tooltip alone. The model therefore stands on a Mermaid comment line beneath it, naming the node, and a renderer draws nothing for a comment. The comment opens with the indent and the block markers its link line opens with.
- **A bundle's path follows its source.**
  The three stages of the diagram above sit in a `stages` folder, so their bundles sit in one too, as [Bundles](../running/bundles.md#derived-names) states.
- **The model is a dispatch setting, not prompt text.**
  The run publishes it beside the link. The dispatched bundle itself states no model.
- **The ledger records the model.**
  A run's [**ledger**](../glossary.md#the-act-and-the-artifact) records each dispatched bundle's capability level and model, as [Ledger](../running/ledger.md#what-the-ledger-records) states.

## What is refused

A `level` or `levels` of the wrong shape is refused where it is declared, as [Frontmatter](frontmatter.md#level-and-levels) states.

| Situation | Code | What to change |
| --- | --- | --- |
| A dispatch's target states a capability level the level map names no model for | `E_LEVEL_UNMAPPED` | Map that capability level in the entry's `levels`, or change the target's `level`. |
| A `level` is in force for the run's entry | `E_LEVEL_ON_ENTRY` | Take `level` out of the presets the entry puts in force. |
| Two presets the entry selects map one capability level to different models | `E_INVALID_USAGE` | Select one of the two presets, or map the capability level alike in both. |
| Two presets one dispatch selects state different capability levels | `E_INVALID_USAGE` | Select one of the two presets. |

## Contract

The contract design states these rules under Dispatch models in [Link classification and resource handling](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#link-classification-and-resource-handling). It states the `level` and `levels` fields in [Conversion metadata](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#conversion-metadata).

These fixtures under [`fixtures/dispatch`](../../fixtures/dispatch) hold a build to them, beside the four quoted above:

- **The entry's map alone.**
  In [a-dispatch-below-a-dispatch-takes-the-entry-s-map](../../fixtures/dispatch/a-dispatch-below-a-dispatch-takes-the-entry-s-map), a dispatch a dispatched document writes resolves against the entry's map.
- **Refusals.**
  [an-unmapped-level-fails](../../fixtures/dispatch/an-unmapped-level-fails) and [a-level-on-the-entry-fails](../../fixtures/dispatch/a-level-on-the-entry-fails).
- **A dispatch outside the selection.**
  In [an-unmapped-level-in-an-unselected-heading-publishes](../../fixtures/dispatch/an-unmapped-level-in-an-unselected-heading-publishes), a dispatch link the run does not publish has its capability level left unresolved.
- **A reference-style link.**
  In [a-shortcut-reference-dispatch-names-its-model](../../fixtures/dispatch/a-shortcut-reference-dispatch-names-its-model), the link is published inline with its model after it.

## Next

[Diagram Links](diagram-links.md)
