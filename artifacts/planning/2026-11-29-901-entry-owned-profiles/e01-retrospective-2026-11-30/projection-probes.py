from pathlib import Path
import subprocess, tempfile, shutil, json
product=Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/main')
root=Path(tempfile.mkdtemp(prefix='pf-e01-retro-projections-'))
seed=product/'fixtures/run-substitution-scope/picked-run-whole-key-shadows-local-choice/source'
extra='''  fast:
    choice: {group: mode, states: Fast mode}
    subst: {scope: run, pairs: []}
  steady:
    choice: {group: mode, states: Steady mode}
    subst: {scope: run, pairs: []}
  ordinary:
    subst: {scope: run, pairs: []}
'''
rows=[]
for title,picks,status,message,absent in [
 ('?profile,?mode',['fixture','fast'],0,None,None),
 ('?profile,?mode',['fast','fixture'],0,None,None),
 ('?PROFILE,?MODE',['FIXTURE','FAST'],0,None,None),
 ('?',['fixture','fast'],0,None,None),
 ('fixture,?',['fast'],0,None,None),
 ('?profile,fast',['fixture'],0,None,None),
 ('?profile,?mode',['fixture'],2,"group 'mode'","group 'detail'"),
 ('?profile,?mode',['ordinary','fast'],2,'invalid pick',None),
 ('?mode',['fixture','fast'],2,'not requested',None),
 ('?profile,?mode',['fixture','fixture','fast'],2,'duplicate pick',None),
 ('?aaa,?profile,?mode',['fixture','fast'],2,'unknown choice group',None),
 ('fixture,?profile,?mode',['fast'],2,'fixed by',None),
]:
    folder=root/str(len(rows)); shutil.copytree(seed,folder)
    entry=folder/'entry.md'; entry.write_text(entry.read_text().replace('---\n# Entry',extra+'---\n# Entry'))
    argv=[str(product/'src/.venv/bin/pf'),'[Entry](entry.md "'+title+'")',*(arg for pick in picks for arg in ('--pick',pick)),'-d','json']
    made=subprocess.run(argv,cwd=folder,capture_output=True,text=True,timeout=30)
    okay=made.returncode==status and (not message or message in made.stderr) and (not absent or absent not in made.stderr)
    rows.append(dict(title=title,picks=picks,passed=okay,expected=status,actual=made.returncode,diagnostics=made.stderr))
(root/'results.json').write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps(dict(root=str(root),cases=len(rows),passed=sum(r['passed'] for r in rows),failures=[r for r in rows if not r['passed']]),indent=2))
