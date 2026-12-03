# Retention: Rules of the Old Pages

Old pages are those at the base commit, under `old/`. New paths are relative to `W/docs/` unless they name `invocation.md`. Each line is one rule of an old section and where it stands now.

Status: KEPT, PARTIAL (a detail was lost), MISSING, CUT (guide) for a rule that retells the guide `pf` prints, CORRECTED (plan) for a drifted statement the plan rewrites.

## Result

| Part | Rules | KEPT | PARTIAL | MISSING | CUT (guide) | CORRECTED (plan) |
| --- | --- | --- | --- | --- | --- | --- |
| A. `sources.md`, all sections | 80 | 79 | 0 | 0 | 0 | 1 |
| B. `references.md`: Classification, Selection by reference, Operators | 40 | 40 | 0 | 0 | 0 | 0 |
| C. `composition.md`: Operator marks | 14 | 14 | 0 | 0 | 0 | 0 |
| D. `dispatch.md`: Briefs, Models | 56 | 54 | 0 | 0 | 1 | 1 |
| E. `references.md`: Diagram links | 30 | 30 | 0 | 0 | 0 | 0 |
| F. `architecture.md`, `selection.md`, `destinations.md`, `validation.md` | 205 | 200 | 0 | 0 | 0 | 5 |
| Total | 425 | 417 | 0 | 0 | 1 | 7 |

A row is one line of the tables below, and some rows hold several clauses of one old sentence. `evidence/count.py` counts parts A to E. No rule is MISSING and none is PARTIAL. Part F stands in full in `evidence/retention-internals.md`, with its own table for each old section; its summary is repeated at the end of this file.

## A. Old `sources.md`

### Opening and Capture (lines 3 to 17)

| Old line | Rule | Now stands at | Status |
| --- | --- | --- | --- |
| 3 | Every Markdown file a run reads is a source | `writing/sources.md` The basics, :19-20 | KEPT |
| 5 | Each file is opened once and decided from that one reading | `writing/sources.md` :20 | KEPT |
| 7 | Each declaration is read and dropped; `..` is resolved before rewriting | `writing/sources.md` Example, :11-15 | KEPT |
| 15 | Each distinct source is opened once; path, bytes, hash and metadata kept together | `writing/sources.md` Capture, :53 | KEPT |
| 15 | Each source is rechecked before publication | :53 | KEPT |
| 15 | A source that changed, disappeared or resolves elsewhere fails with `E_SOURCE_CHANGED` | :53, table :149 | KEPT |
| 15 | A failed run writes nothing | :53 | KEPT |
| 17 | Only regular files are sources | :55 | KEPT |
| 17 | A symbolic link on the path fails with `E_SOURCE_SYMLINK` | :57, table :147 | KEPT |
| 17 | A source that cannot be opened or read fails with `E_SOURCE_ACCESS` | :58, table :148 | KEPT |
| 17 | A bundled target that is missing or no regular file fails with `E_TARGET_NOT_FOUND` | :59, table :145 | KEPT |

### The declaration (lines 19 to 34)

| Old line | Rule | Now stands at | Status |
| --- | --- | --- | --- |
| 21 | A `prosiform` mapping in leading frontmatter declares; `prosiform: {}` too | `writing/sources.md` :21-24 | KEPT |
| 21 | A link naming a declaring document is a dependency | :25-26 | KEPT |
| 21 | A link naming a document that declares nothing is text; its frontmatter is read and no further byte | :27-28 | KEPT |
| 21 | A link naming a document that does not exist is text | :28 | KEPT |
| 23 | A link resolves from the directory of the file that wrote it | :29-30 | KEPT |
| 23 | The target's declaration then decides whether it is bundled | :30 | KEPT |
| 23 | Where a file sits decides nothing; one document reached twice is one answer; a target may sit above the working directory | :31-32 | KEPT |
| 25-32 | Figure 1 | :40-47 | KEPT |
| 34 | Every entry reference names a document that declares | :33-34 | KEPT |
| 34 | One that does not fails with `E_TARGET_NOT_FOUND` before any source is read | :34, table :144 | KEPT |

