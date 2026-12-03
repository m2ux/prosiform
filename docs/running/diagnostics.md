# Diagnostics

What a run reports when it refuses or warns, and the code and exit status each report carries.

## Why

A bundle is handed to an agent that follows it as if it were correct. A broken link, or a section dropped in silence, is a mistake the agent cannot notice. So a run checks its own work, publishes nothing unless every check passes, and says exactly what it refused.

## Example

`SKILL.md` links a heading that `rules/quality.md` does not hold. The run names the link, the document it resolved to, the line it was written on and what to do about it. It publishes nothing, so the reader never sees a broken link.

![SKILL.md, rules/tests.md and rules/quality.md on the left. On the right, one Diagnostics panel carrying E_TARGET_NOT_FOUND for rules/quality.md#reviews, with its reference, resolved path, source line, chain and remedy.](../images/refused.svg)

*Figure 1. A Link Naming a Heading That Does Not Exist Is Refused Before Anything Is Written.*

## The basics

- **A failing run writes nothing.**
  It writes no bundle and publishes nothing.
- **Each report is a diagnostic.**
  A [**diagnostic**](../glossary.md#checking-and-delivery) carries a stable code and the source location or reference it concerns. It carries the identity that reference resolved to, where there is one, and the chain of references that reached it. It carries a remedy where one can be stated accurately.
- **The exit status says what kind of failure it was.**
  [Invocation](../../invocation.md#diagnostics) states what each exit status means.
- **A warning does not stop a run.**
  A warning accompanies a run that publishes, and the run exits `0`. It states the condition that raised it.
- **Diagnostics go to standard error.**
  `-d json` emits one JSON object per line, and never mixes an object with prose.
- **`pf -C` lists the codes.**
  It prints every error and warning code the build reports, one to a line.

## In depth

### Failure

A run validates every bundle it produces before it writes any. A failure in one bundle therefore writes none of them. A run given `--ledger` writes no ledger and no digest when it fails, as [Ledger](ledger.md#what-the-ledger-records) states.

Two rules hold for every failure:

- **Every failing outcome carries a code.**
  Each failing outcome the contract names carries a code. A diagnostic without one reports a defect the contract does not define.
- **Exit `4` names the run.**
  It names no document the run read, so a caller reading it is not sent to look at its sources.

A check run of the [build-ledger example](../../example/build-ledger/README.md), held to one source file, reports its refusal as one JSON object and exits `1`:

```text
$ pf -c -d json --budget files=1 entry.md
{"severity": "error", "message": "the run reached 2 distinct source documents opened, which crosses the files budget of 1", "code": "E_RESOURCE_LIMIT", "remedy": "restructure the sources, or raise --budget files"}
```

### Error codes

Each check below ends the run before anything is written, under the code it names. The page that owns a check's rule states the situation in full, and what to change, in its own refusal table.

| Check | Code | Exit |
| --- | --- | --- |
| A command line the grammar does not admit, an invalid entry selector or pick, a preset disagreement, a `subst` rule within one preset, or explicit off-entry run-configuration activation | `E_INVALID_USAGE` | `2` |
| Several alternatives in one local group, a relevant group missing its member or requested entry pick, a dispatch leaving several groups open, or a brief depending on its open group | `E_ALTERNATIVE_UNRESOLVED` | `2` |
| An entry outside the profile's suffixes | `E_UNSUPPORTED_ENTRY_SUFFIX` | `1` |
| An entry written as an absolute or drive path, or with a scheme or authority | `E_SOURCE_OUTSIDE_ROOT` | `1` |
| A symbolic link on a source's path | `E_SOURCE_SYMLINK` | `1` |
| A source that cannot be opened or read | `E_SOURCE_ACCESS` | `1` |
| A source that is not UTF-8 | `E_INVALID_ENCODING` | `1` |
| Frontmatter that is not one safe YAML mapping, or has no closer | `E_INVALID_FRONTMATTER`, `E_UNTERMINATED_FRONTMATTER` | `1` |
| A `prosiform` declaration outside its grammar, malformed choice group or choice mapping, colliding alternative names, a reserved preset name beginning with `?`, or invalid `stub`, `level` or `levels` | `E_INVALID_CONVERSION_METADATA` | `1` |
| A dispatch whose target's [level](../writing/models.md) the entry's level map names no model for | `E_LEVEL_UNMAPPED` | `1` |
| A `level` in force for the run's entry | `E_LEVEL_ON_ENTRY` | `1` |
| Explicit selection of a `stub` off the run's entry, also on a cached source | `E_STUB_OFF_ENTRY` | `1` |
| Two depths for one group | `E_GROUP_CONFLICT` | `1` |
| A target, a fragment's heading, or the prosiform declaration a preset listing requires, that does not exist | `E_TARGET_NOT_FOUND` | `1` |
| A fragment naming a heading two headings share, or one inside a container | `E_AMBIGUOUS_SOURCE_HEADING`, `E_NESTED_SECTION_TARGET` | `1` |
| Raw HTML in selected content, outside a [command block](../writing/sources.md#command-blocks) | `E_RAW_HTML` | `1` |
| A construct the profile does not support, an invalid source selector, an operator or directive refused, a composition cycle | `E_UNSUPPORTED_CONSTRUCT` | `1` |
| A parser limit suppressing a reference lookup | `E_PARSER_REFERENCE_LIMIT` | `1` |
| A heading beyond H6 | `E_HEADING_DEPTH_OVERFLOW` | `1` |
| Distinct dispatch selections using one heading, or an authored child heading equal to a composed destination section | `E_HEADING_COLLISION` | `1` |
| A chain of dispatches returning to a bundle already on it | `E_DISPATCH_CYCLE` | `1` |
| A budget crossed, or a numeric scalar beyond its ceiling | `E_RESOURCE_LIMIT` | `1` |
| A boundary that absorbs one region into another | `E_UNSAFE_BUNDLE_BOUNDARY` | `1` |
| A source that changed before publication | `E_SOURCE_CHANGED` | `1` |
| A source or bundle that differs from the ledger or is absent, a file the ledger does not name, or a ledger `--verify` cannot hold a set to | `E_LEDGER_MISMATCH` | `1` |
| A folder named to `--verify` that holds no ledger, or a name that is no folder | `E_LEDGER_NOT_FOUND` | `1` |
| A bundle that cannot be written | `E_PUBLICATION_FAILED` | `3` |
| A failure of the run itself | `E_UNEXPECTED_INTERNAL_ERROR` | `4` |

One remedy needs more room than a table cell. Where a stub is selected explicitly off the run's entry:

- **Select it at the entry.**
  Select the trial stub on the initial entry reference, and let bundled or dispatched sources consume that map.
- **Keep the declaration.**
  A bundled source's declaration can remain inactive. Remove the explicit nested selection, and leave the declaration where it is.

[Substitution](../writing/substitution.md#stubs) owns this boundary. The [off-entry refusal fixture](../../fixtures/run-substitution-refusals/same-source-dispatch-stub) observes exit `1` and no publication. The [inactive-wrapper fixture](../../fixtures/run-substitution-scope/inactive-wrapper-workflow) observes the valid wrapper arrangement.

### Warning codes

A run that publishes may warn. Each warning below leaves the run at exit `0`, and the page beside it owns the rule.

| Raised when | Code | Stated on |
| --- | --- | --- |
| Two file headings, or two member headings of one merged group, read alike | `W_COINCIDENT_HEADING` | [Hierarchy](../writing/hierarchy.md#two-headings-that-read-alike) |
| A composition directive names a section of the document that writes it, closing no cycle | `W_COMPOSE_SELF` | [Composition](../writing/composition.md#cycles-and-self-composition) |
| A chain of dispatches reaches a fourth hop | `W_DISPATCH_DEPTH` | [Dispatch](../writing/dispatch.md#depth-and-cycles) |
| A dispatched link names the document that writes it, closing no cycle | `W_DISPATCH_SELF` | [Dispatch](../writing/dispatch.md#depth-and-cycles) |
| A run published, and its earlier set, moved aside, could not be removed | `W_EARLIER_SET_RETAINED` | [Bundles](bundles.md#publication) |
| A generated group, overview or preamble heading would hold nothing, and the run leaves it out of the bundle | `W_EMPTY_SECTION` | [Hierarchy](../writing/hierarchy.md#what-is-refused) |
| A preset of a document the run carries is selected by no reference reaching it, an alternative aside | `W_PRESET_UNUSED` | [Presets](../writing/presets.md#unused-presets) |
| A bundle read elsewhere may not find the resources its text mentions | `W_RESOURCE_PORTABILITY` | [References](../writing/references.md#what-is-carried-as-text) |
| A `subst` pair is used by no reference, and so substitutes nothing | `W_SUBST_UNUSED` | [Substitution](../writing/substitution.md#warnings) |
| A stub's `subst` pair redirected a reference, named once per pair at the first reference that used it | `W_SUBST_USED` | [Substitution](../writing/substitution.md#warnings) |

The last row names a stub's pair alone, since every other pair routes.

### Budgets

A [budget](../../invocation.md#budgets) is a limit a run holds itself to. Invocation's table names each budget, its default and what it counts, and [Output budget](../maintaining/output-budget.md#the-named-budgets) states what each bounds.

- **A crossing fails the run.**
  The diagnostic names the budget and the figure the run had counted when it crossed it. An `output-bytes` refusal therefore names the bundle as far as the part that crossed it, not the whole bundle.
- **One code covers every budget.**
  The remedies are the same for each: restructure the sources, or raise the number.
- **An override is a positive decimal integer.**
  Zero does not mean unlimited, and a run given it is refused.

A check run of the build-ledger example with a small `output-bytes` budget reports the crossing this way:

```text
$ pf -c --budget output-bytes=200 entry.md
E_RESOURCE_LIMIT: the run reached 215 bytes of the complete bundle, which crosses the output-bytes budget of 200
  remedy: restructure the sources, or raise --budget output-bytes
```

One limit is no budget of its own, and it follows from what a byte budget means:

- **A byte budget bounds work only where the work is bounded.**
  Reading, parsing and rendering cost one pass over the content. Bytes therefore bound that work.
- **Canonicalising a numeric scalar is not a pass.**
  A base-prefixed integer converts through a binary value, and a float's exponent accumulates digit by digit. Both cost time quadratic in the digits.
- **A long scalar crosses no budget.**
  A source of one megabyte can hold one scalar of a million digits. It canonicalises in seconds while every byte budget holds.
- **The scalar ceiling closes the gap.**
  One scalar of either notation carries at most 65,536 characters, and a run refuses a longer one. Within the ceiling every scalar costs a pass over its own digits. A source's bytes then bound the work the run performs, and the byte budget is the bound it reads as.

The ceiling is part of what a byte budget means and is no option. It is stated here and in the diagnostic, and the [options table](../../invocation.md#options) carries no row for it.

## What is refused

These are the refusals this page's own rules raise. Every other refusal stands in the table of the page that owns its rule.

| Situation | Code | What to change |
| --- | --- | --- |
| A budget crossed | `E_RESOURCE_LIMIT` | Restructure the sources so the bundle reads, reaches or carries less, or raise the budget with `--budget`. |
| A numeric scalar of either notation longer than 65,536 characters | `E_RESOURCE_LIMIT` | Write the same value in decimal or as a string, or keep it within the ceiling. |
| A `--budget` value that is no positive decimal integer | `E_INVALID_USAGE` | Give a whole number of at least 1. |
| A failure of the run itself | `E_UNEXPECTED_INTERNAL_ERROR` | Change no source: report the failure as a defect of the build. |

## Contract

The design states these rules in three sections:

- [Validation and failure contract](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#validation-and-failure-contract): a failing run writes nothing, and what a diagnostic carries.
- [Exit status and JSON diagnostics](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#exit-status-and-json-diagnostics): the exit statuses, the JSON form and what each warning reports.
- [Resource limits](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#resource-limits): the budgets and how a crossing is reported.

The fixture corpus's [catalogues](../../fixtures/README.md#the-catalogues) state the design clause behind each code. These fixtures hold a build to the rules above:

- **Failure.**
  [a-failing-run-publishes-no-bundle](../../fixtures/publication/a-failing-run-publishes-no-bundle), [a-run-that-fails-in-itself](../../fixtures/diagnostics/a-run-that-fails-in-itself) and [a-failure-two-hops-from-the-entry-reference](../../fixtures/diagnostics/a-failure-two-hops-from-the-entry-reference).
- **The form of a report.**
  [one-json-object-per-diagnostic-line](../../fixtures/diagnostics/one-json-object-per-diagnostic-line) and [informational-codes-response](../../fixtures/cli/informational-codes-response).
- **Budgets.**
  [an-output-byte-budget-crossed](../../fixtures/limits/an-output-byte-budget-crossed), [a-file-count-budget-crossed](../../fixtures/limits/a-file-count-budget-crossed), [a-named-budget-bounds-the-run](../../fixtures/limits/a-named-budget-bounds-the-run), [a-zero-override-is-refused](../../fixtures/limits/a-zero-override-is-refused) and [a-negative-override-is-refused](../../fixtures/limits/a-negative-override-is-refused).

## Next

[Architecture](../internals/architecture.md) states the modules a run passes through.
