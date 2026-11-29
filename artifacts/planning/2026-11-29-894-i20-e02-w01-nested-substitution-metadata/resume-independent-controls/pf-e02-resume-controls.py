from pathlib import Path
import hashlib,json,os,shutil,subprocess,sys
ROOT=Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/w01-nested-substitution-metadata')
ENG=Path('/home/mike1/projects/dev/md-composer/.engineering')
RECORD=ENG/'artifacts/planning/2026-11-29-894-i20-e02-w01-nested-substitution-metadata'
OUT=RECORD/'resume-independent-controls'
INVALID={
    'legacy-list':('[]','must be a mapping','E_INVALID_CONVERSION_METADATA'),
    'empty-object':('{}','.pairs must be a list','E_INVALID_CONVERSION_METADATA'),
    'missing-pairs':('{scope: run}','.pairs must be a list','E_INVALID_CONVERSION_METADATA'),
    'scalar-pairs':('{pairs: wrong}','.pairs must be a list','E_INVALID_CONVERSION_METADATA'),
    'null-pairs':('{pairs: null}','.pairs must be a list','E_INVALID_CONVERSION_METADATA'),
    'mapping-pairs':('{pairs: {}}','.pairs must be a list','E_INVALID_CONVERSION_METADATA'),
    'unknown-scope':('{scope: ambient, pairs: []}','.scope must be document or run','E_INVALID_CONVERSION_METADATA'),
    'number-scope':('{scope: 1, pairs: []}','.scope must be document or run','E_INVALID_CONVERSION_METADATA'),
    'boolean-scope':('{scope: true, pairs: []}','.scope must be document or run','E_INVALID_CONVERSION_METADATA'),
    'null-scope':('{scope: null, pairs: []}','.scope must be document or run','E_INVALID_CONVERSION_METADATA'),
    'sequence-scope':('{scope: [run], pairs: []}','.scope must be document or run','E_INVALID_CONVERSION_METADATA'),
    'unknown-key':('{pairs: [], other: true}','holds only pairs and scope','E_INVALID_CONVERSION_METADATA'),
    'nonstring-key':('{pairs: [], 1: run}','holds only pairs and scope','E_INVALID_CONVERSION_METADATA'),
    'duplicate-pairs':('{pairs: [], pairs: []}',"duplicate YAML key 'pairs'",'E_INVALID_FRONTMATTER'),
    'duplicate-scope':('{scope: run, scope: document, pairs: []}',"duplicate YAML key 'scope'",'E_INVALID_FRONTMATTER'),
    'scalar-shape':('wrong','must be a mapping','E_INVALID_CONVERSION_METADATA'),
    'null-shape':('null','must be a mapping','E_INVALID_CONVERSION_METADATA'),
    'scalar-pair':('{pairs: [wrong]}','.pairs[0] must be a mapping','E_INVALID_CONVERSION_METADATA'),
    'empty-pair':('{pairs: [{}]}','.pairs[0] must be a mapping','E_INVALID_CONVERSION_METADATA'),
    'multi-key-pair':('{pairs: [{a.md: b.md, c.md: d.md}]}','.pairs[0] must be a mapping','E_INVALID_CONVERSION_METADATA'),
    'nonstring-pair-key':('{pairs: [{1: b.md}]}','must name its original reference with a string key','E_INVALID_CONVERSION_METADATA'),
    'nonstring-pair-value':('{pairs: [{a.md: 1}]}','must map a nonempty original','E_INVALID_CONVERSION_METADATA'),
}
VALID={
    'empty-document-default':('default','{subst: {pairs: []}}','entry.bundle.md'),
    'explicit-document-default':('default','{subst: {scope: document, pairs: []}}','entry.bundle.md'),
    'empty-run-preset':('selected','{subst: {scope: run, pairs: []}}','entry-selected.bundle.md'),
    'empty-trial':('selected','{stub: Public synthetic trial, subst: {scope: run, pairs: []}}','entry-selected.bundle.md'),
    'trial-without-substitution':('selected','{stub: Public synthetic trial}','entry-selected.bundle.md'),
}
ROLE_INVALID={
    'default-run':('default','{subst: {scope: run, pairs: []}}'),
    'stub-omitted-scope':('selected','{stub: Public synthetic trial, subst: {pairs: []}}'),
    'stub-document-scope':('selected','{stub: Public synthetic trial, subst: {scope: document, pairs: []}}'),
}

def cases():
    result=[]
    for name,(shape,message,code) in INVALID.items():
        result.append(('run-substitution-refusals/shape-'+name,'selected','{subst: '+shape+'}',1,code,message,None))
    for name,(preset,settings) in ROLE_INVALID.items():
        result.append(('run-substitution-refusals/'+name,preset,settings,1,'E_INVALID_CONVERSION_METADATA','requires document scope in default and explicit run scope in a stub',None))
    for name,(preset,settings,bundle) in VALID.items():
        result.append(('run-substitution-scope/shape-'+name,preset,settings,0,None,None,bundle))
    return result

