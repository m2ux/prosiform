"""Validate W00 evidence integrity without production or native acceptance claims."""

import hashlib
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote

ROOT = Path('/home/mike1/projects/dev/md-composer/.engineering')
RECORD = ROOT / 'artifacts/planning/2026-11-29-894-i20-e02-w00-scope-specimens-and-contract'
SCOPE = ROOT / 'artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution'
SOURCE = Path('/home/mike1/projects/dev/md-composer/.project/main/.worktrees/pr/896-2e49afdf359f')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(name):
    return json.loads((RECORD / name).read_text())


results = read('results.json')
identity = read('compiler-identity.json')
checks = []


def verify(name, assertion, detail):
    assert assertion, (name, detail)
    checks.append({'check': name, 'passed': True, 'detail': detail})


accepted_tree = subprocess.check_output(['git', '-C', str(SOURCE), 'rev-parse', results['accepted_revision'] + '^{tree}'], text=True).strip()
inspection_tree = subprocess.check_output(['git', '-C', str(SOURCE), 'rev-parse', 'HEAD^{tree}'], text=True).strip()
verify('accepted tree identity', accepted_tree == inspection_tree == results['tree'], accepted_tree)
verify('actual module bytes', all(digest(SOURCE / path) == sha for path, sha in identity['accepted_python_files'].items()), len(identity['accepted_python_files']))

history = read('historical-hashes.json')
preserved = {name: sha for name, sha in history.items() if name != 'README.md'}
verify('frozen historical sources/results/bundles', all(digest(SCOPE / 'specimens' / name) == sha for name, sha in preserved.items()), len(preserved))
installed = Path(identity['installed_release_path'])
verify('installed release bytes', all(digest(installed / path) == data['sha256'] and data['matches_old_release_blob'] for path, data in identity['installed_python_files'].items()), len(identity['installed_python_files']))

case_files = 0
for case in results['cases']:
    for path, sha in {**case['source_files'], **case['bundles']}.items():
        verify('source/output hash: ' + path, digest(RECORD / path) == sha, sha)
        case_files += 1
    folder = RECORD / 'observations' / case['id']
    verify('per-case result agrees: ' + case['id'], read(str(folder.relative_to(RECORD) / 'result.json')) == case, case['exit'])
    if case['exit'] != 0:
        actual = list((folder / 'source/bundles').rglob('*.md'))
        verify('no partial set: ' + case['id'], not case['bundles'] and not actual, case['diagnostic_codes'])
    if 'method_sha256' in case:
        snapshot = RECORD / ('executed-method-' + case['method_sha256'] + '.py')
        verify('method identity: ' + case['id'], snapshot.is_file() and case['method_sha256'] == digest(snapshot), case['method_sha256'])
    else:
        verify('retained earlier-method observation: ' + case['id'], case['id'] in {'candidate-missing-profile', 'candidate-transitive-reach'}, 'Retained source/output hashes and failure narrative; no final-method identity claimed')
verify('compiler observation count', len(results['cases']) == 33, len(results['cases']))

fresh = read('reproduction/results.json')
original = {case['id']: case for case in results['cases']}
verify('fresh observation count', len(fresh['cases']) == 31, len(fresh['cases']))
for case in fresh['cases']:
    baseline = original[case['id']]
    for field in ('exit', 'diagnostic_codes', 'source_files', 'bundles'):
        verify('fresh deterministic ' + field + ': ' + case['id'], case[field] == baseline[field], 'Identical to frozen final active observation')
    for path, sha in {**case['source_files'], **case['bundles']}.items():
        verify('fresh source/output hash: ' + path, digest(RECORD / 'reproduction' / path) == sha, sha)
    verify('fresh method identity: ' + case['id'], case['method_sha256'] == digest(RECORD / 'methods.py') == digest(RECORD / 'reproduction/methods.py'), case['method_sha256'])
before = {str(p.relative_to(RECORD)): digest(p) for p in RECORD.rglob('*') if p.is_file()}
guard = subprocess.run(['/home/mike1/.local/share/uv/tools/prosiform/bin/python', str(RECORD / 'methods.py')], text=True, capture_output=True)
after = {str(p.relative_to(RECORD)): digest(p) for p in RECORD.rglob('*') if p.is_file()}
verify('immutable reproduction guard', guard.returncode != 0 and 'Evidence is immutable' in guard.stderr and before == after, {'exit': guard.returncode, 'receipt_files_untouched': before == after})

