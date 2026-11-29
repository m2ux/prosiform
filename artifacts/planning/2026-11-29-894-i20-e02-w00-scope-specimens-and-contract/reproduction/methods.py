"""Source-bound public scope specimens; no native or service invocation."""

import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ENGINEERING = Path('/home/mike1/projects/dev/md-composer/.engineering')
SOURCE = Path('/home/mike1/projects/dev/md-composer/.project/main/.worktrees/pr/896-2e49afdf359f')
RECORD = ENGINEERING / 'artifacts/planning/2026-11-29-894-i20-e02-w00-scope-specimens-and-contract'
if len(sys.argv) > 2 and sys.argv[1] == '--fresh-root':
    RECORD = Path(sys.argv[2]).resolve()
SPECIMENS = ENGINEERING / 'artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/specimens'
PYTHON = '/home/mike1/.local/share/uv/tools/prosiform/bin/python'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def json_file(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')


def adapter(transport=True):
    """Project scrutinised valid objects onto existing metadata and map seams.

    The candidate witnesses fixed named choices only. It adds no production
    validation, inactive-declaration guard, three-layer map or pick-time capture.
    """
    from prosiform import cli, metadata

    scopes = {}
    original_preset = metadata._preset
    original_entry_stubs = cli.entry_stubs
    original_routed = cli.routed

    def projected(name, mapping):
        for key, value in zip(mapping.children[::2], mapping.children[1::2]):
            if key.value == 'subst' and value.kind == 'map':
                settings = {k.value: v for k, v in zip(value.children[::2], value.children[1::2])}
                scopes[(key.location.file, name)] = settings.get('scope').value if 'scope' in settings else 'document'
                value.kind = 'seq'
                value.children = settings['pairs'].children
        return original_preset(name, mapping)

    def captured(entry, conversion):
        pairs = original_entry_stubs(entry, conversion)
        for preset in conversion.presets:
            if scopes.get((entry.path, preset.name)) == 'run' and preset.name.casefold() in cli.run_names(entry):
                clash = cli.layer(pairs, preset, entry.path)
                if clash:
                    raise cli.disagreeing(*clash, entry.path, entry)
        return pairs

    def relevant(path, conversion, *args, **kwargs):
        alternatives = kwargs.get('alternatives', args[4] if len(args) > 4 else None)
        if alternatives is not None and any(scopes.get((path, preset.name)) == 'run' for preset in alternatives):
            return True
        return original_routed(path, conversion, *args, **kwargs)

    metadata._preset = projected
    if transport:
        cli.entry_stubs = captured
        cli.routed = relevant


def one():
    sys.path.insert(0, str(SOURCE / 'src'))
    from prosiform import cli, closure, metadata

    mode, root, entry, output = sys.argv[2:]
    os.chdir(root)
    if mode in ('candidate', 'projection-only'):
        adapter(mode == 'candidate')
    stdout, stderr = io.StringIO(), io.StringIO()
    args = ['-d', 'json', '-o', output, entry]
    status = cli.main(args, stdout, stderr)
    json_file(Path(root).parent / 'result.json', {
        'mode': mode, 'arguments': args, 'exit': status,
        'method_sha256': digest(Path(__file__)),
        'interpreter': sys.executable,
        'modules': {name: {'path': module.__file__, 'sha256': digest(Path(module.__file__))} for name, module in [('cli', cli), ('closure', closure), ('metadata', metadata)]},
    })
    Path(root).parent.joinpath('stdout').write_text(stdout.getvalue())
    Path(root).parent.joinpath('stderr').write_text(stderr.getvalue())


def declared(body, settings='{}'):
    return '---\nprosiform: ' + settings + '\n---\n' + body


def generate():
    if (RECORD / 'observations').exists():
        raise FileExistsError('Evidence is immutable; use --fresh-root with an unused output directory')
    RECORD.mkdir(parents=True, exist_ok=True)
    method = RECORD / 'methods.py'
    if Path(__file__).resolve() != method.resolve():
        shutil.copyfile(__file__, method)
    historical = {str(p.relative_to(SPECIMENS)): digest(p) for p in sorted(SPECIMENS.rglob('*')) if p.is_file()}
    cases = []

    def run(name, origin, mode='baseline', entry='entry.md', changes=None, profile='fixture'):
        base = RECORD / 'observations' / name
        root = base / 'source'
        root.mkdir(parents=True, exist_ok=True)
        for path in origin.rglob('*.md'):
            if 'bundles' not in path.relative_to(origin).parts:
                target = root / path.relative_to(origin)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, target)
        for path, text in (changes or {}).items():
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text)
        output = str(root / 'bundles' / profile)
        command = [PYTHON, str(method), '--one', mode, str(root), entry, output]
        result = subprocess.run(command, text=True, capture_output=True)
        (base / 'process.stderr').write_text(result.stderr)
        if result.returncode:
            raise RuntimeError((name, result.returncode, result.stderr))
        actual = json.loads((base / 'result.json').read_text())
        actual.update({'id': name, 'process_arguments': command,
                       'source_files': {str(p.relative_to(RECORD)): digest(p) for p in sorted(root.rglob('*.md')) if 'bundles' not in p.relative_to(root).parts},
                       'bundles': {str(p.relative_to(RECORD)): digest(p) for p in sorted((root / 'bundles').rglob('*.md'))}})
        actual['diagnostic_codes'] = [json.loads(line)['code'] for line in (base / 'stderr').read_text().splitlines() if line.strip()]
        json_file(base / 'result.json', actual)
        cases.append(actual)
        return actual

    for profile in ('fixture', 'production'):
        actual = run('stub-' + profile, SPECIMENS / 'controls', entry=f'[Entry](entry.md "{profile}")', profile=profile)
        assert actual['exit'] == 0, actual
        matched = []
        for bundle in actual['bundles']:
            path = RECORD / bundle
            old = SPECIMENS / 'controls' / 'bundles' / profile / path.parent.name / path.name
            matched.append(old.is_file() and digest(old) == digest(path))
        assert matched and all(matched), (profile, matched)

    for name, key, target, child in [
        ('explicit-value-fragment', 'profiles/current.md', 'fixture.md#report-owner', (SPECIMENS / 'controls' / 'child.md').read_text()),
        ('fragment-value-owner', 'profiles/fixture.md#board-number', '#report-owner', (SPECIMENS / 'controls' / 'child.md').read_text().replace('profiles/current.md', 'profiles/fixture.md')),
    ]:
        settings = '\n  fixture:\n    stub: Public fragment control\n    subst: [{"' + key + '": "' + target + '"}]'
        actual = run(name, SPECIMENS / 'controls', entry='[Entry](entry.md "fixture")', changes={'entry.md': declared('# Fragment Replacement\n\nDispatch [⇉ Read Board](child.md).\n', settings), 'child.md': child})
        assert actual['exit'] == 0
        child_text = next((RECORD / p).read_text() for p in actual['bundles'] if p.endswith('/child.bundle.md'))
        assert 'OWNER_FIXTURE' in child_text and '810001' not in child_text

    refusal = run('nested-refusal', SPECIMENS / 'proposed', entry='[Entry](shape-only.md "selected")')
    assert refusal['exit'] == 1 and refusal['diagnostic_codes'] == ['E_INVALID_CONVERSION_METADATA'] and not refusal['bundles']
    for harness in ('codex', 'claude'):
        for profile in ('fixture', 'production'):
            actual = run('candidate-' + harness + '-' + profile, SPECIMENS / 'proposed', mode='candidate', entry=f'[Entry](entry.md "{harness}, {profile}")', profile=profile)
            # Keep unsuccessful adapter probes as observations.
            if actual['exit'] == 0:
                texts = [(RECORD / p).read_text() for p in actual['bundles']]
                child = next(text for path, text in zip(actual['bundles'], texts) if path.endswith('/child.bundle.md'))
                root_bundle = next(text for path, text in zip(actual['bundles'], texts) if path.split('/')[-1].startswith('entry-'))
                assert ('810001' if profile == 'fixture' else '820002') in child
                assert 'OWNER_' not in child
                assert f'profiles/{profile}.md#report-owner' in child
                assert ('HARNESS_CODEX' if harness == 'codex' else 'HARNESS_CLAUDE') in root_bundle
                assert 'UNBOUND_HARNESS' not in root_bundle

    current = declared('# Logical Profile\n\n## Board Number\n\n900003\n\n## Report Owner\n\nOWNER_LOGICAL\n')
    actual = run('projection-without-run-map', SPECIMENS / 'proposed', mode='projection-only', entry='[Entry](entry.md "codex, fixture")', changes={'profiles/current.md': current})
    assert actual['exit'] == 0
    child_text = next((RECORD / p).read_text() for p in actual['bundles'] if p.endswith('/child.bundle.md'))
    assert '900003' in child_text and '810001' not in child_text

    retained = RECORD / 'observations/candidate-missing-profile/result.json'
    if retained.exists():
        cases.append(json.loads(retained.read_text()))
    actual = run('candidate-missing-profile-v2', SPECIMENS / 'proposed', mode='candidate', entry='[Entry](entry.md "codex")', changes={'profiles/current.md': current})
    assert actual['exit'] == 2 and not actual['bundles']
    actual = run('candidate-conflicting-profile', SPECIMENS / 'proposed', mode='candidate', entry='[Entry](entry.md "codex, fixture, production")')
    assert actual['exit'] == 2 and not actual['bundles']

    richer = (SPECIMENS / 'proposed' / 'entry.md').read_text().replace('Use [harness](harness.md). Dispatch [⇉ Read Board](child.md).', 'Use [harness](harness.md). Read [board inline](child.md#read-board).\n\n## Compose Board\n\n[↳ Read board](child.md#read-board)\n\nDispatch [⇉ Read Board](child.md) and [⇉ Read Board Again](child.md).')
    child = (SPECIMENS / 'proposed' / 'child.md').read_text().replace('# Read Board', '# Child Flow\n\n## Read Board') + '\nDispatch [⇉ Grandchild](grandchild.md).\n'
    grandchild = declared('# Grandchild\n\nRead [board number](profiles/current.md#board-number).\n')
    retained = RECORD / 'observations/candidate-transitive-reach/result.json'
    if retained.exists():
        cases.append(json.loads(retained.read_text()))
    actual = run('candidate-transitive-reach-v2', SPECIMENS / 'proposed', mode='candidate', entry='[Entry](entry.md "codex, fixture")', changes={'entry.md': richer, 'child.md': child, 'grandchild.md': grandchild})
    assert actual['exit'] == 0, actual
    assert len(actual['bundles']) == 3
    for bundle in actual['bundles']:
        assert '810001' in (RECORD / bundle).read_text()

    actual = run('writer-selected-over-default', SPECIMENS / 'controls', entry='[Entry](entry.md "production")', changes={'entry.md': declared('# Local Layers\n\nRead [board number](profiles/current.md#board-number).\n', '\n  default:\n    subst: [{profiles/current.md: fixture.md}]\n  production:\n    subst: [{profiles/current.md: production.md}]')})
    assert actual['exit'] == 0
    assert '820002' in (RECORD / next(iter(actual['bundles']))).read_text()

    local = '''\n  fixture:\n    subst: [{profiles/current.md: fixture.md}]'''
    actual = run('document-writer-only', SPECIMENS / 'controls', entry='[Entry](entry.md "fixture")', changes={'entry.md': declared('# Document Scope\n\nRead [board number](profiles/current.md#board-number). Dispatch [⇉ Read Board](child.md).\n', local), 'profiles/current.md': current})
    assert actual['exit'] == 0
    root_text = next((RECORD / p).read_text() for p in actual['bundles'] if p.split('/')[-1].startswith('entry-'))
    child_text = next((RECORD / p).read_text() for p in actual['bundles'] if p.endswith('/child.bundle.md'))
    assert '810001' in root_text and '900003' in child_text and '810001' not in child_text

    nested_stub = declared('# Included Trial\n\nRead [board number](profiles/current.md#board-number).\n', '\n  fixture:\n    stub: Public synthetic trial\n    subst: [{profiles/current.md: fixture.md}]')
    for name, body, tags in [
        ('inactive-included-stub', 'Read [child](child.md).', ''),
        ('matching-name-included-stub', 'Read [child](child.md).', 'fixture'),
        ('cached-explicit-stub', 'Read [child](child.md), then [selected child](child.md "fixture").', ''),
    ]:
        actual = run(name, SPECIMENS / 'controls', entry=f'[Entry](entry.md "{tags}")', changes={'entry.md': declared('# Wrapper\n\n' + body + '\n'), 'child.md': nested_stub, 'profiles/current.md': current})
        assert actual['exit'] == 1 and actual['diagnostic_codes'] == ['E_STUB_OFF_ENTRY'] and not actual['bundles']

    field_source = declared('# Nested Fields\n\n## Read\n\nRead [field](#board-number).\n\n## Board Number\n\nORIGINAL_FIELD\n\n## Report Owner\n\nREPLACEMENT_FIELD\n', '\n  default:\n    subst: [{"#board-number": "#report-owner"}]')
    actual = run('nested-fragment-key', SPECIMENS / 'controls', changes={'entry.md': declared('# Fragment Ownership\n\nRead [fields](nested/fields.md#read).\n'), 'nested/fields.md': field_source})
    assert actual['exit'] == 2 and actual['diagnostic_codes'] == ['E_INVALID_USAGE'] and not actual['bundles']

    nested_run = declared('# Nested Run\n\nRead [board number](profiles/current.md#board-number).\n', '\n  fixture:\n    subst:\n      scope: run\n      pairs: [{profiles/current.md: production.md}]')
    for name, links in [
        ('candidate-nested-run-inactive', 'Read [child](child.md).'),
        ('candidate-cached-run-activation', 'Read [child](child.md), then [explicit child](child.md "fixture").'),
    ]:
        head = (SPECIMENS / 'proposed' / 'entry.md').read_text()
        head = head.replace('Use [harness](harness.md). Dispatch [⇉ Read Board](child.md).', 'Use [harness](harness.md). ' + links)
        actual = run(name, SPECIMENS / 'proposed', mode='candidate', entry='[Entry](entry.md "codex, fixture")', changes={'entry.md': head, 'child.md': nested_run})
        assert actual['exit'] == 0
        # The explicit cached activation is an unsupported negative boundary.
        assert '810001' in (RECORD / next(iter(actual['bundles']))).read_text()

    shape_cases = {
        'document-omitted': ('{pairs: []}', True),
        'document-explicit': ('{scope: document, pairs: []}', True),
        'run-explicit': ('{scope: run, pairs: []}', True),
        'pairs-missing': ('{scope: run}', False),
        'pairs-scalar': ('{pairs: wrong}', False),
        'scope-number': ('{scope: 1, pairs: []}', False),
        'scope-unknown': ('{scope: ambient, pairs: []}', False),
        'unknown-key': ('{pairs: [], other: true}', False),
        'duplicate-key': ('{pairs: [], pairs: []}', False),
        'legacy-list': ('[]', False),
    }
    shapes = []
    for name, (shape, intended) in shape_cases.items():
        actual = run('shape-' + name, SPECIMENS / 'controls', entry='[Entry](entry.md "selected")', changes={'entry.md': declared('# Shape\n\nPublic synthetic body.\n', '\n  selected:\n    subst: ' + shape)})
        shapes.append({'id': name, 'authored_contract_valid_shape': intended, 'actual_baseline_exit': actual['exit'], 'observation': 'observations/shape-' + name + '/result.json'})

    json_file(RECORD / 'shape-expectations.json', {'status': 'authored requirements; baseline statuses are observations, candidate does not validate the new schema', 'cases': shapes})
    if not (RECORD / 'historical-hashes.json').exists():
        json_file(RECORD / 'historical-hashes.json', historical)
    assert historical == {str(p.relative_to(SPECIMENS)): digest(p) for p in sorted(SPECIMENS.rglob('*')) if p.is_file()}
    json_file(RECORD / 'results.json', {'accepted_revision': 'dd5a4817683f3f639d5dd4d9943218b1a4ed0b6f', 'inspection_revision': '2e49afdf359f0aad9419bb1d47352f9eaf60f3f9', 'tree': '27de8801c0fe8e8f7e847a6a47eef4481aec9ae4', 'native_trials': False, 'cases': cases})
    print(json.dumps({'cases': len(cases), 'candidate': [{'id': c['id'], 'exit': c['exit'], 'codes': c['diagnostic_codes']} for c in cases if c['mode'] == 'candidate']}))


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--one':
        one()
    else:
        generate()
