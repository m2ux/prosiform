# Substitution

How a preset makes a link lead to another document.

## Why

A link's right destination can depend on the practice a project follows or the profile a run uses. A trial needs a bundle built against stand-in material, with the tree under test left unedited.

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

The bundle carries `stub.md` and nothing of `rules.md`:

```markdown
# Guide

## Keep

Follow [the rules](#stub).

# Stub

Every rule the stand-in states.
```

*From [a-preset-states-the-pair](../../fixtures/inclusion/a-preset-states-the-pair).*

## The basics

- **A pair maps a key to a substitute.**
  Under `{rules.md: stub.md}`, a link naming `rules.md` leads to the [**substitute**](../glossary.md#references) `stub.md` ([Frontmatter](frontmatter.md#subst)).
- **Only a preset's `subst` substitutes.**
  No option and no other field redirects a link. A link no pair in force names keeps its written destination.
- **A pair is in force when its preset is.**
  `default` always applies. A named preset applies where a link's title selects it ([Presets](presets.md#layering)).
- **A pair reaches the links its own document writes.**
  A linked document, a substitute and a generated target document each resolve their links under their own presets. Only the run's entry reaches further ([Scope](#scope)).
- **The substitute is the target outright.**
  For Markdown the run uses its title, [**layout group**](../glossary.md#selection-and-arrangement), declaration and links. A data substitution supplies the selected value.
- **The pairs in force form one mapping.**
  The [**substitution mapping**](../glossary.md#references) is every pair that applies to a link.

## In depth

### Lookup order

A key is the identity a reference resolves to, so `./rules.md` and `rules.md` name one key.

- A Markdown key carrying a fragment redirects that section alone. A whole-document key covers the document and every fragment of it.
- A key resolves from its declaring document's folder, as that document's other paths do.
- A substitute resolves from the key's folder, so `{../references/rules.md: strict-rules.md}` names a file beside its key.
- A substitute naming a section alone names a section of the key's document: `{rules.md#strict: "#lenient"}` leads links to `Strict` to `Lenient` in `rules.md`.
- Either side may carry `..` to name a document above the working directory.

At each key the run asks these layers in turn:

1. Trial pairs: those of the [**stubs**](../glossary.md#sources) the run's entry selects.
2. Configuration pairs: those of the entry's other selected run-scoped presets.
3. The writer's own pairs: the document-scoped pairs in force for the document writing the link.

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

*Figure 1. The Section Key Before the Document Key, and Trial Pairs First.*

- A substitute's fragment wins, and a substitute carrying none keeps the link's. Under `{rules.md: stand-in.md}`, `rules.md#escalation` leads to `Escalation` in `stand-in.md`.
- A reference is redirected once: a substitute that is itself a key is read as it stands.
- A redirected link keeps its title. For a Markdown substitute, its tags select that document's presets.
- The mapping is asked before anything else about the link is decided, so a key may name a document that declares nothing or does not exist. The reference is a [**dependency**](../glossary.md#references) on the substitute either way.
- A link with an operator is redirected as an ordinary one is. A fragment-only link is looked up by the section it resolves to, and one in a substitute names a section of that substitute.
- The run's entry is never redirected: no document writes the entry reference.
- Presets one title selects that map one key to two substitutes in one layer are refused, and the diagnostic names both declarations. Two mapping it to one substitute both apply, and the run records each declaration.

### Structured data

A [**data pointer**](../glossary.md#references) looks for an exact key before a file swap. Each lookup uses the layer order above. A file swap or an exact pair naming a replacement file keeps the requested pointer.

The written and effective files both need to be eligible under [`data.files`](frontmatter.md#data). The winning destination must exist and contain the key. An absent file or key may serve as the original, as the [review policy example](../../example/structured-keys/README.md#without-the-preset) shows.

A broken winning pair fails at the link. Supply its effective file and key, or change the pair. Bare data links follow the [resource rules](references.md#what-is-carried-as-text).

### Scope

`scope` is `document` when absent, or `run`. The [preset listing](../../invocation.md#preset-listing) prints each preset's substitution scope before anything is selected.

A document's content is written once in a bundle, however many links reach it:

- Its links resolve through its `default` and every preset any link bundling it selects. A pair one link selects therefore redirects a link in content another link bundled.
- Two links reaching one document whose selected presets map one key to two substitutes are refused.
- A section a directive composes, or a dispatch carries as its [brief](briefs.md), resolves under the presets that directive or dispatch selects alone ([Composition](composition.md#presets-and-substitution)).

Run substitution scope belongs to the run's entry:

- A named preset of the entry may state `scope: run`. Its [**routing pairs**](../glossary.md#sources) are the run's configuration.
- It applies when the entry's title names it, or when it is an [alternative](choices.md#choice-groups) the entry's title or a `--pick` selects.
- The run settles the entry's choices, then fixes the trial and configuration pairs once. They reach ordinary links, composed sections, briefs and every generated bundle, however deep. `pf -c` applies them too, and publishes nothing.
- A selected run-scoped preset no link uses is accepted ([Warnings](#warnings)).
- Off the entry, a declared run-scoped preset or stub does nothing. A name in the entry's title selects no same-named preset of another document.
- A link inside a source selecting a run-scoped preset or a stub of its target is refused, even a link to the entry's own document or to a document the run has already read.
- The entry's selected presets, stubs among them, enter its bundle's file name ([Bundles](../running/bundles.md#derived-names)).

A deferral ends the reach of a run's pairs:

- A deferred link a pair redirects is published with its substitute's path and fragment, from the run folder.
- A deferred document is a run of its own, fixing its mapping from its own entry's presets. The names a deferral carries select presets of that entry ([Presets](presets.md#what-a-deferral-carries)) and bring no pair of this run.

### Stubs

A stub is a preset whose `stub` line states what it stands in for, and whose pairs state the stand-ins ([Frontmatter](frontmatter.md#stub)).

In [an-entry-stub-holds-over-a-stage-s-own-pair](../../fixtures/inclusion/an-entry-stub-holds-over-a-stage-s-own-pair), the entry's `recorded` stub maps `review.md` to `recorded-review.md`, and the dispatched stage's own `default` maps it to `draft-review.md`. Bundled as `pf '[Entry](entry.md "recorded")'`, the stage's bundle carries the recorded review and the run warns. Bundled as `pf entry.md`, it carries the draft review and nothing warns.

- Only the run's entry selects a stub, by naming it in its title.
- A stub belongs to no choice group, and `--pick` cannot name it.
- A stub nothing selects raises no unused-preset warning ([Presets](presets.md#unused-presets)).
- To try one stage of a workflow, bundle an entry that declares the stub and dispatches the stage.

### Warnings

The run warns, and still publishes, of each of these:

- A stub pair that redirects a link: once for each pair, at the first link it redirects, however many bundles use it.
- A trial or configuration pair that no link used: once across the whole [**bundle set**](../glossary.md#the-act-and-the-artifact), naming the preset declaring the pair.
- A writer's own pair whose key no link of its document names: the warning names the key.

No warning is raised for a configuration or writer's own pair a link uses, nor for a writer's own pair whose key a link of its document names outside the selected content.

A bare resource does not use a data pair.

The run records the trial, configuration and writer's own pairs apart.

### Shared profile binding

The fixtures in the table below bind one profile for a whole run, independently of the harness. Their [entry](../../fixtures/run-substitution-scope/codex-production/source/entry.md) declares document-scoped `harness` alternatives and run-scoped `profile` alternatives. `production` maps the absent `profiles/current.md` to [profiles/production.md](../../fixtures/run-substitution-scope/codex-production/source/profiles/production.md), which resolves beside its key. The [dispatched source](../../fixtures/run-substitution-scope/codex-production/source/child.md) links one section of `profiles/current.md` and defers another. Its bundle carries the selected profile's board value and the deferred destination `../profiles/production.md#report-owner`. The run selects sections and parses no setting a section holds.

| Case | Invocation | Entry | Dispatched |
| --- | --- | --- | --- |
| Codex, production | [manifest](../../fixtures/run-substitution-scope/codex-production/manifest.toml) | [entry](../../fixtures/run-substitution-scope/codex-production/expected/entry-codex+production.bundle.md) | [child](../../fixtures/run-substitution-scope/codex-production/expected/child.bundle.md) |
| Codex, fixture | [manifest](../../fixtures/run-substitution-scope/codex-fixture/manifest.toml) | [entry](../../fixtures/run-substitution-scope/codex-fixture/expected/entry-codex+fixture.bundle.md) | [child](../../fixtures/run-substitution-scope/codex-fixture/expected/child.bundle.md) |
| Claude, production | [manifest](../../fixtures/run-substitution-scope/claude-production/manifest.toml) | [entry](../../fixtures/run-substitution-scope/claude-production/expected/entry-claude+production.bundle.md) | [child](../../fixtures/run-substitution-scope/claude-production/expected/child.bundle.md) |
| Claude, fixture | [manifest](../../fixtures/run-substitution-scope/claude-fixture/manifest.toml) | [entry](../../fixtures/run-substitution-scope/claude-fixture/expected/entry-claude+fixture.bundle.md) | [child](../../fixtures/run-substitution-scope/claude-fixture/expected/child.bundle.md) |

The binding ends at a deferral: a [deferred workflow](../../fixtures/run-substitution-scope/deferred-workflow-boundary/manifest.toml) is a run of its own, and a [deferred profile](../../fixtures/run-substitution-scope/fresh-deferred-profile/manifest.toml) is selected by that run's own entry.

The [project-lifecycle example](../../example/project-lifecycle/README.md) and the [local-choice-groups example](../../example/local-choice-groups/README.md) route by writer's own pairs alone ([Choices](choices.md#independent-choices-in-practice)).

## What is refused

[Frontmatter](frontmatter.md#subst) states the refusal of a malformed `subst` or `stub`.

| Situation | Code | What to change |
| --- | --- | --- |
| Presets one title selects map one key to different substitutes in one layer | `E_INVALID_USAGE` | Select one preset, or name one substitute in both. |
| Two links reaching one document select presets mapping one key to different substitutes | `E_INVALID_USAGE` | Select the same preset in both links, or compose the section. |
| A link off the entry selects a stub of its target | `E_STUB_OFF_ENTRY` | Select the stub in the entry's title only. |
| A link off the entry selects a run-scoped preset of its target | `E_INVALID_USAGE` | Select it in the entry's title, or declare the pairs document-scoped. |
| A stub's pair redirects a link (a warning) | `W_SUBST_USED` | Drop the stub from the entry's title to bundle what ships. |
| A pair is unused (a warning) | `W_SUBST_UNUSED` | Correct the key, or remove the pair. |

## Contract

The design states these rules in [Link classification and resource handling](../design.md#link-classification-and-resource-handling) and [Presets](../design.md#presets). Fixtures under [`fixtures/mock`](../../fixtures/mock), [`fixtures/run-substitution-scope`](../../fixtures/run-substitution-scope) and [`fixtures/run-substitution-refusals`](../../fixtures/run-substitution-refusals) hold a build to them, among them:
[a-writer-key-beats-a-trial-file](../../fixtures/structured-keys/a-writer-key-beats-a-trial-file),
[a-file-swap-preserves-the-pointer](../../fixtures/structured-keys/a-file-swap-preserves-the-pointer),
[a-substitute-resolves-from-its-keys-folder](../../fixtures/inclusion/a-substitute-resolves-from-its-keys-folder),
[a-fragment-key-redirects-one-section](../../fixtures/mock/a-fragment-key-redirects-one-section),
[a-document-key-and-a-section-key-together](../../fixtures/mock/a-document-key-and-a-section-key-together),
[fragment-only-value](../../fixtures/run-substitution-scope/fragment-only-value),
[a-substitute-above-the-working-directory-is-reachable](../../fixtures/mock/a-substitute-above-the-working-directory-is-reachable),
[trial-over-configuration](../../fixtures/run-substitution-scope/trial-over-configuration),
[configuration-over-writer](../../fixtures/run-substitution-scope/configuration-over-writer),
[exact-writer-over-whole-run](../../fixtures/run-substitution-scope/exact-writer-over-whole-run),
[a-substitute-that-is-a-key-is-not-redirected-again](../../fixtures/mock/a-substitute-that-is-a-key-is-not-redirected-again),
[a-key-naming-an-absent-document-is-substituted](../../fixtures/mock/a-key-naming-an-absent-document-is-substituted),
[a-deferred-target-is-redirected](../../fixtures/mock/a-deferred-target-is-redirected),
[an-entry-is-not-substituted](../../fixtures/inclusion/an-entry-is-not-substituted),
[a-mocked-dependency-is-bundled](../../fixtures/mock/a-mocked-dependency-is-bundled),
[a-substitute-declaring-a-group-joins-it](../../fixtures/mock/a-substitute-declaring-a-group-joins-it),
[a-subst-pair-stays-in-its-document](../../fixtures/inclusion/a-subst-pair-stays-in-its-document),
[a-pair-one-reference-selects-reaches-every-section](../../fixtures/inclusion/a-pair-one-reference-selects-reaches-every-section),
and [two-references-disagreeing-about-a-subst-key-are-refused](../../fixtures/inclusion/two-references-disagreeing-about-a-subst-key-are-refused).

Other fixtures are [document-scope-stays-local](../../fixtures/run-substitution-scope/document-scope-stays-local),
[an-entry-stub-redirects-a-link-two-dispatches-below](../../fixtures/inclusion/an-entry-stub-redirects-a-link-two-dispatches-below),
[check-mode](../../fixtures/run-substitution-scope/check-mode),
[empty-run-choice](../../fixtures/run-substitution-scope/empty-run-choice),
[pick-time-capture](../../fixtures/run-substitution-scope/pick-time-capture),
[an-inactive-nested-stub-is-inert](../../fixtures/mock/an-inactive-nested-stub-is-inert),
[an-entry-tag-leaves-a-nested-stub-inert](../../fixtures/mock/an-entry-tag-leaves-a-nested-stub-inert),
[an-explicit-nested-stub-is-refused](../../fixtures/mock/an-explicit-nested-stub-is-refused),
[same-source-dispatch-stub](../../fixtures/run-substitution-refusals/same-source-dispatch-stub),
[explicit-off-entry-configuration](../../fixtures/run-substitution-refusals/explicit-off-entry-configuration),
[inactive-wrapper-workflow](../../fixtures/run-substitution-scope/inactive-wrapper-workflow),
[a-stubs-pair-warns-once-across-bundles](../../fixtures/mock/a-stubs-pair-warns-once-across-bundles),
[a-used-routing-pair-raises-no-warning](../../fixtures/inclusion/a-used-routing-pair-raises-no-warning),
[a-routing-pair-outside-the-selection-stays-quiet](../../fixtures/inclusion/a-routing-pair-outside-the-selection-stays-quiet),
[a-stale-routing-pair-warns-unused](../../fixtures/inclusion/a-stale-routing-pair-warns-unused),
[unused-once-across-bundle-set](../../fixtures/run-substitution-scope/unused-once-across-bundle-set),
and [a-substitution-warns-with-its-target](../../fixtures/mock/a-substitution-warns-with-its-target).

## Next

[Briefs](briefs.md)
