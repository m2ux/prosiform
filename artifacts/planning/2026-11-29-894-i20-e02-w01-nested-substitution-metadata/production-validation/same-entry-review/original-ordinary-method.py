from pathlib import Path

method=Path('/tmp/pf-e02-review-same-entry.py').read_text()
method=method.replace('Dispatch [⇉ Child]', 'Read [Child]')
method=method.replace('    choice: {group: profile, states: Fixture configuration}\n','')
method=method.replace('    choice: {group: profile, states: Production configuration}\n','')
exec(compile(method, __file__, 'exec'))
