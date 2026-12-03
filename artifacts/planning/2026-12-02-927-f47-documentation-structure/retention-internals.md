# Rule retention: internals pages

Old pages are read at the base commit. New locations are paths relative to the checkout root. Line numbers are those of the files as read. A location outside the intended homes (`docs/concepts.md`, `docs/internals/*.md`) is marked "elsewhere".

Status values: KEPT, PARTIAL, CHANGED, MISSING, CORRECTED (plan), CUT (guide).

## docs/architecture.md

### Introduction (lines 1-18)

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 3-5 | Given a document or a section, the run returns that text with everything it links to; the reader needs no further lookup | docs/concepts.md, Concepts (opening), 7 | KEPT |
| 5 | The result is assembled as one Markdown file, and that file is the bundle | docs/concepts.md, Terms, 33-34 and 38 (a run produces a bundle set) | CORRECTED (plan) |
| 7 | A run reads the files, follows the links, arranges, checks and writes out | docs/concepts.md, Concepts (opening), 9 | KEPT |
| 9-18 | Figure 1: entry reference, capture, closure, arrange, validate, publish the run folder | docs/concepts.md, Concepts (opening), 11-20 | KEPT |

### Terms

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 22 | Each term has one meaning, defined once in the glossary | docs/concepts.md, Terms, 24 | KEPT |
| 26 | Source: one Markdown file the run reads | docs/concepts.md, Terms, 28 | KEPT |
| 27 | Reference: a link inside a source | docs/concepts.md, Terms, 30 | KEPT |
| 28 | Section: a heading and everything beneath it up to the next heading of the same or higher level | docs/concepts.md, Terms, 31 | KEPT |
| 29 | Bundle: the single Markdown file a run produces | docs/concepts.md, Terms, 33-34 | CORRECTED (plan) |
| 30 | Run: one invocation, which produces a folder of bundles | docs/concepts.md, Terms, 36 with 34-35 | KEPT |

### Source

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 34 | Each opened file is a source, read once and held as bytes, so what was checked is what is published | docs/concepts.md, Source, 42 | KEPT |
| 34 | Frontmatter declares `prosiform` when the document is one a bundle carries | docs/concepts.md, Terms, 29 and Source, 44 | KEPT |
| 34 | A link is followed only to a document that declares; a mode in one directory can carry a rules file in the directory above | docs/concepts.md, Source, 44 | KEPT |
| 34 | Frontmatter never reaches the bundle | docs/concepts.md, Source, 44 | KEPT |
| 36-45 | Figure 2: a target declaring nothing is cited, not opened; the run's copy holds bytes, hash, metadata | docs/concepts.md, Source, 46-55 | KEPT |

### Reference

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 49 | Links are what the run follows; most become dependencies pulled into the bundle | docs/concepts.md, Reference, 61 | KEPT |
| 49 | An operator on a link withholds it | docs/concepts.md, Reference, 63 | KEPT |
| 49 | A deferral leaves the target to another run | docs/concepts.md, Reference, 65 | KEPT |
| 49 | A dispatch hands the target to a sub-agent | docs/concepts.md, Reference, 66 | KEPT |
| 49 | A parallel dispatch hands several over together | docs/concepts.md, Reference, 67 | KEPT |
| 49 | A link opening with `↳` is a composition directive, placing the named section beneath the section that writes it | docs/concepts.md, Reference, 69 | KEPT |
| 51-62 | Figure 3: a link not naming declaring Markdown is carried as authored; outcomes are followed, carried or withheld | docs/concepts.md, Reference, 61, 71 and 73-84 | KEPT |

### Selection

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 66 | Each link occurrence's title selects its target's named presets above `default` | docs/concepts.md, Selection, 105 (pointer); stated in full elsewhere: docs/writing/presets.md, The basics, 65-68 | KEPT |
| 66 | A link entry's title selects for the entry | elsewhere: docs/writing/presets.md, The basics, 73-74 and Title grammar, 103; docs/glossary.md, 21 | KEPT |
| 66 | A plain path selects no named preset | elsewhere: docs/writing/presets.md, The basics, 74; invocation.md, 59; docs/glossary.md, 21 | KEPT |
| 66 | Headings and visible labels select nothing | elsewhere: docs/writing/presets.md, Title grammar, 104 | KEPT |
| 66 | Outgoing links carry their own selections | elsewhere: docs/writing/presets.md, The basics, 69-70 | KEPT |
| 66 | A reference names a whole document or one section, and two may overlap | docs/concepts.md, Selection, 90 | KEPT |
| 66 | The run follows references until nothing new is reachable, keeps each region once, and settles one selection | docs/concepts.md, Selection, 92 | KEPT |
| 66 | The selection is ordered by where each document was first named | docs/concepts.md, Selection, 92 | KEPT |
| 68-77 | Figure 4: overlapping references settle into one selection; first reference wins the order | docs/concepts.md, Selection, 94-103 | KEPT |

