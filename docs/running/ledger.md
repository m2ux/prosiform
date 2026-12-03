# Ledger

The record a run can publish beside its bundles, and how a published set is checked against it.

## Why

A bundle set is read long after the run that wrote it, often by someone who did not run it. That reader needs to know which sources the set came from, and whether a source or a bundle has changed since. A ledger records what the run read, selected and wrote, so both can be held to it.

## Example

A small run shows it. `entry.md` dispatches `worker.md` to a sub-agent, and `worker.md` links `rules.md`. The sources are those of the [build-ledger example](../../example/build-ledger/README.md).

```text
$ pf --ledger -o out entry.md
$ ls out/entry.bundles
entry.bundle.md
ledger.yaml
ledger.yaml.sha256
worker.bundle.md
```

The run writes this `ledger.yaml`:

```yaml
schema: 1
build:
  tool: "pf"
  version: "0.39.0"
  profile: "prosiform-markdown"
invocation:
  entry: "entry.md"
  picks: []
  budgets:
    files: 256
    file-bytes: 1048576
    input-bytes: 16777216
    output-bytes: 262144
    targets: 4096
    links: 32768
    nesting: 64
    depth: 8
levels:
  - name: "judgement"
    model: "opus"
    declared: "entry.md"
    preset: "default"
sources:
  - path: "entry.md"
    sha256: "ad328463888e92d38d5e637065d49af66741945a7ef3cbaa89af6c9fd15047e7"
    use: "content"
  - path: "worker.md"
    sha256: "1990de11fe981f5931cbe3d17f3785fe67bc4445f4faecddeaa6920fb51ab286"
    use: "content"
  - path: "rules.md"
    sha256: "31e8581ea753d5fde7d969dae6315633790469c052e983ca40ee055a7623ae2b"
    use: "content"
bundles:
  - file: "entry.bundle.md"
    sha256: "1c771d0dafabf969918926a8d47f74911f92756f5ab032a3271df84e5dbaf7a1"
    role: "entry"
    document: "entry.md"
    selected: []
    content:
      - source: "entry.md"
        lines: [10, 14]
        presets: ["default"]
      - source: "worker.md"
        lines: [11, 11]
        presets: ["default"]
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
    sha256: "0cd27911d0b784ba1db57fe7850fca3cbf14f15e78e0464bdb7145b10ba39b2d"
    role: "dispatched"
    document: "worker.md"
    selected: []
    level: "judgement"
    model: "opus"
    content:
      - source: "worker.md"
        lines: [7, 15]
        presets: ["default"]
      - source: "rules.md"
        lines: [6, 7]
        presets: ["default"]
```

`pf --verify out/entry.bundles` then prints nothing and exits `0`, because every source and bundle is the bytes the ledger records.

## The basics

