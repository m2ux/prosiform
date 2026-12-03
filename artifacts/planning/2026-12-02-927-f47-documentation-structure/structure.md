# [F47] Documentation Structure: The Proposed Structure

> Reviewed 2026-12-02: the docs at `main` [`cc91bb167`](https://github.com/m2ux/prosiform/tree/cc91bb167a498819309cd7e76b2630c73b7af7c3/docs) (v0.39.0 with F45) against the design at `engineering` [`aaf5317a5`](https://github.com/m2ux/prosiform/blob/aaf5317a5/artifacts/planning/2026-10-17-prosiform-v1/design.md).

## Decisions

Confirmed by the user on 2026-12-02.

| Decision | Choice |
| --- | --- |
| First reader | Skill authors. Operators and implementers each keep a reading path from the index. |
| Layout | Folders named for the reader's task: `writing/`, `running/`, `internals/`, `maintaining/`. |
| Page titles | The contract term, above a one-line plain subtitle. File names keep the contract term. |
| Timing | Work starts on `main` as it stands. The branch merges after pull request #916 (I20:E04 preset imports), taking `main` in and re-homing that change's docs lines. |
| Upkeep | A `make prose` check holds the countable writing limits. `AGENTS.md` states every writing rule. |
| The guide | The guide `pf` prints is written for an agent. The docs retell none of it, and state the link marks for an author. |
| Design corrections | Made directly on `engineering`, with no issue or pull request. Commit `7e5eaac16` states nested bundle paths and the pick sub-section's heading. |
| Entry wording | "The run's entry", never a compilation. Commit `dabde6d02` states it in the design; hot-fix F48 carries it into the build. |

## Reading Rungs

A page uses only terms its own rung or an earlier one introduces, or links the term's glossary row.

| Rung | Reader's question | Pages | Terms first met |
| --- | --- | --- | --- |
| 1 Start | What is it, and can I run it? | `README.md`, `docs/getting-started.md` | source, declaration, link, section, bundle, run folder, entry |
| 2 Concepts | How does a run work, on one page? | `docs/concepts.md` | dependency, selection, layout group, destination, operator, validation |
| 3 Writing Basics | What do I write? | `writing/` sources, references, operators, hierarchy, composition, dispatch | deferral, dispatch, set, composition directive, file heading, member |
| 4 Writing Advanced | How do I vary or reuse content? | `writing/` presets, choices, substitution, briefs, models, diagram-links, frontmatter | preset, alternative, choice group, pick, substitute, stub, brief, capability level |
| 5 Running | What do I run, and what comes back? | `invocation.md`, `running/` bundles, ledger, diagnostics | budget, ledger, verification, exit status |
| 6 Internals | Why did it do that? | `internals/` architecture, selection, destinations, validation | closure, consolidation, structural ancestor, ordinal, provenance, invariant |
| Lookup | | `docs/glossary.md`, `maintaining/` versioning, diagram-renderer, output-budget | |

Three reading paths start at `docs/README.md`:

- **Author:** rungs 1 to 4, then 5.
- **Operator:** rung 1, then 5, then the operators page of rung 3.
- **Implementer:** rungs 2 and 6, then the contract design and the fixture corpus.

## Page Map

Seventeen pages become 27. Section names are those of the pages at `cc91bb167`.

| New page | Drawn from |
| --- | --- |
| `docs/README.md` | The index, rewritten as the map: start here, the three paths, one line per page. |
| `docs/getting-started.md` | New. A first bundle from three files, then one section link, then one dispatch. |
| `docs/concepts.md` | `architecture.md`: Terms through Validation, with its figures 1 to 10. |
| `docs/glossary.md` | `glossary.md`, each entry at most two sentences and a link to its owner. The day-one terms lead. Rows are added for brief, operator, declaration, file heading, local choice group, run-pf line, bundle set and link entry. |
| `docs/writing/sources.md` | `sources.md`: Capture, The declaration, The working directory, The profile, Text that is not a source, Why a source is read whole. `bundles.md`: Command blocks. |
| `docs/writing/frontmatter.md` | `sources.md`: Frontmatter. The field table, each field's grammar and its refusals. |
| `docs/writing/references.md` | `references.md`: Classification, and the whole-document and section rules of Selection by reference. |
| `docs/writing/operators.md` | `references.md`: Operators. `composition.md`: Operator marks. |
| `docs/writing/hierarchy.md` | `hierarchy.md`, basics first: file headings, the level shift, groups. Then where a group stands, preamble groups, member names. |
| `docs/writing/composition.md` | `composition.md`, less Operator marks. |
| `docs/writing/dispatch.md` | `dispatch.md`: What it looks like, What a dispatch changes, Where the links point, Depth and cycles, Generated headings, Target shape. |
| `docs/writing/briefs.md` | `dispatch.md`: Briefs. `sources.md`: the `brief` field's use. |
| `docs/writing/models.md` | `dispatch.md`: Models. `sources.md`: the `level` and `levels` fields' use. |
| `docs/writing/presets.md` | `selection.md`: Presets in force, less its choice and run-configuration bullets. `references.md`: the title grammar of Selection by reference. `invocation.md`: Conversion metadata. |
| `docs/writing/choices.md` | `sources.md`: the `choice` field's use. `selection.md`: the choice bullets of Presets in force, Independent Choices In Practice. `references.md`: The pick token. `dispatch.md`: the picking dispatch. |
| `docs/writing/substitution.md` | `selection.md`: The substitution mapping, Shared Profile Binding, the run-configuration and stub bullets of Presets in force. `sources.md`: the `subst` and `stub` fields' use. |
| `docs/writing/diagram-links.md` | `references.md`: Diagram links. |
| `docs/running/bundles.md` | `bundles.md`: The shape of a result, Derived names, Publication, The output folder, Delivery. `dispatch.md`: The run-pf line, with the `§ Instructions` heading a bundle opens on. |
| `docs/running/ledger.md` | `bundles.md`: The ledger, Verifying a published set. `validation.md`: What verification reports. |
| `docs/running/diagnostics.md` | `validation.md`: Failure, What a run refuses, the warnings, Budgets. |
| `docs/internals/architecture.md` | `architecture.md`: Modules, with the pipeline figure. |
| `docs/internals/selection.md` | `selection.md`: Closure, Consolidation, Placement order, Structural ancestors, Boundaries, What is not a dependency. |
| `docs/internals/destinations.md` | `destinations.md`. |
| `docs/internals/validation.md` | `validation.md`: The invariants, Two modes, The corpus. |
| `docs/maintaining/versioning.md` | `versioning.md`. |
| `docs/maintaining/diagram-renderer.md` | `diagram-renderer.md`. |
| `docs/maintaining/output-budget.md` | `output-budget.md`. |

`invocation.md` stays at the repository root. Its Guide section says what `pf` prints with no arguments and who reads it, and retells no rule of it. Its Conversion metadata and Bundling sections become links to their owners. `dispatch.md`: The guide goes, and the glossary's guide entry shrinks to what the guide is. `writing/operators.md` states the link marks for an author: what each mark asks `pf` to do with the link, and what the reader of the bundle then sees.

## Page Template

Each page under `writing/` and `running/` carries these parts in order. A reference card such as `frontmatter.md` carries the parts it has content for.

1. **Title and subtitle.**  The contract term, then one plain line: `References`, then `What a link means to the bundle`.
2. **Why.**  At most three sentences on the problem the feature answers.
3. **Example.**  A real-run panel from `docs/images/`, or a before-and-after block from a fixture.
4. **The basics.**  The rules a first use needs, as bullets with bold leads.
5. **Diagram.**  Where the page holds a decision or a flow.
6. **In depth.**  One H3 for each edge topic.
7. **What is refused.**  A table of the situation, its code and what to change.
8. **Contract.**  The design rules the page summarises, and the fixtures holding a build to them.
9. **Next.**  One link to the next page of the reading path.

## Writing Rules

`AGENTS.md` states all of these in a Documentation section.

**Held by `make prose`:**

- A sentence of prose holds at most 40 words.
- A paragraph of prose holds at most 120 words.
- A glossary definition holds at most two sentences.
- Every link to the contract design names one revision.
- Every page under `docs/` is reachable by links from `docs/README.md`.

**Held by review:**

- One new term to a paragraph. A term is bold at its first use on a page and links its glossary row there; bold marks nothing else but a list item's lead.
- The rule a first use needs precedes its exceptions, and a diagnostic code stands in the page's refusal table.
- An example precedes the rules it shows.
- An overloaded word is qualified: layout group and choice group, heading level and capability level, composition scope and substitution scope, dispatch set and bundle set, grouping depth, expansion depth and dispatch depth.
- A rule another page owns is named in one sentence and linked.

## Owner Table

Each rule is stated on its owner alone. The marker is a phrase of the rule's statement; the delivering session fixes each marker as it writes the owning page, and a search of `docs/` and `invocation.md` finds it on the owner and nowhere else.

| Rule | Owner | Stated today on |
| --- | --- | --- |
| Operator marks and their combinations | `writing/operators.md` | references, composition, glossary, dispatch |
| What a deferral, a dispatch and a set publish | `writing/operators.md` | references, destinations, composition, glossary |
| The guide's rules | The build: `pf` prints them. No page retells them. | invocation, dispatch, glossary |
| Link-title preset grammar | `writing/presets.md` | selection, references, invocation |
| Frontmatter field grammar | `writing/frontmatter.md` | sources, invocation |
| Choice groups, pick tokens and picks | `writing/choices.md` | sources, references, selection, dispatch, invocation |
| Substitution lookup, scope and warnings | `writing/substitution.md` | selection, sources, references, composition |
| Link resolution and the declaration | `writing/sources.md` | sources, references, architecture, invocation |
| Options, budgets and exit statuses | `invocation.md` | invocation, validation, output-budget, sources |
| Diagnostic codes with their exit status | `running/diagnostics.md` | validation, composition, invocation |
| The bundle's opening | `running/bundles.md` | dispatch, destinations, composition |
| Publication and the swap | `running/bundles.md` | bundles, architecture, invocation, glossary |
| The ledger and verification | `running/ledger.md` | bundles, validation, invocation |
| Where a group stands | `writing/hierarchy.md` | hierarchy, selection, invocation |
| The invariants | `internals/validation.md` | validation, destinations |

A page's refusal table owns each situation it refuses. `running/diagnostics.md` owns what each code means and the exit status it carries.

## Diagrams

The real-run panels under `docs/images/` stay as their pages' examples. The ten concept figures of `architecture.md` move to `concepts.md`.

**Added:**

| Figure | Page | Form |
| --- | --- | --- |
| The docs map: three paths across the rungs | `docs/README.md` | flowchart |
| A first run: author, `pf`, run folder, agent | `getting-started.md` | sequence |
| A link title's names layered over `default` | `writing/presets.md` | flowchart |
| A choice group fixed by a title, answered by `--pick`, or bundled once per member | `writing/choices.md` | flowchart |
| Lookup order: section key before document key, trial before configuration before the writer's own | `writing/substitution.md` | flowchart |
| A deferral across two runs | `writing/operators.md` | sequence |
| The dispatch hand-over: agent, `pf`, sub-agent | `writing/dispatch.md` | sequence |
| What verification reads, in order | `running/ledger.md` | flowchart |

**Retired:** the four-hop chain (`dispatch.md` figure 2), siblings in link order (`selection.md` figure 2), and resolved-then-rewritten (`destinations.md` figure 2), which the concepts page's destination figure already shows.

**Rules:** one idea to a figure; at most nine nodes; labels in plain words; a flowchart runs left to right for a flow and top down for a tree or a decision; a sequence diagram where actors take turns; the caption states the takeaway; a figure follows the sentence it illustrates.

## Drifted Statements

Each agrees with the build once rewritten. Line numbers are at `cc91bb167`.

| Statement | Stands at | The build | Fixture |
| --- | --- | --- | --- |
| The run-pf line is the bundle's first bytes, ahead of every heading, and reads one fixed sentence. | `dispatch.md:176`, `destinations.md:26` | A bundle opens on the H1 `§ Instructions`, and the line names the heading to follow next. | `prosiform/a-bundle-using-neither-operator-opens-with-the-run-pf-line` |
| The example command reads `pf --out`. | `sources.md:92`, `bundles.md:47` | The option is `-o DIR`. The fixture's source is sample input and keeps its bytes. | `profile/a-command-block-is-emitted-as-its-content` |
| Dispatch lines name `stages_gather-the-facts.bundle.md`. | `dispatch.md:155-156`, `dispatch.md:162` | A bundle sits under its source's folders in the run folder. | `dispatch/a-dispatch-to-a-target-with-a-level-names-its-model` |
| An authored heading equal to a dispatch-set heading is refused. | `glossary.md:51` | Both publish, as `dispatch.md:199` states. | `parallel-dispatch/a-dispatch-set-heading-publishes-beside-an-equal-authored-heading` |
| Only a whole-document selection carries a preamble. | `glossary.md:25` | A document joined to a merged group by fragment selections contributes its preamble, as `hierarchy.md:81` states. | `grouping/partial-selections-share-folder-preambles` |
| A scope's destination sections precede its "In Parallel Sub-Section". | `composition.md:131` | The sub-section is headed `⫽ Dispatch Set`. | `parallel-dispatch/a-dispatch-set-heading-publishes-beside-an-equal-authored-heading` |
| A bundle is the single Markdown file a run produces. | `architecture.md:29`, `README.md:31` | A run produces a bundle set: the entry's bundle and one for each dispatched selection. | `dispatch/a-dispatch-to-a-target-with-a-level-names-its-model` |

Also corrected in the rewrite: the README sentence at `README.md:31` that breaks off before "walks through the example", and "compilation" at `selection.md:88` and `validation.md:91`, which become the run's entry and a run.

## Paths the Checks Read

Moving a page moves each of these with it.

- `checks/tests/test_authoring.py` reads `docs/bundles.md`, `docs/dispatch.md`, `docs/composition.md`, `docs/architecture.md` and `docs/output-budget.md`.
- `checks/invocation.py` requires `invocation.md` to carry `[Bundles](docs/bundles.md)`.
- `checks/releases.py` names `docs/versioning.md`.
- `checks/vocabulary.py`, `checks/independence.py`, `checks/smoke.py` and `src/pyproject.toml` read `docs/glossary.md`, whose path stays. Confirm `vocabulary.py` reads pages in sub-folders.
- `make tables` holds `checks.md` to the `Makefile`, so the `prose` target takes a row there and in `checks/README.md`.
- `scripts/render-example.py` writes `docs/images/`, whose path stays.
- `make invocation` holds `invocation.md` to the statements the contract requires of it. Read what `checks/invocation.py` requires of the Guide section before cutting it.
- Links into `docs/` from `invocation.md`, `README.md`, `checks.md`, `fixtures/README.md`, `src/README.md`, the example READMEs and this branch's `README.md`; `make links` names each one that breaks.

## Outside This Hot-fix

- **The design's output names and pick heading.**  Corrected on `engineering` at `7e5eaac16`: a bundle stands under its source's directories, and a pick sub-section is headed by its link text. With the README's pin moved to that commit on a tree of `main` at `cc91bb167`, `make vocabulary`, `make conformance` and `make independence` pass and report what they report at the commit before it: 49 marked terms, 468 clauses, 115 covered by no fixture, no declaration naming no clause.
- **The design's guide text.**  The design states the guide's printed text, and about 40 of its 59 lines differ from the 75 the build prints, which `cli/informational-guide-response` holds. Left as it stands.
- **"Compilation".**  The name is the run's entry. The design states it at `dabde6d02`, and hot-fix F48 (#928) carries it into the build's remedy, the manifest schema, an example and an evaluation. This hot-fix writes it on the docs pages.
- **The eight glossary rows need no design change.**  `make vocabulary` admits a definition the design's text carries, marked or not, and the design carries each of the eight.
- **Preset imports.**  Designed and delivered by pull request #916; its docs lines are re-homed when this branch takes `main` in.
- **Reported, not re-verified.**  The design comparison found rules the docs state and the design does not: preamble groups, several statements on one diagram line, the 65,536-character scalar ceiling and the member-level rules.

## Baseline

Measured at `cc91bb167`. A list item counts as a paragraph; fenced code, tables, headings and captions are excluded.

| Page | Words | Paragraphs | Over 120 words | Longest paragraph | Sentences over 40 words | Longest sentence | Codes in prose | Mermaid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `docs/README.md` | 378 | 3 | 0 | 34 | 0 | 23 | 0 | 0 |
| `architecture.md` | 2,147 | 15 | 0 | 107 | 3 | 50 | 0 | 11 |
| `bundles.md` | 1,921 | 40 | 1 | 186 | 2 | 64 | 5 | 2 |
| `composition.md` | 2,191 | 123 | 1 | 200 | 5 | 50 | 9 | 1 |
| `destinations.md` | 848 | 19 | 0 | 94 | 1 | 49 | 0 | 2 |
| `diagram-renderer.md` | 858 | 16 | 0 | 110 | 0 | 36 | 0 | 0 |
| `dispatch.md` | 3,449 | 44 | 6 | 243 | 13 | 120 | 15 | 2 |
| `glossary.md` | 3,192 | 3 | 0 | 51 | 0 | 23 | 0 | 0 |
| `hierarchy.md` | 2,217 | 42 | 1 | 122 | 3 | 50 | 4 | 2 |
| `output-budget.md` | 844 | 13 | 0 | 85 | 1 | 48 | 1 | 0 |
| `references.md` | 2,886 | 39 | 3 | 296 | 7 | 79 | 12 | 2 |
| `selection.md` | 2,936 | 48 | 3 | 166 | 6 | 65 | 8 | 3 |
| `sources.md` | 2,224 | 34 | 1 | 181 | 5 | 61 | 23 | 1 |
| `validation.md` | 2,146 | 28 | 0 | 89 | 2 | 43 | 17 | 1 |
| `versioning.md` | 823 | 23 | 0 | 93 | 0 | 40 | 0 | 0 |
| `README.md` | 341 | 15 | 0 | 55 | 0 | 22 | 0 | 0 |
| `invocation.md` | 2,759 | 37 | 5 | 498 | 5 | 379 | 8 | 0 |
| **Total** | **32,160** | **542** | **21** | | **53** | | **102** | **27** |

The glossary's definitions sit in tables, which the paragraph count excludes: 70 terms, seven over 60 words, the longest 236. The contract design is linked at two revisions, `25b9048` six times and `d7e8924` nine.
