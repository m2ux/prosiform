## Overview

Authors should be able to select static YAML and JSON data with ordinary relative Markdown links such as `[Expected exits](workflow.yaml#/graph/assumptions-review)`. The fragment identifies the data. Prosiform governs which sources participate in compilation and how the selected value is included, placed and substituted.

## Problem

A reader that needs one value from a structured source depends on a separately maintained copy or an extra extraction step.

- **Two small selections illustrate the cost.**
  The [five routing exits](https://github.com/m2ux/workflow-server/blob/fcce61e41dab4c9be7a29308351fe0d85eb6ba00/corpus/work-package/workflow.yaml#L200-L207) occupy 8 of 256 lines. The [five allowed variable types](https://github.com/m2ux/workflow-server/blob/2899b127185ba254d8f93350f35452bdfca18991/schemas/workflow.schema.json#L154-L160) occupy 7 of 314 lines.
- **A link can succeed without the data.**
  In pf 0.47.0 both references survived as [resource text](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/design.md#L701-L707). The build warned about portability and included neither value.
- **Addressing and composition have different rules.**
  Single-document YAML and JSON Schema define pointer fragments. Plain `application/json` has no default JSON Pointer interpretation. A valid Markdown link alone gives no guarantee that a bundle contains the data.
- **Preset names serve a different purpose.**
  [YAML imports](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/writing/presets.md#L182-L192) select named compiler settings. They cannot select an arbitrary nested field as content.

The review identified five risks. [I23](https://github.com/m2ux/prosiform/issues/1025) records how delivery addresses them.

- **Substitution targets.**
  A preset can redirect a data link to Markdown and bring further instructions into a dispatched child. Allow structured selections to redirect only to other explicitly declared data selections.
- **Overlapping selections.**
  Selecting a parent and replacing one child can expose two values for the same key. Apply the replacement only to the direct reference, leave the parent intact and reject conflicting values in one bundle. Allow overlaps that agree.
- **Declaration scope.**
  A source declared in one preset may be needed in a composed section, a brief or a dispatched child. Default to the declaring document and require explicit run scope on the entry preset to share sources across the run.
- **Missing local targets.**
  A typo in an ordinary Markdown link or structured pointer can silently omit required content. Apply substitution first, then require the effective target to resolve in both check mode and normal builds.
- **Whole-file substitution.**
  A file-wide rule can redirect both a resource link and a key selection. Support file swaps that preserve a selection’s pointer. An exact key override takes precedence. Preserve ordinary resource links and ensure substitution warnings agree with the ledger.

## Goal

- An author can opt local YAML and JSON sources into composition and select a key or subtree through a relative link with a JSON Pointer fragment, without including unrelated siblings.
- For plain JSON, the author can rely on an explicit Prosiform interpretation of the pointer. JSON Schema keys are selectable as literal data.
- A selected value supports the same reuse, local placement and preset substitution as a referenced Markdown section.
- A selected value retains its type and value or the build refuses it. Strings remain literal data even when they resemble links or instructions.
- A reviewer can trace each contribution to the original structured file, exact key path and any effective substitution. Verification detects changes to the contributing file.
- In `pf -c` and normal builds, a missing local Markdown file or a missing section of a declaring document fails at the source link after substitution. An absent placeholder with a valid substitute succeeds.
- A local YAML or JSON pointer must resolve to an eligible file and an unambiguous key. A missing, ineligible or invalid target stops publication and identifies the referring source.
- Ordinary links to existing Markdown files without a Prosiform declaration stay as written. Remote links, images, bare data files and other resources keep their existing treatment. YAML preset imports keep their existing meaning.

## Non-Goals

- Query live records or inject runtime values.
- Validate instances against schemas or follow schema references.
- Evaluate expressions, run procedures from data or fetch remote sources.
- Support TOML in the initial scope.

## References

- **R1.** [Feasibility study](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-12-19-structured-key-selection/feasibility.md) — Relative link examples, explicit source selection and experiment results.
- **R2.** [Section selection](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/design.md#L25-L31) — The current contract for selecting content.
- **R3.** [Run values](https://github.com/m2ux/prosiform/issues/1021) — The separate question of binding a setting for a run.
- **R4.** [CommonMark §6.3](https://spec.commonmark.org/0.31.2/#links) — Link syntax and destinations. The target format determines what its fragment addresses.
- **R5.** [RFC 6901 §6](https://www.rfc-editor.org/rfc/rfc6901.html#section-6) — JSON Pointer in URI fragments and the limit for plain `application/json`.
- **R6.** [RFC 9512 §1.2](https://www.rfc-editor.org/rfc/rfc9512.html#section-1.2) — Pointer fragments in single-document `application/yaml` streams along JSON-compatible paths.
- **R7.** [JSON Schema Core 2020-12 §5](https://json-schema.org/draft/2020-12/json-schema-core#section-5) — JSON Pointer fragments and named anchors for `application/schema+json`.
- **R8.** [Review evidence for the five decisions](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-12-19-structured-key-selection/feasibility.md#open-decisions-for-initiative-planning) — Compiler observations, examples and proposed checks for all five decisions.
- **R9.** [Delivery plan](https://github.com/m2ux/prosiform/issues/1025) and [link resolution examples](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-12-19-i23-structured-keys/design.md#link-resolution) — Approved scope, order and syntax.