### The working directory (line 38)

| Old line | Rule | Now stands at | Status |
| --- | --- | --- | --- |
| 38 | The working directory confines the run, captured once at the start | `writing/sources.md` :35-36 | KEPT |
| 38 | An entry reference resolves from it; diagnostic paths are written from it | :36 | KEPT |
| 38 | An entry's parent segments resolve from it too | The working directory, :63 | KEPT |
| 38 | An absolute path, a drive path, a scheme or an authority fails with `E_SOURCE_OUTSIDE_ROOT` | :65-71, table :146 | KEPT |
| 38 | Inside a source, such a link is text | :71 | KEPT |

### Frontmatter (lines 40 to 80)

| Old line | Rule | Now stands at | Status |
| --- | --- | --- | --- |
| 42 | Frontmatter is read for metadata and excluded from the body | `writing/frontmatter.md` The block, :53-54 | KEPT |
| 42 | Opens on the first physical line with exactly `---`; closes at the next `---` or `...`; a byte-order mark may precede | :47-50 | KEPT |
| 44 | One YAML 1.2 Core mapping | :56 | KEPT |
| 44 | Malformed YAML, a root that is no mapping, duplicate keys, aliases, merge keys and custom tags fail with `E_INVALID_FRONTMATTER` | :58-61, table :218-219 | KEPT |
| 44 | An opener with no closer fails with `E_UNTERMINATED_FRONTMATTER` | :50, table :217 | KEPT |
| 46 | The presence of `prosiform` is the declaration | `writing/sources.md` :23-24; `writing/frontmatter.md` :24-25 | KEPT |
| 46 | Every key is a preset name whose value is a mapping; anything else fails with `E_INVALID_CONVERSION_METADATA` | `writing/frontmatter.md` :26-27, :71-72, table :221 | KEPT |
| 46 | `default` is in force wherever the document is bundled; a title selects other presets by comma-separated names | `writing/presets.md` :63-66 | KEPT |
| 46 | A key outside the listed fields fails as an unknown field | `writing/frontmatter.md` :28-29, table :222 | KEPT |
| 46 | A budget name or a caller's option is such a key, with the reason | :77-80 | KEPT |
| 46 | `root` fails at the top level or within a preset, naming the field, with the reason | :81-82, table :223 | KEPT |
| 50 | `group`: one single-entry mapping; name without `:` or `/`; integer 1 to 6 | `group`, :95-102 | KEPT |
| 51 | `subst`: required ordered `pairs`, optional `scope` of `document` (default) or `run` | `subst`, :117-126 | KEPT |
| 52 | `choice`: one nonempty one-line string, or a mapping of exactly `group` and `states` | `choice`, :148-153 | KEPT |
| 53 | `stub`: one nonempty one-line string | `stub`, :169-170 | KEPT |
| 54 | `brief`: one fragment naming a heading of the declaring document | `brief`, :187-190 | KEPT |
| 55-56 | `level`: one nonempty one-line string; `levels`: a mapping of such strings | `level` and `levels`, :202-207 | KEPT |
| 58 | A brief is bundled as a `↳` composition, lifted around the dispatch line, lead content above and child sections beneath | `writing/briefs.md` :76-77, :127-128, :146-147 | KEPT |
| 58 | "so the dispatching agent reads it before it hands the bundle on" | `writing/briefs.md:130` says "Its reader therefore meets the brief's lead content first"; `glossary.md:49` states what the dispatch carries and no reader | KEPT |
| 58 | A `brief` that is no such fragment fails with `E_INVALID_CONVERSION_METADATA` naming the field | `writing/frontmatter.md` :189-190, :86, table :235 | KEPT |
| 58 | A fragment naming a heading the document lacks fails the dispatch with `E_TARGET_NOT_FOUND` | `writing/briefs.md` table :283; `writing/frontmatter.md` :191-192 | KEPT |
| 60 | `level` and `levels` use; a malformed one fails with `E_INVALID_CONVERSION_METADATA` | `writing/models.md` :57-60; `writing/frontmatter.md` :206-207, table :236 | KEPT |
| 62 | `group: {modes: 1}` joins the document to a group at a depth | `writing/hierarchy.md` :52-53, :58-59 | KEPT |
| 62 | A link places the document under one group; another placement takes another preset | `writing/presets.md` Group pairs, :179-186 | KEPT |
| 62 | A group name of hyphens, underscores and whitespace alone fails | `writing/frontmatter.md` :97-98, table :225 | KEPT |
| 62 | A file whose presets name no group keeps a group of its own | `writing/presets.md` :183-184 | KEPT |
| 64 | `subst` shape: only `pairs` and `scope`; `pairs` may be empty; a list-shaped `subst`, an unknown setting, a wrong type or scope value fails | `writing/frontmatter.md` :117-126, table :226 | KEPT |
| 64 | `default` uses document scope; a stub states run scope | :127-128, table :228 | KEPT |
| 64 | A side holding a colon and a space is quoted | :123-124 | KEPT |
| 66 | A non-single entry, a key that is no string, a depth outside 1 to 6, an empty or non-string side, a side the reference grammar refuses, a side ending in a separator fail with `E_INVALID_CONVERSION_METADATA` | :96-102, :119-122, tables :225, :227 | KEPT |
| 66 | Duplicate normalized keys, a key naming its own value, a value naming no Markdown document and a fragment-only key fail with `E_INVALID_USAGE`, exit 2 | :130-135, table :229; exit at `running/diagnostics.md:58` | KEPT |
| 66 | Other top-level fields carry no conversion meaning | :83-84 | KEPT |
| 68 | A string `choice` makes an alternative of the unnamed group; a mapping names its group; the preset's own `group` is layout | `writing/frontmatter.md` :150-153, :159; `writing/choices.md` :61-64, :100-103 | KEPT |
| 70 | Choice group name grammar: one nonblank printable line; trimmed, case-folded, compared whole; reserved characters; literal characters; `unnamed` is an ordinary name; names are local to one document | `writing/choices.md` :104-118 | KEPT |
| 72 | Alternative names: nonblank, no comma, unique after trimming and case folding across the document; matched names keep their spelling | `writing/frontmatter.md` :154-155 | KEPT |
| 72 | Malformed choices, `choice` in `default`, both `choice` and `stub` fail with `E_INVALID_CONVERSION_METADATA` | :156-157, tables :230-234 | KEPT |
| 72 | A preset whose trimmed name begins with `?` fails | :76 "A preset whose trimmed name begins with `?` is refused", table :224 | KEPT |
| 74 | Stub declaration; a malformed stub line, a `stub` in `default`, a stub with document-scoped `subst` fail; a stub without `subst` keeps its role | `stub`, :169-176, tables :228, :233-234 | KEPT |
| 76 | Frontmatter counts toward the byte budgets and obeys the nesting budget on its own count; it supplies no headings, links or content | :53-54, :64-65 | KEPT |
| 78 | The two-axis example and its harness and profile declaration; names imply no inherited settings | `writing/choices.md` :106-107, :289-304; `glossary.md:53` | KEPT |
| 80 | The shared-profile example; the preset listing shows declared scope before selection | `writing/substitution.md` :131, :230-254 | KEPT |

