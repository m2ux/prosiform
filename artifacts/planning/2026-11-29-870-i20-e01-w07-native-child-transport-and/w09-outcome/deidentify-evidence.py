from pathlib import Path
import copy
import hashlib
import json
import os
import re

source = Path('/tmp/pf-i20-w09-final-r5')
target = Path('/tmp/pf-i20-w09-deidentified-candidate')
target.mkdir(mode=0o700, exist_ok=False)
identifier_keys = {'id', 'threadId', 'agentThreadId', 'parentThreadId', 'forkedFromId', 'turnId', 'call_id', 'callId', 'responseId'}
identifiers = {}
all_events = {}

def gather(value):
    if isinstance(value, dict):
        for key, held in value.items():
            if key in identifier_keys and isinstance(held, str) and held:
                identifiers.setdefault(held, 'native-' + str(len(identifiers) + 1).zfill(4))
            gather(held)
    elif isinstance(value, list):
        for held in value:
            gather(held)

for arm in ('control', 'candidate'):
    events = [json.loads(line) for line in (source / 'native' / arm / 'transcript.jsonl').read_text().splitlines()]
    all_events[arm] = events
    for event in events:
        gather(event)
assert len(set(identifiers.values())) == len(identifiers)
private_map = Path('/tmp/pf-i20-w09-native-id-map.json')
private_map.write_text(json.dumps(identifiers, indent=2) + '\n')
os.chmod(private_map, 0o600)

def transform(value, arm):
    if isinstance(value, str):
        for native, alias in sorted(identifiers.items(), key=lambda held: -len(held[0])):
            value = value.replace(native, alias)
        value = value.replace(str(source / 'workspaces' / arm) + '/', '')
        value = value.replace(str(source / 'workspaces' / arm), '.')
        return value
    if isinstance(value, list):
        return [transform(held, arm) for held in value]
    if isinstance(value, dict):
        return {transform(key, arm): transform(held, arm) for key, held in value.items() if key != 'instructionSources'}
    return value

manifest = {'state': 'local-candidate-for-coordinator-inspection', 'native_id_mapping': 'bijective; full map retained separately locally', 'source_head': '1c5f7d3a93a13796772c79a2c98e9aea9d89edcb', 'freeze_sha256': hashlib.sha256((source / 'freeze.json').read_bytes()).hexdigest(), 'arms': {}}
methods = {'rawResponseItem/completed', 'rawResponse/completed', 'item/started', 'item/completed', 'turn/started', 'turn/completed', 'thread/tokenUsage/updated', 'item/tool/call'}
for arm, events in all_events.items():
    rows = []
    positions = []
    for position, original in enumerate(events, 1):
        event = copy.deepcopy(original)
        keep = event.get('method') in methods or event.get('type') in {'read', 'pf'}
        if event.get('type') == 'codex_request':
            message = event['message']
            if 'method' not in message:
                keep = True
            elif message['method'] == 'thread/start':
                message['params'] = {key: held for key, held in message.get('params', {}).items() if key in {'model', 'reasoningEffort', 'cwd'}}
                keep = True
        elif 'id' in event and 'method' not in event and isinstance(event.get('result'), dict):
            result = event['result']
            if 'thread' in result:
                event['result'] = {key: held for key, held in result.items() if key in {'thread', 'model', 'reasoningEffort'}}
                keep = True
        if not keep:
            continue
        item = event.get('params', {}).get('item', {})
        if item.get('type') == 'function_call':
            arguments = json.loads(item.get('arguments', '{}'))
            arguments.pop('message', None)
            arguments.pop('prompt', None)
            item['arguments'] = json.dumps(arguments)
        row = transform(event, arm)
        encoded = json.dumps(row)
        assert not re.search(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', encoded)
        assert '/home/' not in encoded and '/tmp/' not in encoded
        assert 'gAAAAA' not in encoded
        rows.append(row)
        positions.append(position)
    arm_target = target / arm
    arm_target.mkdir()
    transcript = arm_target / 'evidence.jsonl'
    transcript.write_text(''.join(json.dumps(row) + '\n' for row in rows))
    gate = json.loads((source / 'native' / arm / 'gate.json').read_text())
    facts = gate['facts']
    summary = {key: held for key, held in facts.items() if key not in {'root_id', 'child_id', 'child_parent', 'cwd', 'native_usage'}}
    summary['usage_by_role'] = {role: facts['native_usage'][facts[role + '_id']] for role in ('root', 'child')}
    summary['gate_failures'] = gate['failures']
    (arm_target / 'gate-summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    manifest['arms'][arm] = {'full_local_transcript_sha256': hashlib.sha256((source / 'native' / arm / 'transcript.jsonl').read_bytes()).hexdigest(), 'full_local_rows': len(events), 'evidence_sha256': hashlib.sha256(transcript.read_bytes()).hexdigest(), 'evidence_rows': len(rows), 'source_row_positions': positions}
(target / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(json.dumps({'local_candidate': str(target), 'arms': {arm: {key: value for key, value in held.items() if key != 'source_row_positions'} for arm, held in manifest['arms'].items()}, 'native_id_count': len(identifiers)}, indent=2))
