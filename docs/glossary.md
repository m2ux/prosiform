# Glossary

Every term the contract uses, defined once.

Each term means the same in the [design](https://github.com/m2ux/prosiform/blob/d505142ce07d5f4cf08b15b15c2c5104f0340147/artifacts/planning/2026-10-17-prosiform-v1/design.md), the acceptance criteria, the fixture corpus and the diagnostics. Each row links the page stating the term's rules in full.

The tool is `prosiform`. It bundles; what it produces is a bundle.

## Day-one terms

[Getting Started](getting-started.md) writes source, link and entry for source document, reference and entry reference.

| Term | Definition | Stated in |
| --- | --- | --- |
| **source document** | One captured local Markdown file, with a `.md` or `.markdown` suffix. | [Sources](writing/sources.md) |
| **declaration** | A `prosiform` mapping in a document's leading frontmatter, which makes the document one a bundle carries. | [Sources](writing/sources.md) |
| **reference** | An authored Markdown link to a local document or section, or a `mermaid` diagram link naming one. | [References](writing/references.md) |
| **section** | A heading and its subsections, ending before the next heading of equal or higher level: the smallest unit a reference selects. | [References](writing/references.md#whole-documents-and-sections) |
| **bundle** (n.) | One validated Markdown document of a run's bundle set: the entry's or a generated target's. | [Bundles](running/bundles.md) |
| **run folder** | Where a run publishes its bundles: its effective entry selection's name with the `.bundles` suffix, under the output folder `-o` names. | [Bundles](running/bundles.md#derived-names) |
| **entry reference** | The one published link, or plain `document` or `document#fragment` path, given as the positional argument, where traversal starts. | [Invocation](../invocation.md#options) |

## The act and the artifact

| Term | Definition | Stated in |
| --- | --- | --- |
| **bundle** (v.) | To resolve a reference closure into one self-contained Markdown document. | [Concepts](concepts.md#bundle) |
| **bundle set** | The bundles one run produces, the entry's and each distinct generated selection's, validated whole and published together. | [Bundles](running/bundles.md) |
| **candidate** | A bundle before it has passed validation. | [Validation](internals/validation.md) |
| **profile** | The named, versioned Markdown grammar and option set a run declares. | [Sources](writing/sources.md#the-profile) |
| **ledger** | The YAML record of what one build read, selected and wrote, published as `ledger.yaml` by `--ledger`. | [Ledger](running/ledger.md) |
| **guide** | What `pf` with no arguments prints: the rules an agent follows a bundle by, stated in no bundle. | [Invocation](../invocation.md#guide) |
| **run-pf line** | Every bundle's first content beneath its `§ Instructions` heading, telling its reader to run `pf` and follow the guidance it prints. | [Bundles](running/bundles.md#the-bundles-opening) |

## Sources

| Term | Definition | Stated in |
| --- | --- | --- |
| **region** | A contiguous span of a source document a run selects: a whole document, or a section. | [Selection](internals/selection.md#consolidation) |
| **preamble** | Content above a source document's first heading, belonging to no section. | [Hierarchy](writing/hierarchy.md#preamble-groups) |
| **frontmatter** | A leading delimited YAML block, validated, kept as source metadata and out of Markdown content and dependency discovery. | [Frontmatter](writing/frontmatter.md#the-block) |
| **preset** | A named mapping of conversion settings, declared under a document's `prosiform` or in a settings file. | [Presets](writing/presets.md) |
| **import** | An entry naming one preset of a YAML settings file so its values are available to the receiving preset. | [Shared settings](writing/presets.md#shared-settings) |
| **alternative** | A preset holding `choice`, one member of a local choice group. | [Choices](writing/choices.md#choice-groups) |
| **local choice group** | The exclusive set of alternatives one document declares: the unnamed group its string choices share, or one a `choice` mapping names. | [Choices](writing/choices.md#choice-groups) |
| **choice line** | An alternative's one-line statement of when to pick it, held in a string `choice` or its mapping's `states`. | [Frontmatter](writing/frontmatter.md#choice) |
| **pick** | The member selected for one local choice group, by its complete alternative name in a reference title or an entry `--pick`. | [Choices](writing/choices.md) |
| **stub** | A preset holding `stub`, whose one-line value states the trial material it stands in for. | [Substitution](writing/substitution.md#stubs) |
| **routing pair** | A `subst.pairs` entry in a preset other than a stub, supplying document routing or entry run configuration. | [Substitution](writing/substitution.md#scope) |
| **brief** | The section of the declaring document a preset's `brief` names, which a dispatch selecting that preset carries around its dispatch line. | [Briefs](writing/briefs.md) |
| **level** | The capability level a document's work needs, a word the workflow chooses, stated by a preset's `level`. | [Models](writing/models.md) |
| **level map** | The `levels` of the presets the run's entry puts in force, mapping each level to a model name for every dispatch. | [Models](writing/models.md#the-level-map) |

The [two-axis example](../example/local-choice-groups/README.md) shows independent alternatives beside an additive ordinary preset and a separate entry stub.

## References

| Term | Definition | Stated in |
| --- | --- | --- |
| **link entry** | An entry reference given as a published link, quoted as one argument. | [Invocation](../invocation.md#options) |
| **target** | The document or section a reference resolves to, after path and fragment normalization. | [References](writing/references.md) |
| **dependency** | A target whose document declares `prosiform`, unless an operator withholds it from the bundle carrying the link. | [References](writing/references.md) |
| **operator** | A mark opening a link's text, followed by a space, stating how the link's material is bundled: `¬`, `⇉`, `⫽` or `↳`. | [Operators](writing/operators.md) |
| **deferral** | An author's statement that a reference is bundled in a run of its own, written `¬`, or `¬↳` against the composition mark. | [Operators](writing/operators.md#what-each-mark-publishes) |
| **same-agent bundle link** | An authored `→` link that generates a separate bundle and publishes as a plain link to that file. | [Operators](writing/operators.md#what-each-mark-publishes) |
| **dispatch operator** | An author's statement that a sub-agent follows a link's material, written `⇉`. The run bundles the target on its own. | [Operators](writing/operators.md#what-each-mark-publishes) |
| **dispatched bundle** | The bundle a run writes for each distinct effective selection of document, fragment and matching named presets its dispatches reach, transitively. | [Dispatch](writing/dispatch.md#what-a-dispatch-changes) |
| **parallel dispatch mark** | The `⫽` operator for a dispatch that belongs to a dispatch set. | [Operators](writing/operators.md#what-each-mark-publishes) |
| **set** | A dispatch set: the `⫽` links in one section's own content, dispatched together in no stated order. | [Dispatch](writing/dispatch.md#dispatch-sets) |
| **dispatch-set sub-section** | The section a bundle generates for a set of two or more distinct effective selections, headed `⫽ Dispatch Set`, listing each as a bare `⇉` link to its bundle file. | [Dispatch](writing/dispatch.md#dispatch-sets) |
| **arrow** | A scalar stating no operation, which the run refuses as a link's whole label. | [Operators](writing/operators.md#arrow-labels) |
| **composition directive** | A link opening with `↳`, alone or as `¬↳`, which places the section it names beneath the section writing it. | [Composition](writing/composition.md) |
| **dispatch depth** | Hops along one chain of bundles, counted from the run's entry. | [Dispatch](writing/dispatch.md#depth-and-cycles) |
| **closure** | Every declaring target reachable from the entry reference through the references selected content carries. | [Selection](internals/selection.md#closure) |
| **expansion depth** | Link hops from the nearest entry reference to a target, along its shortest path. | [Invocation](../invocation.md#budgets) |
| **substitution mapping** | The effective reference-to-substitute pairs from writer-local declarations and the entry's captured configuration and trial layers. | [Substitution](writing/substitution.md#lookup-order) |
| **substitute** | The target a substitution mapping names: the target outright, not an overlay of its bytes. | [Substitution](writing/substitution.md) |
| **pick token** | A bare `?` or named `?group` title token requesting choices of relevant unfixed local groups. | [Choices](writing/choices.md#the-pick-token) |
| **resource** | A reference the bundle carries as authored text and never opens, rebases or resolves: an image, a remote address, any other link naming no local Markdown document. | [References](writing/references.md#what-is-carried-as-text) |

## Selection and arrangement

| Term | Definition | Stated in |
| --- | --- | --- |
| **selection** | The set of regions a run chooses to carry. | [Selection](internals/selection.md) |
| **consolidation** | Replacing overlapping selections with their union, so each region appears exactly once. | [Selection](internals/selection.md#consolidation) |
| **structural ancestor** | A heading emitted with no body, keeping the outline of a partial selection. | [Selection](internals/selection.md#structural-ancestors) |
| **group** | A layout group, one division of the bundle: one source document, or the contributing documents declaring the same group identity and depth. | [Hierarchy](writing/hierarchy.md) |
| **file heading** | The top-level heading a bundle generates for a source document keeping its individual file group, carrying its title or, absent one, its path in title case. | [Hierarchy](writing/hierarchy.md#the-basics) |
| **placement order** | Where a bundle stands each source: at the first reference naming it, read from the entry reference on. | [Selection](internals/selection.md#placement-order) |
| **grouping rule** | The `group` pair of a source document's preset, pairing a group identity with its grouping depth. | [Hierarchy](writing/hierarchy.md) |
| **member** | A contributing source document whose metadata declares a named group. | [Hierarchy](writing/hierarchy.md#member-names) |
| **variant** | One of several same-named sections a merged group draws from different documents, emitted under one shared heading with a subheading per source document. | [Hierarchy](writing/hierarchy.md) |
| **overview** | The section a merged group gathers its member subheadings beneath, where it also emits merged sections. | [Hierarchy](writing/hierarchy.md) |
| **scope** | A composition scope: the section holding a composition directive, at the heading the bundle emits for it. | [Composition](writing/composition.md#where-it-lands) |
| **destination section** | The section a scope gains, one level below it, for each heading title its directives' targets carry. | [Composition](writing/composition.md#where-it-lands) |
| **contribution** | What one composition directive places in its destination section: a heading naming the target's immediate parent, then the target's body and subsections. | [Composition](writing/composition.md#where-it-lands) |
| **title case** | Every generated heading's spelling: each word capitalized, every separator kept. | [Hierarchy](writing/hierarchy.md#title-case) |

## Addressing

| Term | Definition | Stated in |
| --- | --- | --- |
| **destination** | The fragment naming a place in the bundle: the slug a renderer generates for the emitted heading, with its ordinal where needed. | [Destinations](internals/destinations.md#the-destination) |
| **slug** | The identifier a renderer derives from heading text under the declared profile. | [Destinations](internals/destinations.md#the-destination) |
| **ordinal** | The counter a renderer appends when two emitted headings produce one slug. | [Destinations](internals/destinations.md#ordinals) |
| **rewriting** | Repointing a reference at the destination of the target it resolved to. | [Destinations](internals/destinations.md#rewriting) |

## Checking and delivery

| Term | Definition | Stated in |
| --- | --- | --- |
| **validation** | Checking a candidate against the provenance recorded while building it, mandatory and prior to any output. | [Validation](internals/validation.md) |
| **provenance** | The record of which source region produced which span of the candidate, kept apart from generated structure. | [Validation](internals/validation.md#the-invariants) |
| **invariant** | A property validation establishes, such as exactly-once coverage or one intended destination per rewritten reference. | [Validation](internals/validation.md#the-invariants) |
| **diagnostic** | One message a run emits to standard error, carrying a severity and a stable code. | [Diagnostics](running/diagnostics.md) |
| **publication** | Writing a run's bundle set, once every bundle has validated. | [Bundles](running/bundles.md#publication) |
| **delivery** | Transporting a published bundle to the caller, which a successful build does not establish. | [Bundles](running/bundles.md#delivery) |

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