### The profile, Text that is not a source, Why a source is read whole (lines 82 to 110)

| Old line | Rule | Now stands at | Status |
| --- | --- | --- | --- |
| 84 | One versioned grammar, `prosiform-markdown`, reported by `-v`; CommonMark with pipe tables and strikethrough; task-list markers kept | `writing/sources.md` The profile, :75 | KEPT |
| 86 | Valid UTF-8 or `E_INVALID_ENCODING`; no replacement characters; one byte-order mark removed | :77-78, table :150 | KEPT |
| 86 | `.md` and `.markdown` in any case; another entry suffix fails with `E_UNSUPPORTED_ENTRY_SUFFIX` | :79-80, table :151 | KEPT |
| 88 | Raw HTML in selected content fails with `E_RAW_HTML`, with one exception | :81-82, table :152 | KEPT |
| 88 | A command block: a paragraph opening `<big><pre>` and closing `</pre></big>`; its links are followed and rewritten | Command blocks, :88, :106-107 | KEPT |
| 90-95 | The example command reads `pf --out` | :92 reads `pf -o` | CORRECTED (plan) |
| 97 | `<pre>` or `<big>` alone, an unclosed wrapper and one with an attribute are raw HTML | :121 | KEPT |
| 97 | Footnotes, wiki links and heading attributes fail with `E_UNSUPPORTED_CONSTRUCT` where they would name a dependency or a section | :83-84, table :153 | KEPT |
| 103 | A link inside code is an example, but for a diagram's link lines | Text that is not a source, :127-128 | KEPT |
| 104 | A bare path is text | :129-130 | KEPT |
| 108 | The whole file is parsed; the heading index and the definitions are needed | Why a source is read whole, :134 | KEPT |
| 108 | A file's content fails the run only where the run needed it | :136 | KEPT |
| 110 | An unreadable encoding or nesting past the budget still fails, reported as an inability to index the source | :138, table :154 | KEPT |

