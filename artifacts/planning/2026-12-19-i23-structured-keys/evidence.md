# Requirements and compiler baseline

The [approved goals](https://github.com/m2ux/prosiform/blob/c2f8fd43feb127bea15c5bca653449a43e6cbae2/artifacts/planning/2026-12-19-structured-key-selection/proposal.md#goal) define the scope. The [feasibility study](https://github.com/m2ux/prosiform/blob/c2f8fd43feb127bea15c5bca653449a43e6cbae2/artifacts/planning/2026-12-19-structured-key-selection/feasibility.md) records the source slices, standards, adapter limitations and five open decisions. Use the original pinned [workflow exits](https://github.com/m2ux/workflow-server/blob/fcce61e41dab4c9be7a29308351fe0d85eb6ba00/corpus/work-package/workflow.yaml#L200-L207) and [schema enum](https://github.com/m2ux/workflow-server/blob/2899b127185ba254d8f93350f35452bdfca18991/schemas/workflow.schema.json#L154-L160) as independent controls during acceptance.

## Observed with pf 0.47.0

The [Python baseline](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/pyproject.toml#L6-L14) uses markdown-it-py and ruamel-yaml. Running `pf -c required-entry.md` with this proposed specimen produced `E_INVALID_CONVERSION_METADATA` at line 4, column 5 for the unknown data field.

```markdown
---
prosiform:
  default:
    data:
      files: [policy.json]
---
# Review

[! Rating cap](policy.json#/review/rating_cap)
[Review labels](policy.json#/review/labels)
[!↳ Escalation](policy.json#/review/escalation)
[Full policy](policy.json)
```

With an empty default preset and the inline directive removed, the same compiler emitted `W_RESOURCE_PORTABILITY` and left all three links as written, including the literal `!` character. A separate baseline run preserved `!↳`, `!⇉` and `!¬↳` as literal label text. Earlier experiments also found a redirect into a Markdown child, divergent parent and child values, and unused warnings for pairs the ledger recorded as applied. These results establish the starting point. They provide no evidence that a build implements native key selection.

## Where the work lands

| Concern | Baseline and consequence |
| --- | --- |
| Declarations | [Preset fields](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/prosiform/metadata.py#L171-L214) and [explanations](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/prosiform/listing.py#L33-L64) carry origins. Keep declared file paths relative to the declaring source through imports. |
| Precision | [Current plain conversion](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/prosiform/metadata.py#L751-L778) converts decimals through floating point. Preserve exact number tokens or refuse before rounding. |
| Source capture | [Bounded access](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/prosiform/imports.py#L241-L271) and [invocation reads](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/prosiform/cli.py#L2438-L2460) establish the budget and snapshot model. A local file read twice must yield one consistent set of bytes. |
| Selection | [Link discovery](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/prosiform/cli.py#L2582-L2615) skips resources. Keep one resolution result through discovery, rewriting, rendering and audit. |
| Substitutions | [Precedence](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/prosiform/closure.py#L389-L431), [Markdown target checks](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/prosiform/cli.py#L792-L802) and [unused warnings](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/prosiform/cli.py#L6514-L6543) must agree for data. |
| Literal output | [Composition](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/design.md#L629-L634) uses placement headings. [Candidate checks](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/design.md#L865-L880) require exact coverage and no new links. |
| Verification | [The ledger](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/design.md#L773-L775) is a closed schema. [Verification](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/prosiform/cli.py#L7255-L7285) checks original file bytes. A line span alone cannot distinguish two keys on one line. |
| Compatibility | The [previous corpus](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/maintaining/versioning.md#L18-L24) determines the release impact. Use the candidate executable in both corpus runs. |

The [authoring trial guidance](https://github.com/m2ux/prosiform-skills/blob/acbfc0dc11f21f310bb74e72526e8399229b7499/skills/prosiform-authoring/references/trials.md) informs the distinction between compile evidence and observed workflow execution. This initiative verifies a compiler. Workflow trials remain part of the migration.
