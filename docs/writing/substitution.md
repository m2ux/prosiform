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

*From [a-preset-states-the-pair](../../fixtures/inclusion/a-preset-states-the-pair), shown beneath the bundle's opening.*

## The basics

- **A pair maps a key to a substitute.**
  Under `{rules.md: stub.md}`, a link naming `rules.md` leads to the [**substitute**](../glossary.md#references) `stub.md`. [Frontmatter](frontmatter.md#subst) states the field's shape.
- **Only a preset's `subst` substitutes.**
  No option and no other field redirects a link. A link no pair in force names keeps its written destination.
- **A pair is in force when its preset is.**
  `default` always applies. A named preset applies where a link's title selects it ([Presets](presets.md#layering)).
- **A pair reaches the links its own document writes.**
  A linked document, a substitute and a dispatched document each resolve their links under their own presets. Only the run's entry reaches further ([Scope](#scope)).
- **The substitute is the target outright.**
  The run uses its title, [**layout group**](../glossary.md#selection-and-arrangement), declaration and links.
- **The run consults the pairs first.**
  The [**substitution mapping**](../glossary.md#references) is every pair that applies to a link, consulted before anything else about the link is decided.

## In depth

### Lookup order

A key is the identity a reference resolves to, so `./rules.md` and `rules.md` name one key.

- A key carrying a fragment redirects that section alone. A whole-document key covers the document and every fragment of it.
- A key resolves from its declaring document's folder, as that document's other paths do.
- A substitute resolves from the key's folder, so `{../references/rules.md: strict-rules.md}` names a file beside its key.
- A substitute naming a section alone names a section of the key's document: `{rules.md#strict: "#lenient"}` leads links to `Strict` to `Lenient` in `rules.md`.
- Either side may carry `..` to name a document above the working directory.

The first pair found answers. At each key the run asks three layers in turn:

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

- A writer's section key therefore holds over an entry's whole-document key.
- A substitute's fragment wins, and a substitute carrying none keeps the link's. Under `{rules.md: stand-in.md}`, `rules.md#escalation` leads to `Escalation` in `stand-in.md` ([a-substitution-warns-with-its-target](../../fixtures/mock/a-substitution-warns-with-its-target)).
- A reference is redirected once: a substitute that is itself a key is read as it stands.
- A redirected link keeps its title, whose tags select presets the substitute declares.
- The mapping is asked before the target, so a key may name a document that declares nothing or does not exist. The reference is a [**dependency**](../glossary.md#references) on the substitute either way.
- A deferred, a dispatched and a composing link are redirected as an ordinary one is. A fragment-only link is looked up by the section it resolves to, and one in a substitute names a section of that substitute.
- The run's entry is never redirected: no document writes the entry reference.

Presets in force together agree within a layer:

- A selected pair holds over `default`'s for its key ([Presets](presets.md#layering)).
- Presets one title selects that map one key to two substitutes are refused, and the diagnostic names both declarations.
- Two presets mapping one key to one substitute both apply, and the run records each declaration.

### Scope

`scope: document` is the value when the field is absent. `scope: run` reaches every link of the run. The [preset listing](../../invocation.md#preset-listing) prints each preset's substitution scope before anything is selected.

A document's content is written once in a bundle, however many links reach it:

- Its links resolve through its `default` and every preset any link bundling it selects. A pair one link selects therefore redirects a link in content another link bundled.
- Two links reaching one document whose selected presets map one key to two substitutes are refused. Links written once could not say which substitute they lead to.
- A section a directive composes, or a dispatch carries as its [brief](briefs.md), resolves under the presets that directive or dispatch selects alone ([Composition](composition.md#presets-and-substitution)).
- Each bundle of a run holds its own document-scoped pairs.

Run substitution scope belongs to the run's entry:

- A named preset of the entry may state `scope: run`. Its [**routing pairs**](../glossary.md#sources) are the run's configuration.
- It applies when the entry's title names it, or when it is an [alternative](choices.md#choice-groups) the entry's title or a `--pick` selects.
- The run settles the entry's choices, then fixes the trial and configuration pairs once. They reach ordinary links, composed sections, briefs and every dispatched bundle, however deep. `pf -c` applies them too, and publishes nothing.
- A selected run-scoped preset no link uses is accepted ([Warnings](#warnings)).
- Off the entry, a declared run-scoped preset or stub does nothing. A name in the entry's title selects no same-named preset of another document.
- A link inside a source whose title names a run-scoped preset or a stub of its target is refused, and nothing is published. That holds for a link to the entry's own document, and to a document the run has already read.
- The entry's selected presets, stubs among them, enter its bundle's file name ([Bundles](../running/bundles.md#derived-names)).

A deferral ends the reach of a run's pairs:

- A deferred link a pair redirects is published with its substitute's path and fragment, from the run folder.
- A deferred document is a run of its own, fixing its mapping from its own entry's presets. The names a deferral carries select presets of that entry ([Presets](presets.md#what-a-deferral-carries)) and bring no pair of this run.

### Stubs

A stub is a preset whose `stub` line states what it stands in for, and whose pairs state the stand-ins:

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

- A stub declaring `subst` writes `scope: run`. A stub declaring no `subst` is still a stub.
- Only the run's entry selects a stub, by naming it in its title.
- A stub belongs to no choice group, and `--pick` cannot name it.
- A stub nothing selects raises no unused-preset warning ([Presets](presets.md#unused-presets)).
- To try one stage of a workflow, bundle an entry that declares the stub and dispatches the stage. The stage's own stubs stay inactive.

### Warnings

A run that substitutes still publishes. It warns of three things:

- A stub pair that redirects a link: once for each pair, at the first link it redirects, however many bundles use it.
- A trial or configuration pair no link of the run names: once across the whole [**bundle set**](../glossary.md#the-act-and-the-artifact), naming the preset declaring the pair.
- A writer's own pair whose key no link of its document names: the warning names the key.

Two cases raise no warning:

- A configuration pair or a writer's own pair that a link uses.
- A writer's own pair whose key a link of its document names outside the selected content. That link still establishes the route.

The run records the trial, configuration and writer's own pairs apart, and keeps the declaration of every equal pair.

### Shared profile binding

Four fixtures bind one profile for a whole run, independently of the harness. Their [entry](../../fixtures/run-substitution-scope/codex-production/source/entry.md) declares document-scoped `harness` alternatives and run-scoped `profile` alternatives:

```yaml
production:
  choice: {group: profile, states: Uses production configuration}
  subst:
    scope: run
    pairs:
      - profiles/current.md: production.md
```

- No file `profiles/current.md` exists: the substitute resolves beside its key, as [profiles/production.md](../../fixtures/run-substitution-scope/codex-production/source/profiles/production.md).
- The [dispatched source](../../fixtures/run-substitution-scope/codex-production/source/child.md) links `profiles/current.md#board-number` and defers `profiles/current.md#report-owner`. Its bundle carries board `820002` and the deferred destination `../profiles/production.md#report-owner`. Under `fixture` it carries `810001` and `../profiles/fixture.md#report-owner`.
- The harness stays with the entry, whose bundle carries Codex and dispatches `child.bundle.md`.
- The run selects sections and parses no setting a section holds.

| Harness and profile | Invocation | Entry's bundle | Dispatched bundle |
| --- | --- | --- | --- |
| Codex, production | [manifest](../../fixtures/run-substitution-scope/codex-production/manifest.toml) | [entry](../../fixtures/run-substitution-scope/codex-production/expected/entry-codex+production.bundle.md) | [child](../../fixtures/run-substitution-scope/codex-production/expected/child.bundle.md) |
| Codex, fixture | [manifest](../../fixtures/run-substitution-scope/codex-fixture/manifest.toml) | [entry](../../fixtures/run-substitution-scope/codex-fixture/expected/entry-codex+fixture.bundle.md) | [child](../../fixtures/run-substitution-scope/codex-fixture/expected/child.bundle.md) |
| Claude, production | [manifest](../../fixtures/run-substitution-scope/claude-production/manifest.toml) | [entry](../../fixtures/run-substitution-scope/claude-production/expected/entry-claude+production.bundle.md) | [child](../../fixtures/run-substitution-scope/claude-production/expected/child.bundle.md) |
| Claude, fixture | [manifest](../../fixtures/run-substitution-scope/claude-fixture/manifest.toml) | [entry](../../fixtures/run-substitution-scope/claude-fixture/expected/entry-claude+fixture.bundle.md) | [child](../../fixtures/run-substitution-scope/claude-fixture/expected/child.bundle.md) |

Each manifest states its exact invocation. The first row's, run in its `source` folder, exits `0` and publishes both bundles:

```text
pf '[Entry](entry.md "codex, production")'
```

Two more fixtures show where the binding ends: a [deferred workflow](../../fixtures/run-substitution-scope/deferred-workflow-boundary/manifest.toml) is a run of its own, and a [deferred profile](../../fixtures/run-substitution-scope/fresh-deferred-profile/manifest.toml) is selected by that run's own entry.

The [project-lifecycle example](../../example/project-lifecycle/README.md) and the [local-choice-groups example](../../example/local-choice-groups/README.md) route by writer's own pairs alone ([Choices](choices.md#independent-choices-in-practice)).

## What is refused

[Frontmatter](frontmatter.md#subst) states the refusal of a malformed `subst` or `stub`. The last two rows are warnings: the run publishes.

| Situation | Code | What to change |
| --- | --- | --- |
| Presets one title selects map one key to different substitutes in one layer | `E_INVALID_USAGE` | Select one preset, or name one substitute in both. |
| Two links reaching one document select presets mapping one key to different substitutes | `E_INVALID_USAGE` | Select the same preset in both links, or compose the section. |
| A link off the entry selects a stub of its target | `E_STUB_OFF_ENTRY` | Select the stub in the entry's title only. |
| A link off the entry selects a run-scoped preset of its target | `E_INVALID_USAGE` | Select it in the entry's title, or declare the pairs document-scoped. |
| A stub's pair redirects a link | `W_SUBST_USED` | Nothing, for a trial. Drop the stub from the entry's title to bundle what ships. |
| A pair is unused | `W_SUBST_UNUSED` | Correct the key, or remove the pair. |

## Contract

The design states the mapping under *The substitution mapping* in [Link classification and resource handling](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#link-classification-and-resource-handling), and stubs and selection in [Presets](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#presets). The fixtures under [`fixtures/mock`](../../fixtures/mock), [`fixtures/run-substitution-scope`](../../fixtures/run-substitution-scope) and [`fixtures/run-substitution-refusals`](../../fixtures/run-substitution-refusals) hold a build to them, among them:

- **Keys and substitutes:**
  [a-substitute-resolves-from-its-keys-folder](../../fixtures/inclusion/a-substitute-resolves-from-its-keys-folder), [a-fragment-key-redirects-one-section](../../fixtures/mock/a-fragment-key-redirects-one-section), [a-document-key-and-a-section-key-together](../../fixtures/mock/a-document-key-and-a-section-key-together), [fragment-only-value](../../fixtures/run-substitution-scope/fragment-only-value), [a-substitute-above-the-working-directory-is-reachable](../../fixtures/mock/a-substitute-above-the-working-directory-is-reachable)
- **Lookup order:**
  [trial-over-configuration](../../fixtures/run-substitution-scope/trial-over-configuration), [configuration-over-writer](../../fixtures/run-substitution-scope/configuration-over-writer), [exact-writer-over-whole-run](../../fixtures/run-substitution-scope/exact-writer-over-whole-run), [a-substitute-that-is-a-key-is-not-redirected-again](../../fixtures/mock/a-substitute-that-is-a-key-is-not-redirected-again), [a-key-naming-an-absent-document-is-substituted](../../fixtures/mock/a-key-naming-an-absent-document-is-substituted), [a-deferred-target-is-redirected](../../fixtures/mock/a-deferred-target-is-redirected), [an-entry-is-not-substituted](../../fixtures/inclusion/an-entry-is-not-substituted), [a-mocked-dependency-is-bundled](../../fixtures/mock/a-mocked-dependency-is-bundled), [a-substitute-declaring-a-group-joins-it](../../fixtures/mock/a-substitute-declaring-a-group-joins-it)
- **Document substitution scope:**
  [a-subst-pair-stays-in-its-document](../../fixtures/inclusion/a-subst-pair-stays-in-its-document), [a-pair-one-reference-selects-reaches-every-section](../../fixtures/inclusion/a-pair-one-reference-selects-reaches-every-section), [two-references-disagreeing-about-a-subst-key-are-refused](../../fixtures/inclusion/two-references-disagreeing-about-a-subst-key-are-refused), [document-scope-stays-local](../../fixtures/run-substitution-scope/document-scope-stays-local)
- **Run substitution scope:**
  [an-entry-stub-redirects-a-link-two-dispatches-below](../../fixtures/inclusion/an-entry-stub-redirects-a-link-two-dispatches-below), [check-mode](../../fixtures/run-substitution-scope/check-mode), [empty-run-choice](../../fixtures/run-substitution-scope/empty-run-choice), [pick-time-capture](../../fixtures/run-substitution-scope/pick-time-capture)
- **Off the entry:**
  [an-inactive-nested-stub-is-inert](../../fixtures/mock/an-inactive-nested-stub-is-inert), [an-entry-tag-leaves-a-nested-stub-inert](../../fixtures/mock/an-entry-tag-leaves-a-nested-stub-inert), [an-explicit-nested-stub-is-refused](../../fixtures/mock/an-explicit-nested-stub-is-refused), [same-source-dispatch-stub](../../fixtures/run-substitution-refusals/same-source-dispatch-stub), [explicit-off-entry-configuration](../../fixtures/run-substitution-refusals/explicit-off-entry-configuration), [inactive-wrapper-workflow](../../fixtures/run-substitution-scope/inactive-wrapper-workflow)
- **Warnings:**
  [a-stubs-pair-warns-once-across-bundles](../../fixtures/mock/a-stubs-pair-warns-once-across-bundles), [a-used-routing-pair-raises-no-warning](../../fixtures/inclusion/a-used-routing-pair-raises-no-warning), [a-routing-pair-outside-the-selection-stays-quiet](../../fixtures/inclusion/a-routing-pair-outside-the-selection-stays-quiet), [a-stale-routing-pair-warns-unused](../../fixtures/inclusion/a-stale-routing-pair-warns-unused), [unused-once-across-bundle-set](../../fixtures/run-substitution-scope/unused-once-across-bundle-set)

## Next

[Briefs](briefs.md)
