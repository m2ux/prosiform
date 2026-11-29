from pathlib import Path
import json,os,shutil,subprocess
root=Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/w01-nested-substitution-metadata')
fixtures=root/'fixtures'
seed=fixtures/'run-substitution-scope/source'
environment=dict(os.environ,PYTHONPATH=str(root/'src'))
build=root/'src/.venv/bin/pf'
observations=[]

def document(body,settings=None):
    return '---\nprosiform: '+json.dumps(settings or {},ensure_ascii=False)+'\n---\n'+body+'\n'

def pairs(key,value,scope='document'):
    return {'subst':{'scope':scope,'pairs':[{key:value}]}}

def run(name,sources,args=None,status=0,codes=(),contains=(),absent=(),description=None,family='run-substitution-scope'):
    base=fixtures/family/name
    source=base/'source';source.mkdir(parents=True,exist_ok=True)
    for name,text in sources.items():
        p=source/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text)
    args=args or ['entry.md']
    result=subprocess.run([str(build),'-d','json',*args],cwd=source,env=environment,text=True,capture_output=True)
    diagnostics=[json.loads(line) for line in result.stderr.splitlines() if line]
    outputs=sorted(source.rglob('*.bundle.md'))
    actual={'id':str(base.relative_to(fixtures)),'arguments':args,'exit':result.returncode,'diagnostics':diagnostics,'bundles':[p.name for p in outputs]}
    observations.append(actual)
    assert result.returncode==status,(actual,status)
    assert [one['code'] for one in diagnostics]==list(codes),(actual,codes)
    text='\n'.join(p.read_text() for p in outputs)
    for value in contains:assert value in text,(actual,value)
    for value in absent:assert value not in text,(actual,value)
    if status:assert not outputs,actual
    expected=base/'expected';expected.mkdir(exist_ok=True)
    for p in outputs:shutil.copyfile(p,expected/p.name)
    manifest='description = '+json.dumps(description or name.replace('-',' '))+ '\n\nclauses = ["Conversion metadata — subst holds colon pairs", "Link classification and resource handling — The substitution mapping", "Presets — Stubs"]\n\n[invocation]\ncwd = "source"\narguments = '+json.dumps(args,ensure_ascii=False)+'\n\n[expected]\nexit_status = '+str(status)+'\nbundles = '+json.dumps(['expected/'+p.name for p in outputs],ensure_ascii=False)+'\n'
    if not codes:manifest+='diagnostics = []\n'
    for one in diagnostics:
        manifest+='\n[[expected.diagnostics]]\nseverity = '+json.dumps(one['severity'])+'\ncode = '+json.dumps(one['code'])+'\n'
    (base/'manifest.toml').write_text(manifest)
    for p in source.glob('*.bundles'):shutil.rmtree(p)
    return actual

original={str(p.relative_to(seed)):p.read_text() for p in seed.rglob('*.md')}
for harness in ['codex','claude']:
    for profile in ['fixture','production']:
        run(harness+'-'+profile,original,[f'[Entry](entry.md "{harness}, {profile}")'],contains=['810001' if profile=='fixture' else '820002','HARNESS_'+harness.upper()],absent=['OWNER_','UNBOUND_HARNESS'])
run('pick-time-capture',original,['[Entry](entry.md "?harness, ?profile")','--pick','claude','--pick','production'],contains=['820002','HARNESS_CLAUDE'],absent=['810001'])
run('fixed-harness-open-profile',original,['[Entry](entry.md "codex, ?profile")','--pick','fixture'],contains=['810001','HARNESS_CODEX'])
run('missing-profile',original,['[Entry](entry.md "codex")'],status=2,codes=['E_ALTERNATIVE_UNRESOLVED'],family='run-substitution-refusals')
run('conflicting-profiles',original,['[Entry](entry.md "codex, fixture, production")'],status=2,codes=['E_ALTERNATIVE_UNRESOLVED'],family='run-substitution-refusals')