### Hierarchy

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 81 | A bundle is one Markdown document with one heading tree | docs/concepts.md, Hierarchy, 111 | KEPT |
| 81 | Every contributing source becomes one division headed by its title | docs/concepts.md, Hierarchy, 111 | KEPT |
| 81 | Documents declaring one group are merged under a single heading | docs/concepts.md, Hierarchy, 113 | KEPT |
| 81 | A merged group nests inside the division of the document whose link placed its first member | docs/concepts.md, Hierarchy, 127 (pointer); stated elsewhere: docs/writing/hierarchy.md, Where a group stands, 95 | KEPT |
| 81 | Source headings move down a level beneath whichever heading they land under | docs/concepts.md, Hierarchy, 111 (file heading case); elsewhere: docs/writing/hierarchy.md, The basics, 35-36, 61 and 63 (merged and variant cases) | KEPT |
| 83-93 | Figure 5: file headings, a declared group, one heading per member, a merged section | docs/concepts.md, Hierarchy, 115-125 | KEPT |

### Composition

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 97 | A directive places a section stated elsewhere beneath the step, not in a division of its own | docs/concepts.md, Composition, 131 | KEPT |
| 97 | The target becomes a destination section one level below the step | docs/concepts.md, Composition, 133 | KEPT |
| 97 | Each directive adds a contribution beneath it | docs/concepts.md, Composition, 134 | KEPT |
| 97 | The mark requests placement and carries no other meaning | docs/concepts.md, Composition, 136 | KEPT |
| 99-106 | Figure 6: a deferred directive is published as a `↳` line a later run bundles | docs/concepts.md, Composition, 136 and 138-145 | KEPT |

### Destination

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 110 | Every emitted heading takes a destination, the fragment a Markdown renderer generates for it | docs/concepts.md, Destination, 153 | KEPT |
| 110 | Each bundled link is rewritten to the destination of what it named | docs/concepts.md, Destination, 153 | KEPT |
| 110 | Nothing else is rewritten | docs/concepts.md, Destination, 153 ("Nothing else is rewritten."); docs/internals/destinations.md, Rewriting, 82-86; docs/internals/validation.md, The invariants, 24 (Preservation) | KEPT |
| 112-127 | Figure 7: the heading is renamed where it lands and the link follows | docs/concepts.md, Destination, 155-170 | KEPT |

### Dispatch

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 131 | A dispatch hands material to another agent; the target is bundled on its own in the same run folder | docs/concepts.md, Dispatch, 176 | KEPT |
| 131 | The dispatching section says which bundle to follow | docs/concepts.md, Dispatch, 176 | KEPT |
| 133-140 | Figure 8: withheld from the carrying bundle, bundled on its own, named by a link, followed by a sub-agent | docs/concepts.md, Dispatch, 178-185 | KEPT |

### Bundle

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 144 | Bundles are written into one folder of the run's own, named for its entry | docs/concepts.md, Bundle, 191 | KEPT |
| 144 | The folder is swapped in whole; a reader sees one run's output or the previous one, never a mixture | docs/running/bundles.md, Publication, 130-135; docs/concepts.md, Bundle, 191 names the swap and links it | KEPT |
| 144 | Nothing else in the output folder is touched | docs/running/bundles.md, 147-150 | KEPT |
| 144 | A run given `--ledger` adds its ledger to the folder in the same swap | docs/concepts.md, Bundle, 203 | KEPT |
| 144 | The ledger records sources read, presets and links followed, bundles written | docs/concepts.md, Bundle, 203 | KEPT |
| 144 | The ledger is projected from the run's records and never read by a run | docs/running/ledger.md, 117 | KEPT |
| 146-154 | Figure 9: new set written beside, earlier set renamed aside; an earlier set that cannot be removed still publishes, with a warning | docs/concepts.md, Bundle, 193-201; also docs/running/bundles.md, 142 and 201 | KEPT |

