# AC9: Drifted Statements

`W` is the checkout `.worktrees/f47-documentation-structure`. Fixture paths are under `W/fixtures/`. Each row quotes every page found stating the statement, the fixture lines that settle it, and a verdict.

## Result

All seven drifted statements agree with their fixtures, and the three "also corrected" items are corrected. One sentence is loose and listed under Defects, uncertain.

## The seven statements

### 1. The bundle's opening and the run-pf line

Pages, found with `grep -rn -e "run-pf line" -e "first bytes" -e "ahead of every heading" -e "first content" docs invocation.md README.md`:

- `docs/running/bundles.md:55`: "Every bundle a run writes opens on the H1 heading `§ Instructions`."
- `docs/running/bundles.md:63`: "The line then names the heading to follow next. It links the first heading the bundle carries beneath it, as `Follow [Guide](#guide) next.`"
- `docs/running/bundles.md:34`: "A bundle opens on the heading `§ Instructions`, with one line beneath it that tells its reader to run `pf`."
- `docs/glossary.md:33`: "The line every bundle carries as its first content beneath its `§ Instructions` heading, telling its reader to run `pf` and follow the guidance it prints."
- `docs/getting-started.md:129-130`: "It opens on `§ Instructions`. Every bundle does. The line beneath is for the agent given the bundle."
- `docs/internals/destinations.md:36`, `:43`, `:50`: "the `§ Instructions` heading every bundle opens on", "The opening heading is the first heading of the walk", "The run-pf line beneath the opening heading is a paragraph".
- `docs/internals/architecture.md:24`: "joins the groups into the candidate behind the `§ Instructions` heading and the run-pf line."
- `invocation.md:21`: "Every bundle opens on the `§ Instructions` heading, with the run-pf line beneath it, as [Bundles](docs/running/bundles.md#the-bundles-opening) states."

Fixture `prosiform/a-bundle-using-neither-operator-opens-with-the-run-pf-line/expected/guide.bundle.md`, lines 1 to 5:

```text
# § Instructions

Run `pf`, then follow the guidance it prints. Follow [Guide](#guide) next.

# Guide
```

Verdict: agrees. No page says the line is the bundle's first bytes or stands ahead of every heading.

### 2. The example command reads `-o`

Pages:

- `docs/writing/sources.md:92`: `pf -o '[**&lt;folder&gt;**](terms.md#folder)' &#92;`, and `:100`: `pf -o '[<folder>](#folder)' \`.
- `docs/writing/sources.md:88`: "The example is a run of this page's own small source, which holds one:", and `:97`: "The run of `pf` on that source writes:".
- `docs/writing/sources.md:189`: "The first command-block fixture holds the same behaviour with sample text of its own. A run reads that text and never runs it, so the command it spells is no worked invocation."
- `docs/running/bundles.md` no longer carries a command block section; `sources.md#command-blocks` holds it.

Fixture `profile/a-command-block-is-emitted-as-its-content/source/guide.md`, lines 8 to 11:

```text
<big><pre>
pf --out '[**&lt;folder&gt;**](terms.md#folder "○")' &#92;
  [**&lt;entry&gt;**](#entry)
</pre></big>
```

`expected/guide.bundle.md`, lines 9 and 10:

```text
pf --out '[<folder>](#folder "○")' \
  [<entry>](#entry)
```

Verdict: agrees. The fixture keeps its bytes, `--out` among them, as the plan states. The page shows the same block with `-o` and without the `"○"` title. It names its two code blocks as a run of its own small source, and says the fixture holds the same behaviour with sample text of its own.

The page's own example is a run, since no fixture holds it. In `evidence/trial-command-block/`, `guide.md` is the fixture's source with `pf --out` changed to `pf -o` and the `"○"` title dropped. `uv run --project W/src --frozen pf guide.md` exits `0`, and `guide.bundles/guide.bundle.md` lines 9 and 10 read:

```text
pf -o '[<folder>](#folder)' \
  [<entry>](#entry)
```

That is the output `sources.md:100-101` shows.

### 3. A bundle sits under its source's folders