settings={'fixture':pairs('profiles/current.md','fixture.md','run')}
common={'profiles/current.md':document('# Logical\n\n## Board\n\nLOGICAL\n\n## Owner\n\nOWNER_LOGICAL'), 'profiles/fixture.md':document('# Fixture\n\n## Board\n\nFIXTURE\n\n## Owner\n\nOWNER_FIXTURE'), 'profiles/production.md':document('# Production\n\n## Board\n\nPRODUCTION\n\n## Owner\n\nOWNER_PRODUCTION')}
read=document('# Child\n\nRead [board](profiles/current.md#board).')
base={**common,'entry.md':document('# Entry\n\nDispatch [⇉ Child](child.md).',settings),'child.md':read}
run('key-relative-transport',base,['[Entry](entry.md "fixture")'],contains=['FIXTURE'],absent=['LOGICAL','OWNER_'])
run('inactive-wrapper-workflow',{**base,'entry.md':document('# Wrapper\n\nRead [workflow](workflow.md).',settings),'workflow.md':document('# Workflow\n\nDispatch [⇉ Child](child.md).',{'fixture':pairs('profiles/current.md','production.md','run')})},['[Entry](entry.md "fixture")'],codes=['W_PRESET_UNUSED'],contains=['FIXTURE'],absent=['PRODUCTION'])
run('fragment-only-value',{**base,'entry.md':document('# Entry\n\nDispatch [⇉ Child](child.md).',{'fixture':pairs('profiles/fixture.md#board','#owner','run')}),'child.md':document('# Child\n\nRead [field](profiles/fixture.md#board).')},['[Entry](entry.md "fixture")'],contains=['OWNER_FIXTURE'],absent=['## Board'])
run('explicit-value-fragment',{**base,'entry.md':document('# Entry\n\nDispatch [⇉ Child](child.md).',{'fixture':pairs('profiles/current.md','fixture.md#owner','run')})},['[Entry](entry.md "fixture")'],contains=['OWNER_FIXTURE'],absent=['## Board'])
run('document-scope-stays-local',{**base,'entry.md':document('# Entry\n\nRead [board](profiles/current.md#board). Dispatch [⇉ Child](child.md).',{'fixture':pairs('profiles/current.md','fixture.md')})},['[Entry](entry.md "fixture")'],contains=['FIXTURE','LOGICAL'])
trial={**pairs('profiles/current.md','fixture.md','run'),'stub':'Public synthetic trial'}
configuration=pairs('profiles/current.md','production.md','run')
run('trial-over-configuration',{**base,'entry.md':document('# Entry\n\nDispatch [⇉ Child](child.md).',{'trial':trial,'production':configuration})},['[Entry](entry.md "trial, production")'],codes=['W_SUBST_USED','W_SUBST_UNUSED'],contains=['FIXTURE'],absent=['PRODUCTION'])
run('configuration-over-writer',{**base,'child.md':document('# Child\n\nRead [board](profiles/current.md#board).',{'default':pairs('profiles/current.md','production.md')})},['[Entry](entry.md "fixture")'],contains=['FIXTURE'],absent=['PRODUCTION'])
run('exact-writer-over-whole-run',{**base,'child.md':document('# Child\n\nRead [board](profiles/current.md#board).',{'default':pairs('profiles/current.md#board','production.md')})},['[Entry](entry.md "fixture")'],codes=['W_SUBST_UNUSED'],contains=['PRODUCTION'],absent=['FIXTURE'])
run('exact-configuration-over-whole-trial',{**base,'entry.md':document('# Entry\n\nDispatch [⇉ Child](child.md).',{'trial':trial,'production':pairs('profiles/current.md#board','production.md','run')})},['[Entry](entry.md "trial, production")'],codes=['W_SUBST_UNUSED'],contains=['PRODUCTION'],absent=['FIXTURE'])
run('equal-configuration-contributions',{**base,'entry.md':document('# Entry\n\nDispatch [⇉ Child](child.md).',{'first':settings['fixture'],'second':settings['fixture']})},['[Entry](entry.md "first, second")'],contains=['FIXTURE'])
run('conflicting-configuration-contributions',{**base,'entry.md':document('# Entry\n\nDispatch [⇉ Child](child.md).',{'first':settings['fixture'],'second':configuration})},['[Entry](entry.md "first, second")'],status=2,codes=['E_INVALID_USAGE'],family='run-substitution-refusals')
run('unused-once-across-bundle-set',{**base,'entry.md':document('# Entry\n\nRead [child](child.md). Dispatch [⇉ Child](child.md).',{'fixture':{'subst':{'scope':'run','pairs':[{'profiles/current.md':'fixture.md'},{'unused.md':'unused-fixture.md'}]}}})},['[Entry](entry.md "fixture")'],codes=['W_SUBST_UNUSED'],contains=['FIXTURE'])
run('transitive-composition-brief-grouping',{**base,'entry.md':document('# Entry\n\nRead [child](child.md#read).\n\n## Compose\n\n[↳ Child](child.md#read)\n\nDispatch [⇉ Child](child.md) and [⇉ Again](child.md).',settings),'child.md':document('# Child\n\n## Contract\n\nRead [board](profiles/current.md#board).\n\n## Read\n\nRead [board](profiles/current.md#board).\n\nDispatch [⇉ Grandchild](grandchild.md).',{'default':{'brief':'#contract','group':{'flow':2}}}),'grandchild.md':document('# Grandchild\n\nRead [board](profiles/current.md#board).')},['[Entry](entry.md "fixture")'],contains=['FIXTURE'],absent=['LOGICAL'])
run('check-mode',{**base},['-c','[Entry](entry.md "fixture")'])

