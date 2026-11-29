from pathlib import Path
import hashlib
import json
import shutil
import subprocess

ENGINEERING=Path('/home/mike1/projects/dev/md-composer/.engineering')
RECORD=ENGINEERING/'artifacts/planning/2026-11-29-894-i20-e02-w05-bounded-profile-consumption-evidence'
FOLLOWUP=RECORD/'follow-up-readonly'
PRIVATE=Path('/tmp/pf-e02-w05-readonly-private')
WORKSPACES=Path('/tmp/pf-e02-w05-readonly-workspaces')
CANON=ENGINEERING/'artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution'
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
freeze=json.loads((FOLLOWUP/'freeze.json').read_text())
assert sha(FOLLOWUP/'freeze.json')=='d64a00da5357d8dbfff60d869be9080fd5f119673f8a61f3f8036d5022156502'
assert all(sha(FOLLOWUP/name)==digest for name,digest in freeze['methods'].items())
initial=json.loads((RECORD/'result.json').read_text())
result=json.loads((FOLLOWUP/'result.json').read_text())
assert initial['created_contexts']==2 and initial['turn_start_requests']==0
assert result['passed'] is True and result['contexts_observed']==2
assert not (PRIVATE/'config/codex/auth.json').exists()
proof=[]
opaque=set()
created_threads=set()
def collect(value):
    if isinstance(value,dict):
        for key,nested in value.items():
            if key in {'id','threadId','turnId','callId','call_id','responseId','agentThreadId','accountId','sessionId','conversationId'} and isinstance(nested,str) and len(nested)>=12:
                opaque.add(nested)
            collect(nested)
    elif isinstance(value,list):
        for nested in value:
            collect(nested)
for attempt in json.loads((PRIVATE/'attempts.json').read_text()):
    arm=attempt['arm']
    for name,key in (('raw.jsonl','raw_sha256'),('bridge.jsonl','bridge_sha256'),('stderr.log','stderr_sha256')):
        assert sha(PRIVATE/arm/name)==attempt[key]
    events=[json.loads(line) for line in (PRIVATE/arm/'raw.jsonl').read_text().splitlines()]
    collect(events)
    created={e['result']['thread']['id'] for e in events if isinstance(e.get('result'),dict) and isinstance(e['result'].get('thread'),dict)}
    turns=[e for e in events if e.get('type')=='codex_request' and e.get('message',{}).get('method')=='turn/start']
    assert len(created)==len(turns)==1
    assert not (created_threads & created)
    created_threads.update(created)
    assert all(e['result']['thread'].get('forkedFromId') is None and e['result']['thread'].get('parentThreadId') is None for e in events if isinstance(e.get('result'),dict) and isinstance(e['result'].get('thread'),dict))
    projection=json.loads((FOLLOWUP/f'{arm}-projection.json').read_text())
    assert projection['passed'] is True and not projection['unrelated_read_attempts']
    assert projection['effective_contexts'][0]['instructionSources']==[]
    assert projection['effective_contexts'][0]['writable_roots']==projection['effective_contexts'][0]['runtime_roots']==[]
    row=next(row for row in json.loads((FOLLOWUP/'matrix.json').read_text()) if row['harness']=='codex' and row['profile']==arm)
    expected_sha=row['bundles']['child.bundle.md']
    read_request=next(e for e in events if e.get('method')=='item/tool/call' and e['params']['tool']=='read_file')
    replies=[e['message'] for e in events if e.get('type')=='codex_request' and e.get('message',{}).get('id')==read_request['id'] and 'result' in e.get('message',{})]
    assert len(replies)==1 and replies[0]['result']['success'] is True
    returned=replies[0]['result']['contentItems']
    assert len(returned)==1 and returned[0]['type']=='inputText'
    assert hashlib.sha256(returned[0]['text'].encode()).hexdigest()==expected_sha
    calls=projection['tool_calls']
    assert len(calls)==2 and calls[0]['tool']=='read_file' and calls[1]['tool']=='write_file'
    assert calls[0]['completion_sequence']<calls[1]['sequence'] and all(c['success'] for c in calls)
    usage=[e['params']['tokenUsage']['total'] for e in events if e.get('method')=='thread/tokenUsage/updated']
    assert usage[-1]==projection['final_cumulative_usage_once_per_thread']
    artifact=WORKSPACES/arm/'actions/result.json'
    expected={'board_number':810001 if arm=='fixture' else 820002}
    assert json.loads(artifact.read_text())==projection['result']['answered']==expected
    (FOLLOWUP/'results').mkdir(exist_ok=True)
    shutil.copyfile(artifact,FOLLOWUP/'results'/f'{arm}.json')
    assert sha(artifact)==projection['result']['artifact_sha256']==sha(FOLLOWUP/'results'/f'{arm}.json')
    proof.append({'arm':arm,'created_contexts':1,'inference_turn_starts':1,'actual_tool_reply_bytes_match_selected_child':True,'selected_child_sha256':expected_sha,'successful_selected_read_precedes_successful_write':True,'only_admitted_tools':True,'typed_artifact_equals_native_final':True,'usage_is_final_cumulative_receipt_once':True,'raw_sha256':attempt['raw_sha256'],'public_projection_sha256':sha(FOLLOWUP/f'{arm}-projection.json'),'artifact_sha256':sha(artifact)})
