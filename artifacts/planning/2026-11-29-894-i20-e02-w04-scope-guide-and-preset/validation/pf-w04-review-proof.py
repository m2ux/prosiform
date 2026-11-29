from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import tempfile

tree = Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/w04-scope-guide-and-preset')
scratch = Path(tempfile.mkdtemp(prefix='pf-w04-review-inspection-'))
shutil.copytree(tree / 'fixtures/presets-scope-listing/source', scratch / 'source')
source = scratch / 'source'
before = sorted(str(p.relative_to(source)) for p in source.rglob('*'))
completed = subprocess.run([str(tree / 'src/.venv/bin/pf'), '--presets', 'entry.md', '-c', '-o', 'absent/out'], cwd=source, capture_output=True, text=True, check=False)
after = sorted(str(p.relative_to(source)) for p in source.rglob('*'))
assert completed.returncode == 0, completed.stderr
assert before == after, (before, after)
assert not completed.stderr, completed.stderr
assert 'default\n  subst  document' in completed.stdout
assert 'empty-run          subst  run' in completed.stdout
assert 'explicit-document  subst  document' in completed.stdout
assert '  absent\n' in completed.stdout
assert 'harness.md -> codex.md' in completed.stdout
result = {
    'head': subprocess.check_output(['git', '-C', str(tree), 'rev-parse', 'HEAD'], text=True).strip(),
    'source_sha256': hashlib.sha256((source / 'entry.md').read_bytes()).hexdigest(),
    'cwd': str(source),
    'command': completed.args,
    'status': completed.returncode,
    'stdout': completed.stdout,
    'stderr': completed.stderr,
    'before_paths': before,
    'after_paths': after,
    'no_selection_target_access_or_publication': True,
}
Path('/tmp/pf-w04-review-inspection.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
