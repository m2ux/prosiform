from pathlib import Path
import hashlib
import json

record=Path('/home/mike1/projects/dev/md-composer/.engineering/artifacts/planning/2026-11-29-894-i20-e02-w05-bounded-profile-consumption-evidence')
private=Path('/tmp/pf-e02-w05-private')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
freeze=json.loads((record/'freeze.json').read_text())
assert all(sha(record/name)==digest for name,digest in freeze['methods'].items())
mapping=json.loads((private/'created-thread-map.json').read_text())
identities=[identity for arm in mapping.values() for identity in arm.values()]
assert len(set(identities))==2
followup_result=record/'follow-up-readonly/result.json'
followup_count=json.loads(followup_result.read_text())['contexts_observed'] if followup_result.exists() else 0
followup_map=Path('/tmp/pf-e02-w05-readonly-private/identity-map.json')
if followup_map.exists():
 identities.extend(identity for arm in json.loads(followup_map.read_text()).values() for identity in arm.values())
 assert len(set(identities))==4
 assert not Path('/tmp/pf-e02-w05-readonly-private/config/codex/auth.json').exists()
for p in record.rglob('*'):
    if p.is_file():
        assert p.name not in {'raw.jsonl','bridge.jsonl','auth.json','identity-map.json','created-thread-map.json'}
        assert all(identity not in p.read_text() for identity in identities)
attempts=json.loads((private/'attempts.json').read_text())
for attempt in attempts:
    for name,key in (('raw.jsonl','raw_sha256'),('bridge.jsonl','bridge_sha256'),('stderr.log','stderr_sha256')):
        assert sha(private/attempt['arm']/name)==attempt[key]
assert not (private/'config/codex/auth.json').exists()
check={'initial_frozen_methods_unchanged':True,'initial_freeze_sha256':sha(record/'freeze.json'),'actual_created_contexts':2+followup_count,'actual_inference_turn_starts':followup_count,'initial_raw_hashes_verified':True,'no_raw_auth_or_actual_opaque_ids_in_public_record':True,'copied_auth_removed':True,'public_projection_sha256':{name:sha(record/name) for name in ('fixture-projection.json','production-projection.json','result.json','frozen-scorer-result.json')},'followup_native_contexts_started':followup_count,'followup_source_refresh_pending':not (record/'follow-up-readonly/freeze.json').exists()}
(record/'publication-check.json').write_text(json.dumps(check,indent=2)+'\n')
print(json.dumps(check))
