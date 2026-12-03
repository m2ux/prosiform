# AC8: One Owner per Rule

`W` is the checkout `.worktrees/f47-documentation-structure`. Every search runs from `W` as `grep -rnF "<marker>" docs invocation.md`. A row passes the search when the owner alone holds the marker.

A marker match is weak evidence, so each row also records a reading of the pages the plan's "Stated today on" column names, at their new paths, and of the pages their sections moved to. A restatement is a sentence that states the rule in other words. A sentence that names the rule and links its owner is no restatement.

## Result

- Marker search: 15 of 15 rows pass. Fourteen markers stand once, on the owner. The guide's row passes by reference to `guide-search.md`, with the reservations that file lists.
- Restatements found by reading: No row carries a plain one. 7 rows carry none. 7 rows carry only uncertain text: a glossary definition, the concepts outline and its kept figure, the tutorial, or `docs/maintaining/output-budget.md`, whose content is fixed. The guide's row is read in `guide-search.md`.

## Table

| Rule | Owner | Marker | Search result | Restated elsewhere |
| --- | --- | --- | --- | --- |
| Operator marks and their combinations | `docs/writing/operators.md` | `Where a link carries two marks, no blank stands` (line 37) | 1 hit: `docs/writing/operators.md:37`. Pass. | No. `docs/writing/composition.md:73` names the space rule and links it: "A `↳` followed directly by other text opens no directive, as [Operators](operators.md#the-basics) states." `composition.md:70` states what makes a link a directive, under the Recognition heading the page owns. `composition.md:63-64` states the deferred directive, which `operators.md:80` hands to Composition by link. Uncertain, as summaries: `docs/glossary.md:62` (operator row lists the four marks), `docs/concepts.md:63-69`, `docs/getting-started.md:202`. Named and linked: `references.md:31-32`, `dispatch.md:19-20` and `:56`, `diagram-links.md:99-100`. |
| What a deferral, a dispatch and a set publish | `docs/writing/operators.md` | `A published link carries its text without the marks` (line 173) | 1 hit: `docs/writing/operators.md:173`. Pass. | Uncertain. `docs/glossary.md:63`, `:64` and `:66` define each mark and state nothing a link is published as. `docs/writing/dispatch.md:171-172`: "A dispatch set of one is a single dispatch. A set whose links all name one effective selection gains no sub-section, and each link is published as [Operators](operators.md#what-each-mark-publishes) states", beside `operators.md:196-197`; the publication is linked, and the sub-section is the page's own. `docs/getting-started.md:220` "the link, which keeps its mark and points at the second file" (tutorial); `docs/writing/diagram-links.md:113-114` (an element pointing at a bundle file keeps its dispatch mark). |
| The guide's rules | The build | None: no page owns them | See `guide-search.md`. No sentence of the guide stands on any page: 77 phrases searched, 2 with hits, neither a guide sentence. Pass by reference. | See `guide-search.md`: 2 items held for a decision, 3 uncertain. |
| Link-title preset grammar | `docs/writing/presets.md` | `Split the title on literal commas` (line 82) | 1 hit: `docs/writing/presets.md:82`. Pass. | Uncertain. `docs/writing/dispatch.md:65` "Reordered, repeated, differently cased and unknown tags name the same effective selection" and `docs/running/bundles.md:116` "Unknown names, tag order, case and repetition do not change that effective set." Each applies steps 3 and 4 of the grammar to a bundle's identity. Named and linked: `frontmatter.md:76` ("A link's title selects it by that name, as [Presets](presets.md#title-grammar) states."), `invocation.md:55`, `choices.md:66`, `diagram-links.md:103-104`, `concepts.md:105`, `references.md:64-65`. |
| Frontmatter field grammar | `docs/writing/frontmatter.md` | `and its value is a mapping of that preset's fields` (line 27) | 1 hit: `docs/writing/frontmatter.md:27`. Pass. | No. `briefs.md:73`, `models.md:58-60`, `choices.md:62`, `substitution.md:46` and `hierarchy.md:53` each give one example and link the card. `choices.md:100-118` states the choice group name grammar, which `frontmatter.md:153` hands to it by link. `invocation.md:195` names the page. |
| Choice groups, pick tokens and picks | `docs/writing/choices.md` | `Each choice group that matters takes exactly one member` (line 67) | 1 hit: `docs/writing/choices.md:67`. Pass. | Uncertain, glossary only. `docs/glossary.md:76`: "An entry answers each requested group with one `--pick`, and a picking dispatch leaves one group open and publishes one child for each of its members." It says what the token asks for and states no single rule of Choices in full. `docs/glossary.md:44` defines the local choice group in one sentence and states no count. Named and linked: `presets.md:172-173`, `invocation.md:69-70` and `:174`, `dispatch.md:50`, `operators.md:206`, `briefs.md:227`. `invocation.md:46` is the options table row, which `make invocation` holds to `pf -h`. |
| Substitution lookup, scope and warnings | `docs/writing/substitution.md` | `The key is tried before the layer` (line 87) | 1 hit: `docs/writing/substitution.md:87`. Pass. | No. `references.md:34`, `composition.md:80` and `:171-172`, `dispatch.md:91-92`, `presets.md:168-169` and `:213-214` each state their own case in one or two sentences and link. `substitution.md:122-123` and `:139-140` hand layering and composed copies to Presets and Composition by link. |
| Link resolution and the declaration | `docs/writing/sources.md` | `Each link carrying a path resolves from the directory` (line 30). Second check: `mapping is the document's` (line 24) | 1 hit each: `docs/writing/sources.md:30` and `:24`. Pass. | No. Named and linked: `docs/writing/dispatch.md:86` ("A link in it resolves as [Sources](sources.md#the-basics) states."), `docs/writing/references.md:82-83` (each row reads "Emitted as authored, as [Sources](sources.md#the-basics) states."), `docs/writing/frontmatter.md:82` ("[Sources](sources.md#the-basics) states where a link resolves from and what confines the run"), `references.md:22`, `frontmatter.md:24-25`, `invocation.md:63` and `:194`, `getting-started.md:71`. Uncertain: `docs/concepts.md:44` "A link is followed only to a document that declares. Where either file sits decides nothing" (outline; the link stands at line 57); `docs/glossary.md:16`. |
| Options, budgets and exit statuses | `invocation.md` | `Every budget holds per bundle, because each bundle is read` (line 82) | 1 hit: `invocation.md:82`. Pass. | Uncertain. `invocation.md:82` states what each budget counts for one bundle, and `docs/writing/dispatch.md:89-90` names it: "Each bundle is held to the budgets on its own, as [Invocation](../../invocation.md#budgets) states." `docs/running/diagnostics.md:119-124` states how a crossing is reported and what an override may be, which `invocation.md:102` hands to Diagnostics by link. `docs/maintaining/output-budget.md:5` "The `output-bytes` budget defaults to 262,144." and `:25` "one of eight budgets a run holds each bundle to"; that page's content is fixed. |
| Diagnostic codes with their exit status | `docs/running/diagnostics.md` | `A diagnostic without one reports a defect the contract` (line 41) | 1 hit: `docs/running/diagnostics.md:41`. Pass. | No. `docs/glossary.md:114` defines a diagnostic as "One message a run emits to standard error, carrying a severity and a stable code." No page other than `diagnostics.md` pairs a code with an exit status. `internals/validation.md:38-41` lists two codes in its own refusal table, with no exit status. `invocation.md:227-233` holds the exit status table, which that page owns. |
| The bundle's opening | `docs/running/bundles.md` | `Every bundle a run writes opens on the H1 heading` (line 55) | 1 hit: `docs/running/bundles.md:55`. Pass. | Uncertain. `docs/getting-started.md:129-130`: "It opens on `§ Instructions`. Every bundle does. The line beneath is for the agent given the bundle." No link to Bundles (tutorial). `docs/glossary.md:33`: "The line every bundle carries as its first content beneath its `§ Instructions` heading, telling its reader to run `pf` and follow the guidance it prints." Named and linked: `invocation.md:21`, `internals/destinations.md:36`, `composition.md:341`. `internals/architecture.md:24` names the heading and the line in a module's row. |
| Publication and the swap | `docs/running/bundles.md` | `The run writes the whole set into a fresh folder` (line 130) | 1 hit: `docs/running/bundles.md:130`. Pass. | Uncertain, the figure alone. `docs/concepts.md:191` names the swap and links it: "swaps that folder in whole, as [Bundles](running/bundles.md#publication) states." The figure at `concepts.md:195-198` draws the steps of `bundles.md:130-133`; it is one of the ten concept figures the plan keeps. `docs/glossary.md:115` defines publication in one sentence and states no swap. `invocation.md:36` holds "swapped in whole" in the options table. Named and linked: `invocation.md:212-213`, `ledger.md:104-105`. |
| The ledger and verification | `docs/running/ledger.md` | `The ledger is projected from the run's own records` (line 117) | 1 hit: `docs/running/ledger.md:117`. Pass. | Uncertain, glossary only. `grep -rnF "projected from the run's own records" docs invocation.md` returns `docs/running/ledger.md:117` alone. `docs/concepts.md:203` says what the ledger records in one sentence, and `:205` links Ledger. `docs/glossary.md:31` "It states build facts alone, no agent's runtime and no policy." Named and linked: `invocation.md:73-76` and `:214-215`, `bundles.md:159-160`, `diagnostics.md:36`, `models.md:159-160`. |
| Where a group stands | `docs/writing/hierarchy.md` | `inside the division holding the document whose link placed` (line 95) | 1 hit: `docs/writing/hierarchy.md:95`. Pass. | No. `internals/selection.md:74`, `concepts.md:127`, `presets.md:188`, `frontmatter.md:104` and `invocation.md:198` each name the rule and link it. `grep -rn -i "first member\|stands inside\|stands at the top level" docs invocation.md` finds `hierarchy.md` alone. |
| The invariants | `docs/internals/validation.md` | `Validation compares the finished candidate with that record` (line 13). Second check: `each selected region appears exactly once` (line 26) | 1 hit each: `docs/internals/validation.md:13` and `:26`. Pass. | No. `docs/internals/destinations.md:88` names the row and links it: "[Validation](validation.md#the-invariants) holds each rewritten link to the destination of what it named, as its Target integrity row states." `destinations.md:102` names four invariants and states none. `concepts.md:211` and `glossary.md:113` name the invariants without stating one. |

## Commands

```text
cd W
grep -rnF "Where a link carries two marks, no blank stands" docs invocation.md
grep -rnF "A published link carries its text without the marks" docs invocation.md
grep -rnF "Split the title on literal commas" docs invocation.md
grep -rnF "and its value is a mapping of that preset's fields" docs invocation.md
grep -rnF "Each choice group that matters takes exactly one member" docs invocation.md
grep -rnF "The key is tried before the layer" docs invocation.md
grep -rnF "Each link carrying a path resolves from the directory" docs invocation.md
grep -rnF "mapping is the document's" docs invocation.md
grep -rnF "Every budget holds per bundle, because each bundle is read" docs invocation.md
grep -rnF "A diagnostic without one reports a defect the contract" docs invocation.md
grep -rnF "Every bundle a run writes opens on the H1 heading" docs invocation.md
grep -rnF "The run writes the whole set into a fresh folder" docs invocation.md
grep -rnF "The ledger is projected from the run's own records" docs invocation.md
grep -rnF "inside the division holding the document whose link placed" docs invocation.md
grep -rnF "Validation compares the finished candidate with that record" docs invocation.md
grep -rnF "each selected region appears exactly once" docs invocation.md
```

Each returns one line, on the owner. The restatement searches are:

```text
grep -rnF -e "projected from the run's own records" -e "never a mixture" -e "renamed aside" -e "swapped in whole" -e "holds per bundle" -e "measured on its own" docs invocation.md
grep -rn -i "resolves from" docs invocation.md
grep -rn -i "first member\|stands inside\|stands at the top level" docs invocation.md
```

The first returns `docs/running/ledger.md:117`, `docs/running/bundles.md:35`, `:36`, `:131` and `:135`, `invocation.md:36`, `:82` and `:213`, and the figure lines `docs/concepts.md:196` and `:197`. "measured on its own" has no hit. The second returns `docs/writing/sources.md:29`, `:30`, `:36`, `:42` and `:47`, `docs/writing/substitution.md:67` and `:69` (the key and the substitute, that page's own rule), `docs/writing/frontmatter.md:82` and `invocation.md:63` (each linking Sources), and `docs/writing/dispatch.md:86`.

## Defects

None.

## Uncertain

- `docs/concepts.md:195-198`: the swap figure draws the owner's four steps. The plan keeps the ten concept figures.
- `docs/maintaining/output-budget.md:5` and `:25`: budget facts beside `invocation.md`. The page's content is fixed.
- `docs/running/diagnostics.md:119-124`: budget reporting, handed to Diagnostics by `invocation.md:102`.
- `docs/writing/dispatch.md:65` and `docs/running/bundles.md:116`: the title grammar applied to a bundle's identity.
- The glossary rows at `docs/glossary.md:31`, `:33`, `:62` and `:76` each say what the term is in two sentences, and each links its owner.
- `docs/getting-started.md:129-130`, `:202` and `:220`, and `docs/concepts.md:44` and `:63-69`: tutorial and outline summaries.