### Validation

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 158 | Nothing is published before every bundle of the run is built and has passed validation | docs/concepts.md, Validation, 209 | KEPT |
| 158 | A failing run writes nothing | docs/concepts.md, Validation, 213 | KEPT |
| 158 | A failing run reports a diagnostic on standard error with a stable code and an exit status naming the kind of failure | docs/concepts.md, Validation, 213 | KEPT |
| 160-167 | Figure 10: published at exit 0, or nothing written with exit 1-4 | docs/concepts.md, Validation, 215-222 | KEPT |

### Modules

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 171 | The build in `src/prosiform` carries a run through the modules beside `__init__`, which names the profile | docs/internals/architecture.md, opening 5 and Modules, 9 | KEPT |
| 171 | `cli` drives the run and calls the stages in turn; no other module calls back into it | docs/internals/architecture.md, Modules, 9 | KEPT |
| 175 | `cli`: command line and budgets, entry and dispatched bundles, presets and `subst` in force, refuses misplaced operators and directives, publishes | docs/internals/architecture.md, Modules, 13 | KEPT |
| 176 | `access`: rooted no-follow walk, never past its budget | docs/internals/architecture.md, Modules, 14 | KEPT |
| 177 | `source`: removes byte-order mark and frontmatter, indexes headings and slugs, lists regions and links | docs/internals/architecture.md, Modules, 15 | KEPT |
| 178 | `metadata`: decodes frontmatter YAML into presets, `group` pairs and `subst` pairs | docs/internals/architecture.md, Modules, 16 (list extended with `choice`, `stub`, `brief`, `level`, `levels`) | KEPT |
| 179 | `listing`: renders the declaration listing | docs/internals/architecture.md, Modules, 17 | KEPT |
| 180 | `choice_groups`: resolves cardinality, selector requests and entry picks before presets combine | docs/internals/architecture.md, Modules, 18 | KEPT |
| 181 | `entry`: reads a published link, `click` line, class diagram `link` line, or plain path | docs/internals/architecture.md, Modules, 19 | KEPT |
| 182 | `tags`: normalizes preset-name lists, identifies selector requests, validates names | docs/internals/architecture.md, Modules, 20 | KEPT |
| 183 | `marks`: reads operator marks, a diagram link's element text among them | docs/internals/architecture.md, Modules, 21 | KEPT |
| 184 | `profile`: configures the parser, reads diagram links as uses, refuses what the profile does not admit | docs/internals/architecture.md, Modules, 22 | KEPT |
| 185 | `closure`: normalises each reference, classifies it by its target's declaration, reads operators and directive label | docs/internals/architecture.md, Modules, 23 | KEPT |
| 186 | `bundle`: one file group per source under a file heading with structural ancestors, joined into the candidate | docs/internals/architecture.md, Modules, 24 (adds the `§ Instructions` heading and run-pf line) | KEPT |
| 187 | `grouping`: merges a declared group's members under one heading, with overview and variants | docs/internals/architecture.md, Modules, 25 | KEPT |
| 188 | `preamble`: groups title and introduction of fragment-selected documents beneath the parent folder; resolves preamble links | docs/internals/architecture.md, Modules, 26 | KEPT |
| 189 | `composition`: places each directive's target in a destination section beneath the writing section | docs/internals/architecture.md, Modules, 27 (adds building the brief) | KEPT |
| 190 | `dispatch`: inserts dispatch-set sub-sections; finds cycles, deep chains and self-dispatch | docs/internals/architecture.md, Modules, 28 | KEPT |
| 191 | `rewrite`: rewrites bundled links, inlines reference-style uses, drops definitions | docs/internals/architecture.md, Modules, 29 | KEPT |
| 192 | `heading`: title-cases every generated heading | docs/internals/architecture.md, Modules, 30 | KEPT |
| 193 | `provenance`: records the source range or generated heading behind each part | docs/internals/architecture.md, Modules, 31 | KEPT |
| 194 | `pruning`: omits empty generated wrappers, retains authored and addressed structure | docs/internals/architecture.md, Modules, 32 | KEPT |
| 195 | `candidate`: reparses the candidate and holds it to provenance before publication | docs/internals/architecture.md, Modules, 33 | KEPT |
| 196 | `ledger`: projects capture and provenance records into the ledger, writes it as YAML | docs/internals/architecture.md, Modules, 34 (adds the digest and reading a ledger back) | KEPT |
| 197 | `limits`: declares the eight budgets and counts each | docs/internals/architecture.md, Modules, 35 | KEPT |
| 198 | `diagnostics`: writes the stream as text or JSON | docs/internals/architecture.md, Modules, 36 | KEPT |
| 200 | Bytes become content and settings, then tokens and uses, then classified references | docs/internals/architecture.md, Modules, 38 | KEPT |
| 200 | Arranging modules turn the selection into groups, rewrite each link as a group is built, and record provenance | docs/internals/architecture.md, Modules, 38 | KEPT |
| 200 | Validation reads the record against the reparsed candidate; `cli` publishes what passes | docs/internals/architecture.md, Modules, 40 | KEPT |
| 200 | Under `--ledger`, `ledger` projects captured sources and the record; `cli` publishes it with the bundles | docs/internals/architecture.md, Modules, 42 | KEPT |
| 200 | `limits`, `diagnostics` and `heading` serve every stage | docs/internals/architecture.md, Modules, 44 | KEPT |
| 202-216 | Figure 11: module hand-offs | docs/internals/architecture.md, Modules, 46-60 (Figure 1) | KEPT |

