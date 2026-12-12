# Review decisions

The [plan review](review.md) identified five gaps. Each has a corresponding delivery change.

| Finding | Decision | Work |
| --- | --- | --- |
| Plain deferral could lose a YAML-authored stub's carried name | On 2026-12-12 the user chose a targeted YAML read. Read metadata for a candidate carried name only when its receiving preset needs an imported stub classification. | [E01 W02](e01/w02.md) |
| Fresh and cached reads checked roles at different points | Validate the effective preset before role-sensitive checks. Share the capture and keep activation checks tied to the selecting reference. | [E01 W01](e01/w01.md), [E01 W02](e01/w02.md) |
| Conflicts and receiving-role restrictions could both apply | Report contribution conflicts before receiving-role restrictions. Preserve shape diagnostics and deterministic locations. | [Conflict matrix](scope.md#refusals) |
| Wildcard fan-out lacked a measurable gate | Count concrete resolutions and YAML captures on a broad match and nested diamond. Include distinct YAML sources in listing's aggregate input budget. | [E00 W01](e00/w01.md), [E01 W02](e01/w02.md) |
| Existing purity fixtures and docs could obscure the release boundary | Hold settings-only eligibility through E00. Replace its former purity refusals in E01 and show the model and brief in the working example. | [E00 W01](e00/w01.md), [E01 W01](e01/w01.md), [E01 W03](e01/w03.md) |

The [review-fix cycle](review-cycle.md) resolves the second pass's five findings.

## Companion features

- **Include effective-preset explanation.** An opt-in command shows selector matches, effective fields and origins for one local preset. [E02 W01](e02/w01.md)
- **Catalog validation follow-up.** A CI check could validate a library's YAML declarations, matches and cycles before entries use it. Receiver-specific behavior still requires a Markdown source.
- **Wildcard exclusions follow-up.** An explicit exclusion list could help catalogs that mix current and archived profiles. Capture real examples before selecting its syntax.