## B. Old `references.md`: Classification, Selection by reference, Operators

### Opening and Classification (lines 3 to 43)

| Old line | Rule | Now stands at | Status |
| --- | --- | --- | --- |
| 5 | Every link in a source is a reference, answered before anything is bundled | `writing/references.md` :19-20 | KEPT |
| 13 | A dependency carries no scheme and no authority and names a declaring Markdown document or section | :23-24 | KEPT |
| 13 | A dependency is followed, bundled and rewritten to its destination | :25-26 | KEPT |
| 13 | A composition directive is a dependency whose target lands beneath the section writing it | :31-32; `internals/selection.md:45-46`; `glossary.md:70` | KEPT |
| 15 | The question is asked of the target | :21-22 | KEPT |
| 15 | Where either file sits decides nothing | `writing/sources.md` :31-32 | KEPT |
| 17 | A `subst` pair is asked first, on the identity the reference normalized to | `writing/references.md` :34, figure :42; `writing/substitution.md` :63, :111-112 | KEPT |
| 19-27 | The five kinds carried as text, with what happens to each | What is carried as text, :77-85 | KEPT |
| 29 | A bundle naming a resource succeeds and warns once with `W_RESOURCE_PORTABILITY` | :87, table :98 | KEPT |
| 31-43 | Figure 1 | :38-50 | KEPT |

### Selection by reference (lines 47 to 51)

| Old line | Rule | Now stands at | Status |
| --- | --- | --- | --- |
| 47 | Each inline or reference-style link supplies its own names through its title, preamble and operator-marked links among them | `writing/presets.md` Title grammar, :98-101 | KEPT |
| 47 | Complete-name matching and layering over `default` | `writing/presets.md` :82-96, :67-68 | KEPT |
| 47 | A redirected link's tags match the substitute's own declarations | `writing/substitution.md` :109-110 | KEPT |
| 47 | A diagram link's title is its tooltip | `writing/presets.md` :102; `writing/diagram-links.md` :41-42 | KEPT |
| 47 | Image and external-reference titles select nothing | `writing/presets.md` :104 | KEPT |
| 47 | A title tag stating operator marks fails with `E_UNSUPPORTED_CONSTRUCT`, naming the link and the line its block opens on | `writing/presets.md` :109, table :238 | KEPT |
| 47 | A `?` or `?group` token selects no preset | `writing/presets.md` :108 | KEPT |
| 49 | No fragment, or an empty one, selects the whole document with its preamble, less frontmatter | `writing/references.md` :56-57 | KEPT |
| 49 | A fragment selects one section, ending before the next heading of equal or higher level | :58-59 | KEPT |
| 51 | Only a heading names a section; the fragment is looked up exactly as spelled | :60-61 | KEPT |
| 51 | No heading: `E_TARGET_NOT_FOUND`; nested heading: `E_NESTED_SECTION_TARGET`; shared slug: `E_AMBIGUOUS_SOURCE_HEADING` | :67-71, table :95-97 | KEPT |
| 51 | Each is reported ahead of a failure of alternatives or presets | :73 | KEPT |