## docs/selection.md

Sections in scope: Closure, Consolidation, Placement order, Structural ancestors, Boundaries, What is not a dependency.

### Closure

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 15 | The run starts at the entry reference, the command line's one positional argument | docs/internals/selection.md, Closure, 19 | KEPT |
| 15 | It follows each dependency the selected content carries, until nothing new is reachable; the result is the closure | docs/internals/selection.md, Closure, 19 | KEPT |
| 17 | A fragment-only reference resolves against its own source, wherever that source sits | docs/internals/selection.md, Closure, 23-24 | KEPT |
| 17 | A link to a sibling section is an ordinary reference; a self-reference only if it names the region it sits in | docs/internals/selection.md, Closure, 25-26 | KEPT |
| 19 | A reference back to held material resolves to that material's destination | docs/internals/selection.md, Closure, 27-28 | KEPT |
| 19 | Nothing is expanded twice | docs/internals/selection.md, Closure, 27 | KEPT |
| 21-30 | Figure 1: two paths to one target carry it once | docs/internals/selection.md, Closure, 30-39 | KEPT |
| 32 | A withheld link is not followed; a deferred or dispatched target contributes nothing to this closure | docs/internals/selection.md, Closure, 43-44 | KEPT |
| 32 | A composition directive is followed, and its target lands beneath the section writing it | docs/internals/selection.md, Closure, 45-46 | KEPT |

### Consolidation

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 94 | Overlapping selections would otherwise emit a section twice | docs/internals/selection.md, Consolidation, 52 | KEPT |
| 96 | Consolidation unions overlaps; each region appears once and the larger wins | docs/internals/selection.md, Consolidation, 54 | KEPT |
| 96 | A child selection is satisfied by its parent | docs/internals/selection.md, Consolidation, 54 | KEPT |
| 96 | Destinations are assigned from the resolved target, not the region the reference sits in, so consolidation changes no destination | docs/internals/selection.md, Consolidation, 56 | KEPT |
| 98 | Reachability is settled before any output is arranged | docs/internals/selection.md, Consolidation, 58 | KEPT |
| 98 | A source an expansion newly reaches has its dependencies followed before the closure is complete | docs/internals/selection.md, Consolidation, 58 (worded "a source the closure reaches late", which is broader and includes the old case) | KEPT |

### Placement order

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 102 | Sources are placed in the order the first reference names them: the entry, then each placed source's selected content in turn, in source order | docs/internals/selection.md, Placement order, 64 | KEPT |
| 104-110 | The order is the author's; Rules then Conventions follow the entry's own sections; another link order writes another bundle | docs/internals/selection.md, Placement order, 66-72 | KEPT |
| 112-119 | Figure 2: siblings stand in the order the links were written | Figure retired; rule in prose at docs/internals/selection.md, Placement order, 72 | CORRECTED (plan) |
| 121 | A group stands where its first source is placed | docs/internals/selection.md, Placement order, 74 | KEPT |
| 121 | A merged group stands inside the division of the document whose link placed its first member | docs/internals/selection.md, Placement order, 74 (pointer); stated elsewhere: docs/writing/hierarchy.md, Where a group stands, 95 | KEPT |
| 121 | A reference reaching a document already placed under the pair it puts in force places nothing more and resolves to where it stands | docs/internals/selection.md, Placement order, 76 | KEPT |
| 121 | A reference putting another pair in force places the document in that pair's group too | docs/internals/selection.md, Placement order, 76 | KEPT |

