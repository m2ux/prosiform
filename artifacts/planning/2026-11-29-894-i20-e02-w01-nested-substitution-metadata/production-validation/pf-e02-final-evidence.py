from pathlib import Path
from dataclasses import asdict
import hashlib,json,os,shutil,subprocess,sys
ROOT=Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/w01-nested-substitution-metadata')
ENG=Path('/home/mike1/projects/dev/md-composer/.engineering')
RECORD=ENG/'artifacts/planning/2026-11-29-894-i20-e02-w01-nested-substitution-metadata'
OUT=RECORD/'production-validation'
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
paths=subprocess.check_output(['git','ls-files'],cwd=ROOT,text=True).splitlines()+subprocess.check_output(['git','ls-files','--others','--exclude-standard'],cwd=ROOT,text=True).splitlines()
actual={p:digest(ROOT/p) for p in sorted(set(paths)) if (ROOT/p).is_file()}
before=json.loads(Path('/tmp/pf-e02-final2-before.json').read_text())
renames=json.loads((OUT/'fixture-vocabulary-renames.json').read_text())['renames']
deltas={}
for name,sha in before.items():
    mapped=name
    for old,new in renames.items():
        if mapped.startswith(old):mapped=new+mapped[len(old):];break
    if actual.get(mapped)!=sha:deltas[mapped]={'before':sha,'after':actual.get(mapped)}
allowed={'README.md','invocation.md','docs/selection.md','docs/glossary.md','docs/validation.md',*(new+'manifest.toml' for new in renames.values())}
assert set(deltas)==allowed,deltas
assert len(before)==len(actual)==5073
(OUT/'final-source-bridge.json').write_text(json.dumps({'files':len(actual),'runtime_and_test_inputs_unchanged':True,'renamed_source_and_expected_bytes_equal':True,'allowed_document_and_description_deltas':deltas,'path_renames':renames,'runtime_baseline':'pf-e02-make-check-final2.log','final_delta_checks':'pf-e02-final-doc-checks.log and pf-e02-renamed-fixtures.log','sha256':actual},indent=2)+'\n')
original=json.loads((RECORD/'source-inventory.json').read_text())['before']
expected={name:sha for name,sha in original.items() if '/expected/' in name}
assert all((ROOT/name).is_file() and digest(ROOT/name)==sha for name,sha in expected.items())
(OUT/'maintained-output-preservation.json').write_text(json.dumps({'original_expected_files':len(expected),'all_original_expected_bundle_bytes_equal':True,'paired_actual_baseline_candidate_bundle_check':'../fit-checkpoint/paired-results.json','lifecycle_image_generation':'pf-e02-example-render.log','legacy_list_control':'fixtures/run-substitution-refusals/shape-legacy-list/manifest.toml'},indent=2)+'\n')
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'checks')]
os.environ['PROSIFORM_BUILD']=str(ROOT/'src/.venv/bin/pf');os.environ['PYTHONPATH']=str(ROOT/'src')
from runner import run_fixture
names=['run-substitution-scope/unused-run-profile','run-substitution-scope/codex-fixture','mock/an-explicit-nested-stub-is-refused','mock/a-cached-nested-stub-selection-is-refused','run-substitution-refusals/explicit-off-entry-configuration','run-substitution-refusals/cached-off-entry-configuration']
observations=[]
for name in names:
    result=run_fixture(ROOT/'fixtures'/name);assert result.passed,result.report()
    diagnostics=[json.loads(line) for line in result.stderr.decode().splitlines() if line]
    if 'off-entry-' in name or 'nested-stub' in name:
        assert result.exit_status in (1,2) and not result.written
        assert diagnostics[0]['location']['file']=='entry.md'
        assert any(one['file']=='child.md' for one in diagnostics[0]['related'])
    if name.endswith('unused-run-profile'):
        assert len(diagnostics)==1 and diagnostics[0]['code']=='W_SUBST_UNUSED'
        assert diagnostics[0]['remedy']=='reference the setting in selected content, or drop the pair'
    emitted=[]
    for one in result.written:
        target=OUT/'emitted'/name/one.name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(one.data)
        emitted.append({'path':str(target.relative_to(RECORD)),'sha256':digest(target)})
    observations.append({'id':name,'exit':result.exit_status,'passed':True,'diagnostics':diagnostics,'emitted':emitted})
(OUT/'diagnostic-and-publication-observations.json').write_text(json.dumps(observations,indent=2)+'\n')
from prosiform import cli
from prosiform.closure import Substitution,inside
reference=cli.entry('[Entry](entry.md "first, second")',None)
opened=cli.read_document(ROOT/'fixtures/run-substitution-scope/equal-configuration-contributions/source',reference,cli.budgets(cli.parser().parse_args(['entry.md'])))
pairs=cli.entry_pairs(reference,opened.source.conversion,False)
key,pair=next(iter(pairs.items()))
assert [name for name,_ in pair.declarations]==['first','second']
assert pair.scope=='run' and pair.routing
mapping=Substitution(entry='entry.md',stubs={key:pair.substitute},configuration={key:pair.substitute})
inside('child.md','profiles/current.md#board',mapping)
assert mapping.redirects.served(('entry.md',key),pair.substitute,'trial')
assert not mapping.redirects.served(('entry.md',key),pair.substitute,'configuration')
records={'equal_contribution_origins':[{'preset':name,'pair':asdict(one)} for name,one in pair.declarations],'scope':pair.scope,'routing':pair.routing,'redirects':[asdict(one) for one in mapping.redirects.targets()],'configuration_usage_not_conflated_with_trial':True}
(OUT/'captured-layer-records.json').write_text(json.dumps(records,indent=2)+'\n')
fixture_paths=sorted({str((ROOT/p).parent.relative_to(ROOT/'fixtures')) for p in subprocess.check_output(['git','ls-files','--others','--exclude-standard'],cwd=ROOT,text=True).splitlines() if p.startswith('fixtures/') and p.endswith('/manifest.toml')})
(OUT/'new-fixture-source-bundle-inventory.json').write_text(json.dumps({'fixtures':fixture_paths,'files':{p:sha for p,sha in actual.items() if any(p.startswith('fixtures/'+name+'/') for name in fixture_paths)}},indent=2)+'\n')
for name in ['pf-e02-make-check-1.log','pf-e02-make-check-2.log','pf-e02-make-check-3.log','pf-e02-make-check-4.log','pf-e02-make-check-5.log','pf-e02-make-check-final.log','pf-e02-make-check-final2.log','pf-e02-final-doc-checks.log','pf-e02-renamed-fixtures.log','pf-e02-eval-harness-1.log','pf-e02-eval-harness-final.log','pf-e02-production-matrix-1.log','pf-e02-production-boundaries-1.log','pf-e02-inactive-run-choice-before.log','pf-e02-inactive-run-choice-after.log','pf-e02-harness-corpus-1.log','pf-e02-shim-clean-rerun.log','pf-e02-example-render.log','pf-e02-final-failed-source-check.json']:
    shutil.copyfile(Path('/tmp')/name,OUT/name)
for name in ['pf-e02-complete-matrix.py','pf-e02-prose-and-diagnostics.py','pf-e02-owner-prose.py','pf-e02-contract.py','pf-e02-final-evidence.py']:
    shutil.copyfile(Path('/tmp')/name,OUT/name)
print(json.dumps({'source_bridge':True,'original_expected_files_unchanged':len(expected),'new_fixtures':len(fixture_paths),'observations':len(observations),'captured_layers':True}))
