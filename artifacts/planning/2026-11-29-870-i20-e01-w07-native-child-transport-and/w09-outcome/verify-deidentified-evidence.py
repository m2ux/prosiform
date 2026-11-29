from collections import Counter
from pathlib import Path
import copy
import hashlib
import json

source = Path('/tmp/pf-i20-w09-final-r5')
candidate = Path('/tmp/pf-i20-w09-deidentified-candidate')
mapping = json.loads(Path('/tmp/pf-i20-w09-native-id-map.json').read_text())
assert len(mapping) == len(set(mapping.values()))
manifest = json.loads((candidate / 'manifest.json').read_text())

def rewrite(value, arm):
    if isinstance(value, dict):
        return {rewrite(key, arm): rewrite(held, arm) for key, held in value.items() if key != 'instructionSources'}
    if isinstance(value, list):
        return [rewrite(held, arm) for held in value]
    if isinstance(value, str):
        for native in sorted(mapping, key=len, reverse=True):
            value = value.replace(native, mapping[native])
        prefix = str(source / 'workspaces' / arm)
        return value.replace(prefix + '/', '').replace(prefix, '.')
    return value

proof = {'native_id_map_bijective': True, 'method_script': '/tmp/pf-i20-w09-deidentify-evidence.py', 'verification_scope': 'Every retained row recomputed from its original local row; allowlisted field omission plus bijective native-ID and workspace-path rewriting only.', 'arms': {}}
for arm in ('control', 'candidate'):
    original = [json.loads(line) for line in (source / 'native' / arm / 'transcript.jsonl').read_text().splitlines()]
    retained = [json.loads(line) for line in (candidate / arm / 'evidence.jsonl').read_text().splitlines()]
    positions = manifest['arms'][arm]['source_row_positions']
    assert len(positions) == len(set(positions)) == len(retained)
    for position, row in zip(positions, retained, strict=True):
        expected = copy.deepcopy(original[position - 1])
        if expected.get('type') == 'codex_request' and expected['message'].get('method') == 'thread/start':
            expected['message']['params'] = {key: held for key, held in expected['message']['params'].items() if key in {'model', 'reasoningEffort', 'cwd'}}
        elif 'id' in expected and 'method' not in expected and isinstance(expected.get('result'), dict) and 'thread' in expected['result']:
            expected['result'] = {key: held for key, held in expected['result'].items() if key in {'thread', 'model', 'reasoningEffort'}}
        item = expected.get('params', {}).get('item', {})
        if item.get('type') == 'function_call':
            arguments = json.loads(item.get('arguments', '{}'))
            arguments.pop('message', None)
            arguments.pop('prompt', None)
            item['arguments'] = json.dumps(arguments)
        assert rewrite(expected, arm) == row, (arm, position)
        serialized = json.dumps(row)
        assert all(native not in serialized for native in mapping)
        assert '/home/' not in serialized and '/tmp/' not in serialized and 'gAAAAA' not in serialized
    excluded = Counter()
    for position, row in enumerate(original, 1):
        if position not in positions:
            label = row.get('method') or row.get('type') or 'response'
            if row.get('type') == 'codex_request':
                label += ':' + row['message'].get('method', 'tool-result')
            excluded[label] += 1
    gate = json.loads((source / 'native' / arm / 'gate.json').read_text())
    assert isinstance(gate['facts']['child_parent'], bool)
    summary_path = candidate / arm / 'gate-summary.json'
    summary = json.loads(summary_path.read_text())
    summary['child_parent'] = gate['facts']['child_parent']
    summary_path.write_text(json.dumps(summary, indent=2) + '\n')
    selected = source / 'bundles' / arm / 'worker__check-alpha+small.bundle.md'
    selected_bytes = selected.read_bytes()
    body_receipts = []
    for index, row in enumerate(original):
        params = row.get('params', {})
        if row.get('method') != 'item/tool/call' or params.get('threadId') != gate['facts']['child_id'] or params.get('tool') != 'read_file':
            continue
        if not params.get('arguments', {}).get('path', '').endswith('worker__check-alpha+small.bundle.md'):
            continue
        for reply in original[index + 1:]:
            message = reply.get('message', {})
            if reply.get('type') == 'codex_request' and message.get('id') == row['id'] and 'result' in message:
                result = message['result']
                body = result['contentItems'][0]['text'].encode()
                assert result['success'] is True and body == selected_bytes
                body_receipts.append({'bytes': len(body), 'sha256': hashlib.sha256(body).hexdigest()})
                break
    assert body_receipts
    proof['arms'][arm] = {'verified_retained_rows': len(retained), 'excluded_rows': sum(excluded.values()), 'excluded_method_type_counts': dict(excluded), 'native_ids_absent_from_body_strings': True, 'workspace_paths_relative': True, 'child_parent_boolean': summary['child_parent'], 'selected_native_child_read_body_receipts': body_receipts}
(candidate / 'verification.json').write_text(json.dumps(proof, indent=2) + '\n')
print(json.dumps(proof, indent=2))
