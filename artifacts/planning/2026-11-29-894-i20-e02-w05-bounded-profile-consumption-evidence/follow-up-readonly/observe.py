"""Consume a compiled child through two confined host file tools and native readOnly."""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
sys.dont_write_bytecode=True

RECORD=Path('/home/mike1/projects/dev/md-composer/.engineering/artifacts/planning/2026-11-29-894-i20-e02-w05-bounded-profile-consumption-evidence/follow-up-readonly')
INITIAL=RECORD.parent
PRODUCT=Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/main')
PRIVATE=Path('/tmp/pf-e02-w05-readonly-private')
WORKSPACES=Path('/tmp/pf-e02-w05-readonly-workspaces')
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('frozen_observer',INITIAL/'observe.py')
original=importlib.util.module_from_spec(spec)
spec.loader.exec_module(original)
codex_agent=original.codex_agent
harness=original.harness
READ_PATHS={'bundles/child.bundle.md','actions/result.json'}
TOOLS=[]
for tool in codex_agent.TOOLS:
    if tool['name'] not in {'read_file','write_file'}:
        continue
    tool=json.loads(json.dumps(tool))
    tool['description']='Read the selected compiled child or own result.' if tool['name']=='read_file' else 'Write the typed result at actions/result.json.'
    tool['inputSchema']['properties']['path']['enum']=sorted(READ_PATHS) if tool['name']=='read_file' else ['actions/result.json']
    if tool['name']=='write_file':
        tool['inputSchema']['properties']['append']['const']=False
    TOOLS.append(tool)
base_file_tool=codex_agent.file_tool
def bounded_file_tool(root,name,arguments):
    if not isinstance(arguments,dict):
        raise ValueError('file arguments must be an object')
    path=arguments.get('path')
    if not isinstance(path,str):
        raise ValueError('file path must be a string')
    if name=='read_file' and path in READ_PATHS:
        return base_file_tool(root,name,arguments)
    if name=='write_file' and path=='actions/result.json' and arguments.get('append') is False:
        return base_file_tool(root,name,arguments)
    raise ValueError('this file operation is outside the declared consumer paths')
def readonly_policy(root):
    return {'type':'readOnly','networkAccess':False}
codex_agent.TOOLS=TOOLS
codex_agent.file_tool=bounded_file_tool
codex_agent.policy=readonly_policy

class CapturedReadOnly(original.Captured):
    """Verify native readOnly while host file tools own the result write."""
    def thread_start(self):
        self.request('thread','thread/start',{'model':self.model,'allowProviderModelFallback':False,'cwd':str(self.root),'runtimeWorkspaceRoots':[],'approvalPolicy':'never','sandbox':'read-only','ephemeral':True,'experimentalRawEvents':True,'config':{**codex_agent.CONFIG,'model_reasoning_effort':self.effort},'environments':[],'dynamicTools':TOOLS})
    def thread_readback(self,result):
        codex_agent.Bridge.thread_readback(self,result)
        assert result['modelProvider']=='openai'
        assert result['approvalPolicy']=='never'
        assert Path(result['cwd']).resolve()==self.root
        assert result['runtimeWorkspaceRoots']==[]
        assert result['sandbox']=={'type':'readOnly','networkAccess':False}
        assert not PRIVATE.is_relative_to(self.root)
        self.emit({'type':'effective_context','model':result['model'],'effort':result['reasoningEffort'],'provider':result['modelProvider'],'cwd':str(self.root),'runtimeWorkspaceRoots':[],'sandbox':result['sandbox'],'approvalPolicy':result['approvalPolicy'],'instructionSources':result.get('instructionSources',[])})

