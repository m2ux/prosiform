from pathlib import Path
import hashlib,json,os,shutil,subprocess
root=Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/w01-nested-substitution-metadata')
out=Path('/home/mike1/projects/dev/md-composer/.engineering/artifacts/planning/2026-11-29-894-i20-e02-w01-nested-substitution-metadata/production-validation/padded-name-review')
observations=[]
for trial in [False,True]:
 name='padded-stub-name' if trial else 'padded-configuration-name'
 fixture=root/'fixtures/run-substitution-scope'/name
 source=fixture/'source';source.mkdir(parents=True,exist_ok=True)
 text=(out/'original-observation/entry.md').read_text()
 if trial:text=text.replace('  " fixture ":','  " fixture ":\n    stub: Public recorded settings')
 (source/'entry.md').write_text(text)
 for filename in ['fixture.md','settings.md']:shutil.copyfile(out/'original-observation'/filename,source/filename)
 command=[str(root/'src/.venv/bin/pf'),'-d','json','[Entry](entry.md "fixture")']
 result=subprocess.run(command,cwd=source,env=dict(os.environ,PYTHONPATH=str(root/'src')),text=True,capture_output=True)
 diagnostics=[json.loads(line) for line in result.stderr.splitlines() if line]
 bundles=list(source.rglob('*.bundle.md'))
 assert result.returncode==0 and len(bundles)==1,(result.returncode,result.stderr,bundles)
 bundle=bundles[0];assert bundle.name=='entry.bundle.md' and 'PRODUCTION' in bundle.read_text() and 'FIXTURE' not in bundle.read_text()
 assert [x['code'] for x in diagnostics]==([] if trial else ['W_PRESET_UNUSED']),diagnostics
 expected=fixture/'expected';expected.mkdir(exist_ok=True);shutil.copyfile(bundle,expected/bundle.name)
 manifest='description = "An unmatched preset name leaves the authored setting in force."\n\nclauses = ["Conversion metadata — subst holds colon pairs", "Presets — Stubs", "Link classification and resource handling — The substitution mapping"]\n\n[invocation]\ncwd = "source"\narguments = '+json.dumps(['[Entry](entry.md "fixture")'])+'\n\n[expected]\nexit_status = 0\nbundles = ["expected/entry.bundle.md"]\n'
 if trial:manifest+='diagnostics = []\n'
 if not trial:manifest+='\n[[expected.diagnostics]]\nseverity = "warning"\ncode = "W_PRESET_UNUSED"\n'
 (fixture/'manifest.toml').write_text(manifest)
 observations.append({'id':'run-substitution-scope/'+name,'command':command,'exit':result.returncode,'diagnostics':diagnostics,'bundle':bundle.name,'bundle_sha256':hashlib.sha256(bundle.read_bytes()).hexdigest(),'contains_production':True,'contains_fixture':False,'cli_sha256':hashlib.sha256((root/'src/prosiform/cli.py').read_bytes()).hexdigest()})
 for directory in source.glob('*.bundles'):shutil.rmtree(directory)
(out/'fixed-observations.json').write_text(json.dumps(observations,indent=2)+'\n')
print(json.dumps(observations,indent=2))
