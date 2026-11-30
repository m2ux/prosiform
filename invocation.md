# Invocation

Bundle one local Markdown entry and its dependencies into one validated bundle, and each effective selection it dispatches into a bundle of its own.

```text
pf [OPTIONS] REF [--pick ALTERNATIVE]...
pf --presets DOC
pf --verify FOLDER
pf
```

## Guide

`pf` with no arguments prints the guide to standard output and exits `0`. It opens on following a bundle: its reader follows every instruction in the bundle as written, taking each link by the guide's symbol grammar, and a sub-agent handed a bundle follows it the same way, handing on each `⇉` and `⫽` link it meets. It states the bundle step, `pf -o <folder> '<link>' [--pick <alternative>]...` run on a link in a bundle as written, quoted as one argument, though never by the agent on a `⇉` or `⫽` link, or `pf -o <folder> <document>[#<section>]` naming a document, run in the directory holding the source document, into a folder the run makes if it is not there, with a non-zero exit stopping the run and reporting its diagnostics; that a link whose text opens with `↳` names an inline target, which is bundled, read whole and followed, its reader reading the bundle `pf` writes and not the source; that a link whose text opens with `⇉` names a bundle given to a sub-agent, and one opening with `⫽` marks a dispatch set, whose members are given to their own sub-agents at once, each sub-agent given the path of its bundle file, which it reads there, with the inputs the dispatching step states as given, the dispatching agent handing on the bundle's link and those inputs alone, adding no instruction, framing or reply form, without opening the bundle, and taking its answer as given, neither checking nor redoing its work, and starting the sub-agent on the model `on <model>` after a `⇉` link, or in a diagram's comment beneath its node's link, names, or as its harness does by default where neither does, as [Dispatch](docs/dispatch.md#models) states; that where a `⇉` link points at a sub-section rather than at a bundle file, the text above its `⇉` line there, and the sections beneath that line, are that bundle's brief, whose asks of the agent it does before it hands the bundle on, what the brief states the bundle takes being what it hands over and what the brief states the bundle leaves or answers being the sub-agent's work; and that `?group` requests one complete local group while bare `?` requests every otherwise unresolved relevant group; the agent runs the link as written with one `--pick` per requested group, naming the alternative that fits its task, when it knows it or once `pf` lists the groups, or, on a `⇉` link, which points at a sub-section listing one bundle for each alternative beside its choice line, hands on the one bundle whose choice line fits its work. Every bundle opens with the run-pf line, which tells its reader to run `pf` first. A document's bootstrap is therefore one instruction: run `pf` and follow it. The build requires no skill: any Markdown document declaring `prosiform` is a valid entry. No option prints the guide, `pf -h` names the bare command, and bundling arguments naming no entry reference are invalid usage.

## Options

Flags are case-sensitive.
`pf -h` and these tables agree; `make invocation` verifies them. The profile is `prosiform-markdown`, which `-v` reports beside the version. A conformance run's fault is not an option: the run reads it from its environment, as the design's [Conformance faults](https://github.com/m2ux/prosiform/blob/aaf5317a5014739da27617ee4e9775f9bcba3a16/artifacts/planning/2026-10-17-prosiform-v1/design.md#conformance-faults) section states.

| Option | Effect |
| --- | --- |
| `REF` | a link as a bundle publishes it, or document[#fragment]; paths from cwd |
| `-o DIR` | folder the run's own folder of bundles is written into, made if absent, swapped in whole; default: the working directory |
| `-c` | discover, bundle, validate; publish nothing; accepts -o |
| `--ledger` | write the run's ledger.yaml and its digest beside its bundles; with -c, write the ledger to stdout; never beside -C, -v or -h |
| `-d {text,json}` | stderr diagnostics; default text |
| `--budget NAME=VALUE` | set the budget NAME to VALUE, a positive decimal integer, given once per budget; repeatable; the budgets, their defaults and what each counts are listed below |
| `-C, --codes` | list this build's error and warning codes |
| `-v, --version` | tool version and profile identifier |
| `-h, --help` | usage, defaults and exit statuses |
| `--presets DOC` | list one document's presets, choice groups and stubs; publish nothing |
| `--verify FOLDER` | hold one published run folder to its ledger and report each source or bundle that differs; publish nothing |
| `--pick ALTERNATIVE` | one alternative for each requested entry group; repeatable |

Bundling requires exactly one `REF`: a published link — a Markdown link, a Mermaid `click` line or a class diagram `link` line — or a plain path. A link's destination names the document and section bundled, and its title or tooltip selects that document's presets; the operator marks opening a link's text direct the agent and are ignored. A plain path selects no named preset, and one holding `](` is written percent-encoded or as a link's destination. Each `--pick` names one complete alternative of a requested local group. A named `?group` requests that complete group; bare `?` requests every otherwise unresolved relevant group. Give one occurrence per requested group. Duplicate picks for one group, members of fixed or unrequested groups, comma-separated pick values, and picks beside a plain path or a title without requests are invalid usage and exit `2`. Two entry references, a text holding several links, and ordinary title tags stating operator marks are invalid usage too. Informational invocations require no entry.

`--verify FOLDER` names one published run folder and nothing else: `--verify` given twice, or beside an entry or any option but `-d`, is invalid usage. [Bundles](docs/bundles.md#verifying-a-published-set) states what it reads and reports.

### Budgets

Each budget fails the run rather than truncating a bundle, and holds per bundle. An entry naming a budget outside these, an entry carrying no `=`, an empty name or a value that is no positive decimal integer, a budget named twice, and `nesting` below 2 are each invalid usage.

| Budget | Effect |
| --- | --- |
| `files` | default 256; distinct source documents opened |
| `file-bytes` | default 1048576; raw bytes in one source |
| `input-bytes` | default 16777216; raw source bytes, counted once per source |
| `output-bytes` | default 262144; bytes of the complete bundle |
| `targets` | default 4096; distinct document and section targets discovered |
| `links` | default 32768; authored link and image occurrences in selected content |
| `nesting` | default 64; levels of container nesting and, independently, YAML collection nesting in one source; at least 2 |
| `depth` | default 8; link hops from the nearest entry reference |

## Preset Listing

`pf --presets example/local-choice-groups/worker.md` prints its implicit or declared default, alternatives grouped by their local identifiers and choice lines, ordinary presets and stubs. Each name carries its declared settings. Names and groups retain declaration order; a normalized group name matches the suffix of its `?group` selector. The unnamed group is headed alternatives.

A preset holding `imports` lists each import as `import  <path> <preset>`, then each level and pair it holds through its imports, followed by the document and preset declaring it; the listing reads each target's frontmatter under the same budgets and refusals. A declared substitution setting prints `subst  document` or `subst  run` before its ordered pairs. Omitted scope prints its metadata default, `document`; an explicitly declared empty `pairs: []` still prints scope. A preset without substitution settings prints no substitution line. Scope describes the declaration, not an applied selection. The [scope listing fixture](fixtures/presets-scope-listing/manifest.toml) inspects unresolved choices and missing targets without producing a bundle set.

The listing reads frontmatter alone through the same rooted access and metadata checks as a declaration probe. It selects nothing, follows no body links and writes no files or folders, including with `-c` or `-o DIR`. An empty `prosiform` mapping lists default; a document without that mapping fails with `E_TARGET_NOT_FOUND`. A fragment, published link, repeated listing option, positional entry or `--pick` alongside the listing is invalid usage. The output-bytes budget bounds the complete UTF-8 listing, including alignment and newlines; overflow reports `E_RESOURCE_LIMIT` before any listing text is written. Diagnostic and budget options retain their meanings.

## Examples

An agent encountering `[Plan Report](guide.md#plan-report "checks,draft")` in a bundle runs it as written:

```text
pf '[Plan Report](guide.md#plan-report "checks,draft")'
pf -o out '[¬ Review](modes/review.md#review "checks, final draft")'
pf 'click Review "modes/review.md#review" "checks"'
pf guide.md#plan-report
pf -c '[Plan Report](guide.md#plan-report "checks,draft")'
```

Run a link in a bundle as written, from the folder that bundle is in, quoted as one shell argument: a deferral names its target from that folder, as [References](docs/references.md#operators) states. A plain path names a document, or a section as `document#section`, from the command's working directory, and selects no named preset. An entry reference beginning with `-` is read as an option, so it is invalid usage unless a `--` separates it from the options before it.

The following commands use the checked source tree of a [preset fixture](fixtures/inclusion/a-link-title-selects-its-preset/manifest.toml):

```bash
cd fixtures/inclusion/a-link-title-selects-its-preset/source
pf guide.md
pf -c guide.md
```

A deferral carrying the pick token publishes the title tags its author wrote, followed by any names the run's entry title gives: the mode of the [kind router fixture](fixtures/deferral/the-pick-token-command-lists-the-kind-routers-alternatives/manifest.toml) writes `[¬ Populate the body](../work-kind.md#populate-body "?")`, and its bundle, written into `modes_plan.bundles`, carries `[Populate the body](../work-kind.md#populate-body "?")`. Run as written, that link lists the alternatives with their choice lines and exits `2`, and the rerun on the same link with `--pick` naming the one that fits bundles; an agent that knows its pick passes `--pick` on the first run:

```text
$ cd fixtures/deferral/the-pick-token-command-lists-the-kind-routers-alternatives/source
$ pf modes/plan.md
$ cd modes_plan.bundles
$ pf '[Populate the body](../work-kind.md#populate-body "?")'
$ pf '[Populate the body](../work-kind.md#populate-body "?")' --pick epic
```

## Conversion metadata

A document declares `prosiform` in leading YAML frontmatter. Every key is a preset name holding a mapping of settings. `default` applies wherever the document is bundled. A link's title, or a diagram link's tooltip, supplies comma-separated complete preset names, and a link entry's title supplies the entry's. Split on literal commas, trim surrounding Unicode whitespace, compare without case and ignore empty, repeated and unknown names. Headings and visible link labels select no presets.

Matching presets layer over `default` in declaration order and govern the destination document's own content. A selected `group` pair holds over `default`'s; [Sources](docs/sources.md) states what `subst` holds. Selected presets union their settings. Different group pairs in one selection, or conflicting substitutes for one key in the same layer of one selection or among the including references reaching one document, fail with `E_INVALID_USAGE`, naming both presets. [Selection](docs/selection.md#presets-in-force) gives the full rules. `prosiform: {}` declares with no preset; a document with no group pair keeps its own file group. A preset no bundled reference selected and no import names warns with `W_PRESET_UNUSED` and the run publishes.

A preset holding `stub` binds trial material. [Selection](docs/selection.md#presets-in-force) states entry-owned activation and inactive nested declarations; [Sources](docs/sources.md#frontmatter) states the canonical substitution settings.

A preset holding `imports` lists entries such as `{path: shared/settings.md, preset: strict}`, each naming one preset of another document, or of its own, by a path resolved from the declaring document. The named preset holds `levels`, `imports` and `subst` pairs alone; a `group`, `choice`, `stub`, `brief`, `level` or `subst` scope makes it impure. Its settings flatten into the receiving preset before any rule reads them: an imported pair resolves from the document declaring it, serves at the receiving preset's scope, and is a stand-in under a stub, which states `scope: run`. Equal values coalesce; unequal ones, imported or the receiving preset's own, fail with `E_INVALID_USAGE` and exit `2`. A chain returning to a preset already on it fails with `E_IMPORT_CYCLE`, a malformed entry or impure target with `E_INVALID_CONVERSION_METADATA`, and a missing document or preset with `E_TARGET_NOT_FOUND`, each at the import entry. A target counts toward `files`, `file-bytes` and `input-bytes`, is rechecked before publication and contributes no body; the ledger records it as a `metadata` source, or a `content` source where a bundle also carries it, and traces each imported setting to its declaration. An imported pair warns with `W_SUBST_UNUSED` at most once: under a document-scoped receiver where no importing document writes a link naming its key, under a run-scoped receiver or a stub where no reference of the bundle set used it. A plain deferral resolves no import of its target. The design's [Preset imports](https://github.com/m2ux/prosiform/blob/aaf5317a5014739da27617ee4e9775f9bcba3a16/artifacts/planning/2026-10-17-prosiform-v1/design.md#preset-imports) section states the rules.

A preset holding `choice` is an alternative. A string supplies its choice line in the document's unnamed group; a mapping holds exactly `group` and `states`, naming a local group and its choice line. The preset's separate `group` setting retains its layout meaning. Exactly one alternative is selected in each relevant choice group, while ordinary presets stay additive and stubs keep their entry scope. A document-local group is relevant where its alternatives route selected links or place an included document; layout places no composed copy. Entry run-configuration groups follow the configuration rule in Selection. Several members in any group, or none in a relevant unrequested group, fail with `E_ALTERNATIVE_UNRESOLVED` and exit `2`. Requests and picks are validated before cardinality, and cardinality before preset-union conflicts. A deferral can preserve several open requests; a picking dispatch leaves exactly one group open and retains every fixed alternative. Its brief may use fixed alternatives and ordinary presets, and must be independent of the open group. An alternative no reference picked raises no `W_PRESET_UNUSED`. [Selection](docs/selection.md#presets-in-force) and the design's [Local choice groups](https://github.com/m2ux/prosiform/blob/aaf5317a5014739da27617ee4e9775f9bcba3a16/artifacts/planning/2026-10-17-prosiform-v1/design.md#local-choice-groups) section state the rules.

```yaml
---
prosiform:
  default:
    group: {rules: 2}
  checks:
    group: {checks: 1}
    subst: {pairs: [{steps.md: strict-steps.md}]}
---
```

A link such as `[Review](rules.md "checks")` selects `checks` above `default`: the document joins `checks` at depth 1. A link carrying no matching tag applies `default` alone, joining `rules` at depth 2.

A link places a document under one group. Two links selecting different pairs place it in each of their groups, and it is emitted under each. Contributing files declaring the same group must agree on depth.

A named group nests inside the division of the document whose link placed its first member in that group, one heading level deeper per enclosing division, and a heading pushed past H6 fails the run with `E_HEADING_DEPTH_OVERFLOW`. [Hierarchy](docs/hierarchy.md#where-a-group-stands) states where each group stands and what an author changes when nesting overflows.

[Sources](docs/sources.md) states the frontmatter grammar, the declaration, the fields, the working directory that confines a run and the metadata codes.

## Bundling

Entry references select whole documents or named sections, a section written as `document#fragment`, and each names a document that declares `prosiform`. A fragment alone names no document and is invalid usage. Each local Markdown link resolves from the file that writes it and is followed when its target declares, wherever that target sits, until nothing new is reachable; everything else stays as authored. The working directory bounds entry references and the paths diagnostics name. Operators on a link's text withhold it instead: `¬` defers it to another run, `⇉` dispatches it to a sub-agent, and `⫽` dispatches it alongside the other `⫽` links of its section. A link whose text opens with `↳` and a space, as in `[↳ Inputs](read.md#inputs)`, is a composition directive: it places the section it names beneath the section that writes it, and `[¬↳ Inputs](read.md#inputs)` defers that placement to a run of its own.

A preset states substitution settings as `subst: {pairs: [{rules.md: strict-rules.md}]}`. Document scope governs its writer. An explicitly selected named entry preset may state `scope: run` for the bundle set; trial stubs also state run scope. [Sources](docs/sources.md#frontmatter) owns the shape and [Selection](docs/selection.md#the-substitution-mapping) owns scope, lexical paths, precedence and warnings.

The bundle is arranged in file headings and groups, composed sections stand beneath the sections that place them, its headings take destinations, and its dispatched targets become bundles of their own. Nothing is published until every bundle has been validated.

- [References](docs/references.md) — classification, operators and diagram links
- [Selection](docs/selection.md) — closure, presets in force, substitution, consolidation and order
- [Hierarchy](docs/hierarchy.md) — file headings, groups and depth
- [Composition](docs/composition.md) — directives, destination sections, contributions and deferral
- [Destinations](docs/destinations.md) — slugs, ordinals and rewriting
- [Dispatch](docs/dispatch.md) — dispatch links, dispatch-set sub-sections, the run-pf line and cycles
- [Validation](docs/validation.md) — invariants, codes and budgets

## Output

A run publishes its bundles into a folder of its own, named for its entry with the `.bundles` suffix, under the folder `-o DIR` names, made if absent, or under the working directory when `-o` is absent. The folder is swapped in whole, so a reader sees one run's set or the one before it. `--ledger` adds the run's `ledger.yaml` and its digest, `ledger.yaml.sha256`, to that folder in the same swap, and leaves the bundles' bytes as they are without it. Standard output carries no bundle: the guide and the help, version, code-listing and preset-listing responses use it, and so does the ledger of a check run given `--ledger`, which publishes nothing. `-o -`, which names standard output, and a run folder holding a source the run read are each invalid usage.

File and directory names use hyphens rather than underscores. A path separator is written as `_` in the derived name, so a hyphen keeps a directory boundary visible in the filename.

[Bundles](docs/bundles.md) states the derived names, publication and delivery in full.

## Diagnostics

Diagnostics use stderr: text by default; `-d json` emits one JSON object per line. Warnings accompany a published bundle and exit `0`. `E_DISPATCH_CYCLE` refuses a chain returning to a bundle already on it, the entry's included.

Use exit status to determine the outcome:

| Exit | Meaning |
| --- | --- |
| `0` | successful bundling, validation, or informational response |
| `1` | input, dependency, policy, safety, or resource-limit failure |
| `2` | invalid usage or option combination |
| `3` | output publication or delivery failure, a broken pipe among them |
| `4` | unexpected internal error |

A failed run publishes nothing. Halt and surface its diagnostic; reading the sources itself is unsupported.

## Supported environment

The supported environment is POSIX (Linux, macOS). Working-directory confinement rests on rooted, no-follow source access using `O_NOFOLLOW`, `O_DIRECTORY`, `O_CLOEXEC`. Refuse symbolic links along a source's path; refuse startup if these flags are unavailable.
