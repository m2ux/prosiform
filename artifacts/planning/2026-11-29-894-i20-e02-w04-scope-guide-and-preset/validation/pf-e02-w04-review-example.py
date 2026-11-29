import hashlib
import os
from pathlib import Path
import shutil
import sys
import tempfile

tree=Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/w04-scope-guide-and-preset')
case=tree/'fixtures/run-substitution-scope/codex-production'
root=Path(tempfile.mkdtemp(prefix='pf-e02-w04-doc-example-'))
shutil.copytree(case/'source',root/'source')
sys.path.insert(0,str(tree/'src'))
from prosiform import cli
os.chdir(root/'source')
status=cli.main(['-o','out','[Entry](entry.md "codex, production")'])
actual=next((root/'source/out').rglob('child.bundle.md'))
expected=case/'expected/child.bundle.md'
print('status',status,'root',root)
print('matches_linked_expected_bytes',actual.read_bytes()==expected.read_bytes())
print(actual.read_text())