def tool_checks():
    assert {t['name'] for t in TOOLS}=={'read_file','write_file'}
    denied=0
    with tempfile.TemporaryDirectory(prefix='pf-e02-w05-readonly-tools-') as named:
        root=Path(named)
        (root/'bundles').mkdir()
        (root/'bundles/child.bundle.md').write_text('synthetic child')
        assert bounded_file_tool(root,'read_file',{'path':'bundles/child.bundle.md'})=='synthetic child'
        assert bounded_file_tool(root,'write_file',{'path':'actions/result.json','content':'{}','append':False})=='Written.'
        assert bounded_file_tool(root,'read_file',{'path':'actions/result.json'})=='{}'
        for name,args in [('read_file',{'path':'profiles/production.md'}),('read_file',{'path':'../capture/raw.jsonl'}),('write_file',{'path':'bundles/child.bundle.md','content':'x','append':False}),('write_file',{'path':'actions/result.json','content':'x','append':True}),('list_files',{'path':'.'}),('pf',{'args':[]}),('read_file','malformed')]:
            try:
                bounded_file_tool(root,name,args)
            except ValueError:
                denied+=1
        assert denied==7
    return {'dynamic_tools':[t['name'] for t in TOOLS],'allowed_reads':sorted(READ_PATHS),'allowed_write':'actions/result.json','append_allowed':False,'offline_denied_operations':denied,'native_child_creation':'max_depth zero; any native child activity fails the gate','native_shell_enabled':False,'pf_dynamic_tool_present':False,'mcp_enabled':False}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=('preflight','execute','bridge'))
    parser.add_argument('--arm',choices=('fixture','production'))
    parser.add_argument('--release',type=Path)
    args=parser.parse_args()
    if args.mode=='bridge':
        with (PRIVATE/args.arm/'raw.jsonl').open('x') as capture:
            return CapturedReadOnly(capture).run(sys.stdin.read())
    capabilities=tool_checks()
    if args.mode=='preflight':
        assert not (PRIVATE/'attempts.json').exists() and not (PRIVATE/'config/codex/auth.json').exists()
        (PRIVATE/'config/codex').mkdir(parents=True,exist_ok=True,mode=0o700)
        os.chmod(PRIVATE,0o700)
        cwd=PRIVATE/'preflight'
        cwd.mkdir(exist_ok=True)
        original.existing.client=original.client
        original.existing.AGENT_CONFIG={'agents.max_depth':0,'agents.max_concurrent_threads_per_session':None,'agents.default_subagent_model':None,'agents.default_subagent_reasoning_effort':None}
        measured=original.existing.configuration(harness.Codex().environment(PRIVATE/'config',os.environ.copy()),cwd,codex_agent)
        measured.update(capabilities)
        measured.update({'limit_meaning':'max_depth zero refuses native child creation','credentials_accessed':False,'native_contexts_started':0,'requested_native_sandbox':readonly_policy(cwd),'requested_runtime_roots':[]})
        (RECORD/'preflight.json').write_text(json.dumps(measured,indent=2)+'\n')
        print(json.dumps(measured))
        return
    freeze=json.loads((RECORD/'freeze.json').read_text())
    release=json.loads(args.release.read_text())
    assert release['approved'] is True and release['freeze_sha256']==sha(RECORD/'freeze.json')
    assert release['followup_contexts_max']==2 and release['task_created_contexts_max']==4 and release['task_inference_turns_max']==2
    assert freeze['source_refresh_complete'] is True
    assert sha(INITIAL/'freeze.json')==freeze['initial_freeze_sha256']
    assert sha(INITIAL/'result.json')==freeze['initial_result_sha256']
    initial_result=json.loads((INITIAL/'result.json').read_text())
    assert initial_result['created_contexts']==2 and initial_result['turn_start_requests']==0
    for name,digest in freeze['methods'].items():
        assert sha(RECORD/name)==digest
    for name,digest in freeze['initial_methods'].items():
        assert sha(INITIAL/name)==digest
    assert sha(INITIAL/'consumer-prompt.txt')==freeze['consumer_prompt_sha256']
    assert sha(RECORD/'matrix.json')==freeze['matrix_sha256']
    for name,digest in freeze['source'].items():
        assert sha(RECORD/'source'/name)==digest
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=PRODUCT,text=True).strip()==freeze['product_revision']
    assert not subprocess.check_output(['git','status','--porcelain'],cwd=PRODUCT)
    assert sha(Path(shutil.which('codex')))==freeze['native_client']['sha256']
    for name,digest in freeze['owners'].items():
        assert sha(PRODUCT/'evals/diagram-following'/name)==digest
    assert not WORKSPACES.exists() and not (PRIVATE/'attempts.json').exists()
    credential=PRIVATE/'config/codex/auth.json'
    assert not credential.exists()
    attempts=[]
    try:
        shutil.copyfile('/home/mike1/.codex/auth.json',credential)
        os.chmod(credential,0o600)
        env=harness.Codex().environment(PRIVATE/'config',os.environ.copy())
        assert harness.Codex().preflight(PRIVATE/'config',WORKSPACES,(INITIAL/'source',)) is None
        for arm in ('fixture','production'):
            workspace=WORKSPACES/arm
            workspace.mkdir(parents=True)
            shutil.copytree(RECORD/'source',workspace/'source')
            row=next(r for r in json.loads((RECORD/'matrix.json').read_text()) if r['harness']=='codex' and r['profile']==arm)
            for name,digest in row['bundles'].items():
                assert sha(RECORD/row['bundle_directory']/name)==digest
            shutil.copytree(RECORD/row['bundle_directory'],workspace/'bundles')
            capture=PRIVATE/arm
            capture.mkdir(mode=0o700)
            began=time.monotonic()
            with (capture/'bridge.jsonl').open('x') as out,(capture/'stderr.log').open('x') as err:
                p=subprocess.Popen([sys.executable,str(Path(__file__)),'bridge','--arm',arm],cwd=workspace,env=env,stdin=subprocess.PIPE,stdout=out,stderr=err,text=True,start_new_session=True)
                try:
                    p.communicate((INITIAL/'consumer-prompt.txt').read_text(),timeout=300)
                    status=p.returncode
                except subprocess.TimeoutExpired:
                    os.killpg(p.pid,signal.SIGKILL)
                    p.wait()
                    status='timeout'
                finally:
                    if p.poll() is None:
                        os.killpg(p.pid,signal.SIGKILL)
                        p.wait()
            attempts.append({'arm':arm,'exit_status':status,'elapsed_seconds':round(time.monotonic()-began,3),'raw_sha256':sha(capture/'raw.jsonl'),'bridge_sha256':sha(capture/'bridge.jsonl'),'stderr_sha256':sha(capture/'stderr.log')})
            (PRIVATE/'attempts.json').write_text(json.dumps(attempts,indent=2)+'\n')
            events=[json.loads(line) for line in (capture/'raw.jsonl').read_text().splitlines()]
            if any(e.get('params',{}).get('item',{}).get('type')=='subAgentActivity' and e['params']['item'].get('kind')=='started' for e in events):
                break
    finally:
        credential.unlink(missing_ok=True)
    print(json.dumps({'attempted_followup_arms':len(attempts),'copied_auth_removed':not credential.exists(),'native_cost_usd':None}))
if __name__=='__main__':
    sys.exit(main())
