from pathlib import Path
import os, subprocess, json
root=Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e01-retrospective')
python=Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/main/src/.venv/bin/python')
env=dict(os.environ, PYTHONPATH=str(root/'src'))
env['PATH']=str(python.parent)+os.pathsep+env.get('PATH','')
commands={
    'evaluation': [str(python),'-m','pytest','--config-file','src/pyproject.toml','--rootdir','.','-o','addopts=','evals/diagram-following','-q'],
    'resolver': [str(python),'-m','pytest','-o','addopts=','src/tests/test_choice_groups.py','src/tests/test_choice_group_integration.py','src/tests/test_preset_listing.py','-q'],
}
rows=[]
for label,argv in commands.items():
    log=Path('/tmp/pf-e01-retro-'+label+'-bound.log')
    with log.open('w') as out:
        result=subprocess.run(argv,cwd=root,env=env,stdout=out,stderr=subprocess.STDOUT)
    rows.append(dict(label=label,argv=argv,status=result.returncode,log=str(log),source=str(root),executable=str(python),path_prefix=str(python.parent)))
    print(json.dumps(rows[-1]),flush=True)
Path('/tmp/pf-e01-retro-checks.json').write_text(json.dumps(rows,indent=2)+'\n')
raise SystemExit(any(r['status'] for r in rows))