### Structural ancestors

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 125-137 | An unselected heading above a selected section is kept as a heading and nothing else | docs/internals/selection.md, Structural ancestors, 82-94 (example now says `Alpha` and `Detail` are selected, matching the output shown) | KEPT |
| 139 | A structural ancestor is generated structure, not a dependency | docs/internals/selection.md, Structural ancestors, 96 | KEPT |
| 139 | Its body is not bundled | docs/internals/selection.md, Structural ancestors, 96 | KEPT |
| 139 | Its own links are not followed | docs/internals/selection.md, Structural ancestors, 96 | KEPT |
| 139 | It is no substitute for selecting its section | docs/internals/selection.md, Structural ancestors, 96 | KEPT |
| 141-158 | Figure 3: Alpha with body, Beta heading only, Detail with body | docs/internals/selection.md, Structural ancestors, 98-115 (Figure 2) | KEPT |
| 162 | Each ancestor is emitted once; if later selected as content, the real heading with its body replaces it | docs/internals/selection.md, Structural ancestors, 119-120 | KEPT |
| 163 | An ancestor the file heading already names is not emitted | docs/internals/selection.md, Structural ancestors, 121-122 | KEPT |

### Boundaries

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 167 | Selected regions are separated by blank lines | docs/internals/selection.md, Boundaries, 128 | KEPT |
| 167 | The candidate is reparsed | docs/internals/selection.md, Boundaries, 128 | KEPT |
| 167 | A boundary absorbing content into an unintended code fence, list, block quote or HTML block is refused, not repaired | docs/internals/selection.md, Boundaries, 128 | KEPT |
| 167 | The run does not close a fence its author left open | docs/internals/selection.md, Boundaries, 128 | KEPT |

### What is not a dependency

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 171 | Only linked material is bundled | docs/internals/selection.md, What is not a dependency, 134 | KEPT |
| 171 | Nothing is inferred from a filename, a heading or a directory position | docs/internals/selection.md, What is not a dependency, 134 | KEPT |
| 173 | Inclusion makes material available and does not authorize executing every procedure carried | docs/internals/selection.md, What is not a dependency, 136 | KEPT |
| 173 | The run makes no claim about whether an agent obeys the bundle | docs/internals/selection.md, What is not a dependency, 136 | KEPT |

## docs/destinations.md

### Introduction (lines 1-5)

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 5 | The run names every heading in the bundle and repoints each link at the name of what it reached; the name is a destination | docs/internals/destinations.md, opening, 7 | KEPT |

### The destination

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 9 | A destination is a fragment of the bundle, assigned over the whole bundle, not per file | docs/internals/destinations.md, The destination, 11 | KEPT |
| 9 | A section whose heading text is unique needs no qualification | docs/internals/destinations.md, The destination, 13 | KEPT |
| 9 | A reference from one file heading to another is spelled like a reference within one | docs/internals/destinations.md, The destination, 13 | KEPT |
| 15 | With two same-text headings both links still reach what they named; the second takes ordinal `1` | docs/internals/destinations.md, The destination, 19 | KEPT |
| 15 | The run warns that two file headings read alike | docs/internals/destinations.md, The destination, 19 and 28 | KEPT |
| 17-20 | `#heading-slug` for a unique slug, `#heading-slug-1` for the second heading carrying it | docs/internals/destinations.md, The destination, 21-24 | KEPT |
| 22 | The bundle adds no HTML elements and no identifiers to mark a destination | docs/internals/destinations.md, The destination, 26 | KEPT |
| 22 | The emitted headings are what a renderer indexes | docs/internals/destinations.md, The destination, 26 | KEPT |

