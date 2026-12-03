# Substitution

How a preset makes a link lead to another document.

## Why

One document often writes a link whose right destination depends on who bundles it: the practice a project follows, the profile a run uses. A trial needs the same thing for another reason: a bundle built against stand-in material, with the tree under test left unedited. A `subst` pair answers both. It states that a link naming one document leads to another.

## Example

`guide.md` states one pair in its `default` [**preset**](../glossary.md#sources), and links `rules.md`:

```markdown
---
prosiform:
  default:
    subst: {pairs: [{rules.md: stub.md}]}
---
# Guide

## Keep

Follow [the rules](rules.md).
```

The bundle carries `stub.md` where the link names `rules.md`, and carries nothing of `rules.md`:

```markdown
# Guide

## Keep

Follow [the rules](#stub).

# Stub

Every rule the stand-in states.
```

*From [a-preset-states-the-pair](../../fixtures/inclusion/a-preset-states-the-pair), shown beneath the bundle's opening.*

## The basics

- **A pair maps a key to a substitute.**
  In `{rules.md: stub.md}`, `rules.md` is the key and `stub.md` is the [**substitute**](../glossary.md#references). A link naming the key leads to the substitute. [Frontmatter](frontmatter.md#subst) states the field's shape.
- **A preset's `subst` is the only way to substitute.**
  No option and no other field redirects a link. A link no pair in force names keeps the destination its author wrote.
- **A pair is in force when its preset is.**
  A pair in `default` always applies. A pair in a named preset applies where a link's title selects that preset, as [Presets](presets.md#layering) states.
- **A pair reaches the links its own document writes.**
  A document it links, a substitute, and a dispatched document each resolve their links under their own presets.
- **The substitute is the target outright.**
  Its title, its [**layout group**](../glossary.md#selection-and-arrangement), its own declaration and its own links are the ones the run uses. The bundle reads as if the author had written the substitute's path in the link.
- **The pairs in force form one mapping.**
  The [**substitution mapping**](../glossary.md#references) is every pair that applies to a link. The run consults it before it decides anything else about the link.
- **The run's entry can substitute for the whole run.**
  A pair the entry declares with run substitution scope reaches every bundle of the run, as [Scope](#scope) states.

## In depth

### Lookup order

A key is the identity a reference resolves to, so `./rules.md` and `rules.md` name one key.

- **A key names a document or one section.**
  A key carrying a fragment redirects that section alone. A key naming the whole document covers the document and every fragment of it.
- **The key resolves from its declaring document's folder.**
  Every other path that document writes resolves the same way, so one declaration reads the same wherever the run starts.
- **The substitute resolves from the key's folder.**
  It resolves as a link written in the key's document would. A substitute beside its key is written as its file name, as in `{../references/rules.md: strict-rules.md}`.
- **A substitute naming a section alone names a section of the key's document.**
  `{rules.md#strict: "#lenient"}` leads links to `Strict` to the `Lenient` section of `rules.md`.
- **A side may reach above the working directory.**
  A key or a substitute carrying `..` names a document there, as any link may.

The run looks a reference up in a fixed order, and the first pair found answers:

1. The key naming the reference's exact document and fragment.
2. The key naming the reference's whole document.

At each key, three layers are asked in turn:

1. The trial pairs: those of the [**stubs**](../glossary.md#sources) the run's entry selects.
2. The configuration pairs: those of the entry's other selected presets with run substitution scope.
3. The writer's own pairs: the document-scoped pairs in force for the document writing the link.

The key is tried before the layer. A writer's key naming one section therefore holds over an entry's key naming the whole document.

```mermaid
flowchart TD
  Ref["a reference to look up"] --> Exact["first: the key naming its<br/>exact document and fragment"]
  Exact -- "no pair at this key" --> Whole["then: the key naming<br/>its whole document"]
  Exact -- "a pair" --> Found["the first pair found answers"]
  Whole -- "a pair" --> Found
  Whole -- "no pair at this key" --> Keep["the link keeps the destination<br/>its author wrote"]
  subgraph Layers["asked in turn at each key"]
    Trial["trial pairs"] --> Config["configuration pairs"] --> Own["the writer's own pairs"]
  end
  Exact -.-> Layers
  Whole -.-> Layers
```

*Figure 1. The Section Key Is Tried Before the Document Key, and at Each Key the Trial Pairs Come First.*

- **The substitute's fragment wins, and an absent one keeps the link's.**
  A substitute carrying a fragment supplies it. A substitute carrying none keeps the fragment the link wrote. Under `{rules.md: stand-in.md}`, a link to `rules.md#escalation` leads to the `Escalation` section of `stand-in.md`, as [a-substitution-warns-with-its-target](../../fixtures/mock/a-substitution-warns-with-its-target) shows.
- **Each reference is redirected once.**
  A substitute that is itself a key is read as it stands. The pairs are a lookup table and no chain.
- **The link keeps its title.**
  A redirected link's title tags select presets of the substitute, by the substitute's own declarations.
- **The mapping is asked before the target is.**
  The run consults the mapping before it asks whether the target declares. A key may therefore name a document that declares nothing, or one that does not exist. The reference is a [**dependency**](../glossary.md#references) on the substitute either way.
- **Every kind of link is looked up.**
  A pair redirects a deferred, a dispatched and a composing link as it does an ordinary one. A fragment-only link is looked up by the section it resolves to.
- **A substitute's fragment-only link names a section of that substitute.**
  The substitute's links are its own.
- **The run's entry is never redirected.**
  No document writes the entry reference, so no pair names it.

Presets in force together agree within a layer:

- **A selected pair holds over `default`'s for its key.**
  [Presets](presets.md#layering) states that layering.
- **Two selected presets cannot map one key apart.**
  Presets one title selects that map one key to two substitutes in one layer are refused. The diagnostic names both declarations.
- **Equal pairs agree.**
  Two presets mapping one key to one substitute both apply, and the run records each declaration.

### Scope

A preset's substitution scope says which links its pairs reach. `scope: document`, the value when the field is absent, reaches the links its own document writes. `scope: run` reaches every link of the run. The [preset listing](../../invocation.md#preset-listing) prints the substitution scope each preset declares, before anything is selected.

A document's content is written once in a bundle, however many links reach it:

- **Its links resolve through every preset in force for it.**
  The document-scoped pairs that apply are those of its `default` and of every preset any link bundling it selects. A pair one link selects therefore redirects a link in content another link bundled.
- **Two links cannot map one key apart.**
  Two links reaching one document whose selected presets map one key to two substitutes are refused. The links written once would carry nothing saying which substitute they lead to.
- **A composed copy resolves on its own.**
  A section a directive composes, and a section a dispatch carries as its [brief](briefs.md), resolves under the presets that directive or dispatch selects alone. [Composition](composition.md#presets-and-substitution) states the rule.
- **A dispatched bundle resolves on its own.**
  Each bundle of a run holds its own document-scoped pairs.

Run substitution scope belongs to the run's entry:

- **A named preset of the entry may state `scope: run`.**
  Its pairs are the run's configuration. A [**routing pair**](../glossary.md#sources) of this kind raises no warning when a link uses it.
- **The entry's title selects it.**
  A run-scoped preset applies when the entry's title names it, or when it is an [alternative](choices.md#choice-groups) the entry's title or a `--pick` selects.
- **The run fixes its mapping once.**
  The run settles the entry's choices first. It then fixes the trial and configuration pairs for the whole run.
- **The fixed pairs reach every bundle.**
  They apply to ordinary links, composed sections, briefs, and every bundle the run dispatches, however deep.
- **A selected run-scoped preset may go unused.**
  The run accepts the selection where no link uses its pairs, and warns of each unused pair, as [Warnings](#warnings) states.
- **A check run applies them too.**
  `pf -c` applies the complete mapping and publishes nothing.
- **A run-scoped preset off the entry is inactive.**
  A bundled document may declare run-scoped presets and stubs, and they do nothing there. A name in the entry's title selects no preset of the same name in another document.
- **Selecting one off the entry is refused.**
  A link inside a source whose title names a run-scoped preset or a stub of its target is refused, and nothing is published. A later link to the entry's own document is refused the same way, and so is a link to a document the run has already read.
- **The selected presets name the bundle.**
  The entry's selected presets, stubs among them, are part of its file name, as [Bundles](../running/bundles.md#derived-names) states.

A deferral ends the reach of a run's pairs:

- **A deferred link publishes the substitute.**
  A deferred link a pair redirects is published with the path and fragment of its substitute, from the run folder.
- **A deferred document is a run of its own with its own entry.**
  That run fixes its own mapping from its own entry's presets.
- **Names travel, pairs do not.**
  The names a deferral carries select presets of the later run's entry, as [Presets](presets.md#what-a-deferral-carries) states. They bring no pair of this run with them.

### Stubs

A stub is a preset that binds trial material. Its `stub` line states what it stands in for, and its pairs state the stand-ins:

```markdown
---
prosiform:
  recorded:
    stub: Reads the recorded review in place of a live one.
    subst: {scope: run, pairs: [{review.md: recorded-review.md}]}
---
# Entry

Hand over [⇉ the stage](stage.md).
```

`stage.md` links `review.md`, and its own `default` maps that key to `draft-review.md`. Bundled as `pf '[Entry](entry.md "recorded")'`, the stage's bundle carries the recorded review, and the run warns:

```text
W_SUBST_USED: the reference 'review.md' is redirected to the substitute 'recorded-review.md', where it would have resolved to 'review.md'
  resolved: recorded-review.md
  source: review.md
  location: stage.md:10:1
```

*A run of the sources of [an-entry-stub-holds-over-a-stage-s-own-pair](../../fixtures/inclusion/an-entry-stub-holds-over-a-stage-s-own-pair). Bundled as `pf entry.md`, the stage's bundle carries the draft review and the run warns of nothing.*

- **A stub's pairs state run substitution scope.**
  A stub declaring `subst` writes `scope: run`. A stub declaring no `subst` is still a stub.
- **Only the run's entry selects a stub.**
  The entry's title names it. Its pairs are the trial layer, which is asked first.
- **A stub is no alternative.**
  It belongs to no choice group, and `--pick` cannot name it.
- **A stub nothing selects is quiet.**
  It raises no unused-preset warning, as [Presets](presets.md#unused-presets) states.
- **A stage is tried through a wrapper.**
  To try one stage of a workflow, bundle an entry that declares the stub and dispatches the stage. The stage's own stubs stay inactive.

### Warnings

A run that substitutes still publishes. It warns in two cases:

- **A trial pair is used.**
  The run warns once for each stub pair that redirects a link, at the first link it redirects, however many bundles use it. A bundle of stand-in material is thereby never read as a bundle of the material that ships.
- **A run-scoped pair is unused.**
  A trial or configuration pair no link of the run names warns once across the whole [**bundle set**](../glossary.md#the-act-and-the-artifact). The warning names the preset declaring the pair.
- **A writer's own pair names a key no link of its document names.**
  The warning names the key.

Two cases raise no warning:

- A configuration pair or a writer's own pair that a link uses. Routing is what the pair is for.
- A writer's own pair whose key a link of its document names outside the selected content. That link still establishes the route.

The run keeps the trial, configuration and writer's own pairs apart in what it records, and keeps the declaration of every equal pair.

### Shared profile binding

Four fixtures bind one profile for a whole run, independently of the harness. Their [entry](../../fixtures/run-substitution-scope/codex-production/source/entry.md) declares two choice groups. The `harness` alternatives are document-scoped. The `profile` alternatives are run-scoped:

```yaml
production:
  choice: {group: profile, states: Uses production configuration}
  subst:
    scope: run
    pairs:
      - profiles/current.md: production.md
```

- **The key need not exist.**
  No file `profiles/current.md` exists. The selected file is [profiles/production.md](../../fixtures/run-substitution-scope/codex-production/source/profiles/production.md), because the substitute resolves beside its key.
- **The dispatched bundle reads the entry's profile.**
  The [dispatched source](../../fixtures/run-substitution-scope/codex-production/source/child.md) links `profiles/current.md#board-number` and defers `profiles/current.md#report-owner`. Its [bundle](../../fixtures/run-substitution-scope/codex-production/expected/child.bundle.md) carries the board value `820002`.
- **The deferred link names the selected file.**
  That bundle publishes the deferred destination `../profiles/production.md#report-owner`, and carries nothing of the report owner's section.
- **The harness stays with the entry.**
  The [entry's bundle](../../fixtures/run-substitution-scope/codex-production/expected/entry-codex+production.bundle.md) carries Codex and dispatches `child.bundle.md`.
- **The other profile changes both.**
  Selecting `fixture` yields board `810001` and the destination `../profiles/fixture.md#report-owner`.
- **Values stay text.**
  The run selects sections. It parses no setting a section holds.

| Harness and profile | Invocation | Entry's bundle | Dispatched bundle |
| --- | --- | --- | --- |
| Codex, production | [manifest](../../fixtures/run-substitution-scope/codex-production/manifest.toml) | [entry](../../fixtures/run-substitution-scope/codex-production/expected/entry-codex+production.bundle.md) | [child](../../fixtures/run-substitution-scope/codex-production/expected/child.bundle.md) |
| Codex, fixture | [manifest](../../fixtures/run-substitution-scope/codex-fixture/manifest.toml) | [entry](../../fixtures/run-substitution-scope/codex-fixture/expected/entry-codex+fixture.bundle.md) | [child](../../fixtures/run-substitution-scope/codex-fixture/expected/child.bundle.md) |
| Claude, production | [manifest](../../fixtures/run-substitution-scope/claude-production/manifest.toml) | [entry](../../fixtures/run-substitution-scope/claude-production/expected/entry-claude+production.bundle.md) | [child](../../fixtures/run-substitution-scope/claude-production/expected/child.bundle.md) |
| Claude, fixture | [manifest](../../fixtures/run-substitution-scope/claude-fixture/manifest.toml) | [entry](../../fixtures/run-substitution-scope/claude-fixture/expected/entry-claude+fixture.bundle.md) | [child](../../fixtures/run-substitution-scope/claude-fixture/expected/child.bundle.md) |

The expected files are byte-checked. Their deferred paths resolve from the run folder, which stands beside the source's `profiles` folder. To reproduce the first case, run this in its `source` folder:

```text
pf '[Entry](entry.md "codex, production")'
```

The command exits `0` and publishes the two bundles of the first row. Each manifest states its exact invocation, and the fixture corpus runs all four. The fixtures hold synthetic text, and start no application and no agent.

Two more fixtures show where the binding ends. A [deferred workflow](../../fixtures/run-substitution-scope/deferred-workflow-boundary/manifest.toml) is a run of its own, and a [deferred profile](../../fixtures/run-substitution-scope/fresh-deferred-profile/manifest.toml) is selected by that run's own entry.

Two examples route by writer's own pairs alone:

- The [project-lifecycle example](../../example/project-lifecycle/README.md) binds a skill's engineering lifecycle. One document's presets each substitute a different practice for the one its links name, and the skill's entry selects one preset by a link's title.
- The [local-choice-groups example](../../example/local-choice-groups/README.md) routes a component and a test by alternatives, as [Choices](choices.md#independent-choices-in-practice) states.

## What is refused

A malformed `subst` or `stub` is refused where it is declared, as [Frontmatter](frontmatter.md#subst) states. [Diagnostics](../running/diagnostics.md) states what each code means. The last two rows are warnings: the run publishes.

| Situation | Code | What to change |
| --- | --- | --- |
| Presets one title selects map one key to different substitutes in one layer | `E_INVALID_USAGE` | Select one of the presets, or name one substitute in both. |
| Two links reaching one document select presets mapping one key to different substitutes | `E_INVALID_USAGE` | Select the same preset in both links, or compose the section where each needs its own. |
| A link off the entry selects a stub of its target | `E_STUB_OFF_ENTRY` | Select the stub in the entry's title, and remove the name from the inner link. The inner document may keep its declaration, which stays inactive. |
| A link off the entry selects a run-scoped preset of its target | `E_INVALID_USAGE` | Select the preset in the entry's title, or declare the pairs with document substitution scope. |
| A stub's pair redirects a link | `W_SUBST_USED` | Nothing, for a trial. Remove the stub's name from the entry's title to bundle the material that ships. |
| A pair is unused | `W_SUBST_UNUSED` | Correct the key to the document a link names, or remove the pair. |

## Contract

The design states the mapping under *The substitution mapping* in [Link classification and resource handling](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#link-classification-and-resource-handling). It states stubs, the union of selected presets and one document under several selections in [Presets](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#presets).

The fixtures under [`fixtures/mock`](../../fixtures/mock), [`fixtures/run-substitution-scope`](../../fixtures/run-substitution-scope) and [`fixtures/run-substitution-refusals`](../../fixtures/run-substitution-refusals) hold a build to them. Beside those quoted above:

- **Keys and substitutes.**
  [a-substitute-resolves-from-its-keys-folder](../../fixtures/inclusion/a-substitute-resolves-from-its-keys-folder), [a-fragment-key-redirects-one-section](../../fixtures/mock/a-fragment-key-redirects-one-section), [a-document-key-and-a-section-key-together](../../fixtures/mock/a-document-key-and-a-section-key-together), [fragment-only-value](../../fixtures/run-substitution-scope/fragment-only-value) and [a-substitute-above-the-working-directory-is-reachable](../../fixtures/mock/a-substitute-above-the-working-directory-is-reachable).
- **Lookup order.**
  [trial-over-configuration](../../fixtures/run-substitution-scope/trial-over-configuration), [configuration-over-writer](../../fixtures/run-substitution-scope/configuration-over-writer), [exact-writer-over-whole-run](../../fixtures/run-substitution-scope/exact-writer-over-whole-run) and [a-substitute-that-is-a-key-is-not-redirected-again](../../fixtures/mock/a-substitute-that-is-a-key-is-not-redirected-again).
- **Asked before the target.**
  [a-key-naming-an-absent-document-is-substituted](../../fixtures/mock/a-key-naming-an-absent-document-is-substituted), [a-deferred-target-is-redirected](../../fixtures/mock/a-deferred-target-is-redirected) and [an-entry-is-not-substituted](../../fixtures/inclusion/an-entry-is-not-substituted).
- **The substitute is the target.**
  [a-mocked-dependency-is-bundled](../../fixtures/mock/a-mocked-dependency-is-bundled) and [a-substitute-declaring-a-group-joins-it](../../fixtures/mock/a-substitute-declaring-a-group-joins-it).
- **Document substitution scope.**
  [a-subst-pair-stays-in-its-document](../../fixtures/inclusion/a-subst-pair-stays-in-its-document), [a-pair-one-reference-selects-reaches-every-section](../../fixtures/inclusion/a-pair-one-reference-selects-reaches-every-section), [two-references-disagreeing-about-a-subst-key-are-refused](../../fixtures/inclusion/two-references-disagreeing-about-a-subst-key-are-refused) and [document-scope-stays-local](../../fixtures/run-substitution-scope/document-scope-stays-local).
- **Run substitution scope.**
  [an-entry-stub-redirects-a-link-two-dispatches-below](../../fixtures/inclusion/an-entry-stub-redirects-a-link-two-dispatches-below), [check-mode](../../fixtures/run-substitution-scope/check-mode), [empty-run-choice](../../fixtures/run-substitution-scope/empty-run-choice) and [pick-time-capture](../../fixtures/run-substitution-scope/pick-time-capture).
- **Off the entry.**
  [an-inactive-nested-stub-is-inert](../../fixtures/mock/an-inactive-nested-stub-is-inert), [an-entry-tag-leaves-a-nested-stub-inert](../../fixtures/mock/an-entry-tag-leaves-a-nested-stub-inert), [an-explicit-nested-stub-is-refused](../../fixtures/mock/an-explicit-nested-stub-is-refused), [same-source-dispatch-stub](../../fixtures/run-substitution-refusals/same-source-dispatch-stub), [explicit-off-entry-configuration](../../fixtures/run-substitution-refusals/explicit-off-entry-configuration) and [inactive-wrapper-workflow](../../fixtures/run-substitution-scope/inactive-wrapper-workflow).
- **Warnings.**
  [a-stubs-pair-warns-once-across-bundles](../../fixtures/mock/a-stubs-pair-warns-once-across-bundles), [a-used-routing-pair-raises-no-warning](../../fixtures/inclusion/a-used-routing-pair-raises-no-warning), [a-routing-pair-outside-the-selection-stays-quiet](../../fixtures/inclusion/a-routing-pair-outside-the-selection-stays-quiet), [a-stale-routing-pair-warns-unused](../../fixtures/inclusion/a-stale-routing-pair-warns-unused) and [unused-once-across-bundle-set](../../fixtures/run-substitution-scope/unused-once-across-bundle-set).

## Next

[Briefs](briefs.md)