Pages:

- `docs/writing/models.md:42-43`: `[⇉ Gather the Facts](gather.bundle.md) on haiku` and `[⇉ Record](record.bundle.md).`
- `docs/writing/models.md:136-140`: `click G "stages/gather.bundle.md"`, from another fixture, and `:155-156`: "The three stages of the diagram above sit in a `stages` folder, so their bundles sit in one too".
- `docs/running/bundles.md:32`: "Inside the run folder a bundle keeps its source's directories, and its file name ends in `.bundle.md`." and `:98`: "Inside the run folder, its parent directories mirror the source directories".
- `docs/glossary.md:20`: the run folder is "the name of its single effective entry selection with the `.bundles` suffix".

Fixture `dispatch/a-dispatch-to-a-target-with-a-level-names-its-model/expected/guide.bundle.md`, lines 7 and 8:

```text
1. [⇉ Gather the Facts](gather.bundle.md) on haiku, then
2. [⇉ Record](record.bundle.md).
```

The fixture's sources `gather.md`, `record.md` and `decide.md` stand beside `guide.md`, and its manifest expects `expected/gather.bundle.md`, `expected/record.bundle.md` and `expected/decide.bundle.md` beside `expected/guide.bundle.md`.

Verdict: agrees. `grep -rn "stages_gather-the-facts" docs invocation.md README.md` finds nothing, and `grep -rn "[a-z]_[a-z-]*\.bundle\.md" docs invocation.md README.md` finds no flattened bundle name but the `__` section form.

### 4. An authored heading equal to a dispatch-set heading publishes

Pages, found with `grep -rn -i "equal\b.*heading\|share an authored\|read like an authored" docs invocation.md`:

- `docs/glossary.md:68`: "an authored heading equal to its heading publishes beside it, each under a destination of its own."
- `docs/writing/dispatch.md:207-208`: "A generated heading may share an authored heading's text. Both are published. Their destinations take the ordinals assigned in bundle heading order".
- `docs/writing/briefs.md:141` and `docs/writing/choices.md:285` name the rule and link it.

Fixture `parallel-dispatch/a-dispatch-set-heading-publishes-beside-an-equal-authored-heading/expected/guide.bundle.md`, lines 9 to 16:

```text
## ⫽ Dispatch Set

[⇉ the source review](review__source.bundle.md)
[⇉ the test review](review__tests.bundle.md)

## ⫽ Dispatch Set

How this guide reviews. Read [this section](#⫽-dispatch-set-1).
```

Its manifest states `exit_status = 0` and `diagnostics = []`.

Verdict: agrees. `diagnostics.md:77` keeps the two refusals that do stand: distinct dispatch selections using one heading, and an authored child heading equal to a composed destination section.

### 5. Which selections carry a preamble

Pages:

- `docs/glossary.md:40`: "A whole-document selection carries it, and so does a document joined to a merged layout group by fragment selections alone."
- `docs/writing/hierarchy.md:121`: "A document may join a merged group through fragment selections alone, with no link selecting the whole of it. Such a document also contributes its preamble: its H1 title and the content between that title and its first H2."
- `docs/internals/selection.md:15`: "A document joined to a merged layout group by fragment selections alone also contributes its title and introduction, as Hierarchy states."
- `docs/writing/references.md:57`: "selects the whole document: its body with its preamble, less frontmatter."

Fixture `grouping/partial-selections-share-folder-preambles`. `source/modes/plan-mode.md` line 12 selects fragments alone:

```text
Run [Populate](../artifacts/epic-issue-body.md#populate) and [Validate](../artifacts/epic-issue-body.md#validate), then [Inspect](../artifacts/epic.md#inspect).
```

`expected/modes/plan-mode.bundle.md`, lines 27 to 35:

```text
## Artifacts

### Epic-Issue-Body

Populates an epic body.

### Epic

Tracks an epic's delivery.
```

Verdict: agrees.

### 6. The dispatch-set sub-section's heading

Pages:

