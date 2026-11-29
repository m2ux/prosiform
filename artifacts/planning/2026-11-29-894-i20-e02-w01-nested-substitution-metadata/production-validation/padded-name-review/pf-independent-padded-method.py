from pathlib import Path
import tempfile, sys, os, json, hashlib

checkout = Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/w01-nested-substitution-metadata')
sys.path.insert(0, str(checkout / 'src'))
from prosiform import cli

root = Path(tempfile.mkdtemp(prefix='pf-independent-padded-'))
(root / 'entry.md').write_text('---\nprosiform:\n  " fixture ":\n    subst: {scope: run, pairs: [{settings.md: fixture.md}]}\n---\n# Entry\n\nRead [settings](settings.md).\n')
(root / 'settings.md').write_text('---\nprosiform: {}\n---\n# Settings\n\nPRODUCTION\n')
(root / 'fixture.md').write_text('---\nprosiform: {}\n---\n# Fixture\n\nFIXTURE\n')
os.chdir(root)
status = cli.main(['-d', 'json', '-o', str(root / 'out'), '[Entry](entry.md "fixture")'])
print(json.dumps({'root': str(root), 'status': status, 'compiler': cli.__file__, 'compiler_sha256': hashlib.sha256(Path(cli.__file__).read_bytes()).hexdigest()}))
for path in (root / 'out').rglob('*.md'):
    print(path.name, path.read_text())