- **`--ledger` asks for the ledger.**
  A run writes a [**ledger**](../glossary.md#the-act-and-the-artifact) only when its command line carries [`--ledger`](../../invocation.md#options).
- **Two files join the run folder.**
  `ledger.yaml` is the record. `ledger.yaml.sha256` is its digest: the ledger's own SHA-256.
- **They are published with the bundles.**
  The run writes both files in the swap that publishes its bundles, as [Bundles](bundles.md#publication) states. The folder that stands holds the bundles, the ledger and the digest, or the run publishes nothing.
- **A ledger changes nothing else.**
  The bundles, the diagnostics and the exit status are the same with the option and without it.
- **`pf --verify FOLDER` checks a published set.**
  It holds one published run folder to the ledger inside it, reports each path that differs, and writes nothing.
- **A check run prints the ledger.**
  `-c --ledger` writes the ledger to standard output and publishes nothing.

## In depth

### What the ledger records

The ledger is projected from the run's own records, and no run reads one. It is YAML, with each string double-quoted. Its `schema` key numbers its schema `1`.

- **The run.**
  The ledger names the build and its version. It records the entry and each `--pick` as written, and every budget in force. It records the run's level map, with the document and preset declaring each capability level.
- **Sources.**
  Each source the run opened stands with the SHA-256 of its raw bytes and its use. The use is `content` where a bundle carries its bytes. It is `metadata` where the run read only its declaration, as it does a deferred target's.
- **Bundles.**
  Each bundle the run wrote stands with its SHA-256 and its role, `entry` or `dispatched`. The row names the document and presets it bundles, and a dispatched bundle's capability level and model.
- **Under each bundle.**
  The source lines it carries stand with the presets they were carried under. Each `subst` pair it used has a row. So has each dispatch and deferral it writes, and each dispatch carrying a brief.
- **The digest.**
  `ledger.yaml.sha256` is the line `sha256sum` writes, so `sha256sum -c ledger.yaml.sha256` checks the ledger from the run folder. The digest sits beside the ledger, so it reports a ledger changed by accident. A caller guarding against deliberate change keeps the line somewhere else.
- **Check mode.**
  The ledger `-c --ledger` writes to standard output is the one the same command line without `-c` publishes, byte for byte.

A ledger records the build alone, and four things stand outside it:

- **What a sub-agent ran on.**
  The model in a ledger is the name the build published on a dispatch. The model, provider or effort a sub-agent ran on is the agent harness's evidence. So are delivery, and whether the work was done well.
- **Warnings.**
  Warnings stay on standard error.
- **Line numbers of settings.**
  No row names the line a setting is declared on.
- **Policy.**
  A ledger states facts. What a reader accepts of them is the reader's to decide.

A run that fails writes no ledger and no digest. A ledger the run cannot project or write fails the run, and any earlier set stays where it stands.

### Verifying a published set

`pf --verify FOLDER` reads in a fixed order, and each step must hold before the next begins:

1. **The digest.**
   The ledger's bytes are held to `ledger.yaml.sha256` before the ledger is read. A ledger that differs from its digest, or stands without one, is reported and not read.
2. **The ledger.**
   The ledger is read under the rules frontmatter is read by, and held to schema `1`, before any source or bundle is opened. A ledger is refused when it does not parse, states another schema, departs from the schema, or names one bundle or source twice.
3. **Sources.**
   Each source is opened from the working directory as a build opens one, and its bytes are hashed. A path with parent segments is walked as the build walked it. An absolute path, or one reached through a symbolic link, is refused as a build refuses it.
4. **Bundles.**
   Each bundle is read from the folder as a regular file. The folder's files are compared with the ledger's list in both directions.

Each differing path is a diagnostic of its own, naming the path from the working directory. An unchanged set exits `0` with both streams empty, and any finding exits `1`.

```mermaid
flowchart LR
  Digest["1. the digest<br/>the ledger's bytes held<br/>to ledger.yaml.sha256"] --> Ledger["2. the ledger<br/>read and held<br/>to schema 1"]
  Ledger --> Sources["3. sources<br/>each opened<br/>and hashed"]
  Sources --> Bundles["4. bundles<br/>each read, and the folder's files<br/>compared with the ledger's list"]
  Bundles --> Report["the report<br/>one diagnostic for<br/>each differing path"]
```

*Figure 1. Verification Reads the Digest, the Ledger, the Sources and the Bundles in Turn, Then Reports.*

The run below verifies the example's set after one line is added to `rules.md` and a file `notes.md` is written into the run folder:

```text
$ pf --verify out/entry.bundles
E_LEDGER_MISMATCH: the source 'rules.md' differs from the bytes the ledger records: recorded 31e8581ea753d5fde7d969dae6315633790469c052e983ca40ee055a7623ae2b, found 88c4286be403b86425ed82673e64fa8b6110a44dfa9242dcabcc83c6b29a39f0
  source: rules.md
  remedy: rebuild the bundle set, or restore the source the ledger records
E_LEDGER_MISMATCH: the file 'notes.md' is in the folder and the ledger records no bundle of that name
  source: out/entry.bundles/notes.md
  remedy: rebuild the bundle set
```

Verification reads a set the caller trusts to be the one published. It states nothing about who wrote the ledger.

## What is refused

The first two rows refuse a command line, and the last refuses a run that asks for a ledger. The others are findings of `pf --verify FOLDER`.

| Situation | Code | What to change |
| --- | --- | --- |
| `--ledger` given twice, with no entry, or beside `-C`, `-v` or `-h` | `E_INVALID_USAGE` | Give `--ledger` once, on a command line that bundles an entry. |
| `--verify` given twice, or beside an entry or any option but `-d` | `E_INVALID_USAGE` | Give `--verify FOLDER` alone, or with `-d`. |
| A folder holding no `ledger.yaml`, or a name that is no folder | `E_LEDGER_NOT_FOUND` | Name the run folder itself, or rebuild the set with `--ledger`. |
| A digest that is not the one line `sha256sum` writes for the ledger | `E_LEDGER_MISMATCH` | Rebuild the set with `--ledger`. |
| A ledger differing from its digest, or standing without one | `E_LEDGER_MISMATCH` | Rebuild the set with `--ledger`. |
| A ledger that does not parse, states another schema, departs from it, or names one bundle or source twice | `E_LEDGER_MISMATCH` | Rebuild the set with the build that verifies it. |
| A source whose bytes differ from the ledger's, or one the ledger names that is absent | `E_LEDGER_MISMATCH` | Rebuild the set, or restore the source the ledger records. |
| A bundle whose bytes differ from the ledger's, or one the ledger names that is absent | `E_LEDGER_MISMATCH` | Rebuild the set. |
| A file in the folder the ledger does not name | `E_LEDGER_MISMATCH` | Rebuild the set. |
| An absolute source path | `E_SOURCE_OUTSIDE_ROOT` | Rebuild the set, so the ledger names each source from the working directory. |
| A source reached through a symbolic link | `E_SOURCE_SYMLINK` | Put the source's file where the link stands. |
| A source that cannot be opened or read | `E_SOURCE_ACCESS` | Make the source readable from the working directory. |
| A ledger the run cannot project or write | `E_PUBLICATION_FAILED` | Name an output folder the run can write. |

## Contract

The design states these rules in four sections:

- [Build ledger](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#build-ledger): publication, the digest, check mode, the notation and the order of every list.
- [What the ledger records](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#what-the-ledger-records): every field.
- [Outside the ledger](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#outside-the-ledger): what a ledger does not record.
- [Verification](https://github.com/m2ux/prosiform/blob/d7e89248c882b6b424ad742063d0ae3e183cc3cc/artifacts/planning/2026-10-17-prosiform-v1/design.md#verification): what `--verify` reads and reports.

The [ledger schema](../../fixtures/ledger.schema.json) admits each field a ledger writes. These hold a build to the rules:

- **The example.**
  The [build-ledger example](../../example/build-ledger/README.md) is a small dispatching run. A test holds its ledger to the schema and to the files the run writes.
- **Publication.**
  [a-requested-ledger-is-published-with-its-digest](../../fixtures/ledger/a-requested-ledger-is-published-with-its-digest), [a-ledger-leaves-the-bundles-unchanged](../../fixtures/ledger/a-ledger-leaves-the-bundles-unchanged), [a-failing-run-publishes-no-ledger](../../fixtures/ledger/a-failing-run-publishes-no-ledger) and [a-check-run-writes-the-ledger-to-standard-output](../../fixtures/ledger/a-check-run-writes-the-ledger-to-standard-output).
- **What is recorded.**
  [a-requested-ledger-names-each-bundle-s-sources](../../fixtures/ledger/a-requested-ledger-names-each-bundle-s-sources), [a-source-carrying-no-lines-is-metadata](../../fixtures/ledger/a-source-carrying-no-lines-is-metadata) and [links-from-two-sources-to-one-bundle-are-two-rows](../../fixtures/ledger/links-from-two-sources-to-one-bundle-are-two-rows).
- **Verification.**
  [an-unchanged-set-verifies](../../fixtures/ledger/an-unchanged-set-verifies), [a-changed-source-is-reported](../../fixtures/ledger/a-changed-source-is-reported), [a-changed-bundle-is-reported](../../fixtures/ledger/a-changed-bundle-is-reported), [a-missing-bundle-is-reported](../../fixtures/ledger/a-missing-bundle-is-reported), [a-bundle-the-ledger-does-not-name-is-reported](../../fixtures/ledger/a-bundle-the-ledger-does-not-name-is-reported), [a-changed-ledger-is-reported](../../fixtures/ledger/a-changed-ledger-is-reported), [a-ledger-without-its-digest-is-reported](../../fixtures/ledger/a-ledger-without-its-digest-is-reported), [a-ledger-this-build-cannot-read-is-refused](../../fixtures/ledger/a-ledger-this-build-cannot-read-is-refused) and [a-set-without-a-ledger-is-refused](../../fixtures/ledger/a-set-without-a-ledger-is-refused).

## Next

[Diagnostics](diagnostics.md) states what a run reports when it refuses or warns.
