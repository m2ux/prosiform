# Selecting structured keys

**Recommendation**  Support exact, explicit selection of static YAML and JSON data as literal sections. The strongest use is an author maintaining a second copy of a small part of a larger source. Keep ordinary instruction writing in Markdown.

The [Work Package migration](https://github.com/m2ux/prosiform-skills/issues/12) depends on delivery of P10. Its [first epic](https://github.com/m2ux/prosiform-skills/issues/13) waits for a [verified compiler build](https://github.com/m2ux/prosiform-skills/blob/engineering/artifacts/planning/2026-12-19-i17-workflow-migration/review.md#compiler-prerequisite) before decomposition begins.

## Where this helps

| Existing source | What the reader needs | What stays outside |
| --- | --- | --- |
| [Work Package graph](https://github.com/m2ux/workflow-server/blob/fcce61e41dab4c9be7a29308351fe0d85eb6ba00/corpus/work-package/workflow.yaml#L200-L207) | The five exits at `/graph/assumptions-review`, including the ordered pair of destinations on approval. The source block occupies 259 of 8,472 bytes. | Other activities, variables, and unrelated routes. The [conditions and their order](https://github.com/m2ux/workflow-server/blob/fcce61e41dab4c9be7a29308351fe0d85eb6ba00/corpus/work-package/activities/07-assumptions-review.yaml#L99-L109) remain a separate source. |
| [Workflow schema](https://github.com/m2ux/workflow-server/blob/2899b127185ba254d8f93350f35452bdfca18991/schemas/workflow.schema.json#L152-L162) | The five legal types at `/definitions/workflow/properties/variables/items/properties/type/enum`. The enum occupies 184 of 18,292 bytes. | The remaining constraints, descriptions and schema references. |

These measurements describe source slices. Current pf includes neither selection. The benefit is avoiding a second editable copy and gaining a check that the referenced key exists. Actual bundle size depends on how the data is rendered.

A migration evaluator can stage the pinned graph locally and include the expected routes in a comparison. Keep the oracle out of the workflow being evaluated. A workflow author can show the legal types from a pinned schema. In each case the author controls the source before compilation.

## When to use something else

- A field meaning, rationale or operation with links belongs under a Markdown heading. It already composes and can carry instructions.
- Named compiler settings belong in [YAML presets](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/writing/presets.md#L153-L199). Per-run settings have a separate [run values proposal](https://github.com/m2ux/prosiform/issues/1021).
- A PR rating cap or completion receipt produced after compilation belongs in an operation's runtime result. A static key cannot tell whether a report exists or a review was posted.
- A JSON Schema is a source of literal values. A selected fragment may depend on context elsewhere in the schema. It provides no guarantee of validity in isolation.
- No concrete TOML consumer emerged in this review. Revisit TOML with a real example and a decision on date and time values.

## Relative links and fragment meaning

Use ordinary relative Markdown links for opted-in sources. The examples show proposed behavior. Prosiform 0.47.0 does not compile these data selections.

```markdown
[↳ Expected exits](workflow.yaml#/graph/assumptions-review)
[Permitted types](workflow.schema.json#/definitions/workflow/properties/variables/items/properties/type/enum)
[Rating cap](policy.json#/review/rating_cap)
```

The first link places the selected mapping under its caller. The second reuses a single literal section containing the five legal types. The third reads a static example policy supplied at build time. A live PR's rating cap remains a runtime result.

| Authority | What it defines | Consequence for P10 |
| --- | --- | --- |
| [CommonMark §6.3](https://spec.commonmark.org/0.31.2/#links) | The syntax of a link and its destination | A relative path and fragment fit existing Markdown syntax. An editor's ability to navigate to a key is a separate capability. |
| [RFC 6901 §6](https://www.rfc-editor.org/rfc/rfc6901.html#section-6) | How a JSON Pointer is represented in a URI fragment | Plain `application/json` does not automatically interpret a fragment as a pointer. Prosiform defines that convention for opted-in local JSON inputs. |
| [RFC 9512 §1.2](https://www.rfc-editor.org/rfc/rfc9512.html#section-1.2) | Pointer fragments for single-document `application/yaml` streams on JSON-compatible paths | The initial scope uses slash-prefixed mapping paths. Alias lookup and sequence indexing are outside this proposal. |
| [JSON Schema Core 2020-12 §5](https://json-schema.org/draft/2020-12/json-schema-core#section-5) | Pointers and plain-name fragments for `application/schema+json` | Select literal data using pointer fragments. Named anchors, schema evaluation and following `$ref` are outside scope. |

For this feature, a file suffix helps choose a parser. It cannot establish media-type semantics on its own. Selection, placement, substitution and verification are Prosiform behavior.

## Source selection

Keep [resource links](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/design.md#L701-L707) intact outside the feature. The proposed opt-in is an explicit declaration of eligible local files in the active Prosiform preset. The [author surface](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-12-19-i23-structured-keys/design.md#author-surface) shows the planned declaration and links. Use a declaration that a compiler lacking the feature rejects. This prevents a required value silently passing through as a link.

1. A local `.yaml` or `.json` link with a pointer fragment beginning with `#/` requests data. Require eligibility for both the requested and replacement files. Keep bare file links as resources.
2. Resolve the file path using the [existing local source rules](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/design.md#L667-L678). Decode the URI fragment once, then apply [JSON Pointer escaping](https://www.rfc-editor.org/rfc/rfc6901.html#section-3). Match mapping keys exactly, including case, dots and whitespace. An embedded slash is `~1` and a tilde is `~0`. A list selected by its key travels intact and in order.
3. Apply the [existing substitution precedence](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/writing/substitution.md#L61-L95) once, before requiring the target to exist. A declared placeholder may resolve to a fixture. A missing effective key fails the build. Cite both the requested and effective targets when they differ.
4. Emit the selected value as literal data. Repeated ordinary links share one destination. An explicit `↳` composes at each use. Neither form recursively interprets a string as instructions.

## Open decisions for initiative planning

The [I23 selection contract](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-12-19-i23-structured-keys/design.md) resolves the following review questions. The observations below explain the choices. The experiments used pf 0.47.0 and its existing link and Markdown substitution behavior. Native structured selection was unavailable.

### Substitution targets

A run-scoped pair mapped `policy.json#/review/cap` to `fixture.md#cap`. A dispatched child linked to the JSON path. Its bundle included the Markdown fixture and a further definition reached through `indirect.md#read`. The [current substitute check](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/prosiform/cli.py#L792-L802) expects Markdown.

**Recommendation**  For a declared data selection, accept only a selection from another eligible data source or a different key in the same source. Reject a Markdown target before traversing it. Check that a dispatched child accepts a data replacement containing literal link text without following it. Preserve existing substitutions and resource links outside the opt-in.

### Overlapping selections

A Markdown test selected a parent section and its child, then substituted the child alone. The bundle contained both `BASE_CAP` inside the parent and `FIXTURE_CAP` at the direct reference. The equivalent structured case is `[Review](policy.json#/review)` alongside `[Rating cap](policy.json#/review/rating_cap)` when a preset replaces only the latter.

**Recommendation**  Apply the [substitution](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/writing/substitution.md#L61-L65) to the direct reference. Leave the enclosing object intact. If the same requested file and key path would expose conflicting typed values in one bundle, fail and identify both references. Check that matching overlaps pass, repeated ordinary links share a destination and each `↳` places a copy.

### Declaration scope

The phrase “active preset” leaves the reader unable to tell which files a child may select. The [preset rules](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/design.md#L521-L523) distinguish a document's settings, independently composed copies and the entry configuration captured by dispatched bundles.

**Recommendation**  Keep declarations local to their document by default. Resolve inline copies and dispatch briefs under their own selected presets. Share eligible sources across bundles only through an explicit run-scoped declaration on the selected entry preset. Check the same relative link in a composed section, a brief and a dispatched child with and without that declaration. Verify both eligibility and the resolved file for original and replacement targets. A fresh deferred compilation should establish its own scope from its entry.

### Local target resolution

Both `[Cap](policy.json#/review/cap)` and `[Cap](polciy.json#/review/cap)` built under pf 0.47.0 with a portability warning and no value. The [baseline contract](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/design.md#L615-L617) also accepts an ordinary link naming an absent Markdown file.

**Decision**  Resolve selected local Markdown links and structured pointers by default in both check and build modes. Apply the allowed substitution once before testing existence. A missing effective file, missing section in a declaring document or unresolved pointer is an error. An ordinary link to an existing non-declaring Markdown file stays text. Keep resource and remote links outside data traversal. The [resolution matrix](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-12-19-i23-structured-keys/design.md#link-resolution) lists the controls.

### Whole-file substitution

One test used `[Policy](policy.json)` and `[Cap](policy.json#/review/cap)` together. Mapping `policy.json` to `fixture.md#cap` redirected both links. Mapping only `policy.json#/review/cap` redirected the second link alone. In both runs the ledger recorded the applied pair and pf emitted `W_SUBST_UNUSED` for that same pair.

**Decision**  Allow a file swap for structured selections. Test [exact-key precedence](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/writing/substitution.md#L61-L95) and preservation of the pointer when the replacement names only a file. Keep ordinary resource links intact under data substitutions. Verify that a pair recorded as applied never triggers an unused warning and that a genuinely unused pair still does.

## Feasibility

The [Python implementation](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/pyproject.toml#L6-L14) already has YAML support and the standard library can read JSON. The larger work lies in the contract for identity, selection and faithful output.

| Boundary | Work and risk |
| --- | --- |
| Recognition | [Traversal](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/prosiform/cli.py#L2582-L2615) skips resources. Admit only explicitly selected local sources. Reuse [source confinement](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/design.md#L693-L701), byte and nesting budgets, and one stable snapshot per file. A small selection still incurs the cost of reading the file. |
| Identity | [Sections](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/prosiform/source.py#L599-L621) are heading ranges. Use the source path and exact key path as data identity. A display heading must not merge two distinct keys or two identical leaf names beneath different parents. |
| Placement | [Composition](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/writing/composition.md#L46-L64) uses a section title and parent title. Specify deterministic labels for roots, repeated keys and overlapping parent and child selections. Keep ordinary reuse distinct from deliberate local placement. |
| Substitution | [Substitute checks](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/prosiform/cli.py#L792-L802) currently require Markdown. Resolve exact data replacements under the existing precedence rules. Test a selected key crossing a child boundary. A value is never an executable stage. |
| Literal output | Accept unambiguous data with string keys. Preserve scalar types, numeric precision, list order and nulls. Refuse lossy or unsupported values. Reject duplicate keys, malformed escapes, missing paths and unsupported YAML constructs. Keep link text, fence delimiters and `$ref` inert. |
| Evidence | The [ledger](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/prosiform/ledger.py#L1038-L1058) records source digests and line ranges. Two keys can share one physical line. Record the selected key path and effective replacement. Verify the original structured input by digest, including changes elsewhere in that file. An unrelated edit can change a file digest while leaving the emitted selection identical. |

## Experiment and limits

The installed pf 0.47.0 received two ordinary file links with pointer fragments. It emitted `W_RESOURCE_PORTABILITY`, preserved the links and inserted no values.

A disposable adapter read the two pinned inputs, looked up exact mapping keys and rendered the selected values as fenced JSON beneath temporary Markdown headings. The same pf build then placed the routing table at its caller, emitted the enum once for two links, and applied a preset replacing the routes with the contract-test destination. The adapter rejected missing and wrong-case keys, descending into a sequence, duplicate keys in either format and an invalid escape. A key containing a slash followed by a nested tilde key resolved to the boolean false.

The experiment establishes that existing Markdown composition can present the data once extracted. Parsing and key selection happened outside pf. The compiler ledger identified the temporary Markdown. Native source capture, precise key provenance, substitutions on data paths and cross-build parity remain open.

Additional checks exposed three limits of the adapter. A high-precision decimal rounded on serialization, an unquoted YAML date failed JSON serialization, and changing the original schema left `pf --verify` satisfied with the unchanged generated Markdown. Native tests must cover faithful representation or refusal and verification against the original input.

**Decision test**  Proceed if an author can use the original file as the sole editable source, vary the selected key through a preset, and trace the resulting data without generating wrapper documents. Hold a broader query language until a concrete consumer requires it.
