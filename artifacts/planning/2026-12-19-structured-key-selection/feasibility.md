# Selecting structured keys

**Recommendation**  Support exact, explicit selection of static YAML and JSON data as literal sections. The strongest use is an author maintaining a second copy of a small part of a larger source. Keep ordinary instruction writing in Markdown. The Work Package migration can proceed independently.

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

## Possible author experience

The following links illustrate one spelling for discussion. They are not working pf syntax.

```markdown
[↳ Expected exits](pf-data:workflow.yaml#/graph/assumptions-review)
[Permitted types](pf-data:workflow.schema.json#/definitions/workflow/properties/variables/items/properties/type/enum)
```

The first link places the selected mapping beneath the calling step. The second links to a section containing the five strings. Repeated ordinary links to the same selection share a destination. A preset could replace the expected exits with a fixture mapping at the same boundary.

Use an explicit opt-in because [ordinary resource links](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/design.md#L701-L707) are preserved without reading the file. The illustrative marker would need recognition before ordinary scheme handling. A local path remains subject to normal source access controls.

Use [JSON Pointer escaping](https://www.rfc-editor.org/rfc/rfc6901.html#section-3) for exact, case-sensitive mapping keys. Preserve dots, whitespace and case. Escape a literal slash as `~1` and a tilde as `~0`. Start with named keys. A selected list travels intact and in order. Leave indexing, wildcard queries and expressions outside the first slice.

## Feasibility

The [Python implementation](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/pyproject.toml#L6-L14) already has YAML support and the standard library can read JSON. The larger work lies in the contract for identity, selection and faithful output.

| Boundary | Work and risk |
| --- | --- |
| Recognition | [Traversal](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/prosiform/cli.py#L2582-L2615) skips resources. Admit only explicitly selected local sources. Reuse [source confinement](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/design.md#L693-L701), byte and nesting budgets, and one stable snapshot per file. A small selection still incurs the cost of reading the file. |
| Identity | [Sections](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/prosiform/source.py#L599-L621) are heading ranges. Use the source path and exact key path as data identity. A display heading must not merge two distinct keys or two identical leaf names beneath different parents. |
| Placement | [Composition](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/writing/composition.md#L46-L64) uses a section title and parent title. Specify deterministic labels for roots, repeated keys and overlapping parent and child selections. Keep ordinary reuse distinct from deliberate local placement. |
| Substitution | [Substitute checks](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/prosiform/cli.py#L792-L802) currently require Markdown. Resolve exact data replacements under the existing precedence rules. Test a selected key crossing a child boundary. A value is never an executable stage. |
| Literal output | Accept unambiguous data with string keys. Preserve scalar types, list order and nulls. Reject duplicate keys, malformed escapes, missing paths and unsupported YAML constructs. Keep link text, fence delimiters and `$ref` inert. |
| Evidence | The [ledger](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/prosiform/ledger.py#L1038-L1058) records source digests and line ranges. Two keys can share one physical line. Record the selected key path and effective replacement as well. An unrelated edit can change a file digest while leaving the emitted selection identical. |

## Experiment and limits

The installed pf 0.47.0 received two ordinary file links with pointer fragments. It emitted `W_RESOURCE_PORTABILITY`, preserved the links and inserted no values.

A disposable adapter read the two pinned inputs, looked up exact mapping keys and rendered the selected values as fenced JSON beneath temporary Markdown headings. The same pf build then placed the routing table at its caller, emitted the enum once for two links, and applied a preset replacing the routes with the contract-test destination. The adapter rejected missing and wrong-case keys, descending into a sequence, duplicate keys in either format and an invalid escape. A key containing a slash followed by a nested tilde key resolved to the boolean false.

The experiment establishes that existing Markdown composition can present the data once extracted. Parsing and key selection happened outside pf. The compiler ledger identified the temporary Markdown. Native source capture, precise key provenance, substitutions on data paths and cross-build parity remain open.

**Decision test**  Proceed if an author can use the original file as the sole editable source, vary the selected key through a preset, and trace the resulting data without generating wrapper documents. Hold a broader query language until a concrete consumer requires it.
