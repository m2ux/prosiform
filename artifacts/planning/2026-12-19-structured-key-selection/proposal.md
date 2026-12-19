## Overview

Authors need to reuse a precise part of a local YAML or JSON file in a Prosiform bundle. A selected key should work like a Markdown section for inclusion, placement and substitution while its value remains literal data.

## Problem

A reader that needs one value from a structured source depends on a separately maintained copy or an extra extraction step.

- **Two small selections illustrate the cost.**
  The [five routing exits](https://github.com/m2ux/workflow-server/blob/fcce61e41dab4c9be7a29308351fe0d85eb6ba00/corpus/work-package/workflow.yaml#L200-L207) occupy 8 of 256 lines. The [five allowed variable types](https://github.com/m2ux/workflow-server/blob/2899b127185ba254d8f93350f35452bdfca18991/schemas/workflow.schema.json#L154-L160) occupy 7 of 314 lines.
- **A link can succeed without the data.**
  In pf 0.47.0 both references survived as [resource text](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/design.md#L701-L707). The build warned about portability and included neither value.
- **Preset names serve a different purpose.**
  [YAML imports](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/writing/presets.md#L182-L192) select named compiler settings. They cannot select an arbitrary nested field as content.

## Goal

- An author can explicitly select a local YAML or JSON key, including a key in a JSON Schema, and receive its value or subtree without unrelated siblings.
- A selected value supports the same reuse, local placement and preset substitution as a referenced Markdown section.
- The bundle preserves the selected data and treats its strings literally, including text that resembles links or instructions.
- A reviewer can trace each contribution to its exact source file and key path, including values on the same line.
- Missing, invalid or ambiguous selections stop the build with a diagnostic identifying the reference and its source.
- Ordinary resource links and YAML preset imports keep their existing meaning.

## Non-Goals

- Query live records or inject runtime values.
- Validate instances against schemas or follow schema references.
- Evaluate expressions, run procedures from data or fetch remote sources.
- Support TOML in the initial scope.

## References

- **R1.** [Feasibility study](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-12-19-structured-key-selection/feasibility.md) — Experiments, limits and an illustrative authoring example.
- **R2.** [Section selection](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/design.md#L25-L31) — The current contract for selecting content.
- **R3.** [Run values](https://github.com/m2ux/prosiform/issues/1021) — The separate question of binding a setting for a run.