### Ordinals

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 26 | Headings are walked in bundle order and each takes its slug | docs/internals/destinations.md, Ordinals, 32 | KEPT |
| 26 | The run-pf line precedes every heading and is no heading | docs/internals/destinations.md, Ordinals, 36, 43 and 50 (the walk opens on `§ Instructions`; the line beneath it is a paragraph the walk passes over) | CORRECTED (plan) |
| 26 | The walk covers file headings, a merged group's headings, structural ancestors, selected source headings, headings in a retained container, dispatch-set sub-sections, and composition's destination sections and contribution headings | docs/internals/destinations.md, Ordinals, 34-41 | KEPT |
| 26 | A heading whose slug is already carried takes the slug and an ordinal, counting from one and passing over any in use | docs/internals/destinations.md, Ordinals, 32 | KEPT |
| 28 | An ordinal is safe in a bundle: generated whole in one pass, validated against the map that produced it, assigned and checked in the same run | docs/internals/destinations.md, Ordinals, 64 | KEPT |
| 30-38 | Figure 1: each repeat takes the next ordinal, whatever its level | docs/internals/destinations.md, Ordinals, 52-62 | KEPT |

### Source fragments

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 42 | A fragment is resolved against the original document before anything is arranged, so a destination follows from source identity, not traversal order | docs/internals/destinations.md, Source fragments, 70 | KEPT |
| 44 | A source heading's fragment is the slug its visible text produces | docs/internals/destinations.md, Source fragments, 72 | KEPT |
| 44 | Nothing numbers two headings of one source apart | docs/internals/destinations.md, Source fragments, 72 | KEPT |
| 44 | Two headings of one source sharing a slug are not disambiguated; a fragment needing one fails the run and the author retitles | docs/internals/destinations.md, Source fragments, 74; code at docs/writing/references.md, What is refused, 97 | KEPT |

### Rewriting

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 48 | A bundled reference is rewritten to the destination of the target it resolved to | docs/internals/destinations.md, Rewriting, 80 | KEPT |
| 48 | Every bundled reference has a destination | docs/internals/destinations.md, Rewriting, 80 | KEPT |
| 50 | A link to a document that declares nothing, or to none, keeps its authored bytes | docs/internals/destinations.md, Rewriting, 84 (pointer); elsewhere: docs/writing/references.md, What is carried as text, 82-83 | KEPT |
| 50 | A link with a scheme keeps its authored bytes | elsewhere: docs/writing/references.md, What is carried as text, 81 | KEPT |
| 50 | An image keeps its authored bytes | elsewhere: docs/writing/references.md, What is carried as text, 84 | KEPT |
| 50 | A non-Markdown target keeps its authored bytes | elsewhere: docs/writing/references.md, What is carried as text, 85 | KEPT |
| 50 | A deferred link points at its target's path from the folder the bundle is in | docs/internals/destinations.md, Rewriting, 85 (pointer); elsewhere: docs/writing/operators.md, What each mark publishes, 174-175 | KEPT |
| 50 | A dispatched link points at its target's bundle file | elsewhere: docs/writing/operators.md, What each mark publishes, 192-193 | KEPT |
| 50 | A link of a dispatch set points at the set's dispatch-set sub-section | elsewhere: docs/writing/operators.md, What each mark publishes, 194-195 | KEPT |
| 50 | Each is published without its operator mark, except a dispatch to a file, which keeps its own | elsewhere: docs/writing/operators.md, What each mark publishes, 172-173 | KEPT |
| 50 | A composition directive, deferred or not, points at the contribution heading it places | docs/internals/destinations.md, Rewriting, 86 | KEPT |
| 52-63 | Figure 2: a link reaches the destination of what it named, not one whose slug coincides | Figure retired; rule in the Target integrity row at docs/internals/validation.md, The invariants, 20, which docs/internals/destinations.md, Rewriting, 88 names and links | CORRECTED (plan) |

### Definitions

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 67 | Reference-style links resolve against their own source's definitions alone; `[runner]` stays literal if only another document defines it | docs/internals/destinations.md, Definitions, 94 | KEPT |
| 69 | Selected content's reference-style uses become inline links | docs/internals/destinations.md, Definitions, 96 | KEPT |
| 69 | Every definition is removed from emitted content, unused ones too | docs/internals/destinations.md, Definitions, 96 | KEPT |
| 69 | A definition left behind would be an edge validation does not account for | docs/internals/destinations.md, Definitions, 96 | KEPT |

