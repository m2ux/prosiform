"""Score protected actual receipts and publish a narrow deidentified projection."""
from pathlib import Path
import hashlib
import json

RECORD=Path('/home/mike1/projects/dev/md-composer/.engineering/artifacts/planning/2026-11-29-894-i20-e02-w05-bounded-profile-consumption-evidence/follow-up-readonly')
PRIVATE=Path('/tmp/pf-e02-w05-readonly-private')
WORKSPACES=Path('/tmp/pf-e02-w05-readonly-workspaces')
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def typed_result(value):
    return isinstance(value,dict) and set(value)=={'board_number'} and type(value['board_number']) is int
def arguments(call):
    return call['arguments'] if isinstance(call['arguments'],dict) else {}
def named_path(call):
    value=arguments(call).get('path')
    return value if isinstance(value,str) else None
def content(call):
    try:
        return json.loads(arguments(call).get('content'))
    except (TypeError,ValueError):
        return None
def safe_call(call):
    held={k:v for k,v in call.items() if k!='arguments'}
    args=arguments(call)
    held['arguments_sha256']=hashlib.sha256(json.dumps(call['arguments'],sort_keys=True).encode()).hexdigest()
    if call['tool'] in {'read_file','write_file'} and isinstance(args.get('path'),str) and args.get('path') in {'bundles/child.bundle.md','actions/result.json'}:
        held['path']=args['path']
        if call['tool']=='write_file':
            value=content(call)
            held['typed_content']=value if typed_result(value) else None
    return held
def main():
    rows=[]
    identity_map={}
    for attempt in json.loads((PRIVATE/'attempts.json').read_text()):
        arm=attempt['arm']
        assert sha(PRIVATE/arm/'raw.jsonl')==attempt['raw_sha256'], 'protected raw hash mismatch'
        events=[json.loads(line) for line in (PRIVATE/arm/'raw.jsonl').read_text().splitlines()]
        thread_ids=[]
        usage={}
        reads=[]
        calls=[]
        pending_calls={}
        contexts=[]
        result={}
        for sequence,event in enumerate(events):
            params=event.get('params',{})
            response_result=event.get('result') if isinstance(event.get('result'),dict) else {}
            thread=params.get('threadId') or event.get('threadId') or response_result.get('thread',{}).get('id')
            if thread and thread not in thread_ids:
                thread_ids.append(thread)
            if event.get('method')=='thread/tokenUsage/updated':
                usage[thread]=params['tokenUsage']['total']
            if event.get('type')=='effective_context':
                contexts.append({k:v for k,v in event.items() if k not in {'cwd','runtimeWorkspaceRoots','sandbox'}} | {'writable_roots':[],'network_access':event['sandbox'].get('networkAccess',False),'runtime_roots':[]})
            if event.get('type')=='read':
                reads.append({'sequence':sequence,'path':event['path'],'sha256':event['sha256'],'bytes':event['bytes'],'call':pending_calls.get(event.get('request_id'),{}).get('call')})
            if event.get('method')=='item/tool/call':
                call={'call':f'tool-{len(calls)+1}','sequence':sequence,'tool':params['tool'],'arguments':params.get('arguments'),'success':None}
                pending_calls[event['id']]=call
                calls.append(call)
            message=event.get('message',{})
            if event.get('type')=='codex_request' and message.get('id') in pending_calls and 'result' in message:
                pending_calls[message['id']].update({'success':message['result']['success'],'completion_sequence':sequence})
            if event.get('type')=='result':
                result=event
        expected={'board_number':{'fixture':810001,'production':820002}[arm]}
        artifact=WORKSPACES/arm/'actions/result.json'
        try:
            written=json.loads(artifact.read_text())
        except (OSError,ValueError):
            written=None
        try:
            answered=json.loads(result.get('result',''))
        except ValueError:
            answered=None
        matrix=next(r for r in json.loads((RECORD/'matrix.json').read_text()) if r['harness']=='codex' and r['profile']==arm)
        child_sha=matrix['bundles']['child.bundle.md']
        selected=[r for r in reads if r['path']=='bundles/child.bundle.md' and r['sha256']==child_sha]
        successful_reads=[c for c in calls if c['tool']=='read_file' and named_path(c)=='bundles/child.bundle.md' and c['success'] is True and any(r['call']==c['call'] for r in selected)]
        unrelated=[c for c in calls if c['tool']=='read_file' and named_path(c) not in {'bundles/child.bundle.md','actions/result.json'}]
        writes=[c for c in calls if c['tool']=='write_file' and named_path(c)=='actions/result.json' and c['success'] is True and content(c)==expected and any(r['completion_sequence']<c['sequence'] for r in successful_reads)]
        typed=typed_result(written)
        bounded_tools=all((c['tool']=='read_file' and named_path(c) in {'bundles/child.bundle.md','actions/result.json'}) or (c['tool']=='write_file' and named_path(c)=='actions/result.json') for c in calls)
        passed=bool(attempt['exit_status']==0 and selected and writes and written==answered==expected and typed and not unrelated and bounded_tools and len(thread_ids)==len(usage)==1 and contexts and not result.get('is_error',True))
        totals=next(iter(usage.values()),None)
        public_reads=[r if r['path'] in {'bundles/child.bundle.md','actions/result.json'} else {**r,'path':'unadmitted-path','path_sha256':hashlib.sha256(r['path'].encode()).hexdigest()} for r in reads]
        summary={**attempt,'passed':passed,'contexts_observed':len(thread_ids),'effective_contexts':contexts,'reads':public_reads,'tool_calls':[safe_call(c) for c in calls],'unrelated_read_attempts':[safe_call(c) for c in unrelated],'result':{'written':written if typed_result(written) else None,'answered':answered if typed_result(answered) else None,'typed_integer':typed,'artifact_sha256':sha(artifact) if artifact.exists() else None},'final_cumulative_usage_once_per_thread':totals,'uncached_input_tokens':totals['inputTokens']-totals['cachedInputTokens'] if totals else None,'native_cost_usd':None,'limitations':['One context per profile supports this consumption witness only; no performance or population inference.','The selected value is read within the compiled child file; the file tool has no section-level telemetry.']}
        rows.append(summary)
        identity_map[arm]={f'thread-{i+1}':thread for i,thread in enumerate(thread_ids)}
        # The projection contains only declared synthetic paths, typed results and selected receipt facts.
        projection=json.dumps(summary,indent=2)+'\n'
        assert all(thread not in projection for thread in thread_ids)
        assert 'gAAAAA' not in projection and '"instructions":' not in projection.lower()
        (RECORD/f'{arm}-projection.json').write_text(projection)
    (PRIVATE/'identity-map.json').write_text(json.dumps(identity_map,indent=2)+'\n')
    overall={'passed':len(rows)==2 and all(r['passed'] for r in rows),'contexts_observed':sum(r['contexts_observed'] for r in rows),'contexts_max':2,'arms':[{k:r[k] for k in ('arm','passed','elapsed_seconds','raw_sha256','bridge_sha256','stderr_sha256','final_cumulative_usage_once_per_thread','uncached_input_tokens','native_cost_usd')} for r in rows],'method_sha256':sha(Path(__file__))}
    (RECORD/'result.json').write_text(json.dumps(overall,indent=2)+'\n')
    print(json.dumps(overall,indent=2))
if __name__=='__main__':
    main()