primitives = read('primitive-results.json')['observations']
verify('in-domain primitive outcomes', len([p for p in primitives if p['matched']]) == 17 and [p['id'] for p in primitives if not p['matched']] == ['fragment-key-owner'], '17 matches and one retained out-of-domain method probe')
primitive_provenance = read('primitive-method-provenance.json')
verify('original primitive receipt identity', digest(RECORD / primitive_provenance['receipt']) == primitive_provenance['receipt_sha256'], primitive_provenance['receipt_sha256'])
verify('original primitive method identity', digest(RECORD / primitive_provenance['executed_method']) == primitive_provenance['executed_method_sha256'], primitive_provenance['executed_method_sha256'])
fresh_primitives = read('primitive-reproduction/primitive-results.json')
verify('fresh primitive observations', fresh_primitives['observations'] == primitives and fresh_primitives['module_sha256'] == read('primitive-results.json')['module_sha256'], '18 identical observations and accepted compiler module hashes')
verify('fresh primitive method identity', fresh_primitives['method_sha256'] == digest(RECORD / 'proofs.py') == digest(RECORD / 'primitive-reproduction/proofs.py'), fresh_primitives['method_sha256'])
before = {str(p.relative_to(RECORD)): digest(p) for p in RECORD.rglob('*') if p.is_file()}
proof_guard = subprocess.run(['/home/mike1/.local/share/uv/tools/prosiform/bin/python', str(RECORD / 'proofs.py')], text=True, capture_output=True)
after = {str(p.relative_to(RECORD)): digest(p) for p in RECORD.rglob('*') if p.is_file()}
verify('immutable primitive guard', proof_guard.returncode != 0 and 'Primitive evidence is immutable' in proof_guard.stderr and before == after, {'exit': proof_guard.returncode, 'receipt_files_untouched': before == after})
verify('no native trials', results['native_trials'] is False, False)

authored_docs = [SCOPE / 'design.md', SCOPE / 'matrix.md', SCOPE / 'scrutiny.md', SCOPE / 'specimens/README.md', RECORD / 'README.md', RECORD / 'analysis.md', RECORD / 'observations.md', RECORD / 'failures.md']
link_count = 0
for doc in authored_docs:
    for destination in re.findall(r'\[[^\]]+\]\(([^)]+)\)', doc.read_text()):
        if '://' in destination:
            continue
        path, _, fragment = destination.partition('#')
        target = (doc.parent / unquote(path)).resolve() if path else doc
        verify('local link: ' + str(doc.relative_to(ROOT)) + ' -> ' + destination, target.is_file(), str(target))
        if fragment and target.suffix == '.md':
            headings = re.findall(r'^#{1,6}\s+(.+)$', target.read_text(), re.MULTILINE)
            slugs = {re.sub(r'[^\w -]', '', heading.lower()).replace(' ', '-') for heading in headings}
            verify('local fragment: ' + destination, fragment in slugs, sorted(slugs))
        link_count += 1

for path in [RECORD / 'methods.py', RECORD / 'proofs.py', RECORD / 'failed-method-v1.py']:
    compile(path.read_text(), str(path), 'exec')
verify('evidence methods compile', True, 3)

maintained = {str(p.relative_to(ROOT)) for p in [SCOPE / 'design.md', SCOPE / 'matrix.md', SCOPE / 'scrutiny.md', SCOPE / 'specimens/README.md']}
changed = subprocess.check_output(['git', '-C', str(ROOT), 'diff', '--name-only', 'HEAD'], text=True).splitlines()
untracked = subprocess.check_output(['git', '-C', str(ROOT), 'ls-files', '--others', '--exclude-standard'], text=True).splitlines()
record_prefix = str(RECORD.relative_to(ROOT)) + '/'
verify('declared maintained-file scope', all(path in maintained or path.startswith(record_prefix) for path in changed + untracked), sorted(set(changed + untracked) - maintained)[:5])

payload = {'kind': 'derived integrity summary; regenerable without changing original receipts', 'status': 'W00 evidence integrity checks pass; production acceptance remains outside this unit', 'compiler_observations': 33, 'fresh_reproduced_observations': 31, 'fresh_primitive_observations': 18, 'hash_checked_case_files': case_files, 'in_domain_primitive_matches': 17, 'resolved_out_of_domain_probes': 1, 'local_links_checked': link_count, 'native_trials': False, 'checks': checks}
(RECORD / 'validation.json').write_text(json.dumps(payload, indent=2) + '\n')
if Path(__file__).resolve() != RECORD / 'validate.py':
    (RECORD / 'validate.py').write_text(Path(__file__).read_text())
print(json.dumps({name: value for name, value in payload.items() if name != 'checks'}))
