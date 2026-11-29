import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile

source=Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/w01-nested-substitution-metadata/src')
sys.path.insert(0,str(source))
from prosiform import cli

root=Path(tempfile.mkdtemp(prefix='pf-e02-same-entry-'))
(root/'entry.md').write_text('''---
prosiform:
  fixture:
    choice: {group: profile, states: Fixture configuration}
    subst: {scope: run, pairs: [{settings.md: fixture.md}]}
  production:
    choice: {group: profile, states: Production configuration}
    subst: {scope: run, pairs: [{settings.md: production.md}]}
---
# Entry

## Root

Dispatch [⇉ Child](entry.md#child "production").

## Child

Read [board](settings.md#board).
''')
(root/'fixture.md').write_text('---\nprosiform: {}\n---\n# Fixture\n\n## Board\n\n810001\n')
(root/'production.md').write_text('---\nprosiform: {}\n---\n# Production\n\n## Board\n\n820002\n')
os.chdir(root)
status=cli.main(['-d','json','-o',str(root/'out'),'[Root](entry.md#root "fixture")'])
print(json.dumps({'root':str(root),'status':status,'compiler':cli.__file__,'compiler_sha256':hashlib.sha256(Path(cli.__file__).read_bytes()).hexdigest()}))
for path in sorted((root/'out').rglob('*.md')):
    print(str(path.relative_to(root)))
    print(path.read_text())
