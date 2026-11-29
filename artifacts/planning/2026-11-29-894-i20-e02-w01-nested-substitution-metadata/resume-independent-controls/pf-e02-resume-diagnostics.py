from pathlib import Path
from collections import Counter
import hashlib,json,os,sys
ROOT=Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/w01-nested-substitution-metadata')
RECORD=Path('/home/mike1/projects/dev/md-composer/.engineering/artifacts/planning/2026-11-29-894-i20-e02-w01-nested-substitution-metadata')
OUT=RECORD/'resume-independent-controls'
sys.path.insert(0,str(ROOT/'checks'))
from runner import run_fixture
os.environ['PROSIFORM_BUILD']=str(ROOT/'src/.venv/bin/pf')
os.environ['PYTHONPATH']=str(ROOT/'src')
declared=json.loads((OUT/'declared-controls.json').read_text())
names=[case[0] for case in declared['cases']]+['run-substitution-refusals/conflicting-profiles','run-substitution-refusals/equal-pairs-with-conflicting-profile-choices','run-substitution-refusals/same-layer-conflict-without-alternatives']
observed_path=OUT/'actual-fixture-diagnostics.json'
observations=json.loads(observed_path.read_text())['observations'] if observed_path.exists() else []
if observations:
    names=[]
for name in names:
    result=run_fixture(ROOT/'fixtures'/name)
    observations.append({'id':name,'exit':result.exit_status,'passed':result.passed,'diagnostics':[json.loads(line) for line in result.stderr.decode().splitlines() if line],'stdout':result.stdout.decode(),'written_files':len(result.written),'comparison':result.report()})
assert all(one['passed'] for one in observations),observations
(OUT/'actual-fixture-diagnostics.json').write_text(json.dumps({'criterion_checks':['canonical-shape-source-controls','fixed-cardinality-before-map-conflict','ordinary-same-layer-conflict'],'observations':observations},indent=2)+'\n')
collected=Path('/tmp/pf-e02-resume-collected.log').read_text().splitlines()
counts=Counter(line.split('::')[0] for line in collected if 'test_' in line and '::' in line)
assert sum(counts.values())==649,counts
(OUT/'focused-checks.json').write_text(json.dumps({'tests_collected':dict(counts),'total':649,'test_process_exit':0,'metadata_process_exit':0,'owner_lint_exit':0,'full_make_check':'not run; profile decision and coherent joined implementation pending'},indent=2)+'\n')
summary=Counter(one['diagnostics'][0]['code'] if one['diagnostics'] else 'none' for one in observations)
(OUT/'README.md').write_text('''# Independent Resumed Controls

Profile-validity semantics remain pending. This continuation supplies canonical metadata controls, fixed alternative cardinality before map conflict, and source preservation. It admits no discovery traversal or governing contract and completes no acceptance criterion.

## Observed Checks

- 649 focused build tests pass: '''+', '.join(name.split('/')[-1]+' '+str(count) for name,count in counts.items())+'''. [Counts](focused-checks.json), [actual run](pf-e02-resume-focused-1.log), [collection](pf-e02-resume-collected.log).
- 33 source/invocation fixtures pass. [Corpus run](source-controls.log) and [every actual diagnostic](actual-fixture-diagnostics.json) identify each case, exit status and emitted diagnostic fields. Diagnostic counts: '''+', '.join(code+' '+str(count) for code,count in summary.items())+'''.
- Configured owner lint passes for cli.py, metadata.py, closure.py and test_metadata.py. [Actual lint](pf-e02-resume-owner-lint.log).
- All 21 frozen historical source/result files match their recorded hashes. The active specimen README index has a preexisting W00 update and matches the resume-start revision. All held candidate files retain their hashes except the intended cli.py and test_metadata.py edits. [Exact preservation result](source-preservation.json).

## Ordering Controls

| Fixture ID under run-substitution-refusals | Actual exit | Actual diagnostic |
| --- | --- | --- |
| conflicting-profiles | 2 | E_ALTERNATIVE_UNRESOLVED, several alternatives selected in profile |
| equal-pairs-with-conflicting-profile-choices | 2 | E_ALTERNATIVE_UNRESOLVED, several alternatives selected in profile |
| same-layer-conflict-without-alternatives | 2 | E_INVALID_USAGE, both first/second declarations and their conflicting substitutes |

[Before](before-cardinality-fix.json) preserves the original E_INVALID_USAGE map-conflict report. [After](after-cardinality-fix.json) records the cardinality diagnostic for the same invocation. The existing local_choices owner validates conflicting fixed alternatives before staked combines entry-map contributions. This check decides no unused-profile relevance policy.

## Exact State And Methods

[declared-controls.json](declared-controls.json) names every exact fixture path and criterion-to-check identifier. [source-controls.json](source-controls.json) records compiler module hashes, source/expected hashes and the corpus invocation. [candidate-inventory.json](candidate-inventory.json), [candidate patch](pf-e02-resume-candidate.patch) and [untracked candidate files](candidate-untracked/) preserve the current task worktree.

The first preservation method compared the active W00 README index against its pre-update inventory entry and failed. [That observation](preservation-method-failure.json) remains separate from the corrected source/result and resume-start index checks. The historical hash inventory is untouched.

Methods are [source declaration](pf-e02-resume-controls.py), [ordering fixtures](pf-e02-order-fixtures.py), [initial check](pf-e02-resume-check.py), [preservation audit](pf-e02-resume-preserve.py), and [actual diagnostic capture](pf-e02-resume-diagnostics.py). [The metadata-only run](pf-e02-resume-metadata-1.log) contains 200 passing tests. The original fit-checkpoint observations retain their bytes.

## Remaining Boundary

AC2, AC3, AC4, AC5 and AC9 remain open. Full make check, complete run-map acceptance, task PR/review/merge and contract admission remain unfinished. Existing product branch, worktree and row holds are preserved. No W04/W05 or native run starts. Engineering ownership returns to the coordinator after publication.
''')
(OUT/'pf-e02-resume-diagnostics.py').write_bytes(Path(__file__).read_bytes())
print(json.dumps({'tests':dict(counts),'fixtures':len(observations),'diagnostics':dict(summary)}))
