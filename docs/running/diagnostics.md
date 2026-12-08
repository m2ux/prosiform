# Diagnostics

What a run reports, and the code and exit status each report carries.

## Why

An agent cannot notice a broken link or a dropped section in a bundle. So a run publishes nothing unless every check passes, and says what it refused.

## Example

![Three sources beside one Diagnostics panel refusing the link to rules/quality.md#reviews, with its reference, resolved path, source line, chain and remedy.](../images/refused.svg)

*Figure 1. A Link to an Absent Heading Is Refused.*

## The basics

- **A failing run writes no bundle and publishes nothing.**
- **Each report is a diagnostic.**
  A [**diagnostic**](../glossary.md#checking-and-delivery) carries a stable code and the source location or reference it concerns. It carries the identity that reference resolved to, where there is one, the chain of references that reached it, and a remedy where one can be stated accurately.
- **The exit status says how the run ended,** as [Invocation](../../invocation.md#diagnostics) states.
- **A warning does not stop a run.**
  The run publishes and exits `0`, and the warning states the condition that raised it.
- **Diagnostics go to standard error.**
  `-d json` emits one JSON object per line, and never mixes an object with prose.
- **`pf -C` lists the codes.**
  It prints every diagnostic code the build reports, one to a line.

## In depth

### Entry choices required

An entry awaiting picks for open relevant groups exits with status `5`. It writes no bundle or ledger. The info response names the entry file in `source`, lists [selectable presets](../writing/choices.md#picks-at-the-entry) in `presets`, and identifies unanswered groups in `required_groups`.

Rerun the same entry with one `--pick` for each unanswered group. An unnamed group or a [menu of next picks](../writing/choices.md#picks-at-the-entry) is represented by null.

| Outcome | Code | Exit |
| --- | --- | --- |
| One or more open relevant entry groups need picks | `I_CHOICE_REQUIRED` | `5` |

### Failure

A run validates every bundle before it writes any, so a failure in one writes none, and no ledger or digest ([Ledger](ledger.md#what-the-ledger-records)).

- Every failing outcome carries a code: a diagnostic without one reports a defect the contract does not define.
- Exit `4` names the run, and no document the run read.

A check run of the [build-ledger example](../../example/build-ledger/README.md), held to one source file, exits `1`:

```text
$ pf -c -d json --budget files=1 entry.md
{"severity": "error", "message": "the run reached 2 distinct source documents opened, which crosses the files budget of 1", "code": "E_RESOURCE_LIMIT", "remedy": "restructure the sources, or raise --budget files"}
```

### Error codes

Each check ends the run before anything is written. The page owning its rule states the situation in full, and what to change.

| Check | Code | Exit |
| --- | --- | --- |
| A command line outside the grammar, an invalid entry selector or pick, a preset disagreement, a `subst` rule within one preset, or explicit off-entry run-configuration activation | `E_INVALID_USAGE` | `2` |
| Several alternatives in one local group, a source link leaving a relevant group without a member or valid request, a dispatch leaving several groups open, or a brief depending on its open group | `E_ALTERNATIVE_UNRESOLVED` | `2` |
| An entry outside the profile's suffixes | `E_UNSUPPORTED_ENTRY_SUFFIX` | `1` |
| An entry written as an absolute or drive path, or with a scheme or authority | `E_SOURCE_OUTSIDE_ROOT` | `1` |
| A symbolic link on a source's path | `E_SOURCE_SYMLINK` | `1` |
| A source that cannot be opened or read | `E_SOURCE_ACCESS` | `1` |
| A source that is not UTF-8 | `E_INVALID_ENCODING` | `1` |
| Frontmatter that is not one safe YAML mapping, or has no closer | `E_INVALID_FRONTMATTER`, `E_UNTERMINATED_FRONTMATTER` | `1` |
| A `prosiform` declaration outside its grammar, malformed choice group or choice mapping, colliding alternative names, a reserved preset name beginning with `?`, or invalid `stub`, `level` or `levels` | `E_INVALID_CONVERSION_METADATA` | `1` |
| An invalid [import or imported preset](../writing/presets.md#what-is-refused) | `E_INVALID_CONVERSION_METADATA` | `1` |
| An [import chain](../writing/presets.md#shared-settings) that returns to a preset already on it | `E_IMPORT_CYCLE` | `1` |
| A dispatched target's [level](../writing/models.md) the entry's level map gives no model | `E_LEVEL_UNMAPPED` | `1` |
| A `level` in force for the run's entry | `E_LEVEL_ON_ENTRY` | `1` |
| Explicit selection of a `stub` off the run's entry, also on a cached source | `E_STUB_OFF_ENTRY` | `1` |
| Two depths for one group | `E_GROUP_CONFLICT` | `1` |
| A missing target, fragment heading, imported preset or prosiform declaration required by a preset listing | `E_TARGET_NOT_FOUND` | `1` |
| A fragment naming a heading two headings share, or one inside a container | `E_AMBIGUOUS_SOURCE_HEADING`, `E_NESTED_SECTION_TARGET` | `1` |
| Raw HTML in selected content, outside a [command block](../writing/sources.md#command-blocks) | `E_RAW_HTML` | `1` |
| A construct the profile does not support, an invalid source selector, an operator or directive refused, a composition cycle | `E_UNSUPPORTED_CONSTRUCT` | `1` |
| A parser limit suppressing a reference lookup | `E_PARSER_REFERENCE_LIMIT` | `1` |
| A heading beyond H6 | `E_HEADING_DEPTH_OVERFLOW` | `1` |
| Distinct dispatch selections using one heading, or an authored child heading equal to a composed destination section | `E_HEADING_COLLISION` | `1` |
| A chain of generated bundles returning to a bundle already on it | `E_DISPATCH_CYCLE` | `1` |
| A budget crossed, or a numeric scalar beyond its ceiling | `E_RESOURCE_LIMIT` | `1` |
| A boundary that absorbs one region into another | `E_UNSAFE_BUNDLE_BOUNDARY` | `1` |
| A source that changed before publication | `E_SOURCE_CHANGED` | `1` |
| A source or bundle differing from the ledger or absent, a file the ledger does not name, or a ledger `--verify` cannot hold a set to | `E_LEDGER_MISMATCH` | `1` |
| A `--verify` folder holding no ledger, or a name that is no folder | `E_LEDGER_NOT_FOUND` | `1` |
| A bundle that cannot be written | `E_PUBLICATION_FAILED` | `3` |
| A failure of the run itself | `E_UNEXPECTED_INTERNAL_ERROR` | `4` |



### Warning codes

Each warning leaves the run published at exit `0`, and the page beside it owns the rule.

| Raised when | Code | Stated on |
| --- | --- | --- |
| Two file headings, or two member headings of one merged group, read alike | `W_COINCIDENT_HEADING` | [Hierarchy](../writing/hierarchy.md#two-headings-that-read-alike) |
| A composition directive names a section of its own document, closing no cycle | `W_COMPOSE_SELF` | [Composition](../writing/composition.md#cycles-and-self-composition) |
| A chain of generated bundles reaches a fourth hop | `W_DISPATCH_DEPTH` | [Dispatch](../writing/dispatch.md#depth-and-cycles) |
| A dispatched link names its own document, closing no cycle | `W_DISPATCH_SELF` | [Dispatch](../writing/dispatch.md#depth-and-cycles) |
| The earlier set, moved aside, could not be removed | `W_EARLIER_SET_RETAINED` | [Bundles](bundles.md#publication) |
| A carried document's preset is selected by no reference reaching it, an alternative aside | `W_PRESET_UNUSED` | [Presets](../writing/presets.md#unused-presets) |
| A bundle names a resource that may be absent where it is read | `W_RESOURCE_PORTABILITY` | [References](../writing/references.md#what-is-carried-as-text) |
| A `subst` pair is used by no reference | `W_SUBST_UNUSED` | [Substitution](../writing/substitution.md#warnings) |
| A stub's `subst` pair, and no other pair, redirected a reference, named once per pair at the first reference that used it | `W_SUBST_USED` | [Substitution](../writing/substitution.md#warnings) |

### Budgets

[Invocation](../../invocation.md#budgets) names each budget, its default and what it counts, and [Output budget](../maintaining/output-budget.md#the-named-budgets) states what each bounds.

- A crossing fails the run. The diagnostic names the budget and the figure the run had counted at the crossing, so an `output-bytes` refusal names the bundle as far as the part that crossed it.
- One code and one remedy cover every budget.
- An override is a positive decimal integer: zero does not mean unlimited.
- One limit is no budget and no option: a numeric scalar, base-prefixed integer or float, carries at most 65,536 characters. Canonicalising one costs time quadratic in its digits, so a long scalar crosses no byte budget, and within the ceiling a source's bytes bound the run's work.

## What is refused

| Situation | Code | What to change |
| --- | --- | --- |
| A budget crossed | `E_RESOURCE_LIMIT` | Restructure the sources, or raise `--budget`. |
| A numeric scalar of either notation longer than 65,536 characters | `E_RESOURCE_LIMIT` | Write it in decimal or as a string, or within the ceiling. |
| A `--budget` value that is no positive decimal integer | `E_INVALID_USAGE` | Give a whole number of at least 1. |
| A failure of the run itself | `E_UNEXPECTED_INTERNAL_ERROR` | Change no source: report a defect of the build. |

## Contract

Design rules: [Validation and failure contract](https://github.com/m2ux/prosiform/blob/aaee815ef7cde3f86dbabd93804818595d2d677a/artifacts/planning/2026-10-17-prosiform-v1/design.md#validation-and-failure-contract), [Exit status and JSON diagnostics](https://github.com/m2ux/prosiform/blob/aaee815ef7cde3f86dbabd93804818595d2d677a/artifacts/planning/2026-10-17-prosiform-v1/design.md#exit-status-and-json-diagnostics) and [Resource limits](https://github.com/m2ux/prosiform/blob/aaee815ef7cde3f86dbabd93804818595d2d677a/artifacts/planning/2026-10-17-prosiform-v1/design.md#resource-limits). The fixture corpus's [catalogues](../../fixtures/README.md#the-catalogues) state the design clause behind each code.

The fixtures are [a-failing-run-publishes-no-bundle](../../fixtures/publication/a-failing-run-publishes-no-bundle),
[a-run-that-fails-in-itself](../../fixtures/diagnostics/a-run-that-fails-in-itself),
[a-failure-two-hops-from-the-entry-reference](../../fixtures/diagnostics/a-failure-two-hops-from-the-entry-reference),
[one-json-object-per-diagnostic-line](../../fixtures/diagnostics/one-json-object-per-diagnostic-line),
[informational-codes-response](../../fixtures/cli/informational-codes-response),
[an-output-byte-budget-crossed](../../fixtures/limits/an-output-byte-budget-crossed),
[a-file-count-budget-crossed](../../fixtures/limits/a-file-count-budget-crossed),
[a-named-budget-bounds-the-run](../../fixtures/limits/a-named-budget-bounds-the-run),
[a-zero-override-is-refused](../../fixtures/limits/a-zero-override-is-refused),
[a-negative-override-is-refused](../../fixtures/limits/a-negative-override-is-refused),
[same-source-dispatch-stub](../../fixtures/run-substitution-refusals/same-source-dispatch-stub),
and [inactive-wrapper-workflow](../../fixtures/run-substitution-scope/inactive-wrapper-workflow).

## Next

[Architecture](../internals/architecture.md): the modules a run passes through.