def register():
    OUT.mkdir(exist_ok=True)
    paths=[]
    for name,preset,settings,status,code,message,bundle in cases():
        paths.extend(['fixtures/'+name+'/manifest.toml','fixtures/'+name+'/source/entry.md'])
        if bundle:paths.append('fixtures/'+name+'/expected/'+bundle)
    paths.extend(['fixtures/run-substitution-refusals/conflicting-profiles/manifest.toml','fixtures/run-substitution-refusals/equal-pairs-with-conflicting-profile-choices/manifest.toml','fixtures/run-substitution-refusals/equal-pairs-with-conflicting-profile-choices/source/entry.md','fixtures/run-substitution-refusals/same-layer-conflict-without-alternatives/manifest.toml','fixtures/run-substitution-refusals/same-layer-conflict-without-alternatives/source/entry.md'])
    for path in [RECORD/'w01.md',ENG/'artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/e02/w01.md']:
        s=path.read_text();line=s.splitlines()[0]
        names=[name for name in paths if 'main:'+name not in line]
        path.write_text(s.replace(line,line+', '+', '.join('main:'+name for name in names),1))
    (OUT/'declared-controls.json').write_text(json.dumps({'pending':'profile-validity semantics; no discovery or contract admission','criterion_checks':{'AC2':['canonical-shape-source-controls','metadata-record-assertions'],'AC3':['held-source-hash-preservation'],'AC5':['fixed-cardinality-before-map-conflict','ordinary-same-layer-conflict']},'paths':paths,'cases':cases()},indent=2)+'\n')
    p=RECORD/'README.md';s=p.read_text().replace('## Links','| [resume-independent-controls/README.md](resume-independent-controls/README.md) | Resumed metadata and diagnostic-order controls while profile validity remains pending |\n\n## Links');p.write_text(s)
    (OUT/'README.md').write_text('# Independent Resumed Controls\n\nProfile-validity semantics remain pending. This record holds only canonical metadata/source controls, fixed cardinality before map conflict, and source-hash preservation. No discovery traversal or governing-contract admission belongs to this continuation.\n\n[declared-controls.json](declared-controls.json) names exact fixture files and criterion-to-check identifiers. Fresh observations are recorded here; the fit-checkpoint evidence remains frozen.\n')
    print(len(paths))

def write():
    for name,preset,settings,status,code,message,bundle in cases():
        base=ROOT/'fixtures'/name;source=base/'source';source.mkdir(parents=True,exist_ok=True)
        (source/'entry.md').write_text('---\nprosiform:\n  '+preset+': '+settings+'\n---\n# Shape Control\n\nPublic synthetic source.\n')
        args=['entry.md'] if preset=='default' else ['[Entry](entry.md "selected")']
        manifest='description = '+json.dumps(name.split('/')[-1].replace('-',' '))+ '\n\nclauses = ["Conversion metadata — subst holds colon pairs", "Metadata failures"]\n\n[invocation]\ncwd = "source"\narguments = '+json.dumps(args)+'\n\n[expected]\nexit_status = '+str(status)+'\n'
        if bundle:
            manifest+='bundles = '+json.dumps(['expected/'+bundle])+'\ndiagnostics = []\n'
            result=invoke(source,args)
            assert result['exit']==0 and not result['diagnostics'],result
            expected=base/'expected';expected.mkdir(exist_ok=True)
            for p in source.rglob('*.bundle.md'):shutil.copyfile(p,expected/p.name)
            for p in source.glob('*.bundles'):shutil.rmtree(p)
        else:
            manifest+='\n[[expected.diagnostics]]\nseverity = "error"\ncode = '+json.dumps(code)+'\nmessage_contains = '+json.dumps([message])+'\n'
        (base/'manifest.toml').write_text(manifest)

def invoke(source,args):
    command=[str(ROOT/'src/.venv/bin/pf'),'-d','json',*args]
    completed=subprocess.run(command,cwd=source,env=dict(os.environ,PYTHONPATH=str(ROOT/'src')),text=True,capture_output=True)
    return {'command':command,'cwd':str(source),'exit':completed.returncode,'diagnostics':[json.loads(line) for line in completed.stderr.splitlines() if line],'stdout':completed.stdout}

def observe(label):
    path=ROOT/'fixtures/run-substitution-refusals/conflicting-profiles/source'
    result=invoke(path,['[Entry](entry.md "codex, fixture, production")'])
    (OUT/(label+'.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))

if sys.argv[1]=='register':register()
if sys.argv[1]=='write':write()
if sys.argv[1]=='observe':observe(sys.argv[2])
