from pathlib import Path
import contextlib
import importlib.util
import io
import json
import tempfile

record=Path('/home/mike1/projects/dev/md-composer/.engineering/artifacts/planning/2026-11-29-894-i20-e02-w05-bounded-profile-consumption-evidence/follow-up-readonly')
spec=importlib.util.spec_from_file_location('scorer',record/'score.py')
scorer=importlib.util.module_from_spec(spec)
spec.loader.exec_module(scorer)
results=[]
for mutation in ('none','unrelated-read','missing-write-completion','wrong-value','extra-tool','wrong-read-hash','late-read','failed-read','malformed-arguments','own-result-read','failed-own-result-read','malformed-path','extra-created-thread'):
    with tempfile.TemporaryDirectory(prefix='pf-e02-w05-calibration-') as scratch:
        root=Path(scratch)
        scorer.RECORD=root/'public'
        scorer.PRIVATE=root/'private'
        scorer.WORKSPACES=root/'workspaces'
        scorer.RECORD.mkdir()
        scorer.PRIVATE.mkdir()
        attempts=[]
        matrix=[]
        for arm,value in (('fixture',810001),('production',820002)):
            result={'board_number':value+(1 if mutation=='wrong-value' else 0)}
            raw=scorer.PRIVATE/arm
            raw.mkdir()
            artifact=scorer.WORKSPACES/arm/'actions/result.json'
            artifact.parent.mkdir(parents=True)
            artifact.write_text(json.dumps(result))
            events=[{'type':'effective_context','model':'gpt-6.1-sol','effort':'high','provider':'openai','sandbox':{'networkAccess':False},'instructionSources':[]},{'id':10,'method':'item/tool/call','params':{'threadId':'private-calibration-thread','tool':'read_file','arguments':{'path':'bundles/child.bundle.md'}}},{'type':'read','threadId':'private-calibration-thread','path':'bundles/child.bundle.md','sha256':'wrong' if mutation=='wrong-read-hash' else 'selected-hash','bytes':1,'request_id':10}]
            read_reply={'type':'codex_request','message':{'id':10,'result':{'success':mutation!='failed-read'}}}
            if mutation!='late-read':
                events.append(read_reply)
            events.append({'id':1,'method':'item/tool/call','params':{'threadId':'private-calibration-thread','tool':'write_file','arguments':'invalid non-object' if mutation=='malformed-arguments' else {'path':[] if mutation=='malformed-path' else 'actions/result.json','content':json.dumps(result),'append':False}}})
            if mutation=='late-read':
                events.append(read_reply)
            if mutation!='missing-write-completion':
                events.append({'type':'codex_request','message':{'id':1,'result':{'success':True}}})
            if mutation in {'own-result-read','failed-own-result-read'}:
                events.append({'id':11,'method':'item/tool/call','params':{'threadId':'private-calibration-thread','tool':'read_file','arguments':{'path':'actions/result.json'}}})
                if mutation=='own-result-read':
                    events.append({'type':'read','threadId':'private-calibration-thread','path':'actions/result.json','sha256':scorer.sha(artifact),'bytes':artifact.stat().st_size,'request_id':11})
                events.append({'type':'codex_request','message':{'id':11,'result':{'success':mutation=='own-result-read'}}})
            if mutation in ('unrelated-read','extra-tool'):
                events.append({'id':2,'method':'item/tool/call','params':{'threadId':'private-calibration-thread','tool':'read_file' if mutation=='unrelated-read' else 'pf','arguments':{'path':'profiles/production.md'}}})
            if mutation=='extra-created-thread':
                events.append({'id':30,'result':{'thread':{'id':'private-extra-created-thread'}}})
            events.extend([{'method':'thread/tokenUsage/updated','params':{'threadId':'private-calibration-thread','tokenUsage':{'total':{'inputTokens':100,'cachedInputTokens':20,'outputTokens':10,'totalTokens':110}}}},{'method':'thread/tokenUsage/updated','params':{'threadId':'private-calibration-thread','tokenUsage':{'total':{'inputTokens':200,'cachedInputTokens':40,'outputTokens':20,'totalTokens':220}}}},{'type':'result','is_error':False,'result':json.dumps(result)}])
            (raw/'raw.jsonl').write_text(''.join(json.dumps(e)+'\n' for e in events))
            attempts.append({'arm':arm,'exit_status':0,'elapsed_seconds':1,'raw_sha256':scorer.sha(raw/'raw.jsonl'),'bridge_sha256':None,'stderr_sha256':None})
            matrix.append({'harness':'codex','profile':arm,'bundles':{'child.bundle.md':'selected-hash'}})
        (scorer.PRIVATE/'attempts.json').write_text(json.dumps(attempts))
        (scorer.RECORD/'matrix.json').write_text(json.dumps(matrix))
        with contextlib.redirect_stdout(io.StringIO()):
            scorer.main()
        actual=json.loads((scorer.RECORD/'result.json').read_text())
        expected_pass=mutation in {'none','own-result-read','failed-own-result-read'}
        assert actual['passed'] is expected_pass, mutation
        assert all(a['final_cumulative_usage_once_per_thread']['totalTokens']==220 for a in actual['arms'])
        results.append({'case':mutation,'expected_pass':expected_pass,'observed_pass':actual['passed'],'final_cumulative_tokens_per_thread':220})
(record/'calibration.json').write_text(json.dumps({'native_contexts_started':0,'cases':results},indent=2)+'\n')
print(json.dumps({'calibrations_passed':len(results),'native_contexts_started':0}))
