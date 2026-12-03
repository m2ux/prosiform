# Glossary

Every term the contract uses, defined once.

A term defined here means this and nothing else in the [design](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md), the acceptance criteria, the fixture corpus and the tool's own diagnostics. The design italicises a term where it first uses it, and the vocabulary check holds this file to defining each one. Each row's last cell links the page that states the term's rules in full.

The tool is `prosiform`. It bundles; what it produces is a bundle.

## Day-one terms

The seven terms a first run needs. [Getting Started](getting-started.md) writes source for source document, link for reference and entry for entry reference.

| Term | Definition | Stated in |
| --- | --- | --- |
| **source document** | One captured local Markdown file, recognized by its `.md` or `.markdown` suffix. | [Sources](writing/sources.md) |
| **declaration** | What a document states about itself by carrying a `prosiform` mapping in its leading frontmatter: a document a bundle must carry declares, and one it only names does not. A link naming a document that declares nothing is text the bundle carries. | [Sources](writing/sources.md) |
| **reference** | An authored Markdown link to a local document or section, or a destination naming one that a `mermaid` diagram link writes. A diagram link is a `click` line, a class diagram's `link` line, or a sequence diagram's `link` or `links` participant menu. | [References](writing/references.md) |
| **section** | A document-level heading and its subsections, ending before the next heading of equal or higher level. The smallest unit a reference can select. | [References](writing/references.md#whole-documents-and-sections) |
| **bundle** (n.) | One validated Markdown document of the bundle set a run produces: the entry's, or one dispatched target's. | [Bundles](running/bundles.md) |
| **run folder** | The folder a run publishes its bundles into: the name of its single effective entry selection with the `.bundles` suffix, under the output folder `-o` names, which the run makes where absent. | [Bundles](running/bundles.md#derived-names) |
| **entry reference** | The one published link, or plain `document` or `document#fragment` path, the command line supplies as its positional argument. Traversal starts at the link's destination or the path, under the named presets a link entry's title selects above `default`, and a plain path selects none. | [Invocation](../invocation.md#options) |

## The act and the artifact

| Term | Definition | Stated in |
| --- | --- | --- |
| **bundle** (v.) | To resolve a reference closure into one self-contained Markdown document. | [Concepts](concepts.md#bundle) |
| **bundle set** | The set of bundles one run produces: the entry's and each distinct dispatched selection's. It is validated whole before any bundle is written, and published together into the run folder. | [Bundles](running/bundles.md) |
| **candidate** | A bundle before it has passed validation. Nothing is published while a check fails. | [Validation](internals/validation.md) |
| **profile** | The named, versioned Markdown grammar and option set a run declares. | [Sources](writing/sources.md#the-profile) |
| **ledger** | The YAML record of what one build read, selected and wrote, which `--ledger` publishes as `ledger.yaml` beside the run's bundles with its digest, or writes to standard output under `-c`. It states build facts alone, no agent's runtime and no policy. | [Ledger](running/ledger.md) |
| **guide** | What `pf` run with no arguments prints to standard output: the rules an agent follows a bundle by, written for that agent. It is the build's own text, and no bundle states its rules. | [Invocation](../invocation.md#guide) |
| **run-pf line** | The line every bundle carries as its first content beneath its `§ Instructions` heading, telling its reader to run `pf` and follow the guidance it prints. It stands there so the reader holds the guide's rules before it meets a mark they govern. | [Bundles](running/bundles.md#the-bundles-opening) |

## Sources

| Term | Definition | Stated in |
| --- | --- | --- |
| **region** | A contiguous span of a source document selected for inclusion: a whole document, or a section. | [Selection](internals/selection.md#consolidation) |
| **preamble** | Content above a source document's first heading, which belongs to no section. A whole-document selection carries it, and so does a document joined to a merged layout group by fragment selections alone. | [Hierarchy](writing/hierarchy.md#preamble-groups) |
| **frontmatter** | A leading delimited YAML block, validated and retained as source metadata, excluded from Markdown content and dependency discovery. | [Frontmatter](writing/frontmatter.md#the-block) |
| **preset** | A named mapping of conversion settings a document declares in `prosiform`. Distinct from the profile, the Markdown grammar a run implements. | [Presets](writing/presets.md) |
| **alternative** | A preset holding `choice`, whose choice line states when to select it and whose local choice group identifies the exclusive set it belongs to. A string `choice` belongs to the document's unnamed local group, and a mapping names its group. | [Choices](writing/choices.md#choice-groups) |
| **local choice group** | The exclusive set of alternatives one document declares for one kind of work: the single unnamed group its plain-string choices share, or a group a `choice` mapping names. Each local choice group is counted independently, and each relevant group needs one member. | [Choices](writing/choices.md#choice-groups) |
| **choice line** | The nonempty one-line statement an alternative carries in a string `choice` or its mapping's `states`, explaining when to pick it. | [Frontmatter](writing/frontmatter.md#choice) |
| **pick** | The member selected for one local choice group by its complete alternative name in a reference title or one entry `--pick`. | [Choices](writing/choices.md) |
| **stub** | A preset holding `stub`, whose one-line value states the trial material it stands in for. | [Substitution](writing/substitution.md#stubs) |
| **routing pair** | A `subst.pairs` entry in a preset other than a stub, supplying document routing or entry run configuration under the substitution mapping. | [Substitution](writing/substitution.md#scope) |
| **brief** | The section of a dispatch's target that a preset's `brief` names, a section of the declaring document and of no other. A dispatch selecting that preset carries it into the bundle writing the dispatch, around its dispatch line, so the dispatching agent reads it before it hands the bundle on. | [Briefs](writing/briefs.md) |
| **level** | The capability level a document's work needs, which a preset's `level` states, a word the workflow chooses. A dispatch of the document is published with the model the run's level map gives it. | [Models](writing/models.md) |
| **level map** | The `levels` the presets the run's entry puts in force state, each level mapped to a model name. Every dispatch the run bundles resolves its target's level against it, in every bundle. | [Models](writing/models.md#the-level-map) |

The [two-axis example](../example/local-choice-groups/README.md) shows independent alternatives beside an additive ordinary preset and a separate entry stub.

## References

| Term | Definition | Stated in |
| --- | --- | --- |
| **link entry** | An entry reference given as a published link, quoted as one argument: a Markdown link, a Mermaid `click` line or a class diagram `link` line. Its destination names the document and section the run bundles, its title or tooltip selects that document's presets, and its leading operator marks are ignored. | [Invocation](../invocation.md#options) |
| **target** | The document or section a reference resolves to, after path and fragment normalization. | [References](writing/references.md) |
| **dependency** | A target a reference resolves to whose document declares `prosiform` in its leading frontmatter, where its author has not withheld it with a deferral, a dispatch operator or a parallel dispatch mark. It is resolved, bundled and rewritten wherever the document sits, and a reference naming a document that declares nothing cites what it names and creates none. | [References](writing/references.md) |
| **operator** | A mark opening a link's text, followed by a space, that states how the link's material is bundled. The four are the deferral `¬`, the dispatch operator `⇉`, the parallel dispatch mark `⫽` and the composition mark `↳`. | [Operators](writing/operators.md) |
| **deferral** | An author's statement that a reference is bundled in a run of its own rather than this one, written as a `¬` and a space opening the link's text, or against the composition mark as `¬↳`. The target is required to exist and is carried nowhere: the bundle publishes the link without its mark, pointing at the target's path from the folder the bundle is written into. | [Operators](writing/operators.md#what-each-mark-publishes) |
| **dispatch operator** | An author's statement that a sub-agent follows a link's material, written as a `⇉` and a space opening the link's text. The target contributes no content, dependency or group membership to the bundle carrying the link: the run bundles it on its own, and the link is published with its mark, pointing at that bundle's file. | [Operators](writing/operators.md#what-each-mark-publishes) |
| **dispatched bundle** | The bundle a run writes for one target its dispatches reach, transitively: each distinct effective selection of document, fragment and matching named presets once, as its own entry and under its own budgets, in the run's folder under its own selection's name. A chain of them returning to one already on it is a cycle, and the run publishes nothing. | [Dispatch](writing/dispatch.md#what-a-dispatch-changes) |
| **parallel dispatch mark** | An author's statement that a sub-agent follows a link's material together with the other parallel dispatches of its section, written as a `⫽` and a space opening the link's text. It is a dispatch, and its link is published without its mark, pointing at its section's dispatch-set sub-section, or as a `⇉` link to the target's bundle file where its set holds one target. | [Operators](writing/operators.md#what-each-mark-publishes) |
| **set** | A dispatch set: the `⫽` links in one section's own content, wherever its prose writes them, a child section's links forming that child section's own. A set of two or more distinct effective selections is dispatched together and states no order, and a set of one is a single dispatch. | [Dispatch](writing/dispatch.md#dispatch-sets) |
| **dispatch-set sub-section** | The section a bundle generates for a set of two or more distinct effective selections, headed `⫽ Dispatch Set`, one level below the section holding the set's links, after its own content and before its child sections. It lists each effective selection as a bare `⇉` link to its bundle file, and an authored heading equal to its heading publishes beside it, each under a destination of its own. | [Dispatch](writing/dispatch.md#dispatch-sets) |
| **arrow** | A scalar that states no operation where it is a link's whole label, composition having one mark, so the run refuses the link. It is an assigned scalar of the Arrows block or of Supplemental Arrows-A, -B or -C, or a Dingbats or Miscellaneous Symbols and Arrows scalar whose Unicode character name holds the word `ARROW` or `ARROWS`. | [Operators](writing/operators.md#arrow-labels) |
| **composition directive** | A link whose text opens with the composition mark `↳` and a space, alone or after the deferral mark as `¬↳`. It places the section it names beneath the section writing it, and the link is published without the mark, pointing at its contribution. | [Composition](writing/composition.md) |
| **dispatch depth** | The number of dispatch hops along one chain of bundles, counted from the run's entry: a dispatch the entry carries is the first hop, and a dispatch a dispatched bundle carries is one hop further. A chain deeper than three warns. | [Dispatch](writing/dispatch.md#depth-and-cycles) |
| **closure** | The transitive closure of the reference relation from the single entry reference: every declaring target reachable by following the references selected content carries. | [Selection](internals/selection.md#closure) |
| **expansion depth** | Link hops from the nearest entry reference to a target, along its shortest path. | [Invocation](../invocation.md#budgets) |
| **substitution mapping** | The effective reference-to-substitute pairs from writer-local declarations and the entry's captured configuration and trial layers. It is read before classification, closure and rewriting, which take the one answer it gives. | [Substitution](writing/substitution.md#lookup-order) |
| **substitute** | The target a substitution mapping names, which is the target outright rather than an overlay of its bytes. Its title, its group and depth, its own declaration and its own links are the ones the run uses, so a bundle reads as if the author had written the substitute's path in the link. | [Substitution](writing/substitution.md) |
| **pick token** | A bare `?` or named `?group` title token requesting choices of relevant unfixed local groups. An entry answers each requested group with one `--pick`, and a picking dispatch leaves one group open and publishes one child for each of its members. | [Choices](writing/choices.md#the-pick-token) |
| **resource** | A reference the bundle carries as text rather than opening: an image whatever file it names, a remote address, any other link naming no local Markdown document. It is emitted as authored and never opened, rebased or resolved. | [References](writing/references.md#what-is-carried-as-text) |

## Selection and arrangement

| Term | Definition | Stated in |
| --- | --- | --- |
| **selection** | The set of regions chosen for inclusion. | [Selection](internals/selection.md) |
| **consolidation** | Replacing overlapping selections with their union, so each region appears exactly once however many references reach it. | [Selection](internals/selection.md#consolidation) |
| **structural ancestor** | A heading emitted with no body, to preserve the outline of a partial selection. Not a dependency, and not a substitute for selecting the section it names. | [Selection](internals/selection.md#structural-ancestors) |
| **group** | A layout group, one division of the bundle: one source document, or the contributing documents declaring the same group identity and depth in their metadata. | [Hierarchy](writing/hierarchy.md) |
| **file heading** | The top-level heading a bundle generates for each source document that keeps its individual file group, carrying the document's title or, where it has none, its path in title case. All content from that source belongs beneath it. | [Hierarchy](writing/hierarchy.md#the-basics) |
| **placement order** | The order the bundle arranges its sources in: each is placed at the first reference that names it, starting at the single entry reference and then reading each placed source's selected content in turn. Groups and the members within a group follow it, so the order an author writes links in sets the arrangement. | [Selection](internals/selection.md#placement-order) |
| **grouping rule** | The `group` pair of a source document's preset, pairing a group identity with its grouping depth. | [Hierarchy](writing/hierarchy.md) |
| **member** | A contributing source document whose metadata declares a named group. | [Hierarchy](writing/hierarchy.md#member-names) |
| **variant** | One of several same-named sections a merged group draws from different documents. Emitted once as a shared heading, with one subheading per source document. | [Hierarchy](writing/hierarchy.md) |
| **overview** | The section a merged group gathers its member subheadings beneath, where it also emits merged sections. A titled entry member opens its group with its own title and preamble, its sections lead, and the other members' subheadings follow in the overview. | [Hierarchy](writing/hierarchy.md) |
| **scope** | A composition scope: the section holding a composition directive, at the heading the bundle emits for it. A directive in a preamble, or in a heading the bundle emits as text alone, has none and is refused. | [Composition](writing/composition.md#where-it-lands) |
| **destination section** | The section a scope gains, one level below it, for each heading title its directives' targets carry, headed by that title; directives in one scope naming same-titled targets share one. | [Composition](writing/composition.md#where-it-lands) |
| **contribution** | What one composition directive places in its destination section: a heading naming the target's immediate parent, one level further down, then the target's body and subsections at their relative depth. The directive's link points at that heading. | [Composition](writing/composition.md#where-it-lands) |
| **title case** | The spelling every heading the bundle generates carries: each word of the name capitalized, every separator the name carries kept. It changes letters and not structure, and it reaches what the bundler writes and nothing else. | [Hierarchy](writing/hierarchy.md#title-case) |

## Addressing

| Term | Definition | Stated in |
| --- | --- | --- |
| **destination** | The fragment naming a place in the bundle: the slug a renderer generates for the emitted heading, with its ordinal where one is needed. | [Destinations](internals/destinations.md#the-destination) |
| **slug** | The identifier a renderer derives from heading text under the declared profile. | [Destinations](internals/destinations.md#the-destination) |
| **ordinal** | The counter a renderer appends when two emitted headings produce one slug. | [Destinations](internals/destinations.md#ordinals) |
| **rewriting** | Repointing a reference at the destination of the target it resolved to. | [Destinations](internals/destinations.md#rewriting) |

## Checking and delivery

| Term | Definition | Stated in |
| --- | --- | --- |
| **validation** | Checking a candidate against the provenance recorded while building it. Mandatory, and prior to any output. | [Validation](internals/validation.md) |
| **provenance** | The record of which source region produced which span of the candidate, kept separately from generated structure. | [Validation](internals/validation.md#the-invariants) |
| **invariant** | A property validation establishes, such as exactly-once coverage or one intended destination per rewritten reference. | [Validation](internals/validation.md#the-invariants) |
| **diagnostic** | One message a run emits to standard error, carrying a severity, a stable code, the reference or location it concerns, the identity that reference resolved to and the chain of references that reached it where it has them, and a remedy where one is accurate. | [Diagnostics](running/diagnostics.md) |
| **publication** | Writing a run's bundle set, the entry's bundle and each dispatched bundle, once every one has validated. The set goes into the run folder, built beside it and swapped in whole. | [Bundles](running/bundles.md#publication) |
| **delivery** | Transporting a published bundle to the caller. A successful build does not establish a successful delivery. | [Bundles](running/bundles.md#delivery) |

## Terms deliberately not used

| Avoided | Why |
| --- | --- |
| **compile** | The act is bundling. A run translates nothing, so it compiles nothing. |
| **compiler** | A compiler translates one language into another. A run resolves, consolidates and rewrites within one. |
| **compositor** | A compositor sets type. It arranges; it resolves nothing. |
| **scaffold** | Scaffolding is removed when building finishes. A structural ancestor is permanent in the bundle. |
| **cohort** | Imported from demography, and earns nothing group membership does not already say. |
| **branch** | Collides with the version-control sense. A same-named section from another document is a variant. |
| **anchor** | The bundle emits no anchor elements. A destination names a heading; it is not an element. |
| **include** | Suggests textual substitution at a point. Selection, consolidation and grouping decide what appears and where. |
