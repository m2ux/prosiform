import hashlib
import json
import posixpath
from pathlib import Path
import subprocess

tree = Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/w04-scope-guide-and-preset')
head = '54f9ef65f8a4a007faf552a4047ca165d30d92a8'
evidence = Path('/tmp/pf-w04-evidence')
observed = json.loads((evidence / 'observations.json').read_text())
verified = 0
bundles = 0
for case in observed:
    assert case['passed'], case['fixture']
    for name, digest in case['input_files'].items():
        data = subprocess.check_output(['git', '-C', str(tree), 'show', head + ':' + name])
        assert hashlib.sha256(data).hexdigest() == digest, name
        verified += 1
    for written in case['written']:
        data = (evidence / written['artifact']).read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        assert digest == written['sha256'] == written['expected_sha256'], written
        bundles += 1
literal = json.loads((evidence / 'literal-guide.json').read_text())
assert literal['head'] == head and literal['exit_status'] == 0
assert all(item['matches'] and item['actual_sha256'] == item['expected_sha256'] for item in literal['bundles'])
result = {'head': head, 'cases': len(observed), 'immutable_inputs_verified': verified, 'actual_expected_bundle_hashes_verified': bundles, 'literal_guide_matches_expected': True}
inventory = json.loads((evidence / ('source-' + head + '.json')).read_text())
assert inventory['head'] == head
names = list(inventory['files'])
modes = {}
for entry in subprocess.check_output(['git', '-C', str(tree), 'ls-tree', '-rz', head]).split(b'\0'):
    if entry:
        prefix, path = entry.split(b'\t', 1)
        modes[path.decode()] = prefix.split()[0]
for start in range(0, len(names), 100):
    batch = names[start:start + 100]
    raw = subprocess.check_output(['git', '-C', str(tree), 'cat-file', '--batch'], input=('\n'.join(head + ':' + p for p in batch) + '\n').encode())
    cursor = 0
    for name in batch:
        end = raw.index(b'\n', cursor)
        header = raw[cursor:end].split()
        assert header[1] == b'blob', (name, header)
        size = int(header[2])
        data = raw[end + 1:end + 1 + size]
        original = name
        while modes[name] == b'120000':
            name = posixpath.normpath(posixpath.join(posixpath.dirname(name), data.decode()))
            data = subprocess.check_output(['git', '-C', str(tree), 'show', head + ':' + name])
        assert hashlib.sha256(data).hexdigest() == inventory['files'][original], original
        cursor = end + size + 2
result['complete_source_inventory_git_hashes_verified'] = len(names)
Path('/tmp/pf-w04-review-evidence.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