### What validation holds

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 73 | The map that assigned destinations is the map validation checks against | docs/internals/destinations.md, What validation holds, 102 | KEPT |
| 75 | Every supported reference resolves to a known document or section | docs/internals/destinations.md, What validation holds, 102 (named); docs/internals/validation.md, The invariants, 19 | KEPT |
| 76 | Every rewritten link reaches the destination its own target was assigned, not one whose slug coincides | docs/internals/validation.md, The invariants, 20; docs/internals/destinations.md, Rewriting, 88 names and links it | KEPT |
| 77 | Each destination occurs once and resolves in the renderer that reads the bundle | docs/internals/validation.md, The invariants, 22 | KEPT |
| 78 | No source text parsed as literal brackets becomes a link through bundling | docs/internals/validation.md, The invariants, 25 (No new content) | KEPT |

## docs/validation.md

Sections in scope: The invariants, Two modes, The corpus.

### The invariants

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 15 | Validation compares the finished document with recorded provenance, not surface syntax alone | docs/internals/validation.md, The invariants, 13 | KEPT |
| 19 | Resolution: every supported reference resolves to a known document or section | docs/internals/validation.md, The invariants, 19 | KEPT |
| 20 | Target integrity: every rewritten link reaches the destination its own target was assigned | docs/internals/validation.md, The invariants, 20 | KEPT |
| 21 | One member per destination: no two members of a group share a destination | docs/internals/validation.md, The invariants, 21 | KEPT |
| 22 | Uniqueness: each destination occurs once and resolves in the reading renderer | docs/internals/validation.md, The invariants, 22 | KEPT |
| 23 | Boundaries: combining sections absorbs nothing into an unintended container | docs/internals/validation.md, The invariants, 23 | KEPT |
| 24 | Preservation: selected wording and code survive the declared transformations unchanged, command-block compaction among them | docs/internals/validation.md, The invariants, 24 | KEPT |
| 25 | No new content: no link and no link-reference definition the sources did not write | docs/internals/validation.md, The invariants, 25 | KEPT |
| 26 | Coverage: each selected region appears exactly once and the closure is complete | docs/internals/validation.md, The invariants, 26 | KEPT |
| 27 | Expansion: the only unselected content emitted is a required structural ancestor's heading | docs/internals/validation.md, The invariants, 27 | KEPT |
| 28 | Group isolation: each group opens on one heading at its level and each source sits beneath its own group's heading | docs/internals/validation.md, The invariants, 28 | KEPT |
| 29 | Outline: each selected heading keeps its ancestor chain and relative depth | docs/internals/validation.md, The invariants, 29 | KEPT |
| 30 | Depth: no emitted heading exceeds H6 | docs/internals/validation.md, The invariants, 30 | KEPT |
| 32 | Coverage is checked against provenance ranges, not by counting strings | docs/internals/validation.md, The invariants, 32 | KEPT |
| 32 | Repeated identical prose in different regions is not duplication | docs/internals/validation.md, The invariants, 32 | KEPT |
| 32 | Neither a file heading nor a structural ancestor counts as selected body content | docs/internals/validation.md, The invariants, 32 | KEPT |
| 34 | The invariants establish syntax, reference and coverage properties, not that an instruction was obeyed | docs/internals/validation.md, The invariants, 34 | KEPT |
| 36 | What an author's sources can break is refused while the bundle is built, under the listed codes | docs/internals/validation.md, The invariants, 36 (codes at docs/running/diagnostics.md, Error codes) | KEPT |
| 36 | Once the candidate is built, only Boundaries is an author's to break | docs/internals/validation.md, The invariants, 36 | KEPT |
| 36 | A region the reparse finds inside the container above it fails with `E_UNSAFE_BUNDLE_BOUNDARY`, naming the regions either side and the absorbing container | docs/internals/validation.md, The invariants, 40 | KEPT |
| 36 | A candidate failing any other invariant is a build defect and reports `E_UNEXPECTED_INTERNAL_ERROR` | docs/internals/validation.md, The invariants, 36 and 41 | KEPT |
| 36 | That report exits `4` | Not on the new validation page; elsewhere: docs/running/diagnostics.md, 85 | KEPT |

