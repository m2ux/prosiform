from pathlib import Path
import hashlib
import json
import subprocess
import tempfile

BUILD = Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/main/src/.venv/bin/pf')
ROOT = Path(tempfile.mkdtemp(prefix='pf-e02-further-review-'))
DECLARED = '---\nprosiform: {}\n---\n'
PROFILE = '''---
prosiform:
  fixture:
    choice: {group: profile, states: Fixture}
    subst: {scope: run, pairs: [{settings.md: fixture.md}]}
  production:
    choice: {group: profile, states: Production}
    subst: {scope: run, pairs: [{settings.md: production.md}]}
---
'''
rows = []
def run(name, entry, files, status=0, contains=(), absent=(), code=None, args=(), message=None):
    case = ROOT / name
    case.mkdir()
    all_files = {'fixture.md': DECLARED+'# Fixture\n\n## Board\n\n810001\n', 'production.md': DECLARED+'# Production\n\n## Board\n\n820002\n', **files}
    for path, text in all_files.items():
        target = case / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
    result = subprocess.run([str(BUILD), entry, '-d', 'json', *args], cwd=case, text=True, capture_output=True, timeout=20)
    diagnostics = [json.loads(line) for line in result.stderr.splitlines()]
    bundles = {str(path.relative_to(case)): path.read_text() for path in case.rglob('*.bundle.md')}
    combined = '\n'.join(bundles.values())
    ok = result.returncode == status and all(text in combined for text in contains) and all(text not in combined for text in absent) and (code is None or code in [item.get('code') for item in diagnostics])
    if message is not None:
        ok = ok and any(message in item.get('message', '') for item in diagnostics)
    if status:
        ok = ok and not bundles
    row = {'name': name, 'passed': ok, 'status': result.returncode, 'expected_status': status, 'diagnostics': diagnostics, 'bundle_hashes': {path: hashlib.sha256(text.encode()).hexdigest() for path,text in bundles.items()}, 'path': str(case)}
    rows.append(row)
    return row

for operation, mark in [('include',''), ('compose','↳ '), ('dispatch','⇉ ')]:
    run('self-'+operation, '[Root](entry.md#root "fixture")', {'entry.md': PROFILE+'# Entry\n\n## Root\n\nRead ['+mark+'Child](entry.md#child).\n\n## Child\n\nRead [board](settings.md#board).\n'}, contains=('810001',), absent=('820002',))
    run('self-'+operation+'-reject-production', '[Root](entry.md#root "fixture")', {'entry.md': PROFILE+'# Entry\n\n## Root\n\nRead ['+mark+'Child](entry.md#child "production").\n\n## Child\n\nRead [board](settings.md#board).\n'}, status=2, code='E_INVALID_USAGE')

run('same-source-fresh-defer', '[Root](entry.md#root "fixture")', {'entry.md': PROFILE+'# Entry\n\n## Root\n\nContinue [¬ Child](entry.md#child "production").\n\n## Child\n\nRead [board](settings.md#board).\n'}, absent=('820002',))
run('fresh-production-entry', '[Child](entry.md#child "production")', {'entry.md': PROFILE+'# Entry\n\n## Child\n\nRead [board](settings.md#board).\n'}, contains=('820002',), absent=('810001',))

for mode, start, args in [('fixed','[Entry](entry.md "fixture")',()), ('picked','[Entry](entry.md "?profile")',('--pick','fixture'))]:
    run('defer-setting-'+mode, start, {'entry.md': PROFILE+'# Entry\n\nRead [¬ board](settings.md#board).\n'}, contains=('fixture.md#board',), absent=('810001', '820002'), args=args)
    run('unused-run-setting-'+mode, start, {'entry.md': PROFILE+'# Entry\n\nNothing else.\n'}, code='W_SUBST_UNUSED', args=args)
    run('two-hop-dispatch-'+mode, start, {'entry.md': PROFILE+'# Entry\n\nDispatch [⇉ Child](child.md).\n', 'child.md': DECLARED+'# Child\n\nDispatch [⇉ Grandchild](grandchild.md).\n', 'grandchild.md': DECLARED+'# Grandchild\n\nRead [board](settings.md#board).\n'}, contains=('810001',), absent=('820002',), args=args)

