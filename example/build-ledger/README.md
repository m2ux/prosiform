# Build Ledger

A run given `--ledger` publishes, beside its bundles, a record of what it read, selected and wrote. This example is one small dispatching run whose ledger a reader can hold its sources and bundles to.

[entry.md](entry.md) dispatches [Review the Change](worker.md) to a sub-agent. The worker states a level, `judgement`, which the entry's level map gives the model `opus`, and a brief, its Given section, which the entry's bundle carries around the dispatch line. The worker's bundle carries the [review rules](rules.md) it links.

From this repository's root:

```bash
cd example/build-ledger
pf --ledger -o out entry.md
pf -c --ledger entry.md
pf --ledger -o out '[Review](entry.md "trial")'
pf --verify out/entry.bundles
```

The first run writes `out/entry.bundles/` holding `entry.bundle.md`, `worker.bundle.md`, `ledger.yaml` and `ledger.yaml.sha256`. It warns that the `trial` preset governs nothing, as no reference selects it; the warning stays on standard error, and the ledger records none. The second run writes the same ledger to standard output and publishes nothing. The third selects `trial`, which maps `judgement` to `haiku`, and publishes `entry-trial.bundles/`. The fourth holds the first run's folder to its ledger: it writes nothing and exits `0` while the sources and bundles are the bytes the ledger records, and reports each path that differs once one is edited.

## What the Ledger States

[Invocation](../../invocation.md) states the option, and the design's [Build ledger](https://github.com/m2ux/prosiform/blob/dbdae309cebcc6b1d9ace53f1a9d24da3960ab0d/artifacts/planning/2026-10-17-prosiform-v1/design.md#build-ledger) section states every field; the [ledger schema](../../fixtures/ledger.schema.json) holds them. For the first run, the ledger states:

- **Sources:** `entry.md`, `worker.md` and `rules.md`, each with the SHA-256 of its bytes and the use `content`, since a bundle carries bytes of each.
- **Bundles:** `entry.bundle.md` with the role `entry`, and `worker.bundle.md` with the role `dispatched`, the level `judgement` and the model `opus`. Each `sha256` is the hash of the file published beside the ledger.
- **Content:** the entry's bundle carries lines of `entry.md` and the brief's line of `worker.md`; the worker's bundle carries lines of `worker.md` and of `rules.md`.
- **Links:** one `briefs` row naming the worker's `given` section, and one `dispatches` row from `entry.md` to `worker.md`, published with `opus` and naming `worker.bundle.md`.
- **Levels:** the level map, `judgement` to `opus`, declared by `entry.md` in its `default` preset.
- **The digest:** `ledger.yaml.sha256` is the ledger's SHA-256 in the line `sha256sum` writes, so `sha256sum -c ledger.yaml.sha256` checks it from the run folder.

The `trial` run's ledger names `haiku` wherever the first names `opus`. Its worker bundle is the same bytes, since the model is published on the entry's dispatch line, and its sources hash the same.

## What It Does Not State

The ledger is a projection of the build. It records the model name the build published, not the model, provider or effort a sub-agent ran on, and nothing of whether the work was delivered or done well: those are the agent harness's evidence. It holds no warning, no line a setting is written on, and no policy a reader applies to it. Whether the recorded facts are acceptable is the reader's judgement, made against the facts the ledger states.

## Executable Evidence

[test_example_build_ledger.py](../../src/tests/test_example_build_ledger.py) runs these commands through the build's command line over this folder, holds each written ledger to the schema and to the facts above, and checks that the bundles are the same bytes with `--ledger` and without it. The [ledger fixtures](../../fixtures/ledger/) hold substitutions, choices, deferrals and the publication boundary in the corpus.
