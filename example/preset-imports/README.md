# Preset Imports

A preset can import settings from a shared YAML file. In this example, the entry imports its level map and the worker imports its substitution pair. The [inline form](inline/) writes both settings in the documents that use them. Both forms produce byte-identical Markdown bundles.

## The Sources

- [settings.yaml](settings.yaml) maps each preset name to its settings. `models` maps the level `judgement` to `opus`, and `strict` pairs `rules.md` with `strict-rules.md`.
- [entry.md](entry.md) imports `models` into its `default` preset and dispatches [Review the Change](worker.md). The run's level map is the entry's, so the import reaches the run because the entry makes it.
- [worker.md](worker.md) states its own `level` and imports `strict`. Its link to the [review rules](rules.md) stays authored; the imported pair routes it to the [strict rules](strict-rules.md). The pair's key resolves from the folder of `settings.yaml`, which declares it, so it names this folder's `rules.md` wherever an importer sits.
- [inline/entry.md](inline/entry.md) and [inline/worker.md](inline/worker.md) state the same settings in place. The inline worker writes its pair as `../rules.md: strict-rules.md`, since a key resolves from the folder of the document declaring it and a substitute from the key's folder.
- [subject.md](subject.md) and [strict-rules.md](strict-rules.md) are the plain documents both runs bundle. [rules.md](rules.md) is the document the worker's link names; the pair routes that link before the run reads it.

The worker keeps every role: its `level`, its rule link and the text a reader holds it to are its own. `strict` could state no `level`, `group`, `choice`, `stub`, `brief` or `subst` scope, since those belong to the receiving preset.

## Running It

From this repository's root:

```bash
cd example/preset-imports
pf --ledger -o out entry.md
pf --presets worker.md
cd inline
pf -o ../out-inline entry.md
```

The first run writes `out/entry.bundles/` holding `entry.bundle.md`, `worker.bundle.md`, `ledger.yaml` and `ledger.yaml.sha256`, and warns of nothing. Its entry bundle publishes the dispatch as `[⇉ Review the Change](worker.bundle.md) on opus`, and its worker bundle carries the subject and the strict rules, the review rules' link pointing at `#strict-review-rules`.

The listing prints the worker's `default` with its level, the line `import  settings.yaml strict`, its scope `subst  document` and the pair `rules.md -> strict-rules.md` followed by `settings.yaml strict`, the file and preset declaring it. It writes nothing.

The third run, from `inline/`, writes `out-inline/entry.bundles/` holding the same two bundles, and its `entry.bundle.md` and `worker.bundle.md` are the bytes of the first run's.

## What the Ledger States

The first run's ledger traces each imported setting to its declaration, as the design's [Build ledger](https://github.com/m2ux/prosiform/blob/33882c7398df346ebd60f437beb24adf04fca6c7/artifacts/planning/2026-10-17-prosiform-v1/design.md#build-ledger) section states:

- **Levels:** one row, `judgement` to `opus`, `declared: settings.yaml` and `preset: models`, with `imports` naming `entry.md` and its `default`.
- **Substitutions:** the worker bundle's one row, key `rules.md` and substitute `strict-rules.md`, `kind: routing` and `scope: document`, `declared: settings.yaml` and `preset: strict`, with `imports` naming `worker.md` and its `default`.
- **Sources:** `entry.md`, `worker.md`, `subject.md` and `strict-rules.md` with the use `content`, and `settings.yaml` with the use `metadata`, since the run read it for its presets. `rules.md` is absent: the pair routed its one link before the run read it.

## Refusals

A run checks each import before publishing.

- A path with any suffix other than `.yaml`, or a settings file declaring the reserved preset `default`, fails with `E_INVALID_CONVERSION_METADATA` at the import entry.
- Naming a preset `settings.yaml` does not declare, as `preset: lenient` in `worker.md`, fails with `E_TARGET_NOT_FOUND` at the import entry, the message naming `models` and `strict`.
- A target stating a role, as `level: judgement` added to `strict`, fails with `E_INVALID_CONVERSION_METADATA` at the import entry, naming `strict.level`.

## Executable Evidence

[test_example_preset_imports.py](../../src/tests/test_example_preset_imports.py) runs these commands through the build's command line over a copy of this folder, compares every bundle the imported and inline runs write, holds the ledger to the schema and to the facts above, and edits the copy to reach each refusal. [Shared settings](../../docs/writing/presets.md#shared-settings) describes the import grammar and how imported settings take effect.
