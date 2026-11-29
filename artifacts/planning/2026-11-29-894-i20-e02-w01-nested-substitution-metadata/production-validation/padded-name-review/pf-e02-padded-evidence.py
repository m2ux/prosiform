from pathlib import Path
import hashlib,json,shutil,subprocess
root=Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/w01-nested-substitution-metadata')
record=Path('/home/mike1/projects/dev/md-composer/.engineering/artifacts/planning/2026-11-29-894-i20-e02-w01-nested-substitution-metadata')
out=record/'production-validation/padded-name-review'
paths=subprocess.check_output(['git','ls-files'],cwd=root,text=True).splitlines()
actual={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths if (root/p).is_file()}
before=json.loads(Path('/tmp/pf-e02-padded-before.json').read_text())
assert actual==before,'Source changed during final checks'
prior=json.loads((record/'production-validation/ownership-final-source.json').read_text())['sha256']
delta={p:{'before':prior.get(p),'after':sha} for p,sha in actual.items() if prior.get(p)!=sha}
assert len(delta)==11 and len(actual)==5101
changed=subprocess.check_output(['git','diff','--name-only','dd5a4817683f3f639d5dd4d9943218b1a4ed0b6f','HEAD'],cwd=root,text=True).splitlines()
declared=set()
for name in ['w01.md','w02.md','w03.md']:
 declared.update(x.strip()[5:] for x in (record/name).read_text().splitlines()[0].removeprefix('**Component:** ').split(', ') if x.strip().startswith('main:'))
assert not set(changed)-declared,sorted(set(changed)-declared)
original=json.loads((record/'source-inventory.json').read_text())['before']
expected={p:sha for p,sha in original.items() if '/expected/' in p}
assert all(actual.get(p)==sha for p,sha in expected.items())
result={'head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip(),'files':len(actual),'all_source_hashes_unchanged_during_checks':True,'prior_full_inventory':'../ownership-final-source.json','delta_from_prior_inventory':delta,'prior_files_unchanged':len(actual)-len(delta),'changed_paths':changed,'all_changed_paths_declared':True,'original_expected_files_unchanged':len(expected),'make_check':'pf-e02-make-check-padded.log','eval_harness':'pf-e02-eval-harness-padded.log'}
(out/'final-source-bridge.json').write_text(json.dumps(result,indent=2)+'\n')
for name in ['pf-e02-make-check-padded.log','pf-e02-eval-harness-padded.log']:
 shutil.copyfile(Path('/tmp')/name,out/name)
shutil.copyfile(__file__,out/'pf-e02-padded-evidence.py')
print(json.dumps({k:v for k,v in result.items() if k not in ['changed_paths','delta_from_prior_inventory']}))
