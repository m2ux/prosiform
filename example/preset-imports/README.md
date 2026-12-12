# Preset Imports

The entry imports a model map from YAML. The dispatched worker imports a brief and a substitution pair through a wildcard and a nested import. The [inline form](inline/) writes the same fields in Markdown and produces byte-identical Markdown bundles.

## The Sources

- [entry.md](entry.md) selects `models` in [settings.yaml](settings.yaml) to map `judgement` to `opus`, then dispatches [Review the Change](worker.md).
- [worker.md](worker.md) states `level: judgement` and selects `review-policy` in [settings.yaml](settings.yaml) with `use: [{settings.yaml: ['review-*']}]`.
- [settings.yaml](settings.yaml) imports `strict` from [policy.yaml](policy.yaml), relative to its own folder. The nested preset lifts the worker's `#given` brief into the entry bundle and routes the worker's link from [rules.md](rules.md) to [strict-rules.md](strict-rules.md).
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

The first run writes `out/entry.bundles/` with both Markdown bundles, `ledger.yaml` and `ledger.yaml.sha256`. The entry bundle lifts the worker's brief into the section linked from the entry and places `[⇉ Review the Change](worker.bundle.md) on opus` after the brief text. The worker bundle's review rules link points at `#strict-review-rules`.

The listing returns `{}` because the worker declares only `default`, which applies implicitly. Verification checks the recorded sources and bundles.

The inline run writes `out-inline/entry.bundles/` holding the same two Markdown files byte for byte.

## What the Ledger States

The [build ledger](../../docs/design.md#build-ledger) traces each imported setting to its declaration.

- **Levels.** The `judgement` row names `opus`, `declared: settings.yaml` and `preset: models`. Its `imports` list names the entry's `default`.
- **Briefs.** The entry bundle records `target: worker.md` and `section: given`.
- **Substitutions.** The worker's row names `rules.md` and `strict-rules.md` with `kind: routing`, `scope: document`, `declared: policy.yaml` and `preset: strict`. Its `imports` list names the worker's `default` and `review-policy` in `settings.yaml`.
- **Sources.** The ledger records hashes and `use: metadata` for both YAML files. The entry, the worker, the [subject](subject.md) and the strict rules have `use: content`.

## Refusals

| Situation | Code | What to change |
| --- | --- | --- |
| The worker selects `'lenient-*'`, which matches no preset in `settings.yaml` | `E_TARGET_NOT_FOUND` | Choose a selector that matches a declaration. |
| The `strict` preset in `policy.yaml` declares `level: drafting` while the worker declares `level: judgement` | `E_INVALID_USAGE` | Give both declarations the same capability level. The diagnostic identifies both files. |

## Executable Evidence

[The example test](../../src/tests/test_example_preset_imports.py) runs these commands on a copy, compares the two bundles and checks the ledger against its schema. It verifies the set, edits the nested YAML file and tests the refusal diagnostics. [Shared settings](../../docs/writing/presets.md#shared-settings) gives the authoring rules.
