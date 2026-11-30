from pathlib import Path
import json, os, subprocess, tempfile, itertools, sys

BASE = Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20')
PYTHON = BASE / 'e02/main/src/.venv/bin/python'
BUILD = BASE / 'e02/main/src/.venv/bin/pf'
ROOT = Path(tempfile.mkdtemp(prefix='pf-e01-retro-probes-'))
DECLARED = '---\nprosiform: {}\n---\n'
rows = []

def run(label, text, entry, args=(), expected=0, message=None, contains=(), original=True):
    for version in (['e01-retrospective', 'e02/main'] if original else ['e02/main']):
        folder = ROOT / version.replace('/', '-') / label
        folder.mkdir(parents=True)
        (folder/'workflow.md').write_text(text)
        for name in ['a', 'b', 'c', 'd', 'route', 'second']:
            (folder/(name+'.md')).write_text(DECLARED+'# '+name.upper()+'\n\n'+name.upper()+' content.\n')
        env = dict(os.environ, PYTHONPATH=str(BASE/version/'src'))
        made = subprocess.run([str(BUILD), entry, '-d', 'json', *args], cwd=folder, env=env, capture_output=True, text=True, timeout=30)
        diagnostics = [json.loads(line) for line in made.stderr.splitlines() if line.startswith('{')]
        bundles = {str(p.relative_to(folder)): p.read_text() for p in folder.rglob('*.bundle.md')}
        okay = made.returncode == expected and (not message or any(message in d.get('message', '') for d in diagnostics)) and all(needle in '\n'.join(bundles.values()) for needle in contains)
        rows.append(dict(label=label, version=version, passed=okay, expected=expected, actual=made.returncode, diagnostics=diagnostics, bundles=bundles))

def metadata(groups, current=False):
    lines = ['---', 'prosiform:']
    for (key, group, dest, orig) in groups:
        value = json.dumps(group, ensure_ascii=False)
        lines += ['  '+json.dumps(key)+':', '    choice: {group: '+value+', states: '+json.dumps('Select '+key)+'}', '    subst: '+('{pairs: [' if current else '[')+'{'+orig+': '+dest+'}]'+('}' if current else '')]
    return '\n'.join(lines)+'\n---\n# Workflow\n\nRead [first](route.md). Read [second](second.md).\n'

for group in ['harness/profile', 'harness#kind', 'harness:kind', 'harness\\kind', 'test profile', 'Straße']:
    groups = [(' A ', group, 'a.md', 'route.md'), ('B', group, 'b.md', 'route.md'), ('C', 'profile', 'c.md', 'second.md'), ('D', 'profile', 'd.md', 'second.md')]
    for title, picks, expected, msg in [
        ('?'+group+',?profile', ('--pick','a','--pick','c'),0,None),
        ('?'+group+',?profile', ('--pick','B','--pick','D'),0,None),
        ('a,?', ('--pick','c'),0,None),
        ('a,?'+group+',?profile', (),2,'fixed'),
        ('?'+group+',?profile', ('--pick','C','--pick','D'),2,'duplicate pick'),
    ]:
        label = 'name-'+str(len(rows))
        for version in ['e01-retrospective','e02/main']:
            text = metadata(groups, version=='e02/main')
            saved = len(rows)
            run(label+'-'+version.replace('/','-'), text, '[Entry](workflow.md "'+title.replace('\\','\\\\')+'")', picks, expected, msg, original=False) if version=='e02/main' else None
            if version=='e01-retrospective':
                # The source grammar is version-bound; run the historical compiler directly.
                folder=ROOT/'e01-retrospective'/label
                folder.mkdir(parents=True)
                (folder/'workflow.md').write_text(text)
                for name in ['a','b','c','d']:
                    (folder/(name+'.md')).write_text(DECLARED+'# '+name.upper()+'\n\n'+name.upper()+' content.\n')
                made=subprocess.run([str(BUILD), '[Entry](workflow.md "'+title.replace('\\','\\\\')+'")','-d','json',*picks],cwd=folder,env=dict(os.environ,PYTHONPATH=str(BASE/version/'src')),capture_output=True,text=True,timeout=30)
                diags=[json.loads(line) for line in made.stderr.splitlines() if line.startswith('{')]
                rows.append(dict(label=label,version=version,passed=made.returncode==expected and (not msg or any(msg in d.get('message','') for d in diags)),expected=expected,actual=made.returncode,diagnostics=diags))

(ROOT/'results.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({'root':str(ROOT),'cases':len(rows),'passed':sum(r['passed'] for r in rows),'failures':[r for r in rows if not r['passed']]},ensure_ascii=False,indent=2))
