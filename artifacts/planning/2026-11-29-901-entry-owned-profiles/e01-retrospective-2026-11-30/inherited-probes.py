from pathlib import Path
import json, os, subprocess, tempfile
BASE=Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20')
BUILD=BASE/'e02/main/src/.venv/bin/pf'
ROOT=Path(tempfile.mkdtemp(prefix='pf-e01-retro-inherited-'))
DECLARED='---\nprosiform: {}\n---\n'
rows=[]
for version in ['e01-retrospective','e02/main']:
    subst=lambda pairs: ('{scope: run, pairs: ['+pairs+']}' if version=='e02/main' else '['+pairs+']')
    local=lambda pairs: ('{pairs: ['+pairs+']}' if version=='e02/main' else '['+pairs+']')
    sources={
        'exact-local-choice': '''---
prosiform:
  trial:
    stub: Recorded input
    subst: TRIAL
  a:
    choice: {group: detail, states: Local A}
    subst: A
  b:
    choice: {group: detail, states: Local B}
    subst: B
---
# Entry

Read [board](settings.md#board).
'''.replace('TRIAL',subst('{settings.md: fixture.md}')).replace('subst: A','subst: '+local('{settings.md#board: a.md#board}')).replace('subst: B','subst: '+local('{settings.md#board: b.md#board}')),
        'selector-before-trial-conflict': '''---
prosiform:
  one:
    stub: First trial
    subst: ONE
  two:
    stub: Second trial
    subst: TWO
---
# Entry

Read [board](settings.md#board).
'''.replace('ONE',subst('{settings.md: fixture.md}')).replace('TWO',subst('{settings.md: production.md}'))
    }
    for name,text in sources.items():
        folder=ROOT/version.replace('/','-')/name
        folder.mkdir(parents=True)
        (folder/'entry.md').write_text(text)
        for fn,body in [('fixture','810001'),('production','820002'),('a','111111'),('b','222222')]:
            (folder/(fn+'.md')).write_text(DECLARED+'# '+fn+'\n\n## Board\n\n'+body+'\n')
        args=['[Entry](entry.md "trial,?detail")','--pick','a'] if name=='exact-local-choice' else ['[Entry](entry.md "one,two,?missing")']
        made=subprocess.run([str(BUILD),*args,'-d','json'],cwd=folder,env=dict(os.environ,PYTHONPATH=str(BASE/version/'src')),text=True,capture_output=True,timeout=30)
        bundles={str(p.relative_to(folder)):p.read_text() for p in folder.rglob('*.bundle.md')}
        rows.append(dict(version=version,name=name,status=made.returncode,diagnostics=[json.loads(s) for s in made.stderr.splitlines() if s.startswith('{')],bundles=bundles))
(ROOT/'results.json').write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps({'root':str(ROOT),'cases':rows},indent=2))
