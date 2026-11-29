"""Freeze the separately bounded readOnly follow-up against accepted source."""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
sys.dont_write_bytecode=True

RECORD=Path('/home/mike1/projects/dev/md-composer/.engineering/artifacts/planning/2026-11-29-894-i20-e02-w05-bounded-profile-consumption-evidence/follow-up-readonly')
INITIAL=RECORD.parent
PRODUCT=Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/main')
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def files(root):
    return {str(p.relative_to(root)):sha(p) for p in sorted(root.rglob('*')) if p.is_file()}
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--revision',required=True)
    parser.add_argument('--compiler',type=Path,required=True)
    args=parser.parse_args()
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=PRODUCT,text=True).strip()==args.revision
    assert not subprocess.check_output(['git','status','--porcelain'],cwd=PRODUCT)
    original=json.loads((INITIAL/'freeze.json').read_text())
    assert json.loads((INITIAL/'result.json').read_text())['created_contexts']==2
    assert all(sha(INITIAL/name)==digest for name,digest in original['methods'].items())
    spec=importlib.util.spec_from_file_location('existing',INITIAL.parents[0]/'2026-11-26-prosiform-preset-architecture/changed-pick-run.py')
    existing=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(existing)
    measured=existing.compiler(args.compiler,PRODUCT,args.revision)
    assert not (RECORD/'freeze.json').exists()
    shutil.copytree(INITIAL/'source',RECORD/'source')
    assert files(RECORD/'source')==original['source']
    matrix=[]
    for client in ('codex','claude'):
        for profile in ('fixture','production'):
            argv=[str(args.compiler),f'[Entry](entry.md "{client}, {profile}")','-o',str(RECORD)]
            run=subprocess.run(argv,cwd=RECORD/'source',capture_output=True,text=True)
            (RECORD/f'{client}-{profile}.stderr').write_text(run.stderr)
            assert run.returncode==0, run.stderr
            bundle=RECORD/f'entry-{client}+{profile}.bundles'
            old=next(r for r in json.loads((INITIAL/'matrix.json').read_text()) if r['harness']==client and r['profile']==profile)
            child=(bundle/'child.bundle.md').read_text()
            assert ('810001' if profile=='fixture' else '820002') in child
            assert ('820002' if profile=='fixture' else '810001') not in child
            assert 'OWNER_FIXTURE' not in child and 'OWNER_PRODUCTION' not in child
            assert f'../source/profiles/{profile}.md#report-owner' in child
            matrix.append({'harness':client,'profile':profile,'argv':argv,'exit_status':run.returncode,'bundle_directory':bundle.name,'bundles':files(bundle),'initial_child_sha256':old['bundles']['child.bundle.md'],'selected_value_only':True,'owner_body_absent':True})
    (RECORD/'matrix.json').write_text(json.dumps(matrix,indent=2)+'\n')
    freeze={'state':'prepared-awaiting-source-bound-followup-review','source_refresh_complete':True,'product_revision':args.revision,'product_tree':subprocess.check_output(['git','rev-parse','HEAD^{tree}'],cwd=PRODUCT,text=True).strip(),'compiler':measured,'initial_freeze_sha256':sha(INITIAL/'freeze.json'),'initial_result_sha256':sha(INITIAL/'result.json'),'initial_methods':original['methods'],'initial_created_contexts':2,'initial_inference_turns':0,'followup_contexts_max':2,'task_created_contexts_max':4,'task_inference_turns_max':2,'model':'gpt-6.1-sol','effort':'high','provider':'openai','native_client':original['native_client'],'arm_order':['fixture','production'],'tokens_per_context':100000,'seconds_per_context':300,'consumer_prompt_sha256':original['consumer_prompt_sha256'],'source':files(RECORD/'source'),'matrix_sha256':sha(RECORD/'matrix.json'),'methods':{name:sha(RECORD/name) for name in ('prepare.py','observe.py','score.py','calibrate.py')},'owners':{name:sha(PRODUCT/'evals/diagram-following'/name) for name in ('harness.py','codex_agent.py')},'native_sandbox':{'type':'readOnly','networkAccess':False},'native_runtime_workspace_roots':[],'host_dynamic_tools':['read_file','write_file'],'host_reads':['bundles/child.bundle.md','actions/result.json'],'host_write':'actions/result.json','capture_root':'/tmp/pf-e02-w05-readonly-private','workspaces_root':'/tmp/pf-e02-w05-readonly-workspaces','native_cost_usd':None}
    (RECORD/'freeze.json').write_text(json.dumps(freeze,indent=2)+'\n')
    print(json.dumps({'freeze_sha256':sha(RECORD/'freeze.json'),'source_revision':args.revision,'matrix_rows':4,'native_contexts_started':0}))
if __name__=='__main__':
    main()
