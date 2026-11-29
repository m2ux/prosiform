from pathlib import Path
import ast,hashlib,json,shutil,subprocess
root=Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/w01-nested-substitution-metadata')
record=Path('/home/mike1/projects/dev/md-composer/.engineering/artifacts/planning/2026-11-29-894-i20-e02-w01-nested-substitution-metadata')
out=record/'production-validation'
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
paths=subprocess.check_output(['git','ls-files'],cwd=root,text=True).splitlines()
actual={p:digest(root/p) for p in paths if (root/p).is_file()}
before=json.loads(Path('/tmp/pf-e02-ownership-before.json').read_text())
deltas={p:{'checked':sha,'published':actual.get(p)} for p,sha in before.items() if actual.get(p)!=sha}
assert set(deltas)=={'src/prosiform/closure.py'},deltas
text=(root/'src/prosiform/closure.py').read_text()
checked=text.replace("the original entry context's run names select", "original entry context's run names select")
assert hashlib.sha256(checked.encode()).hexdigest()==before['src/prosiform/closure.py']
def executable(text):
 tree=ast.parse(text)
 for node in ast.walk(tree):
  if isinstance(node,(ast.Module,ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and node.body and isinstance(node.body[0],ast.Expr) and isinstance(node.body[0].value,ast.Constant) and isinstance(node.body[0].value.value,str):node.body.pop(0)
 return ast.dump(tree,include_attributes=False)
assert executable(text)==executable(checked)
original=json.loads((record/'source-inventory.json').read_text())['before']
expected={p:sha for p,sha in original.items() if '/expected/' in p}
assert all(actual.get(p)==sha for p,sha in expected.items())
changed=subprocess.check_output(['git','diff','--name-only','dd5a4817683f3f639d5dd4d9943218b1a4ed0b6f','HEAD'],cwd=root,text=True).splitlines()
declared=set()
for name in ['w01.md','w02.md','w03.md']:
 line=(record/name).read_text().splitlines()[0]
 declared.update(x.strip().removeprefix('main:') for x in line.removeprefix('**Component:** ').split(', ') if x.strip().startswith('main:'))
assert not set(changed)-declared,sorted(set(changed)-declared)
added=subprocess.check_output(['git','diff','--name-only','--diff-filter=A','dd5a4817683f3f639d5dd4d9943218b1a4ed0b6f','HEAD'],cwd=root,text=True).splitlines()
fixtures=sorted(p for p in added if p.startswith('fixtures/') and p.endswith('/manifest.toml'))
result={'head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip(),'files':len(actual),'full_checks_source_stability':'ownership-checked-source-stability.json','post_check_documentation_only_delta':deltas,'executable_ast_equal':True,'changed_paths':changed,'all_changed_paths_declared':True,'new_fixture_manifests':fixtures,'original_expected_files_unchanged':len(expected),'sha256':actual}
(out/'ownership-final-source.json').write_text(json.dumps(result,indent=2)+'\n')
for name in ['pf-e02-make-check-ownership.log','pf-e02-eval-harness-ownership.log']:
 shutil.copyfile(Path('/tmp')/name,out/name)
shutil.copyfile('/tmp/pf-e02-ownership-source-stability.json',out/'ownership-checked-source-stability.json')
shutil.copyfile(__file__,out/'pf-e02-ownership-evidence.py')
print(json.dumps({k:result[k] for k in ['head','files','all_changed_paths_declared','original_expected_files_unchanged']}))
