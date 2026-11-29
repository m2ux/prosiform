from pathlib import Path
import json,shutil,subprocess,os
root=Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/w01-nested-substitution-metadata')
original=Path('/home/mike1/projects/dev/md-composer/.engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/specimens/proposed')
base=root/'fixtures/run-substitution-scope'
source=base/'source'
source.mkdir(parents=True,exist_ok=True)
for p in original.rglob('*.md'):
    target=source/p.relative_to(original);target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target)
command=['/home/mike1/projects/dev/md-composer/.project/main/src/.venv/bin/pf','-d','json','[Entry](entry.md "codex, fixture")']
environment=dict(os.environ,PYTHONPATH=str(root/'src'))
run=subprocess.run(command,cwd=source,env=environment,text=True,capture_output=True)
Path('/tmp/pf-e02-first-result.json').write_text(json.dumps({'exit':run.returncode,'stderr':run.stderr,'stdout':run.stdout},indent=2))
assert run.returncode==0,run.stderr
expected=base/'expected';expected.mkdir(exist_ok=True)
for p in source.rglob('*.bundle.md'):
    shutil.copyfile(p,expected/p.name)
    if p.name=='child.bundle.md':
        text=p.read_text();assert '810001' in text and 'OWNER_' not in text and 'profiles/fixture.md#report-owner' in text
assert not run.stderr,run.stderr
for p in source.glob('*.bundles'):shutil.rmtree(p)
manifest='''description = "An entry profile supplies key-relative configuration to a dispatched child while the harness stays local. The child carries the selected field and publishes a concrete deferred field reference."

clauses = ["Conversion metadata — subst holds colon pairs", "Link classification and resource handling — The substitution mapping"]

[invocation]
cwd = "source"
arguments = ['[Entry](entry.md "codex, fixture")']

[expected]
exit_status = 0
bundles = ["expected/child.bundle.md", "expected/entry-codex+fixture.bundle.md"]
diagnostics = []
'''
(base/'manifest.toml').write_text(manifest)
print('First production profile/child fixture passes without warnings')