### Operators (lines 55 to 92)

| Old line | Rule | Now stands at | Status |
| --- | --- | --- | --- |
| 55 | An operator is a mark opening a link's text, followed by a space | `writing/operators.md` :19 | KEPT |
| 55 | A diagram link's text is its element's text | :87-88; `writing/diagram-links.md` :39-40 | KEPT |
| 57-62 | The four marks and what each states | :21-26. The `⇉` and `⫽` rows now say what `pf` does; "a sub-agent follows the target" stands at `glossary.md:64` and `:66` | KEPT |
| 64 | An operator's target adds no content, no dependency and no group membership | :30-31 | KEPT |
| 64 | The target must exist and name the heading it names | :34-35 | KEPT |
| 66-70 | A mark on a link makes it a dispatch, and the run publishes a second bundle | Example, :11-15 | KEPT |
| 72 | A mark followed directly by text opens no operator | :28-29 | KEPT |
| 74 | Symbols are written together, one blank before the text | :36-37 | KEPT |
| 74 | `¬↳` is a deferred composition | :79-80 | KEPT |
| 74 | `¬⇉` is refused; `⇉↳` is refused; a blank between two symbols is refused; `⇉⫽` is refused, each with its reason | Combinations, :73-76; table :213-216 | KEPT |
| 74 | An arrow label is refused | :77, Arrow labels :92 | KEPT |
| 74 | An operator naming anything but a declaring Markdown document or section is refused | :83-84, table :218 | KEPT |
| 74 | One naming a document that does not exist fails with `E_TARGET_NOT_FOUND` | :85-86, table :219 | KEPT |
| 76 | The published link drops its marks, but a dispatch to a bundle file | :172-173 | KEPT |
| 76 | A deferral publishes its target's path from the bundle's folder, and runs as written from there | :174-177 | KEPT |
| 76 | A dispatch publishes a link to a bundle file; a set a link to its sub-section | :192-197 | KEPT |
| 76 | Neither is rewritten to a destination inside the bundle | :200-201 | KEPT |
| 78-92 | Figure 2 | :43-57 | KEPT |

## C. Old `composition.md`: Operator marks (lines 60 to 96)

| Old line | Rule | Now stands at | Status |
| --- | --- | --- | --- |
| 62 | Composition has one mark | `writing/operators.md` Arrow labels, :92 | KEPT |
| 62 | A label of exactly one arrow, marks and blanks set aside, fails with `E_UNSUPPORTED_CONSTRUCT`, naming the link and pointing at `[↳ …]` | :92, table :217 | KEPT |
| 62 | The four refused examples | :92 | KEPT |
| 62 | What an arrow is | :94; `glossary.md:69` | KEPT |
| 62 | Any other label is an ordinary link: seven kinds | :96-102 | KEPT |
| 64 | Operators and the composition mark share the written-together rule | :36-37 | KEPT |
| 68 | `[↳ Inputs]` is a directive | Combinations, :70 | KEPT |
| 69 | `[¬↳ Inputs]` is a deferred directive, published as `[Inputs](#…)` | :71 | KEPT |
| 70 | `[⇉](a.md)` and `[↳](a.md)` are ordinary links | :72, :94 | KEPT |
| 71 | `[→]` and `[¬→]` are refused | :77 | KEPT |
| 72 | `[¬ ↳ Inputs]` is refused | :73 | KEPT |
| 73 | `[⇉↳ …]` and `[⫽↳ …]` are refused | :75 | KEPT |
| 74-75 | `[¬⇉ …]` is refused; `[¬ …]` is a deferral | :74, :67 | KEPT |
| 79-96 | Eighteen fixtures | Contract, :236-253: all eighteen are linked | KEPT |

## D. Old `dispatch.md`: Briefs and Models

