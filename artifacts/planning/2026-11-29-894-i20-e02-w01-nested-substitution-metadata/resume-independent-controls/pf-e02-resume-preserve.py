from pathlib import Path
import hashlib,json,shutil,subprocess
ROOT=Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/w01-nested-substitution-metadata')
ENG=Path('/home/mike1/projects/dev/md-composer/.engineering')
RECORD=ENG/'artifacts/planning/2026-11-29-894-i20-e02-w01-nested-substitution-metadata'
OUT=RECORD/'resume-independent-controls'
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
historical=ENG/'artifacts/planning/2026-11-29-894-i20-e02-w00-scope-specimens-and-contract/historical-hashes.json'
baseline=json.loads(historical.read_text())
specimens=ENG/'artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/specimens'
actual={name:digest(specimens/name) for name in baseline}
historical_deltas={name:{'recorded':sha,'current':actual[name]} for name,sha in baseline.items() if sha!=actual[name]}
assert set(historical_deltas)=={'README.md'},historical_deltas
readme_path=str((specimens/'README.md').relative_to(ENG))
resume_readme=subprocess.check_output(['git','show','d2658a3eed02f34500659140fa8d9720b297f231:'+readme_path],cwd=ENG)
assert hashlib.sha256(resume_readme).hexdigest()==actual['README.md']
held=json.loads((RECORD/'fit-checkpoint/candidate-inventory.json').read_text())['sha256']
held_deltas={name:{'held':sha,'current':digest(ROOT/name)} for name,sha in held.items() if (ROOT/name).is_file() and digest(ROOT/name)!=sha}
assert set(held_deltas)=={'src/prosiform/cli.py','src/tests/test_metadata.py'},held_deltas
(OUT/'source-preservation.json').write_text(json.dumps({'check_id':'held-source-hash-preservation','frozen_historical_source_result_files_equal':True,'frozen_historical_source_result_files':len(baseline)-1,'preexisting_index_delta':historical_deltas,'index_resume_start_bytes_equal':True,'index_last_modified_commit':subprocess.check_output(['git','log','-1','--format=%H','--',readme_path],cwd=ENG,text=True).strip(),'held_files':len(held),'intentional_held_file_deltas':held_deltas,'other_held_files_equal':True,'full_historical_inventory':str(historical.relative_to(ENG))},indent=2)+'\n')
(OUT/'preservation-method-failure.json').write_text(json.dumps({'method':'pf-e02-resume-check.py','exit':1,'assertion':'historical_actual == baseline','reason':'The W00 hash inventory includes its active README index before W00 updated that index. Only README.md differs; every historical source/result byte matches. The index also matches the resume-start engineering revision.','observed_deltas':historical_deltas},indent=2)+'\n')
changed=subprocess.check_output(['git','diff','--name-only'],cwd=ROOT,text=True).splitlines()
untracked=subprocess.check_output(['git','ls-files','--others','--exclude-standard'],cwd=ROOT,text=True).splitlines()
for name in untracked:
    p=ROOT/name
    if p.is_file():
        target=OUT/'candidate-untracked'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target)
(OUT/'candidate-inventory.json').write_text(json.dumps({'head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'changed_tracked':changed,'untracked':untracked,'sha256':{name:digest(ROOT/name) for name in changed+untracked if (ROOT/name).is_file()},'worktree':str(ROOT),'state':'Independent controls pass; profile-validity decision and joined-unit acceptance remain pending.'},indent=2)+'\n')
for name in ['pf-e02-resume-metadata-1.log','pf-e02-resume-focused-1.log','pf-e02-resume-owner-lint.log','pf-e02-resume-collected.log','pf-e02-resume-candidate.patch','pf-e02-resume-controls.py','pf-e02-order-fixtures.py','pf-e02-resume-check.py','pf-e02-resume-preserve.py']:
    shutil.copyfile(Path('/tmp')/name,OUT/name)
print(json.dumps({'frozen_historical_files_equal':len(baseline)-1,'preexisting_index_delta':list(historical_deltas),'changed_tracked':len(changed),'untracked':len(untracked)}))
