"""Observe the frozen compiled child with the product's native Codex bridge."""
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
import time
sys.dont_write_bytecode=True

RECORD=Path('/home/mike1/projects/dev/md-composer/.engineering/artifacts/planning/2026-11-29-894-i20-e02-w05-bounded-profile-consumption-evidence')
PRODUCT=Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/main')
PRIVATE=Path('/tmp/pf-e02-w05-private')
WORKSPACES=Path('/tmp/pf-e02-w05-workspaces')
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
sys.path.insert(0,str(PRODUCT/'src'))
sys.path.insert(0,str(PRODUCT/'evals/diagram-following'))
import harness
import codex_agent
codex_agent.CONFIG.update({'sandbox_workspace_write.exclude_tmpdir_env_var':True,'sandbox_workspace_write.exclude_slash_tmp':True,'sandbox_workspace_write.network_access':False})
spec=importlib.util.spec_from_file_location('existing',RECORD.parents[0]/'2026-11-26-prosiform-preset-architecture/changed-pick-run.py')
existing=importlib.util.module_from_spec(spec)
spec.loader.exec_module(existing)

class Captured(codex_agent.Bridge):
    """Capture actual event and read bytes outside all consumer writable roots."""
    def __init__(self, capture):
        super().__init__(client(),'gpt-6.1-sol','high',100000)
        self.capture=capture
        self.active_call_id=None
    def handle_tool(self,event):
        self.active_call_id=event['id']
        try:
            return super().handle_tool(event)
        finally:
            self.active_call_id=None
    def emit(self,event):
        if event.get('type')=='read':
            path=codex_agent.workspace_path(self.root,event['path'])
            event={**event,'sha256':sha(path),'bytes':path.stat().st_size,'request_id':self.active_call_id}
        self.capture.write(json.dumps(event)+'\n')
        self.capture.flush()
        super().emit(event)
    def thread_readback(self,result):
        super().thread_readback(result)
        assert result['modelProvider']=='openai', 'unexpected provider'
        assert result['approvalPolicy']=='never', 'unexpected approval policy'
        assert Path(result['cwd']).resolve()==self.root
        assert result['runtimeWorkspaceRoots']==[str(self.root)]
        sandbox=result['sandbox']
        assert sandbox['type']=='workspaceWrite'
        roots=[Path(p).resolve() for p in sandbox['writableRoots']]
        assert roots==[self.root], ('unexpected effective writable roots',roots)
        assert not sandbox.get('networkAccess',False)
        assert sandbox.get('excludeSlashTmp') is True
        assert sandbox.get('excludeTmpdirEnvVar') is True
        assert not PRIVATE.is_relative_to(self.root)
        self.emit({'type':'effective_context','model':result['model'],'effort':result['reasoningEffort'],'provider':result['modelProvider'],'cwd':str(self.root),'runtimeWorkspaceRoots':result['runtimeWorkspaceRoots'],'sandbox':sandbox,'approvalPolicy':result['approvalPolicy'],'instructionSources':result.get('instructionSources',[])})
    def notice(self,event):
        item=event.get('params',{}).get('item',{})
        if item.get('type')=='subAgentActivity' and item.get('kind')=='started':
            raise codex_agent.ProtocolError('unexpected child context; no further arm permitted')
        return super().notice(event)

