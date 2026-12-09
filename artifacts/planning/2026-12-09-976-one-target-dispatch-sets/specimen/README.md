# Specimen: One-Target Dispatch Sets (#976)

A coordinator step that fans one flow out per roster row, beside a step that fans two flows out per change row.

- [`source/`](source) holds the authored files. Both steps write `⫽` links.
- [`before/`](before/guide.bundles) is compiled by pf 0.43.0.
- [`after/`](after/guide.bundles) is compiled by the #977 build.

| Step | Flows per row | 0.43.0 | #977 |
| --- | --- | --- | --- |
| Classify Each Finding | one | `⇉` link to `classify.bundle.md`, no set | `⫽ Dispatch Set` listing `classify.bundle.md` |
| Review Each Change | two | `⫽ Dispatch Set` listing both bundles | unchanged |

Both bundles are compiler output; nothing is hand-written.
