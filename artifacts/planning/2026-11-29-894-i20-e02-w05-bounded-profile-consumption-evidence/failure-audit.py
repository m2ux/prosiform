"""Project pre-turn native isolation failures without changing the frozen scorer."""
from pathlib import Path
import hashlib
import json
import shutil

RECORD=Path('/home/mike1/projects/dev/md-composer/.engineering/artifacts/planning/2026-11-29-894-i20-e02-w05-bounded-profile-consumption-evidence')
PRIVATE=Path('/tmp/pf-e02-w05-private')
WORKSPACES=Path('/tmp/pf-e02-w05-workspaces')
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    assert not (PRIVATE/'config/codex/auth.json').exists()
    freeze=json.loads((RECORD/'freeze.json').read_text())
    assert all(sha(RECORD/name)==digest for name,digest in freeze['methods'].items())
    for name in ('result.json','fixture-projection.json','production-projection.json'):
        target=RECORD/('frozen-scorer-result.json' if name=='result.json' else 'frozen-'+name)
        assert not target.exists()
        shutil.copyfile(RECORD/name,target)
    rows=[]
    identities={}
    for attempt in json.loads((PRIVATE/'attempts.json').read_text()):
        arm=attempt['arm']
        capture=PRIVATE/arm
        for name,key in (('raw.jsonl','raw_sha256'),('bridge.jsonl','bridge_sha256'),('stderr.log','stderr_sha256')):
            assert sha(capture/name)==attempt[key]
        events=[json.loads(line) for line in (capture/'raw.jsonl').read_text().splitlines()]
        requests={}
        facts=[]
        thread_ids=[]
        turn_starts=0
        for sequence,event in enumerate(events):
            message=event.get('message',{})
            if event.get('type')=='codex_request' and message.get('method')=='thread/start':
                requests[message['id']]={'sequence':sequence,'params':message['params']}
            if event.get('type')=='codex_request' and message.get('method')=='turn/start':
                turn_starts+=1
            if event.get('id') in requests and isinstance(event.get('result'),dict):
                result=event['result']
                if 'thread' not in result:
                    continue
                request=requests[event['id']]
                params=request['params']
                thread_ids.append(result['thread']['id'])
                sandbox=result['sandbox']
                assert result['model']=='gpt-6.1-sol' and result['reasoningEffort']=='high' and result['modelProvider']=='openai'
                assert sandbox=={'type':'readOnly','networkAccess':False}
                assert result['runtimeWorkspaceRoots']==[]
                assert params['runtimeWorkspaceRoots']==[str(WORKSPACES/arm)]
                facts.append({'context':f'thread-{len(thread_ids)}','request_sequence':request['sequence'],'readback_sequence':sequence,'request_keys':sorted(params),'requested':{'model':params['model'],'allow_provider_model_fallback':params['allowProviderModelFallback'],'sandbox':params['sandbox'],'runtime_workspace_roots':['consumer workspace'],'approval_policy':params['approvalPolicy'],'ephemeral':params['ephemeral'],'exclude_slash_tmp_config':params['config']['sandbox_workspace_write.exclude_slash_tmp'],'exclude_tmpdir_config':params['config']['sandbox_workspace_write.exclude_tmpdir_env_var']},'effective':{'model':result['model'],'effort':result['reasoningEffort'],'provider':result['modelProvider'],'sandbox':sandbox,'runtime_workspace_roots':result['runtimeWorkspaceRoots'],'cwd_matches_consumer_workspace':result['cwd']==str(WORKSPACES/arm),'instruction_source_count':len(result.get('instructionSources',[]))}})
        tokens=[e for e in events if e.get('method')=='thread/tokenUsage/updated']
        reads=[e for e in events if e.get('type')=='read']
        tools=[e for e in events if e.get('method')=='item/tool/call']
        assert len(thread_ids)==1 and turn_starts==len(tokens)==len(reads)==len(tools)==0
        row={**attempt,'passed':False,'failure':'effective-root readback gate before inference','created_contexts':len(thread_ids),'thread_start_receipts':facts,'turn_start_requests':turn_starts,'actual_field_reads':len(reads),'dynamic_tool_calls':len(tools),'native_usage_events':len(tokens),'final_cumulative_usage_once_per_thread':None,'cached_input_tokens':None,'uncached_input_tokens':None,'output_tokens':None,'native_cost_usd':None,'copied_auth_removed':True,'diagnosis':'Thread/start requested legacy workspace-write plus runtime roots; actual readback is readOnly with no runtime roots. The guard stops before the base bridge submits turn/start sandboxPolicy. This observation does not establish platform inability or field consumption.'}
        public=json.dumps(row,indent=2)+'\n'
        assert all(identity not in public for identity in thread_ids)
        assert 'gAAAAA' not in public
        (RECORD/f'{arm}-projection.json').write_text(public)
        rows.append(row)
        identities[arm]={f'thread-{i+1}':identity for i,identity in enumerate(thread_ids)}
    (PRIVATE/'created-thread-map.json').write_text(json.dumps(identities,indent=2)+'\n')
    result={'passed':False,'acceptance':'AC8 incomplete: no native selected-field consumption','created_contexts':sum(r['created_contexts'] for r in rows),'contexts_max':2,'turn_start_requests':sum(r['turn_start_requests'] for r in rows),'actual_field_reads':0,'dynamic_tool_calls':0,'native_usage_events':0,'final_cumulative_usage_once_per_thread':None,'native_cost_usd':None,'elapsed_seconds_total':round(sum(r['elapsed_seconds'] for r in rows),3),'arms':[{k:r[k] for k in ('arm','passed','exit_status','elapsed_seconds','raw_sha256','bridge_sha256','stderr_sha256','created_contexts')} for r in rows],'frozen_scorer_result_sha256':sha(RECORD/'frozen-scorer-result.json'),'frozen_scorer_limit':'The frozen scorer discovers thread identities in turn/tool/read events; pre-turn created threads are absent from that counter. Its failed output is retained exactly; this separate audit counts actual thread/start response identities.','failure_audit_method_sha256':sha(Path(__file__)),'next_step':'Offline reconcile thread/start permission readback and turn/start sandboxPolicy sequencing; validate with protocol fixtures. Any native follow-up needs a separately approved explicit context cap.'}
    (RECORD/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':
    main()
