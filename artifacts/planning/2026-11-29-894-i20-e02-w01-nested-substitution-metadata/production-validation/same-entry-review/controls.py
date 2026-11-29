from pathlib import Path
import hashlib,json,os,shutil,subprocess,sys
ROOT=Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/w01-nested-substitution-metadata')
ENG=Path('/home/mike1/projects/dev/md-composer/.engineering')
RECORD=ENG/'artifacts/planning/2026-11-29-894-i20-e02-w01-nested-substitution-metadata'
OUT=RECORD/'production-validation/same-entry-review'
ORIGINAL=Path('/tmp/pf-e02-same-entry-wrfsun6t')
KINDS={'same-source-dispatch-configuration':(2,'E_INVALID_USAGE'),'same-source-cached-configuration':(2,'E_INVALID_USAGE'),'same-source-dispatch-stub':(1,'E_STUB_OFF_ENTRY'),'same-source-document-child':(0,'W_DISPATCH_SELF')}

def register():
 OUT.mkdir(parents=True,exist_ok=True)
 shutil.copyfile('/tmp/pf-e02-review-same-entry.py',OUT/'original-method.py')
 shutil.copytree(ORIGINAL,OUT/'original-observation',dirs_exist_ok=True)
 paths=[]
 for name,(status,code) in KINDS.items():
  if label=='before-ordinary' and not name.endswith('cached-configuration'):continue
  base='fixtures/'+('run-substitution-refusals/' if status else 'run-substitution-scope/')+name+'/'
  paths.extend([base+'manifest.toml',*[base+'source/'+p for p in ['entry.md','fixture.md','production.md']]])
  if not status:paths.extend(base+'expected/'+p for p in ['entry__root-fixture.bundle.md','entry__child-draft.bundle.md'])
 for p in [RECORD/'w03.md',ENG/'artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/e02/w03.md']:
  s=p.read_text();line=s.splitlines()[0];p.write_text(s.replace(line,line+', '+', '.join('main:'+name for name in paths),1))
 (OUT/'declared-controls.json').write_text(json.dumps({'paths':paths,'observed_bug':'A same-source child could claim another run profile while consuming the original map.','cases':KINDS,'original_compiler_cli_sha256':'c3a0013cd39e9cbdffa22f032ec63ceb7145b438387642e30728e1a82804e540'},indent=2)+'\n')
 print(len(paths))

def run(label):
 results=[]
 for name,(status,code) in KINDS.items():
  base=ROOT/'fixtures'/('run-substitution-refusals' if status else 'run-substitution-scope')/name
  source=base/'source';source.mkdir(parents=True,exist_ok=True)
  text=(ORIGINAL/'entry.md').read_text()
  if name.endswith('cached-configuration'):
   text='\n'.join(line for line in text.replace('Dispatch [⇉ Child]','Read [Child]').splitlines() if '    choice:' not in line)+'\n'
  if name.endswith('dispatch-stub'):
   text=text.replace('  production:\n    choice: {group: profile, states: Production configuration}', '  recorded:\n    stub: Public recorded configuration').replace('"production"','"recorded"')
  if name.endswith('document-child'):
   text=text.replace('---\n# Entry','  draft:\n    subst: {pairs: [{settings.md: production.md}]}\n---\n# Entry').replace('"production"','"draft"')
  (source/'entry.md').write_text(text)
  for file in ['fixture.md','production.md']:shutil.copyfile(ORIGINAL/file,source/file)
  args=['[Root](entry.md#root "fixture")']
  completed=subprocess.run([str(ROOT/'src/.venv/bin/pf'),'-d','json',*args],cwd=source,env=dict(os.environ,PYTHONPATH=str(ROOT/'src')),text=True,capture_output=True)
  diagnostics=[json.loads(line) for line in completed.stderr.splitlines() if line]
  bundles=sorted(source.rglob('*.bundle.md'))
  observation={'id':str(base.relative_to(ROOT/'fixtures')),'arguments':args,'expected_exit':status,'expected_code':code,'exit':completed.returncode,'diagnostics':diagnostics,'bundles':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in bundles},'compiler_cli_sha256':hashlib.sha256((ROOT/'src/prosiform/cli.py').read_bytes()).hexdigest()}
  results.append(observation)
  if label=='after':
   assert completed.returncode==status,(name,observation)
   assert [one['code'] for one in diagnostics]==[code],observation
   if status:
    assert not bundles
    assert diagnostics[0]['location']['file']=='entry.md'
    assert any(one['file']=='entry.md' and one['line']!=diagnostics[0]['location']['line'] for one in diagnostics[0]['related'])
   else:
    assert len(bundles)==2
    child=next(p for p in bundles if '__child-' in p.name)
    assert '810001' in child.read_text() and '820002' not in child.read_text()
   expected=base/'expected';expected.mkdir(exist_ok=True)
   for p in bundles:shutil.copyfile(p,expected/p.name)
   manifest='description = '+json.dumps('A same-source child uses document-local settings under the captured map.' if not status else 'A later same-source reference cannot activate run configuration or trial material.')+'\n\nclauses = ["Presets — Stubs", "Link classification and resource handling — The substitution mapping"]\n\n[invocation]\ncwd = "source"\narguments = '+json.dumps(args)+'\n\n[expected]\nexit_status = '+str(status)+'\n'
   if bundles:manifest+='bundles = '+json.dumps(['expected/'+p.name for p in bundles])+'\n'
   manifest+='\n[[expected.diagnostics]]\nseverity = '+json.dumps('warning' if not status else 'error')+'\ncode = '+json.dumps(code)+'\n'
   (base/'manifest.toml').write_text(manifest)
  emitted=OUT/label/name;emitted.mkdir(parents=True,exist_ok=True)
  for p in bundles:shutil.copyfile(p,emitted/p.name)
  for p in source.glob('*.bundles'):shutil.rmtree(p)
 (OUT/(label+'.json')).write_text(json.dumps(results,indent=2)+'\n')
 print(json.dumps([{k:one[k] for k in ['id','exit','expected_exit']} for one in results]))

if sys.argv[1]=='register':register()
else:run(sys.argv[1])