### Briefs (lines 71 to 127)

| Old line | Rule | Now stands at | Status |
| --- | --- | --- | --- |
| 71 | A target's preset names a section as its brief, a fragment of its own document | `writing/briefs.md` :72-73 | KEPT |
| 79 | A dispatch carries the brief its presets in force name | :74-75 | KEPT |
| 79 | In `default`, every dispatch carries it; in a named preset, the dispatch selecting it | :75 | KEPT |
| 79 | A dispatch with no brief in force publishes as an ordinary dispatch | :82-83 | KEPT |
| 79 | A named preset's brief holds over `default`'s | :75 | KEPT |
| 79 | Two selected presets naming different briefs fail with `E_INVALID_USAGE`, naming both | table :282: "the refusal names both presets" | KEPT |
| 81 | A briefed `⇉` link, and a set of one, is lifted one level below its section, headed by its link text | :76-77, :137-138 | KEPT |
| 81 | Body order: lead content, dispatch line, child sections and composed sections one level down | :127-128 | KEPT |
| 81 | The dispatch line stands under no heading the brief emits | :129-130 | KEPT |
| 81 | The link is published without its mark, title as authored, pointing at the sub-section | :78-79 | KEPT |
| 81 | A diagram link naming the sub-section drops its mark; one pointing at a bundle keeps it | :139-140; `writing/diagram-links.md` :111-114 | KEPT |
| 81 | Where the sub-section stands in its section | :133-134 | KEPT |
| 83-115 | Two examples | Example :47-64; :107-123 | KEPT |
| 117 | Bundled as a `↳` composition under the dispatch's presets; links resolve through those presets' pairs over `default` | :146-149 | KEPT |
| 117 | Its links are followed into the dispatching bundle's closure | :148-149 | KEPT |
| 117 | Its own heading gives way to the generated one | :131-132 | KEPT |
| 117 | The target's own bundle carries the section unchanged | :80-81 | KEPT |
| 117 | Every dispatch carries its own complete copy, at its own level | :150-151 | KEPT |
| 117 | Two dispatches sharing a sub-section share one copy | :135-136 | KEPT |
| 117 | A link to the brief's own child stays in the copy | :154-155 | KEPT |
| 117 | A region composed more than once shares its dispatches, unless routed apart | :156-157 | KEPT |
| 117 | Two copies routing one briefed dispatch apart fail with `E_HEADING_COLLISION`, with the reason | :158-159, table :287 | KEPT |
| 119 | A dispatch a brief writes is its own; its brief is lifted one level below, after the outer brief | :163-166 | KEPT |
| 119 | It is never a member of a set around the brief | :164 | KEPT |
| 119 | A loop of briefs fails with `E_DISPATCH_CYCLE`, naming the chain and the closing dispatch | :169-170, table :289 | KEPT |
| 119 | The loop is found before any level is fitted; a composed section past H6 still fails | :173-174 | KEPT |
| 121 | A picking dispatch holds its brief around its pick lines | :258-259 | KEPT |
| 121 | The brief is declared in `default` or an ordinary preset, bundled with no member of the open group | :260-263 | KEPT |
| 121 | A brief needing the open group fails with `E_ALTERNATIVE_UNRESOLVED`, with its remedy | :264-265, table :291 | KEPT |
| 121 | A brief declared by an alternative fails under the same code, with its remedy | :261, table :292 | KEPT |
| 123 | In a set with one briefed member, every member is lifted, in written order | :214-215 | KEPT |
| 123 | A briefed member holds lead content, its line, then its sections; an unbriefed one holds its line alone | :216-219 | KEPT |
| 123 | No line stands beneath another member's headings; a set with no brief lists bare lines | :220-223 | KEPT |
| 125 | Two `⇉` links alike share one sub-section | :135-136 | KEPT |
| 125 | A lifted sub-section or brief heading past H6 fails with `E_HEADING_DEPTH_OVERFLOW` | table :285 | KEPT |
| 125 | One dispatch text for two selections fails with `E_HEADING_COLLISION` | table :286 | KEPT |
| 125 | A `brief` naming another document, or a fragment no reference decodes, fails with `E_INVALID_CONVERSION_METADATA`; a missing heading with `E_TARGET_NOT_FOUND` | `writing/frontmatter.md` :189-190; `writing/briefs.md` table :283-284 | KEPT |
| 125 | A `brief` in force for a link that is no dispatch has no effect | :84-85 | KEPT |
| 127 | The two examples and the example guide | :267-274 | KEPT |

