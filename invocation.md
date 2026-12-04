# Invocation

The command line of `pf`: what each option does, what each budget counts and what each exit status means.

```text
pf [OPTIONS] REF [--pick ALTERNATIVE]...
pf --presets DOC
pf --verify FOLDER
pf
```

The first form bundles one local Markdown entry and its dependencies into a validated bundle, and each selection the entry dispatches into a bundle of its own. The other three publish nothing.

## Guide

`pf` with no arguments prints the guide to standard output and exits `0`.

- **What it is.**
  The guide is the build's own text: plain text, written for a terminal.
- **Who reads it.**
  The agent following a bundle reaches the guide from the [bundle opening](docs/running/bundles.md#the-bundles-opening).
- **Where its rules stand.**
  The guide is the one home of its rules. No page of this documentation states them.
- **How it is reached.**
  No option prints the guide, and `pf -h` names the bare command. Bundling arguments naming no entry reference are invalid usage.

## Options

Flags are case-sensitive. `pf -h` and these tables agree, and `make invocation` verifies them. The profile is `prosiform-markdown`, which `-v` reports beside the version.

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

A conformance run's fault is not an option. The run reads it from its environment, as the design's [Conformance faults](https://github.com/m2ux/prosiform/blob/33882c7398df346ebd60f437beb24adf04fca6c7/artifacts/planning/2026-10-17-prosiform-v1/design.md#conformance-faults) section states.

The entry reference, `REF`, takes one of two forms:

- **`REF` is given exactly once.**
  Bundling requires exactly one `REF`: a published link or a plain path. Two entry references, and a text holding several links, are invalid usage.
- **A published link.**
  A published link is a Markdown link, a Mermaid `click` line or a class diagram `link` line. Its destination names the document and section bundled. Its title or tooltip selects that document's presets, as [Presets](docs/writing/presets.md#title-grammar) states.
- **Operator marks on a link entry.**
  The operator marks opening a link's text direct the agent, and the run ignores them. An ordinary title tag stating operator marks is invalid usage.
- **A plain path.**
  Entry references select whole documents or named sections, a section written as `document#fragment`, and each names a document that declares `prosiform`. A plain path selects no named preset. A fragment alone names no document and is invalid usage.
- **A path holding `](`.**
  Such a path reads as a link attempt. It is written percent-encoded, or as a link's destination.
- **Where a path resolves.**
  Every path in `REF` resolves from the command's working directory, which bounds the run as [Sources](docs/writing/sources.md#the-working-directory) states.
- **A leading `-`.**
  An entry reference beginning with `-` is read as an option. It is invalid usage unless a `--` separates it from the options before it.

Four options are stated in full on the pages that own them:

- **`--pick`.**
  `--pick` answers a choice group the entry's title leaves open, and [Choices](docs/writing/choices.md#picks-at-the-entry) states which picks a run admits.
- **`-c`.**
  A check run holds every check a publishing run holds and writes no bundle, as [Bundles](docs/running/bundles.md#the-output-folder) states.
- **`--ledger`.**
  `--ledger` publishes a record of what the run read, selected and wrote, as [Ledger](docs/running/ledger.md) states.
- **`--verify FOLDER`.**
  `--verify` names one published run folder and nothing else, and [Ledger](docs/running/ledger.md#verifying-a-published-set) states what it reads and reports.

Informational invocations require no entry: `-C`, `-v`, `-h`, `--presets DOC` and the bare command.

### Budgets

Each budget fails the run rather than truncating a bundle. Every budget holds per bundle, because each bundle is read by one agent from its own entry. `depth` counts hops from that bundle's entry, and every other budget counts what that bundle alone opens, reaches and publishes.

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

Each of these `--budget` entries is invalid usage:

- an entry naming a budget outside the eight
- an entry carrying no `=`, or an empty name
- a budget named twice
- `nesting` below 2

[Diagnostics](docs/running/diagnostics.md#budgets) states what a value may be and how a crossing is reported.

## Preset Listing

`pf --presets DOC` lists what one document declares, and publishes nothing. This is the listing of the worker in the [local choice groups example](example/local-choice-groups/README.md):

```text
$ pf --presets example/local-choice-groups/worker.md
example/local-choice-groups/worker.md

default
  brief  #contract

component  one in force wherever the bundled content depends on it
  alpha  The requested component is alpha.
         subst  document
         component.md -> component-alpha.md
  beta   The requested component is beta.
         subst  document
         component.md -> component-beta.md

test  one in force wherever the bundled content depends on it
  small  The requested test is small.
         subst  document
         test.md -> test-small.md
  large  The requested test is large.
         subst  document
         test.md -> test-large.md

presets  each selected by name, any number together
  grouped  group  checks -> 1
```

- **What it prints.**
  The listing prints the implicit or declared default. Alternatives follow, grouped by their local identifiers and choice lines. Ordinary presets and stubs come last. Each name carries its declared settings.
- **Order and names.**
  Names and choice groups retain declaration order. A normalized choice group name matches the suffix of its `?group` selector. The unnamed choice group is headed `alternatives`.
- **Substitution settings.**
  A declared substitution setting prints `subst  document` or `subst  run` before its ordered pairs. An omitted scope prints `document`, its default. An explicitly declared empty `pairs: []` still prints its scope. A preset without substitution settings prints no substitution line.
- **Scope describes the declaration.**
  The scope printed is the one declared, not an applied selection.
- **What it reads.**
  The listing reads the document's frontmatter through the same rooted access and metadata checks as a declaration probe. It also reads the YAML files named by its [imports](docs/writing/presets.md#shared-settings). It follows no body links and writes no files or folders.
- **Imported settings.**
  Each import prints its path and preset, followed by each setting and the file and preset declaring it.
- **A document that declares nothing.**
  An empty `prosiform` mapping lists default. A document without that mapping is refused.
- **What may stand beside it.**
  A fragment, a published link, a repeated listing option, a positional entry or `--pick` beside the listing is invalid usage. Diagnostic and budget options retain their meanings.
- **Its budget.**
  The `output-bytes` budget bounds the complete UTF-8 listing, with its alignment and line endings. A listing that crosses it is refused before any listing text is written.

The [scope listing fixture](fixtures/presets-scope-listing/manifest.toml) inspects unresolved choices and missing targets without producing a bundle set. The [import listing fixture](fixtures/listing/imported-presets-retain-origins/manifest.toml) shows the imported settings and their origins.

## Examples

Each command below gives `REF` in one admitted form. They run in the source tree of a [preset fixture](fixtures/inclusion/a-link-title-selects-its-preset/manifest.toml):

```bash
cd fixtures/inclusion/a-link-title-selects-its-preset/source
pf guide.md
pf -c guide.md
pf guide.md#checks
pf '[the rules](rules.md "checks")'
pf 'click Rules "rules.md" "checks"'
```

- **A plain path.**
  `guide.md` names a document, and `guide.md#checks` names one section of it. `-c` validates and publishes nothing.
- **A link entry.**
  The Markdown link and the `click` line each name `rules.md` and select its `checks` preset. `pf` accepts each as one argument.
- **A link taken from a bundle.**
  A link a bundle publishes names its target from the bundle's own folder, and `pf` resolves it from the working directory. [Operators](docs/writing/operators.md#what-each-mark-publishes) states what a published link names.

A link whose title carries `?` leaves a choice open, as [Choices](docs/writing/choices.md#the-pick-token) states. The mode of the [kind router fixture](fixtures/deferral/the-pick-token-command-lists-the-kind-routers-alternatives/manifest.toml) publishes one. Run as published, the link lists the alternatives and exits `2`. Run with `--pick`, it bundles and exits `0`:

```text
$ cd fixtures/deferral/the-pick-token-command-lists-the-kind-routers-alternatives/source
$ pf modes/plan.md
$ cd modes_plan.bundles/modes
$ pf '[Populate the body](../../work-kind.md#populate-body "?")'
E_ALTERNATIVE_UNRESOLVED: missing alternative for choice group (initiative: States a goal and lists its epics.; epic: Lists its tasks in a Work Breakdown table.; task: One pull request's worth of work.)
  reference: ../../work-kind.md#populate-body
  resolved: ../../work-kind.md
  source: ../../work-kind.md
  chain: ../../work-kind.md#populate-body
  remedy: Select one alternative for choice group (initiative: States a goal and lists its epics.; epic: Lists its tasks in a Work Breakdown table.; task: One pull request's worth of work.) with one --pick.
$ pf '[Populate the body](../../work-kind.md#populate-body "?")' --pick epic
```

## Writing sources

This page states the command line alone. The rules for what a source says stand on the pages that own them:

- [Sources](docs/writing/sources.md): the declaration, how a link resolves and the working directory.
- [Frontmatter](docs/writing/frontmatter.md): each field's shape and allowed values.
- [References](docs/writing/references.md): which links a run follows.
- [Operators](docs/writing/operators.md): the marks on a link's text.
- [Hierarchy](docs/writing/hierarchy.md): file headings, layout groups and grouping depth.
- [Composition](docs/writing/composition.md): composition directives and where a section lands.
- [Dispatch](docs/writing/dispatch.md): dispatched bundles and dispatch sets.
- [Presets](docs/writing/presets.md): preset names in a link's title, and how they layer.
- [Choices](docs/writing/choices.md): choice groups, the pick token and picks.
- [Substitution](docs/writing/substitution.md): `subst` pairs, their scope and stubs.
- [Selection](docs/internals/selection.md): what a run reaches, and in what order it is placed.
- [Destinations](docs/internals/destinations.md): slugs, ordinals and rewriting.
- [Diagnostics](docs/running/diagnostics.md): every code a run reports.

## Output

- **Where the bundles go.**
  A run publishes its bundles into a folder of its own, under the folder `-o DIR` names or under the working directory.
- **The swap.**
  [Publication](docs/running/bundles.md#publication) describes the folder swap.
- **The ledger.**
  `--ledger` adds the run's ledger and its digest to that folder, as [Ledger](docs/running/ledger.md) states.
- **Standard output carries no bundle.**
  The guide and the help, version, code-listing and preset-listing responses use standard output. So does the ledger of a check run given `--ledger`.

[Bundles](docs/running/bundles.md) states the derived names, the output folder and delivery in full.

## Diagnostics

`-d` selects the form diagnostics take on standard error, text or JSON. [Diagnostics](docs/running/diagnostics.md) states what a diagnostic carries, and each code with its exit status.

Use exit status to determine the outcome:

| Exit | Meaning |
| --- | --- |
| `0` | successful bundling, validation, or informational response |
| `1` | input, dependency, policy, safety, or resource-limit failure |
| `2` | invalid usage or option combination |
| `3` | output publication or delivery failure, a broken pipe among them |
| `4` | unexpected internal error |

See [what a failed run writes](docs/running/diagnostics.md#failure). Reading the sources itself is unsupported.

## Supported environment

The supported environment is POSIX (Linux, macOS). Working-directory confinement rests on rooted, no-follow source access using `O_NOFOLLOW`, `O_DIRECTORY`, `O_CLOEXEC`. A run refuses a symbolic link along a source's path, and refuses to start where these flags are unavailable.

## Next

[Bundles](docs/running/bundles.md) states what a run writes and where it writes it.