for kind in ['stub','configuration']:
    nested=trial if kind=='stub' else settings['fixture']
    for cached in [False,True]:
        entry_body='# Entry\n\n'+('Read [unselected](child.md), then ' if cached else '')+'read [selected](child.md "fixture").'
        run(('cached-' if cached else 'explicit-')+'off-entry-'+kind,{**common,'entry.md':document(entry_body),'child.md':document('# Child\n\nRead [board](profiles/current.md#board).',{'fixture':nested})},status=1 if kind=='stub' else 2,codes=['E_STUB_OFF_ENTRY' if kind=='stub' else 'E_INVALID_USAGE'],family='run-substitution-refusals')
    run('matching-name-inactive-'+kind,{**common,'entry.md':document('# Entry\n\nRead [child](child.md).'),'child.md':document('# Child\n\nRead [board](profiles/current.md#board).',{'fixture':nested})},['[Entry](entry.md "fixture")'],codes=[] if kind=='stub' else ['W_PRESET_UNUSED'],contains=['LOGICAL'],absent=['FIXTURE'])

shapes={'legacy-list':'[]','missing-pairs':'{scope: run}','scalar-pairs':'{pairs: x}','unknown-scope':'{scope: ambient, pairs: []}','number-scope':'{scope: 1, pairs: []}','unknown-key':'{pairs: [], other: true}','duplicate-key':'{pairs: [], pairs: []}','null-pairs':'{pairs: null}','mapping-pairs':'{pairs: {}}','scalar-shape':'x','nonstring-key':'{1: [], pairs: []}'}
for name,shape in shapes.items():
    run('shape-'+name,{'entry.md':'---\nprosiform:\n  selected:\n    subst: '+shape+'\n---\n# Shape\n\nPublic synthetic source.\n'},['[Entry](entry.md "selected")'],status=1,codes=['E_INVALID_CONVERSION_METADATA'],family='run-substitution-refusals')
for name,settings in [('default-run',{'default':pairs('profiles/current.md','fixture.md','run')}),('stub-omitted-scope',{'trial':{'stub':'Synthetic trial','subst':{'pairs':[]}}}),('stub-document-scope',{'trial':{'stub':'Synthetic trial','subst':{'scope':'document','pairs':[]}}})]:
    run(name,{'entry.md':document('# Shape\n\nPublic synthetic source.',settings)},status=1,codes=['E_INVALID_CONVERSION_METADATA'],family='run-substitution-refusals')
Path('/tmp/pf-e02-matrix-results.json').write_text(json.dumps(observations,indent=2)+'\n')
print(str(len(observations))+' canonical production fixtures asserted')
