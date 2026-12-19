# Ledger

The record a run can publish beside its bundles, and how a published set is checked against it.

## Why

A ledger records what a run read, selected and wrote, so a reader can tell whether a source or bundle has changed since.

## Example

In the [build-ledger example](../../example/build-ledger/README.md), `entry.md` dispatches `worker.md`, and `worker.md` links `rules.md`.

```text
$ pf --ledger -o out entry.md
$ ls out/entry.bundles
entry.bundle.md
ledger.yaml
ledger.yaml.sha256
worker.bundle.md
```

The run's `ledger.yaml`, with one entry of each kind kept:

```yaml
schema: 1
build:
  tool: "pf"
  version: "0.46.0"
  profile: "prosiform-markdown"
invocation:
  entry: "entry.md"
  picks: []
  budgets:
    files: 256
    …
    import-steps: 65536
    …
levels:
  - name: "judgement"
    model: "opus"
    declared: "entry.md"
    preset: "default"
sources:
  - path: "entry.md"
    sha256: "ad328463888e92d38d5e637065d49af66741945a7ef3cbaa89af6c9fd15047e7"
    use: "content"
  …
bundles:
  - file: "entry.bundle.md"
    sha256: "056fde00554fa49b801114ecebd6f3c6071334158a152960ed1a9ba83cb9203c"
    role: "entry"
    document: "entry.md"
    selected: []
    content:
      - source: "entry.md"
        lines: [10, 14]
        presets: ["default"]
      …
    briefs:
      - target: "worker.md"
        section: "given"
    dispatches:
      - target: "worker.md"
        source: "entry.md"
        title: ""
        level: "judgement"
        model: "opus"
        bundle: "worker.bundle.md"
  - file: "worker.bundle.md"
    role: "dispatched"
    level: "judgement"
    model: "opus"
    …
```

## The basics

