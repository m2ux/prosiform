from pathlib import Path
import hashlib,json,os,shutil,subprocess
ROOT=Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/w01-nested-substitution-metadata')
ENG=Path('/home/mike1/projects/dev/md-composer/.engineering')
RECORD=ENG/'artifacts/planning/2026-11-29-894-i20-e02-w01-nested-substitution-metadata'
OUT=RECORD/'resume-independent-controls'
declared=json.loads((OUT/'declared-controls.json').read_text())
names=[case[0] for case in declared['cases']]+['run-substitution-refusals/conflicting-profiles','run-substitution-refusals/equal-pairs-with-conflicting-profile-choices','run-substitution-refusals/same-layer-conflict-without-alternatives']
command=[str(ROOT/'src/.venv/bin/python'),'checks/corpus.py',*names]
environment=dict(os.environ,PYTHONPATH=str(ROOT/'src'),PROSIFORM_BUILD=str(ROOT/'src/.venv/bin/pf'),PROSIFORM_CORPUS_WORKERS='4')
result=subprocess.run(command,cwd=ROOT,env=environment,text=True,capture_output=True)
(OUT/'source-controls.log').write_text(result.stdout+result.stderr)
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
sources={str(p.relative_to(ROOT)):digest(p) for name in names for p in (ROOT/'fixtures'/name).rglob('*') if p.is_file()}
(OUT/'source-controls.json').write_text(json.dumps({'check_id':'canonical-shape-source-controls-and-cardinality-order','arguments':command,'exit':result.returncode,'compiler_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'compiler_modules':{name:digest(ROOT/'src/prosiform'/name) for name in ['metadata.py','cli.py','closure.py']},'sources_and_expected_bundles':sources,'pending':'profile-validity semantics; no governing contract admission'},indent=2)+'\n')
historical=ENG/'artifacts/planning/2026-11-29-894-i20-e02-w00-scope-specimens-and-contract/historical-hashes.json'
baseline=json.loads(historical.read_text())
specimens=ENG/'artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/specimens'
historical_actual={name:digest(specimens/name) for name in baseline}
held=json.loads((RECORD/'fit-checkpoint/candidate-inventory.json').read_text())['sha256']
deltas={name:{'held':sha,'current':digest(ROOT/name)} for name,sha in held.items() if (ROOT/name).is_file() and digest(ROOT/name)!=sha}
assert set(deltas)=={'src/prosiform/cli.py','src/tests/test_metadata.py'},deltas
assert historical_actual==baseline
(OUT/'source-preservation.json').write_text(json.dumps({'check_id':'held-source-hash-preservation','historical_specimens_equal':True,'historical_files':len(baseline),'held_files':len(held),'intentional_held_file_deltas':deltas,'other_held_files_equal':True,'full_historical_inventory':str(historical.relative_to(ENG))},indent=2)+'\n')
for name in ['pf-e02-resume-controls.py','pf-e02-order-fixtures.py','pf-e02-resume-check.py']:
    shutil.copyfile(Path('/tmp')/name,OUT/name)
print(result.stdout+result.stderr)
raise SystemExit(result.returncode)
