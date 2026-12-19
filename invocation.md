# Invocation

The command line of `pf`: what each option does, what each budget counts and what each exit status means.

```text
pf [OPTIONS] REF [--pick ALTERNATIVE]...
pf --presets DOC
pf --explain-preset PRESET DOC
pf --verify FOLDER
pf
```

The first form bundles one local Markdown entry and its dependencies into a validated bundle, and each selection reached by a same-agent bundle link or dispatch into a bundle of its own. The other forms publish nothing.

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
| `-C, --codes` | list this build's diagnostic codes |
| `-v, --version` | tool version and profile identifier |
| `-h, --help` | usage, defaults and exit statuses |
| `--presets DOC` | list one document's selectable presets as JSON; publish nothing |
| `--explain-preset PRESET` | show one preset's matches, values and origins as JSON; publish nothing |
| `--verify FOLDER` | hold one published run folder to its ledger and report each source or bundle that differs; publish nothing |
| `--pick ALTERNATIVE` | one alternative for each open entry group; repeatable |

A conformance run's fault is not an option. The run reads it from its environment, as the design's [Conformance faults](docs/design.md#conformance-faults) section states.

The entry reference, `REF`, is a published link or a plain path:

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

These options are stated in full on the pages that own them:

- **`--pick`.**
  `--pick` answers an open choice group at the entry. [Choices](docs/writing/choices.md#picks-at-the-entry) states which picks a run admits.
- **`-c`.**
  A check run holds every check a publishing run holds and writes no bundle, as [Bundles](docs/running/bundles.md#the-output-folder) states.
- **`--ledger`.**
  `--ledger` publishes a record of what the run read, selected and wrote, as [Ledger](docs/running/ledger.md) states.
- **`--verify FOLDER`.**
  `--verify` names one published run folder and nothing else, and [Ledger](docs/running/ledger.md#verifying-a-published-set) states what it reads and reports.

The bare command, `-C`, `-v`, `-h`, `--presets DOC` and `--explain-preset PRESET DOC` require no bundle entry.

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
| `import-steps` | default 65536; preset selector lookups, import edges and origin work |
| `nesting` | default 64; levels of container nesting and, independently, YAML collection nesting in one source; at least 2 |
| `depth` | default 8; link hops from the nearest entry reference |

Each of these `--budget` entries is invalid usage:

- an entry naming an undeclared budget
- an entry carrying no `=`, or an empty name
- a budget named twice
- `nesting` below 2

[Diagnostics](docs/running/diagnostics.md#budgets) states what a value may be and how a crossing is reported.

## Preset Listing

`pf --presets DOC` writes a JSON object to standard output. The worker in the [local choice groups example](example/local-choice-groups/README.md) produces this listing:

```text
$ pf --presets example/local-choice-groups/worker.md
{"groups": [{"name": "component", "alternatives": [{"name": "alpha", "choice": "The requested component is alpha."}, {"name": "beta", "choice": "The requested component is beta."}]}, {"name": "test", "alternatives": [{"name": "small", "choice": "The requested test is small."}, {"name": "large", "choice": "The requested test is large."}]}], "presets": ["grouped"]}
```

- **Choice groups.**
  `groups` lists each group in declaration order. Its `name` is the normalized selector name, or null for the unnamed group. Each alternative has its authored `name` and `choice` line.
- **Other selectable presets.**
  `presets` lists ordinary names, and `stubs` lists each entry stub's `name` and `stub` line. Default applies implicitly.
- **Empty categories.**
  The response omits empty categories. A document with only the implicit default returns `{}`.
- **What it reads.**
  The listing reads frontmatter and validates its [imports](docs/writing/presets.md#shared-settings). A document that declares no `prosiform` mapping is refused. The listing follows no body links and writes nothing to disk.
- **What may stand beside it.**
  A fragment, a published link, a repeated listing option, a positional entry or `--pick` beside the listing is invalid usage. Diagnostic and budget options retain their meanings.
- **Its budget.**
  Distinct YAML files reached through imports count toward `input-bytes`. The Markdown frontmatter read is bounded by `file-bytes`.
  The `output-bytes` budget bounds the complete UTF-8 response, including the final line feed. A listing that crosses it is refused before any output is written.

## Preset Explanation

Run this command in the [explanation fixture](fixtures/listing/an-explanation-traces-effective-preset-fields/manifest.toml) to trace the capability level of `review`:

```bash
cd fixtures/listing/an-explanation-traces-effective-preset-fields/source
pf --explain-preset review review.md
```

The selector `view-*` matches `view-a` and `view-b`. Both import `shared-capability`. The JSON response shows both paths to the same `level` declaration in `presets/leaf.yaml`.

- **Which preset.**
  Give the exact Markdown key, including case and spaces. Use `--explain-preset=-name` for a leading hyphen. You can inspect `default` when the document declares it.
- **What it reads.**
  The command checks the frontmatter structure and resolves only the named preset's [imports](docs/writing/presets.md#shared-settings). It shows the composed preset before default layering, follows no body links and writes no files.
- **How to read it.**
  `document` and `preset` identify the receiving preset. `matches` gives each selector on its first depth-first visit, with matching names in declaration order. `fields` gives effective values and their distinct `origins`. Paths resolve from the working directory.
- **What may stand beside it.**
  Give the option once with one plain document path, without a fragment or link. Only `-d` and `--budget` may accompany it. The [listing budgets](#preset-listing) apply, including the final line feed.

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

An entry with an open choice group lists its alternatives and exits `5`. The [kind router fixture](fixtures/deferral/the-pick-token-command-lists-the-kind-routers-alternatives/manifest.toml) shows the same choice on a published link. The entry can be run by path and section, then rerun with a pick:

```text
$ cd fixtures/deferral/the-pick-token-command-lists-the-kind-routers-alternatives/source
$ pf work-kind.md#populate-body
I_CHOICE_REQUIRED: Give one --pick per required group.
  source: work-kind.md
  alternatives (pick one):
    initiative: States a goal and lists its epics.
    epic: Lists its tasks in a Work Breakdown table.
    task: One pull request's worth of work.
$ pf work-kind.md#populate-body --pick epic
```

## Writing sources

This page states the command line alone. The rules for what a source says stand on the pages that own them:

- [Sources](docs/writing/sources.md): the declaration, how a link resolves and the working directory.
- [Frontmatter](docs/writing/frontmatter.md): each field's shape and allowed values.
- [References](docs/writing/references.md): which links a run follows.
- [Structured keys example](example/structured-keys/README.md): commands that select data, apply a preset and verify the result.
- [Operators](docs/writing/operators.md): the marks on a link's text.
- [Hierarchy](docs/writing/hierarchy.md): file headings, layout groups and grouping depth.
- [Composition](docs/writing/composition.md): composition directives and where a section lands.
- [Dispatch](docs/writing/dispatch.md): dispatched bundles and parallel work.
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
  The guide, help, version, code listing, preset listing and preset explanation use standard output. So does the ledger of a check run given `--ledger`.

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
| `5` | entry choices required; rerun with one --pick per required group |

See [what a failed run writes](docs/running/diagnostics.md#failure). Reading the sources itself is unsupported.

## Supported environment

The supported environment is POSIX (Linux, macOS). Working-directory confinement rests on rooted, no-follow source access using `O_NOFOLLOW`, `O_DIRECTORY`, `O_CLOEXEC`. A run refuses a symbolic link along a source's path, and refuses to start where these flags are unavailable.

## Next

[Bundles](docs/running/bundles.md) states what a run writes and where it writes it.