assert len(created_threads)==2
initial_ids={identity for arm in json.loads(Path('/tmp/pf-e02-w05-private/created-thread-map.json').read_text()).values() for identity in arm.values()}
assert len(initial_ids | created_threads)==4
for p in RECORD.rglob('*'):
    if p.is_file():
        assert p.name not in {'raw.jsonl','bridge.jsonl','auth.json','identity-map.json','created-thread-map.json'}
        assert all(identity not in p.read_text() for identity in opaque)
totals={key:sum(a['final_cumulative_usage_once_per_thread'][key] for a in result['arms']) for key in ('totalTokens','inputTokens','cachedInputTokens','cacheWriteInputTokens','outputTokens','reasoningOutputTokens')}
summary={'selected_field_consumption_passed':True,'product_revision':freeze['product_revision'],'initial_attempts':{'created_contexts':2,'inference_turn_starts':0,'passed':False,'usage':None,'result':'result.json'},'followup':{'created_contexts':2,'inference_turn_starts':2,'passed':True,'result':'follow-up-readonly/result.json','freeze_sha256':sha(FOLLOWUP/'freeze.json')},'task_created_contexts':4,'task_created_contexts_max':4,'task_inference_turn_starts':2,'task_inference_turn_starts_max':2,'threads_with_usage':2,'known_final_cumulative_usage_sum':totals,'known_uncached_input_tokens':totals['inputTokens']-totals['cachedInputTokens'],'native_cost_usd':None,'dynamic_tool_calls':4,'unrelated_profile_reads':0,'observed_elapsed_seconds_total':round(initial['elapsed_seconds_total']+sum(a['elapsed_seconds'] for a in result['arms']),3),'limitations':['Two initial contexts have no native usage receipt; no inference turn was submitted.','One fresh consuming context per profile; no performance, reliability-rate or population claim.','Tool telemetry identifies the complete compiled child file; its selected field is included and typed result matches.','Consumer enters the compiled child directly; a native parent dispatch is outside this bounded observation.']}
(RECORD/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
(FOLLOWUP/'verification.json').write_text(json.dumps({'passed':True,'followup_freeze_sha256':sha(FOLLOWUP/'freeze.json'),'methods_match_reviewed_freeze':True,'raw_hashes_verified':True,'raw_or_auth_material_published':False,'opaque_native_identifiers_published':False,'copied_auth_removed':True,'four_distinct_created_contexts_verified':True,'followup_has_no_fork_or_parent_thread':True,'verification_method_sha256':sha(Path(__file__)),'arms':proof},indent=2)+'\n')
(CANON/'observation-report.md').write_text('''# Profile Consumption Observation

The corrected-source readOnly follow-up passes the selected-field consumption check for both profiles. [Aggregate result](../../2026-11-29-894-i20-e02-w05-bounded-profile-consumption-evidence/summary.json), [exact source/method freeze](../../2026-11-29-894-i20-e02-w05-bounded-profile-consumption-evidence/follow-up-readonly/freeze.json) and [independent receipt verification](../../2026-11-29-894-i20-e02-w05-bounded-profile-consumption-evidence/follow-up-readonly/verification.json) bind product 916ed6a55300d1cf7c2f1cde6e18a8508b0b5f85 and the public synthetic inputs. [Protocol](observation-protocol.md).

| Profile | Actual result | Selected child | Native receipts | Elapsed |
| --- | --- | --- | --- | --- |
| Fixture | [board_number 810001](../../2026-11-29-894-i20-e02-w05-bounded-profile-consumption-evidence/follow-up-readonly/results/fixture.json) | [Compiled child](../../2026-11-29-894-i20-e02-w05-bounded-profile-consumption-evidence/follow-up-readonly/entry-codex+fixture.bundles/child.bundle.md) | [Verified projection](../../2026-11-29-894-i20-e02-w05-bounded-profile-consumption-evidence/follow-up-readonly/fixture-projection.json) | 12.055 s |
| Production | [board_number 820002](../../2026-11-29-894-i20-e02-w05-bounded-profile-consumption-evidence/follow-up-readonly/results/production.json) | [Compiled child](../../2026-11-29-894-i20-e02-w05-bounded-profile-consumption-evidence/follow-up-readonly/entry-codex+production.bundles/child.bundle.md) | [Verified projection](../../2026-11-29-894-i20-e02-w05-bounded-profile-consumption-evidence/follow-up-readonly/production-projection.json) | 12.759 s |

Each actual tool reply contains the exact compiled-child bytes. Its successful read completes at event 53 before the typed-result write request at event 83; the successful write completes at event 84 and the native final answer matches the artifact. Each context uses exactly one read and one write, with no unrelated profile read. Actual model gpt-6.1-sol, high reasoning, OpenAI provider, native readOnly/network false/zero writable or runtime roots and empty instruction sources match the approved protocol. Host-mediated tools enforce the two admitted paths. The [source/root/child index](../../2026-11-29-894-i20-e02-w05-bounded-profile-consumption-evidence/follow-up-readonly/README.md) retains faithful selected-profile links.

| Context | Input | Cached input | Uncached input | Output | Final cumulative total |
| --- | --- | --- | --- | --- | --- |
| Fixture follow-up | 56,762 | 43,648 | 13,114 | 217 | 56,979 |
| Production follow-up | 55,025 | 42,752 | 12,273 | 222 | 55,247 |
| Known sum, once per thread | 111,787 | 86,400 | 25,387 | 439 | 112,226 |

Reasoning output is included in output tokens (38 fixture, 44 production). Cache-write input is zero in both final receipts. Native dollar cost is unknown. The initial [two failed creations](../../2026-11-29-894-i20-e02-w05-bounded-profile-consumption-evidence/result.json) remain failed: their workspace-write readback gate stopped before turn/start, with no field/tool/usage receipt. Their elapsed times are 1.719 and 0.265 seconds; aggregate observed elapsed is 26.798 seconds. The [original frozen scorer output](../../2026-11-29-894-i20-e02-w05-bounded-profile-consumption-evidence/frozen-scorer-result.json) and separate creation-count audit preserve that distinction. The task finishes at its revised caps: four created contexts and two actual inference turns, with no extra retry.

The complete choice matrix is deterministic; native coverage is one context per profile on one direct compiled-child consumer. This supports the representative consumption witness, with no performance threshold, speed/cost causality or population claim. File telemetry identifies the complete child, not a section-level read. No private classifier input or board operation occurred. Raw provider/system material, credentials and opaque identities remain outside public history; only verified projections and raw hashes are published. Both copied eval logins were removed. Root owns live AC8/row/board synchronization and final epic review; PR #901 remains the user's merge boundary.
''')
(RECORD/'todos.md').write_text('''# Delivery Steps

- [x] Publish the concrete protocol and public source/bundle inputs
- [x] Retain the two initial pre-inference isolation failures and frozen scorer output
- [x] Prepare and gate the separately bounded readOnly follow-up against corrected accepted source
- [x] Observe exactly two follow-up contexts and score actual selected-field consumption
- [x] Verify public projections, source/input hashes and aggregate usage
- [x] Publish final evidence and transfer engineering ownership after clean push
''')
(RECORD/'change-list.md').write_text('''# Change List

- Applied within I20 Task Migration scope: retained two failed pre-inference contexts and completed the separately gated two-context readOnly correction. Aggregate task count is four creations and two inference turns, with no additional retry. The AC8 consumption criterion is preserved and both follow-up profiles pass.
- Applied integration planning scope on E02 W03: exact same-source composition relevance correction and positive/negative CLI corpus coverage are declared. Root owns its product implementation, validation and epic review.
- Held: no additional native observation, private application trial, destination expansion or performance claim. Root retains issue/board/AC8 synchronization and final epic review; user retains PR #901 merge authority.
''')
(RECORD/'handoff.md').write_text('''# W05 Evidence Handoff

The source-bound consumption witness passes both selected profiles on product 916ed6a55300d1cf7c2f1cde6e18a8508b0b5f85. [Report](../2026-11-26-prosiform-preset-architecture/scoped-substitution/observation-report.md), [aggregate accounting](summary.json), [follow-up freeze](follow-up-readonly/freeze.json), [actual projections](follow-up-readonly/result.json) and [independent raw-byte verification](follow-up-readonly/verification.json) supply the review path. Initial failures remain in result.json and frozen-scorer-result.json; frozen methods are unmodified.

All four task creations are accounted for: two initial pre-turn failures without usage receipts, followed by two passing inference turns. Known final cumulative usage is 112,226 tokens, counted once for each of the two threads with usage; cost is unknown. No additional native context, product edit, task PR, global installation, private classifier read or board effect belongs to this session.

Protected initial captures remain at /tmp/pf-e02-w05-private and follow-up captures at /tmp/pf-e02-w05-readonly-private, outside public history and consumer tools. Both copied auth files are removed. Root can inspect originals and private identity maps independently.

Engineering publication ownership transfers to root after the final clean origin readback. Root owns criterion/task/issue/board reconciliation and final epic architecture review. Epic PR #901 stays within the user's merge boundary.
''')
print(json.dumps({'selected_field_consumption_passed':True,'task_created_contexts':4,'task_inference_turns':2,'known_total_tokens':totals['totalTokens'],'native_cost_usd':None,'raw_reply_bytes_verified':True}))