### Models (lines 131 to 168)

| Old line | Rule | Now stands at | Status |
| --- | --- | --- | --- |
| 131 | A stage declares a level; the entry maps each level to a model | `writing/models.md` :7, :57-60 | KEPT |
| 150 | The level map is the `levels` the entry's presets in force state, read from the entry alone | :96-97 | KEPT |
| 150 | Every dispatch of the run resolves against it, in every bundle | :98-99 | KEPT |
| 150 | A named preset's map layers over `default`'s, level by level; the `trial` example | :74-94, :100-101 | KEPT |
| 150 | Two selected presets mapping one level apart fail with `E_INVALID_USAGE`, naming both | :102-103, table :170 | KEPT |
| 150 | Two maps are two entry selections, each with its own run folder | :104-105 | KEPT |
| 152 | A target's level comes from its dispatch's presets; a named preset's holds over `default`'s | :106-107 | KEPT |
| 152 | `on` and the model follow a `⇉` link, a set line, a pick line and a lifted brief's line | :145-150 | KEPT |
| 154-157 | The example names `stages_gather-the-facts.bundle.md` | :42-43 reads `gather.bundle.md`; :136-140 reads `stages/gather.bundle.md` | CORRECTED (plan) |
| 159 | A pick line carries its own alternative's model before the em dash | :151-152 | KEPT |
| 159 | A target with no level gains nothing | :63-64 | KEPT |
| 159 | A diagram names the model on a comment line beneath its link line | :153-154 | KEPT |
| 166 | The model is a dispatch setting, not prompt text | :157-158 | KEPT |
| 166 | The guide tells the dispatching agent to start the sub-agent on it; the hand-over carries the path and inputs alone | No page | CUT (guide) |
| 168 | An unmapped level fails with `E_LEVEL_UNMAPPED`, naming the level and the dispatch | :65-66 "The diagnostic names the capability level and the dispatch", table :168 | KEPT |
| 168 | The entry states no level; one in force fails with `E_LEVEL_ON_ENTRY` | :67-68, table :169 | KEPT |
| 168 | A deferred stage states no level and its run reads its own entry's map | :108-109 | KEPT |

## E. Old `references.md`: Diagram links (lines 112 to 135)

