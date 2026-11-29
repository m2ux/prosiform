import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import shutil
import tempfile

root = Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/w04-scope-guide-and-preset')
destination = Path('/tmp/pf-w04-evidence')
destination.mkdir(exist_ok=True)
os.chdir(root)
sys.path.insert(0, str(root / 'checks'))
from runner import run_fixture

digest = lambda data: hashlib.sha256(data).hexdigest()
head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
paths = subprocess.check_output(['git', 'ls-files', '-z']).decode().split('\0')
hashes = {p: digest((root / p).read_bytes()) for p in paths if p and (root / p).is_file()}
(destination / f'source-{head}.json').write_text(json.dumps({'head': head, 'files': hashes}, indent=2) + '\n')
if '--snapshot' in sys.argv:
    raise SystemExit()
observations = []
families = ['run-substitution-scope/' + case for case in ['codex-production', 'codex-fixture', 'claude-production', 'claude-fixture']]
families += ['presets-scope-listing', 'listing/a-listing-publishes-nothing', 'listing/a-listing-selects-no-pick', 'listing/a-listing-of-a-document-declaring-nothing-is-refused', 'run-substitution-refusals/same-source-dispatch-stub', 'run-substitution-refusals/explicit-off-entry-dispatch-configuration', 'run-substitution-scope/inactive-wrapper-workflow', 'run-substitution-scope/deferred-workflow-boundary', 'run-substitution-scope/fresh-deferred-profile']
for name in families:
    fixture = root / 'fixtures' / name
    result = run_fixture(fixture)
    item = {'fixture': name, 'passed': result.passed, 'exit_status': result.exit_status, 'stdout': result.stdout.decode(), 'stderr': result.stderr.decode(), 'written': []}
    for written in result.written:
        relative = Path(written.name)
        emitted = destination / 'emitted' / name / relative.name
        emitted.parent.mkdir(parents=True, exist_ok=True)
        emitted.write_bytes(written.data)
        expected = fixture / 'expected' / relative.name
        item['written'].append({'name': written.name, 'sha256': digest(written.data), 'expected_sha256': digest(expected.read_bytes()) if expected.is_file() else None, 'artifact': str(emitted.relative_to(destination))})
    item['input_files'] = {str(p.relative_to(root)): digest(p.read_bytes()) for p in fixture.rglob('*') if p.is_file() and '.bundles' not in str(p)}
    observations.append(item)
(destination / 'observations.json').write_text(json.dumps(observations, indent=2) + '\n')
assert all(item['passed'] for item in observations), observations
example = root / 'fixtures/run-substitution-scope/codex-production'
fresh = Path(tempfile.mkdtemp(prefix='pf-w04-literal-guide-'))
shutil.copytree(example / 'source', fresh / 'source')
command = [os.environ['PROSIFORM_BUILD'], '[Entry](entry.md "codex, production")']
actual = subprocess.run(command, cwd=fresh / 'source', capture_output=True, text=True)
written = list((fresh / 'source').rglob('*.bundle.md'))
literal = {'head': head, 'command': command, 'cwd': str(fresh / 'source'), 'exit_status': actual.returncode, 'stdout': actual.stdout, 'stderr': actual.stderr, 'bundles': []}
for path in written:
    expected = example / 'expected' / path.name
    literal['bundles'].append({'name': path.name, 'actual_sha256': digest(path.read_bytes()), 'expected_sha256': digest(expected.read_bytes()), 'matches': path.read_bytes() == expected.read_bytes()})
assert actual.returncode == 0 and len(written) == 2 and all(one['matches'] for one in literal['bundles'])
(destination / 'literal-guide.json').write_text(json.dumps(literal, indent=2) + '\n')
print(f'{len(observations)} source-bound observations pass at {head}')