- **`--ledger` asks for the ledger.**
  A run writes a [**ledger**](../glossary.md#the-act-and-the-artifact) only when its command line carries [`--ledger`](../../invocation.md#options).
- **The ledger and its digest join the run folder.**
  `ledger.yaml` is the record, and `ledger.yaml.sha256` its digest: the ledger's own SHA-256. Both are written in the swap [Bundles](bundles.md#publication) states, so the folder holds bundles, ledger and digest, or the run publishes nothing.
- **A ledger changes nothing else.**
  The bundles, the diagnostics and the exit status are the same with the option and without it.
- **`pf --verify FOLDER` checks a published set.**
  It holds one run folder to the ledger inside it, reports each differing path, and writes nothing.
- **A check run prints the ledger.**
  `-c --ledger` publishes nothing and writes to standard output the ledger the same command line without `-c` publishes, byte for byte.

## In depth

### What the ledger records

The build projects the ledger from its own records and writes YAML with double-quoted strings. The `schema` key is `1` for a run without structured contributions. One structured contribution makes the entire run's ledger schema `2`.

| Part | Records |
| --- | --- |
| The run | The build and its version, the entry and each `--pick` as written, every budget in force, and the level map with the source and preset declaring each capability level |
| Sources | Each source the run opened, with the SHA-256 of its raw bytes and its use. Bundled sources have `content`. Deferred declarations and imported settings files have `metadata`. |
| Bundles | Each bundle's SHA-256, source document and presets. The role is `entry` for the entry, `dispatched` for a bundle reached by any dispatch and `linked` for one reached only by same-agent bundle links. Dispatched bundles record their capability level and model when present. |
| Under each bundle | The source lines and presets it carries, each `subst` pair it uses, and rows for dispatches, deferrals, briefs and same-agent bundle links. A `follows` row records the target, source, title and generated bundle file. |

An effective capability level or substitution reached through an [import](../writing/presets.md#shared-settings) records the supplying source and preset. Its `imports` list names the presets along the chains that reached that declaration, and `also` holds further equal declarations.

`ledger.yaml.sha256` is the line `sha256sum` writes, so `sha256sum -c ledger.yaml.sha256` checks the ledger from the run folder. Standing beside the ledger, it reports a ledger changed by accident, and a caller guarding against deliberate change keeps the line somewhere else.

A ledger records the build alone. Outside it stand:

- **What a sub-agent ran on.**
  A ledger's model is the name the build published on a dispatch. The model, provider or effort a sub-agent ran on, delivery, and how well the work was done are the agent harness's evidence.
- **Warnings,** which stay on standard error.
- **Line numbers of ordinary settings.**
  The level and bundle summary rows name settings by their source and preset. Structured substitution declarations carry their own coordinates in the contribution rows.
- **Policy.**
  What a reader accepts of a ledger's facts is the reader's to decide.

A failing run writes no ledger and no digest. A ledger the run cannot project or write fails the run, and any earlier set stays where it stands.

### Structured contributions

Each bundle's `data` rows record the writer and reference site, written and effective files and pointer tokens, and placement. A row that uses a substitution records the winning pair and its declarations.

Files that supply values appear in `sources` as content. A substituted placeholder appears only in the request unless the run also captures it. The [review policy example](../../example/structured-keys/README.md#reading-the-ledger) shows both kinds of source identity.

### Verifying a published set

Verification reads in a fixed order, and each step must hold before the next begins:

1. The ledger's bytes are held to `ledger.yaml.sha256`, and a ledger failing here is reported and not read.
2. The ledger is read under the rules frontmatter is read by and held to the schema it declares. Verification supports schemas `1` and `2`.
3. Each source is opened from the working directory as a build opens one, and hashed. A path with parent segments is walked as the build walked it, and an absolute path or a symbolic link is refused as a build refuses it.
4. Each bundle is read from the folder as a regular file, and the folder's files are compared with the ledger's list in both directions.

Each differing path is a diagnostic of its own, naming the path from the working directory. An unchanged set exits `0` with both streams empty, and any finding exits `1`.

```mermaid
flowchart LR
  Digest["1. the digest<br/>the ledger's bytes held<br/>to ledger.yaml.sha256"] --> Ledger["2. the ledger<br/>read and held<br/>to its schema"]
  Ledger --> Sources["3. sources<br/>each opened<br/>and hashed"]
  Sources --> Bundles["4. bundles<br/>each read, and the folder's files<br/>compared with the ledger's list"]
  Bundles --> Report["the report<br/>one diagnostic for<br/>each differing path"]
```

*Figure 1. Verification Reads in Turn, Then Reports.*

Verification states nothing about who wrote the ledger: the caller trusts the set to be the one published.

## What is refused

| Situation | Code | What to change |
| --- | --- | --- |
| `--ledger` given twice, with no entry, or beside `-C`, `-v` or `-h` | `E_INVALID_USAGE` | Give `--ledger` once, with an entry. |
| `--verify` given twice, or beside an entry or any option but `-d` | `E_INVALID_USAGE` | Give `--verify FOLDER` alone, or with `-d`. |
| A folder holding no `ledger.yaml`, or a name that is no folder | `E_LEDGER_NOT_FOUND` | Name the run folder, or rebuild with `--ledger`. |
| A digest that is not the one line `sha256sum` writes for the ledger | `E_LEDGER_MISMATCH` | Rebuild with `--ledger`. |
| A ledger differing from its digest, or standing without one | `E_LEDGER_MISMATCH` | Rebuild with `--ledger`. |
| A ledger that does not parse, states another schema, departs from it, or names one bundle or source twice | `E_LEDGER_MISMATCH` | Rebuild with the build that verifies it. |
| A source whose bytes differ from the ledger's, or one the ledger names that is absent | `E_LEDGER_MISMATCH` | Rebuild, or restore the source. |
| A bundle whose bytes differ from the ledger's, or one the ledger names that is absent | `E_LEDGER_MISMATCH` | Rebuild. |
| A file in the folder the ledger does not name | `E_LEDGER_MISMATCH` | Rebuild. |
| An absolute source path | `E_SOURCE_OUTSIDE_ROOT` | Rebuild from the working directory. |
| A source reached through a symbolic link | `E_SOURCE_SYMLINK` | Put the source's file where the link stands. |
| A source that cannot be opened or read | `E_SOURCE_ACCESS` | Make the source readable. |
| A ledger the run cannot project or write | `E_PUBLICATION_FAILED` | Name an output folder the run can write. |

## Contract

Design rules: [Build ledger](../design.md#build-ledger), [What the ledger records](../design.md#what-the-ledger-records), [Outside the ledger](../design.md#outside-the-ledger) and [Verification](../design.md#verification). The [ledger schema](../../fixtures/ledger.schema.json) admits each field a ledger writes, and a test holds the [build-ledger example](../../example/build-ledger/README.md)'s ledger to the schema and to the files the run writes.

The fixtures are [a-requested-ledger-is-published-with-its-digest](../../fixtures/ledger/a-requested-ledger-is-published-with-its-digest),
[a-ledger-leaves-the-bundles-unchanged](../../fixtures/ledger/a-ledger-leaves-the-bundles-unchanged),
[a-failing-run-publishes-no-ledger](../../fixtures/ledger/a-failing-run-publishes-no-ledger),
[a-check-run-writes-the-ledger-to-standard-output](../../fixtures/ledger/a-check-run-writes-the-ledger-to-standard-output),
[a-requested-ledger-names-each-bundle-s-sources](../../fixtures/ledger/a-requested-ledger-names-each-bundle-s-sources),
[a-source-carrying-no-lines-is-metadata](../../fixtures/ledger/a-source-carrying-no-lines-is-metadata),
[links-from-two-sources-to-one-bundle-are-two-rows](../../fixtures/ledger/links-from-two-sources-to-one-bundle-are-two-rows),
[an-unchanged-set-verifies](../../fixtures/ledger/an-unchanged-set-verifies),
[a-changed-source-is-reported](../../fixtures/ledger/a-changed-source-is-reported),
[a-changed-bundle-is-reported](../../fixtures/ledger/a-changed-bundle-is-reported),
[a-missing-bundle-is-reported](../../fixtures/ledger/a-missing-bundle-is-reported),
[a-bundle-the-ledger-does-not-name-is-reported](../../fixtures/ledger/a-bundle-the-ledger-does-not-name-is-reported),
[a-changed-ledger-is-reported](../../fixtures/ledger/a-changed-ledger-is-reported),
[a-ledger-without-its-digest-is-reported](../../fixtures/ledger/a-ledger-without-its-digest-is-reported),
[a-ledger-this-build-cannot-read-is-refused](../../fixtures/ledger/a-ledger-this-build-cannot-read-is-refused),
and [a-set-without-a-ledger-is-refused](../../fixtures/ledger/a-set-without-a-ledger-is-refused).

## Next

[Diagnostics](diagnostics.md) states what a run reports when it refuses or warns.