- `docs/writing/composition.md:114`: "Destination sections follow the scope's own content. They stand before the scope's dispatch-set sub-section and its child sections." Its figure at `:120` labels the node `### ⫽ Dispatch Set`.
- `docs/writing/dispatch.md:146`: "A set naming two or more distinct effective selections gains one dispatch-set sub-section, headed `⫽ Dispatch Set`."
- `docs/glossary.md:68`: "headed `⫽ Dispatch Set`".

Fixture `parallel-dispatch/a-dispatch-set-heading-publishes-beside-an-equal-authored-heading/expected/guide.bundle.md`, line 9:

```text
## ⫽ Dispatch Set
```

Verdict: agrees. `grep -rni "in parallel" docs invocation.md README.md` finds nothing.

### 7. A run produces a bundle set

Pages, found with `grep -rni -e "single Markdown" -e "one Markdown file" -e "one Markdown document" -e "single file" -e "one continuous document" docs invocation.md README.md`:

- `README.md:31`: "One run turns an entry file, typically linked from `SKILL.md`, into a bundle set: the entry's bundle, and one for each dispatched selection."
- `README.md:50`: "A completed run writes a `.bundles` folder containing the entry Markdown bundle and any dispatched bundles".
- `docs/concepts.md:33-34`: bundle is "one Markdown document a run produces"; bundle set is "every bundle one run produces: the entry's, and one for each selection the run hands to another agent".
- `docs/concepts.md:38`: "A run of the fixture a dispatch to a target with a level names its model produces four bundles: the entry's, and one for each of the three documents the entry hands over."
- `docs/glossary.md:19`: "One validated Markdown document of the bundle set a run produces: the entry's, or one dispatched target's."
- `docs/glossary.md:28` and `docs/running/bundles.md:25-26`: "A run writes a bundle set."
- `docs/getting-started.md:20`: "writes a bundle: one Markdown file holding a task and everything its links reach."
- `invocation.md:12`: "bundles one local Markdown entry and its dependencies into a validated bundle, and each selection the entry dispatches into a bundle of its own."

Fixture `dispatch/a-dispatch-to-a-target-with-a-level-names-its-model/manifest.toml`, lines 16 to 21:

```text
bundles = [
  "expected/decide.bundle.md",
  "expected/gather.bundle.md",
  "expected/guide.bundle.md",
  "expected/record.bundle.md",
]
```

Verdict: agrees. Four bundles, as `concepts.md:38` counts. `getting-started.md:20` defines one bundle and is true of the run it describes. `README.md:18` is loose: see Defects.

## Also corrected

| Item | Now reads | Fixture | Verdict |
| --- | --- | --- | --- |
| The README sentence that broke off before "walks through the example" | `README.md:31`: "[Getting Started](docs/getting-started.md) walks through a first run." | None cited | Agrees: the sentence is whole and its link resolves to a page in `W`. |
| "compilation" at old `selection.md:88` | `docs/writing/substitution.md:169-170`: "A deferred document is a run of its own with its own entry. That run fixes its own mapping from its own entry's presets." | None cited | Agrees: "a run". |
| "compilation" at old `validation.md:91` | `docs/running/diagnostics.md:69`: "Explicit selection of a `stub` off the run's entry, also on a cached source" | None cited | Agrees: "the run's entry". |

## Retired words

Run from `W`:

```text
grep -rn -e "pf --out" docs invocation.md README.md                  no line
grep -rn "stages_gather-the-facts" docs invocation.md README.md      no line
grep -rn "In Parallel Sub-Section" docs invocation.md README.md      no line
grep -rni "compilation" docs invocation.md README.md                 no line
```

Wider searches: `grep -rn -e "--out" docs invocation.md README.md` finds no `--out` option, `grep -rni "in parallel"` finds nothing, and `grep -rni "compil"` finds only `docs/glossary.md:122-123`, the "compile" and "compiler" rows of Terms deliberately not used.

## Defects

1. `README.md:18`, uncertain. "The agent receives the selected material in one continuous document". True of one bundle, and line 31 of the same page states the bundle set. No change needed unless the overview should mention dispatched bundles.