| Old line | Rule | Now stands at | Status |
| --- | --- | --- | --- |
| 112 | In a `mermaid` block, link-line destinations are references, counted against `links` and followed | `writing/diagram-links.md` :33-34, :47-48 | KEPT |
| 116-119 | The five line forms | Link lines, :56-62 | KEPT |
| 121 | The diagram's type is its first word, front matter, directives and comments aside | :64-65 | KEPT |
| 121 | `link` in any other diagram is carried as written | :66-67 | KEPT |
| 121 | Keywords match in any case | :68-69 | KEPT |
| 121 | Several statements on one line, each ended by `;` | :70-71 | KEPT |
| 123 | A sequence diagram spells its fragment `#35;<slug>` | :72-73 | KEPT |
| 123 | A Gantt `click` binds a handler | :76-77 | KEPT |
| 125 | A callback, a silent destination, no document and a C4 `$link` open nothing | :127-132 | KEPT |
| 125 | A `links` array or non-string value is refused, with the reason | :82-83, table :146 | KEPT |
| 127 | A Kanban link and a label `<a>` are not followed; one naming a local document is refused | :133-134, table :147 | KEPT |
| 127 | Where Mermaid draws no `<a>` element, one is carried as written | :135-136 | KEPT |
| 129 | The element's text is the link's text; the tooltip is its title | :39-42 | KEPT |
| 129 | A flowchart node's text; the last text given is read | :95-96 | KEPT |
| 129 | A class's text is its label | :97-98 | KEPT |
| 129 | Marks opening the text state the operator, as Operators states; a mark with no blank opens none | :99-100 | KEPT |
| 129 | An element drawn with its name carries no operator, nor does a link in any other diagram | :101-102 | KEPT |
| 129 | The tooltip's tags select presets, the pick token among them | :103-104 | KEPT |
| 129 | A tooltip tag stating marks fails with `E_UNSUPPORTED_CONSTRUCT`, naming the link and its line | :105-106, table :143 | KEPT |
| 129 | The three worked nodes | table :89-93 | KEPT |
| 129 | A diagnostic names a diagram link by keyword and node | :49-50 | KEPT |
| 131 | A second link line on one element fails with `E_UNSUPPORTED_CONSTRUCT`, naming both lines | :45-46, :80-81, table :142 | KEPT |
| 133 | A Gantt `click` has one form; any other opens nothing and states no operator and no title | :78-79 | KEPT |
| 133 | One naming a local Markdown document fails with `E_UNSUPPORTED_CONSTRUCT`, naming its line; a remote one is carried | :79 "the diagnostic names its line", table :145 | KEPT |
| 135 | No tooltip selects `default` alone; a sequence diagram's links carry no title and no operator; labels supply no tags | :43-44, :107-108 | KEPT |
| 135 | The destination is published as its operator publishes it | :109-110 | KEPT |
| 135 | A composing label and a locally dispatching label drop their marks | :111-112 | KEPT |
| 135 | A label pointing at a bundle keeps its dispatch mark | :113-114 | KEPT |
| 135 | The tooltip and the rest of the block keep their text, but for the run's names a deferral gains | :120-124 | KEPT |
| 135 | A deferring line with no tooltip gains one after the destination | :125-126 | KEPT |

## F. Old `architecture.md`, `selection.md`, `destinations.md`, `validation.md`

The full tables stand in `evidence/retention-internals.md`: one table for each old section, 205 rows. Its summary:

| Status | Rows |
| --- | --- |
| KEPT | 200 |
| CORRECTED (plan) | 5 |
| PARTIAL, MISSING, CUT (guide) | 0 |

CORRECTED (plan): `architecture.md:5` and `:29` (a bundle is the single file a run produces); `destinations.md:26` (the run-pf line precedes every heading); `selection.md:112-119` and `destinations.md:52-63` (retired figures, whose rules stand at `internals/selection.md:72` and in the Target integrity row of `internals/validation.md:20`, which `internals/destinations.md:88` names and links).

Two KEPT rows stand in the old page's words:

- Old `architecture.md:110`, "Nothing else is rewritten". `concepts.md:153` says "the wording around it is carried as written. Nothing else is rewritten." The per-link rules stand at `internals/destinations.md:82-86`.
- Old `validation.md:139`, a fixture "binds any implementation". `internals/validation.md:81` says "It names no language, package or module, so it binds any implementation: it states what a build does and not how one is written."

Six rules are KEPT outside `concepts.md` and `internals/`:

- Old `architecture.md:144`, the swap, the untouched output folder and the ledger's projection: `running/bundles.md:130-135` and `:147-150`, `running/ledger.md:117`.
- Old `architecture.md:66`, five preset-selection rules: `writing/presets.md:65-74` and `:103-104`.
- Old `architecture.md:81` and `selection.md:121`, where a merged group nests: `writing/hierarchy.md:95`.
- Old `destinations.md:50`, links kept as authored bytes: `writing/references.md:81-85`.
- Old `destinations.md:50`, what deferred and dispatched links publish: `writing/operators.md:172-175` and `:192-195`.
- Old `validation.md:36`, exit `4` for `E_UNEXPECTED_INTERNAL_ERROR`: `running/diagnostics.md:85`.

## Defects

None. `src/prosiform/metadata.py:505` trims a preset's name before it tests for `?`, as `writing/frontmatter.md:76` states.