### Two modes

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 40 | Source and candidate validation share one grammar but not one policy | docs/internals/validation.md, Two modes, 53 | KEPT |
| 42 | Source mode enforces declaration rules, resolves fragments against one document's headings, and checks the self-references a source owns | docs/internals/validation.md, Two modes, 55 | KEPT |
| 42 | A source fragment names one heading and carries no ordinal | docs/internals/validation.md, Two modes, 55 | KEPT |
| 43 | Candidate mode accepts generated headings, shifted levels and structural ancestors | docs/internals/validation.md, Two modes, 56 | KEPT |
| 43 | Candidate mode checks destinations, coverage and boundaries against recorded provenance | docs/internals/validation.md, Two modes, 56 | KEPT |
| 45 | The candidate is never fed back through frontmatter stripping or dependency discovery | docs/internals/validation.md, Two modes, 58 | KEPT |
| 47-60 | Figure 1: capture, closure, consolidate and place, assign destinations, build, validate, recheck each source's hash, publish; a validation failure or a changed source ends the run with nothing written | docs/internals/validation.md, Two modes, 60 and 62-75 | KEPT |

### The corpus

| Old line | Rule | Now stands at (file, heading, line) | Status |
| --- | --- | --- | --- |
| 139 | The corpus under `fixtures/` is the behavioural contract | docs/internals/validation.md, The corpus, 81 | KEPT |
| 139 | Each fixture declares a source tree, an invocation and an expected result | docs/internals/validation.md, The corpus, 81 | KEPT |
| 139 | A fixture names no language, package or module, so it binds any implementation | docs/internals/validation.md, The corpus, 81 ("so it binds any implementation: it states what a build does and not how one is written") | KEPT |
| 139 | A fixture asking for a ledger declares it, and the runner holds it to the published ledger schema | docs/internals/validation.md, The corpus, 83 | KEPT |
| 141 | A fixture may declare behaviour a build does not meet, marked `awaiting` the work that delivers it | docs/internals/validation.md, The corpus, 85 | KEPT |
| 141 | The corpus stays green, and the delivering change fails until the marker goes | docs/internals/validation.md, The corpus, 85 | KEPT |

## Summary

Rows per old page:

| Old page | Rows | KEPT | PARTIAL | CHANGED | MISSING | CORRECTED (plan) | CUT (guide) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| docs/architecture.md | 92 | 90 | 0 | 0 | 0 | 2 | 0 |
| docs/selection.md (six sections) | 38 | 37 | 0 | 0 | 0 | 1 | 0 |
| docs/destinations.md | 40 | 38 | 0 | 0 | 0 | 2 | 0 |
| docs/validation.md (three sections) | 35 | 35 | 0 | 0 | 0 | 0 | 0 |
| Total | 205 | 200 | 0 | 0 | 0 | 5 | 0 |

MISSING rows: none.

PARTIAL rows: none.

CHANGED rows: none.

CORRECTED (plan) rows:

- architecture.md 5: the result is one Markdown file.
- architecture.md 29: a bundle is the single Markdown file a run produces.
- selection.md 112-119: Figure 2 retired; its rule stands in prose.
- destinations.md 26: the run-pf line precedes every heading.
- destinations.md 52-63: Figure 2 retired; its rule stands in the invariants table.

KEPT rows carrying an uncertain judgement: none. docs/concepts.md, 153 states "Nothing else is rewritten", and docs/internals/validation.md, 81 states that a fixture "binds any implementation".

KEPT rows whose rule stands outside the intended homes (the intended home carries a pointer or nothing):

- architecture.md 144, the swap, the untouched output folder and the ledger's projection: docs/running/bundles.md 130-135 and 147-150, docs/running/ledger.md 117.
- architecture.md 66, five preset-selection rules: docs/writing/presets.md 65-74 and 103-104.
- architecture.md 81 and selection.md 121, where a merged group nests: docs/writing/hierarchy.md 95.
- architecture.md 81, headings shift beneath a merged or variant heading: docs/writing/hierarchy.md 61 and 63.
- destinations.md 50, links carried as text: docs/writing/references.md 81-85.
- destinations.md 50, what deferred and dispatched links publish: docs/writing/operators.md 172-175 and 192-195.
- validation.md 36, exit `4` for `E_UNEXPECTED_INTERNAL_ERROR`: docs/running/diagnostics.md 85.

No in-scope old text uses the word "compilation", and no in-scope rule tells an agent how to follow a bundle's link marks, so no row is CUT (guide).
