from pathlib import Path
import json
root=Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/w01-nested-substitution-metadata/fixtures/run-substitution-refusals')
for name,choice,code in [('equal-pairs-with-conflicting-profile-choices',True,'E_ALTERNATIVE_UNRESOLVED'),('same-layer-conflict-without-alternatives',False,'E_INVALID_USAGE')]:
    base=root/name;source=base/'source';source.mkdir(parents=True,exist_ok=True)
    settings={}
    for preset,value in [('first','fixture.md'),('second','fixture.md' if choice else 'production.md')]:
        fields={'subst':{'scope':'run','pairs':[{'profiles/current.md':value}]}}
        if choice:fields['choice']={'group':'profile','states':'Uses '+preset+' profile'}
        settings[preset]=fields
    (source/'entry.md').write_text('---\nprosiform: '+json.dumps(settings)+'\n---\n# Conflict Control\n\nPublic synthetic source.\n')
    description='Two fixed members of one profile group fail before combining equal map contributions.' if choice else 'Two ordinary run configurations mapping one key to different substitutes fail with both declarations.'
    manifest='description = '+json.dumps(description)+'\n\nclauses = ["Presets — Exactly one alternative", "Presets — Selected presets union"]\n\n[invocation]\ncwd = "source"\narguments = [\'[Entry](entry.md "first, second")\']\n\n[expected]\nexit_status = 2\n\n[[expected.diagnostics]]\nseverity = "error"\ncode = '+json.dumps(code)+'\nmessage_contains = '+json.dumps(["several alternatives selected in group 'profile'"] if choice else ['prosiform.first.subst','prosiform.second.subst','fixture.md','production.md'])+'\n'
    (base/'manifest.toml').write_text(manifest)
base=root/'conflicting-profiles'
(base/'manifest.toml').write_text('''description = "Two fixed profile alternatives fail cardinality before their incompatible run-map pairs combine."

clauses = ["Presets — Exactly one alternative", "Presets — Selected presets union"]

[invocation]
cwd = "source"
arguments = ['[Entry](entry.md "codex, fixture, production")']

[expected]
exit_status = 2

[[expected.diagnostics]]
severity = "error"
code = "E_ALTERNATIVE_UNRESOLVED"
message_contains = ["several alternatives selected in group 'profile'"]
''')