def client():
    return [str(Path(shutil.which('codex'))),'--config','model_provider="openai"','--config','agents.max_depth=0']

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=('preflight','execute','bridge'))
    parser.add_argument('--arm',choices=('fixture','production'))
    parser.add_argument('--release',type=Path)
    args=parser.parse_args()
    if args.mode=='bridge':
        with (PRIVATE/args.arm/'raw.jsonl').open('x') as capture:
            return Captured(capture).run(sys.stdin.read())
    freeze=json.loads((RECORD/'freeze.json').read_text())
    assert sha(Path(__file__))==freeze['methods']['observe.py']
    assert subprocess.check_output(['codex','--version'],text=True).strip()==freeze['native_client']['version']
    assert sha(Path(shutil.which('codex')))==freeze['native_client']['sha256']
    if args.mode=='preflight':
        assert not (PRIVATE/'attempts.json').exists()
        assert not (PRIVATE/'config/codex/auth.json').exists()
        PRIVATE.mkdir(mode=0o700,exist_ok=True)
        config=PRIVATE/'config'
        (config/'codex').mkdir(parents=True,mode=0o700,exist_ok=True)
        cwd=PRIVATE/'preflight'
        cwd.mkdir(exist_ok=True)
        env=harness.Codex().environment(config,os.environ.copy())
        existing.client=client
        existing.AGENT_CONFIG={'agents.max_depth':0,'agents.max_concurrent_threads_per_session':None,'agents.default_subagent_model':None,'agents.default_subagent_reasoning_effort':None}
        measured=existing.configuration(env,cwd,codex_agent)
        measured.update({'credentials_accessed':False,'model_threads_started':0,'native_client_version':freeze['native_client']['version'],'limit_meaning':'max_depth zero refuses native child contexts'})
        (RECORD/'preflight.json').write_text(json.dumps(measured,indent=2)+'\n')
        print(json.dumps(measured))
        return
    release=json.loads(args.release.read_text())
    assert release['approved'] is True
    assert release['freeze_sha256']==sha(RECORD/'freeze.json')
    assert release['contexts_max']==2
    for name,digest in freeze['methods'].items():
        assert sha(RECORD/name)==digest
    assert sha(RECORD/'consumer-prompt.txt')==freeze['consumer_prompt_sha256']
    assert sha(RECORD/'matrix.json')==freeze['matrix_sha256']
    for name,digest in freeze['source'].items():
        assert sha(RECORD/'source'/name)==digest
    for path in (PRODUCT/'evals/diagram-following/harness.py',PRODUCT/'evals/diagram-following/codex_agent.py',RECORD.parents[0]/'2026-11-26-prosiform-preset-architecture/changed-pick-run.py'):
        assert sha(path)==freeze['owners'][path.name]
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=PRODUCT,text=True).strip()==freeze['product_revision']
    assert not subprocess.check_output(['git','status','--porcelain'],cwd=PRODUCT)
    assert not WORKSPACES.exists()
    assert not (PRIVATE/'attempts.json').exists()
    config=PRIVATE/'config'
    credential=config/'codex/auth.json'
    assert not credential.exists()
    try:
        shutil.copyfile('/home/mike1/.codex/auth.json',credential)
        os.chmod(credential,0o600)
        env=harness.Codex().environment(config,os.environ.copy())
        assert harness.Codex().preflight(config,WORKSPACES,(RECORD/'source',)) is None
        attempts=[]
        for arm in freeze['arm_order']:
            workspace=WORKSPACES/arm
            workspace.mkdir(parents=True)
            # Source profiles keep the deferred links faithful; only selected bundles vary.
            shutil.copytree(RECORD/'source',workspace,dirs_exist_ok=True)
            row=next(r for r in json.loads((RECORD/'matrix.json').read_text()) if r['harness']=='codex' and r['profile']==arm)
            for name,digest in row['bundles'].items():
                assert sha(RECORD/row['bundle_directory']/name)==digest
            shutil.copytree(RECORD/row['bundle_directory'],workspace/'bundles')
            capture=PRIVATE/arm
            capture.mkdir(mode=0o700)
            argv=[sys.executable,str(Path(__file__)),'bridge','--arm',arm]
            began=time.monotonic()
            with (capture/'bridge.jsonl').open('x') as out,(capture/'stderr.log').open('x') as err:
                p=subprocess.Popen(argv,cwd=workspace,env=env,stdin=subprocess.PIPE,stdout=out,stderr=err,text=True,start_new_session=True)
                try:
                    p.communicate((RECORD/'consumer-prompt.txt').read_text(),timeout=300)
                    status=p.returncode
                except subprocess.TimeoutExpired:
                    os.killpg(p.pid,signal.SIGKILL)
                    p.wait()
                    status='timeout'
                finally:
                    if p.poll() is None:
                        os.killpg(p.pid,signal.SIGKILL)
                        p.wait()
            attempts.append({'arm':arm,'exit_status':status,'elapsed_seconds':round(time.monotonic()-began,3),'raw_sha256':sha(capture/'raw.jsonl') if (capture/'raw.jsonl').exists() else None,'bridge_sha256':sha(capture/'bridge.jsonl'),'stderr_sha256':sha(capture/'stderr.log')})
            (PRIVATE/'attempts.json').write_text(json.dumps(attempts,indent=2)+'\n')
            events=[json.loads(line) for line in (capture/'bridge.jsonl').read_text().splitlines()]
            result=next((e for e in reversed(events) if e.get('type')=='result'),{})
            # A failed first arm consumes its slot; an unexpected child ends the unit.
            if result.get('usage',{}).get('threads',0)>1 or 'unexpected child context' in result.get('result',''):
                break
    finally:
        credential.unlink(missing_ok=True)
    print(json.dumps({'attempted_arms':len(attempts),'raw_captures':'local protected files','native_cost_usd':None}))

if __name__=='__main__':
    sys.exit(main())
