"""Observe the accepted lexical, fragment and layer owners directly."""

from dataclasses import asdict, replace
import hashlib
import json
from pathlib import Path
import sys

SOURCE = Path('/home/mike1/projects/dev/md-composer/.project/main/.worktrees/pr/896-2e49afdf359f')
RECORD = Path('/home/mike1/projects/dev/md-composer/.engineering/artifacts/planning/2026-11-29-894-i20-e02-w00-scope-specimens-and-contract')
if len(sys.argv) > 2 and sys.argv[1] == '--fresh-root':
    RECORD = Path(sys.argv[2]).resolve()
if (RECORD / 'primitive-results.json').exists():
    raise FileExistsError('Primitive evidence is immutable; use --fresh-root with an unused output directory')
RECORD.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(SOURCE / 'src'))
from prosiform import cli
from prosiform.closure import Reference, Substitution
from prosiform.diagnostics import Location
from prosiform.metadata import Conversion, Preset, Subst


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


observations = []


def check(name, owner, actual, expected):
    observations.append({'id': name, 'owner': owner, 'actual': actual, 'expected': expected, 'matched': actual == expected})


def pair(key, target, line=10, file='entry.md'):
    return Subst(key, target, Location(file, line, 5))


check('lexical-key-owner', 'cli.subst_identity', list(cli.subst_identity('profiles/current.md', 'wrappers/entry.md')), ['wrappers/profiles/current.md', None])
check('key-relative-substitute', 'cli.subst_reference', cli.subst_reference(pair('profiles/current.md', 'fixture.md'), 'entry.md').path, 'profiles/fixture.md')
check('nested-key-relative-substitute', 'cli.subst_reference', cli.subst_reference(pair('profiles/current.md', 'fixture.md'), 'wrappers/entry.md').path, 'wrappers/profiles/fixture.md')
check('fragment-key-owner', 'cli.subst_identity', list(cli.subst_identity('#board-number', 'profiles/current.md')), ['profiles/current.md', 'board-number'])
observations[-1]['interpretation'] = 'Method correction: this key is outside the helper input domain; cli.stated_once refuses it before lookup. It is no product defect.'
try:
    cli.stated_once(Conversion(presets=(Preset('selected', substs=(pair('#board-number', '#report-owner'),)),)), Reference('profiles/current.md', 'profiles/current.md'))
except cli.Failure as failure:
    check('fragment-key-validation-boundary', 'cli.stated_once', [failure.status, failure.diagnostic.code], [2, 'E_INVALID_USAGE'])
else:
    raise AssertionError('fragment-only key crossed the source validation boundary')
fragment_target = cli.subst_reference(pair('profiles/current.md', '#report-owner'), 'entry.md')
check('fragment-value-owner', 'cli.subst_reference', [fragment_target.path, fragment_target.fragment], ['profiles/current.md', 'report-owner'])

original = Reference('profiles/current.md#board-number', 'profiles/current.md', 'board-number', origin='child.md:8', tags=frozenset({'literal-tag'}), chain=('entry.md', 'child.md'))
fixture = Reference('fixture.md', 'profiles/fixture.md')
production = Reference('production.md', 'profiles/production.md')
whole = ('profiles/current.md', None)
exact = ('profiles/current.md', 'board-number')


def mapped(run, writer):
    return Substitution(entry='entry.md', stubs=run, documents={'child.md': writer}).writing('child.md').redirect(original)


check('whole-file-preserves-fragment', 'closure.Substitution.redirect', mapped({whole: fixture}, {}).fragment, 'board-number')
check('substitute-fragment-wins', 'closure.Substitution.redirect', mapped({whole: replace(fixture, fragment='report-owner')}, {}).fragment, 'report-owner')
check('writer-exact-before-entry-whole', 'closure.Substitution.redirect', mapped({whole: fixture}, {exact: production}).path, 'profiles/production.md')
check('entry-exact-before-writer-whole', 'closure.Substitution.redirect', mapped({exact: fixture}, {whole: production}).path, 'profiles/fixture.md')
check('entry-before-writer-same-key', 'closure.Substitution.redirect', mapped({whole: fixture}, {whole: production}).path, 'profiles/fixture.md')
preserved = mapped({whole: fixture}, {})
check('occurrence-retains-context', 'closure.Substitution.redirect', [preserved.original, preserved.origin, sorted(preserved.tags), list(preserved.chain)], [original.original, original.origin, ['literal-tag'], list(original.chain)])

first = Preset('first', substs=(pair('profiles/current.md', 'fixture.md', 11),))
equal = Preset('equal', substs=(pair('profiles/current.md', 'fixture.md', 21),))
conflict = Preset('conflict', substs=(pair('profiles/current.md', 'production.md', 31),))
layer = {}
check('first-layer-contribution', 'cli.layer', cli.layer(layer, first, 'entry.md'), None)
check('equal-contribution-coalesces', 'cli.layer', cli.layer(layer, equal, 'entry.md'), None)
check('equal-contribution-retains-first', 'cli.layer', [layer[whole].preset, layer[whole].pair.location.line], ['first', 11])
clash = cli.layer(layer, conflict, 'entry.md')
assert clash is not None
failure = cli.disagreeing(*clash, 'entry.md', Reference('entry.md', 'entry.md'))
check('conflict-primary-origin', 'cli.disagreeing', asdict(failure.diagnostic.location), {'file': 'entry.md', 'line': 11, 'column': 5})
check('conflict-related-origin', 'cli.disagreeing', [one.line for one in failure.diagnostic.related], [31])
check('conflict-keeps-first-map', 'cli.layer', layer[whole].substitute.path, 'profiles/fixture.md')

payload = {'mode': 'accepted-source primitive observations; no three-layer production implementation',
           'method_sha256': digest(Path(__file__)),
           'module_sha256': {str(path.relative_to(SOURCE)): digest(path) for path in [SOURCE / 'src/prosiform/cli.py', SOURCE / 'src/prosiform/closure.py']},
           'observations': observations,
           'unsupported': ['Three independently attributed trial/configuration/writer layers', 'Retention of all equal contribution origins: cli.layer retains the first equal route', 'Candidate inactive/cached activation guards', 'Run-pair-specific diagnostics']}
(RECORD / 'primitive-results.json').write_text(json.dumps(payload, indent=2) + '\n')
if Path(__file__).resolve() != RECORD / 'proofs.py':
    (RECORD / 'proofs.py').write_text(Path(__file__).read_text())
print(json.dumps({'primitive_checks': len(observations), 'gaps': [one for one in observations if not one['matched']]}))
assert [one['id'] for one in observations if not one['matched']] == ['fragment-key-owner']
