# Preset Imports

A preset can import settings from a shared YAML file. The entry names its level map exactly, and the worker selects a preset by wildcard and reaches a substitution pair in a second file. The [inline form](inline/) writes both settings in the documents that use them. Both forms produce byte-identical Markdown bundles.

## The Sources

- [entry.md](entry.md) selects `models` in [settings.yaml](settings.yaml) to map `judgement` to `opus`, then dispatches [Review the Change](worker.md).
- [worker.md](worker.md) states `level: judgement` and selects `review-policy` in [settings.yaml](settings.yaml) with `presets: ['review-*']`.
- [settings.yaml](settings.yaml) imports `strict` from [policy.yaml](policy.yaml), relative to its own folder. The pair in `policy.yaml` routes the worker's link from [rules.md](rules.md) to [strict-rules.md](strict-rules.md).
- [inline/entry.md](inline/entry.md) and [inline/worker.md](inline/worker.md) put the same settings in the receiving presets. The inline worker writes `../rules.md: strict-rules.md` because its pair has a different declaring folder.

## Running It

From this repository's root:

```bash
cd example/preset-imports
pf --ledger -o out entry.md
pf --presets worker.md
pf --verify out/entry.bundles
cd inline
pf -o ../out-inline entry.md
```

The first run writes `out/entry.bundles/` holding `entry.bundle.md`, `worker.bundle.md`, `ledger.yaml` and `ledger.yaml.sha256`, and warns of nothing. Its entry bundle publishes the dispatch as `[⇉ Review the Change](worker.bundle.md) on opus`, and its worker bundle carries the subject and the strict rules, the review rules' link pointing at `#strict-review-rules`.

The listing returns `{}` because the worker declares only `default`, which applies implicitly. Verification checks the recorded sources and bundles.

The inline run writes `out-inline/entry.bundles/` holding the same two Markdown files byte for byte.

## What the Ledger States

The [build ledger](../../docs/design.md#build-ledger) traces each imported setting to its declaration.

- **Levels.** The `judgement` row names `opus`, `declared: settings.yaml` and `preset: models`. Its `imports` list names the entry's `default`.
- **Substitutions.** The worker's row names `rules.md` and `strict-rules.md` with `kind: routing`, `scope: document`, `declared: policy.yaml` and `preset: strict`. Its `imports` list names the worker's `default` and `review-policy` in `settings.yaml`.
- **Sources.** The ledger records hashes and `use: metadata` for both YAML files. The entry, the worker, the [subject](subject.md) and the strict rules have `use: content`.

## Refusals

| Situation | Code | What to change |
| --- | --- | --- |
| The worker selects `'lenient-*'`, which matches no preset in `settings.yaml` | `E_TARGET_NOT_FOUND` | Choose a selector that matches a declaration. |
| The `strict` preset in `policy.yaml` declares `level: judgement` | `E_INVALID_CONVERSION_METADATA` | Put the level in the worker's preset. |

## Executable Evidence

[The example test](../../src/tests/test_example_preset_imports.py) runs these commands on a copy, compares the two bundles and checks the ledger against its schema. It also verifies the published set, edits the nested YAML file and checks both refusals. [Shared settings](../../docs/writing/presets.md#shared-settings) gives the authoring rules.