run('nested-config-name-inert', '[Entry](entry.md "fixture")', {'entry.md': PROFILE+'# Entry\n\nRead [Child](child.md).\n', 'child.md': PROFILE+'# Child\n\nRead [board](settings.md#board).\n'}, contains=('810001',), absent=('820002',))
run('nested-picked-config-refused', '[Entry](entry.md "fixture")', {'entry.md': PROFILE+'# Entry\n\nDispatch [⇉ Child](child.md "?profile").\n', 'child.md': PROFILE+'# Child\n\nRead [board](settings.md#board).\n'}, status=1, code='E_UNSUPPORTED_CONSTRUCT')

run('configuration-exact-over-trial-whole', '[Entry](entry.md "fixture,trial")', {'entry.md': '''---
prosiform:
  fixture:
    subst: {scope: run, pairs: [{settings.md#board: fixture.md}]}
  trial:
    stub: Trial replacement
    subst: {scope: run, pairs: [{settings.md: production.md}]}
---
# Entry

Read [board](settings.md#board).
'''}, contains=('810001',), absent=('820002',))

LOCAL_EXACT = PROFILE[:-4] + '''  a:
    choice: {group: detail, states: Local A}
    subst: {pairs: [{settings.md#board: a.md#board}]}
  b:
    choice: {group: detail, states: Local B}
    subst: {pairs: [{settings.md#board: b.md#board}]}
---
# Entry

Read [board](settings.md#board).
'''
local_files = {'entry.md': LOCAL_EXACT, 'a.md': DECLARED+'# A\n\n## Board\n\n111111\n', 'b.md': DECLARED+'# B\n\n## Board\n\n222222\n'}
run('exact-local-choice-missing', '[Entry](entry.md "fixture")', local_files, status=2, code='E_ALTERNATIVE_UNRESOLVED')
run('exact-local-choice-requested', '[Entry](entry.md "fixture,?detail")', local_files, contains=('111111',), absent=('810001',), args=('--pick','a'))
run('exact-local-choice-fixed', '[Entry](entry.md "fixture,a")', local_files, contains=('111111',), absent=('810001',))

for scope in ['document', 'run']:
    conflicting = '''---
prosiform:
  one:
    subst: {scope: SCOPE, pairs: [{settings.md: fixture.md}]}
  two:
    subst: {scope: SCOPE, pairs: [{settings.md: production.md}]}
---
# Entry

Read [board](settings.md#board).
'''.replace('SCOPE', scope)
    run('selector-priority-'+scope, '[Entry](entry.md "one,two,?missing")', {'entry.md': conflicting}, status=2, code='E_INVALID_USAGE', message="unknown choice group 'missing'")

for mode, start, args in [('fixed', '[Entry](entry.md "fixture")', ()), ('picked', '[Entry](entry.md "?profile")', ('--pick', 'fixture'))]:
    choices = PROFILE[:-4] + '''  a:
    choice: {group: detail, states: Local A}
    subst: {pairs: [{fixture.md#board: a.md#board}]}
  b:
    choice: {group: detail, states: Local B}
    subst: {pairs: [{fixture.md#board: b.md#board}]}
---
# Entry

Read [board](settings.md#board).
'''
    run('rewritten-local-choice-'+mode, start, {**local_files, 'entry.md': choices}, contains=('810001',), absent=('111111','222222'), args=args)
    if mode == 'fixed':
        run('rewritten-local-choice-fixed-a', '[Entry](entry.md "fixture,a")', {**local_files, 'entry.md': choices}, contains=('810001',), absent=('111111','222222'))
        run('rewritten-local-choice-fixed-b', '[Entry](entry.md "fixture,b")', {**local_files, 'entry.md': choices}, contains=('810001',), absent=('111111','222222'))

run('local-choice-without-run-map', '[Entry](entry.md)', {**local_files, 'entry.md': LOCAL_EXACT.replace('scope: run, ', '')}, status=2, code='E_ALTERNATIVE_UNRESOLVED')

Path('/tmp/pf-e02-further-probe-results.json').write_text(json.dumps({'root': str(ROOT), 'results': rows}, indent=2)+'\n')
print(json.dumps({'root': str(ROOT), 'cases': len(rows), 'passed': sum(row['passed'] for row in rows), 'mismatches': [row for row in rows if not row['passed']]}, indent=2))
