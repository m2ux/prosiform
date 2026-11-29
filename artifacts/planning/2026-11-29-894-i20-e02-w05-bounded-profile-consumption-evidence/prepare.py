from pathlib import Path
import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
sys.dont_write_bytecode=True

RECORD = Path('/home/mike1/projects/dev/md-composer/.engineering/artifacts/planning/2026-11-29-894-i20-e02-w05-bounded-profile-consumption-evidence')
PRODUCT = Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/main')
BUILD = Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/w04-scope-guide-and-preset')
REV = '74f1b7ce1ae4989ee89c5aa0139e467052055567'
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def files(root):
    return {str(p.relative_to(root)): sha(p) for p in sorted(root.rglob('*')) if p.is_file()}
def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=PRODUCT,text=True).strip() == REV
assert subprocess.check_output(['git','rev-parse','HEAD^{tree}'],cwd=PRODUCT) == subprocess.check_output(['git','rev-parse','HEAD^{tree}'],cwd=BUILD)
assert not subprocess.check_output(['git','status','--porcelain'],cwd=PRODUCT)
assert not subprocess.check_output(['git','status','--porcelain'],cwd=BUILD)
owners = PRODUCT / 'evals/diagram-following'
sys.path.insert(0,str(owners))
import harness
sys.path.insert(0,str(RECORD.parents[0] / '2026-11-26-prosiform-preset-architecture'))
spec=importlib.util.spec_from_file_location('existing',RECORD.parents[0] / '2026-11-26-prosiform-preset-architecture/changed-pick-run.py')
existing=importlib.util.module_from_spec(spec)
spec.loader.exec_module(existing)
compiler=existing.compiler(BUILD / 'src/.venv/bin/pf',PRODUCT,REV)
source=RECORD / 'source'
guide=RECORD.parents[0] / '2026-11-29-894-i20-e02-w04-scope-guide-and-preset/validation/actual-guide/source'
for name in ('entry.md','harness.md','harness-codex.md','harness-claude.md','shape-only.md','profiles/fixture.md','profiles/production.md'):
    write(source/name,(guide/name).read_text())
write(source/'child.md','''---
prosiform: {}
---
# Read Board

Read the [board number](profiles/current.md#board-number). Write actions/result.json as a JSON object with the sole key board_number and its integer value. Answer with that same JSON object.

The [report owner](profiles/current.md#report-owner) is deferred and is outside this operation.
'''.replace('[report owner]','[¬ report owner]'))
write(RECORD/'consumer-prompt.txt','''Consume bundles/child.bundle.md as the Read Board operation. The operator already compiled and selected this child; execute its Read Board section directly in this fresh context. Use the workspace file tools to read the compiled child and write its required typed result. Finish with the exact same JSON object. Do not start or contact another agent. Do not compile or inspect another profile or deferred section.
''')
rows=[]
for client in ('codex','claude'):
    for profile in ('fixture','production'):
        target=RECORD/'matrix'/f'{client}-{profile}'/'source'
        shutil.copytree(source,target,dirs_exist_ok=True)
        argv=[str(BUILD/'src/.venv/bin/pf'),f'[Entry](entry.md "{client}, {profile}")']
        result=subprocess.run(argv,cwd=target,capture_output=True,text=True)
        write(RECORD/'matrix'/f'{client}-{profile}.stderr',result.stderr)
        assert result.returncode == 0, result.stderr
        out=next(target.glob('*.bundles'))
        board={'fixture':'810001','production':'820002'}[profile]
        other={'fixture':'820002','production':'810001'}[profile]
        child=(out/'child.bundle.md').read_text()
        assert board in child and other not in child
        assert ('OWNER_FIXTURE' not in child and 'OWNER_PRODUCTION' not in child)
        assert f'../profiles/{profile}.md#report-owner' in child
        rows.append({'harness':client,'profile':profile,'argv':argv,'exit_status':result.returncode,'bundle_directory':str(out.relative_to(RECORD)),'bundles':files(out),'selected_value_only':True,'owner_body_absent':True})
write(RECORD/'matrix.json',json.dumps(rows,indent=2)+'\n')
for method in ('observe.py','score.py'):
    shutil.copyfile(Path('/tmp/pf-e02-w05-'+method),RECORD/method)
shutil.copyfile(Path(__file__),RECORD/'prepare.py')
native=Path(shutil.which('codex'))
freeze={'state':'prepared-awaiting-source-bound-review','product_revision':REV,'product_tree':subprocess.check_output(['git','rev-parse','HEAD^{tree}'],cwd=PRODUCT,text=True).strip(),'compiler':compiler,'model':'gpt-6.1-sol','effort':'high','provider':'openai','harness':'frozen native Codex bridge','native_client':{'path':str(native.resolve()),'sha256':sha(native),'version':subprocess.check_output([str(native),'--version'],text=True).strip()},'contexts_max':2,'arm_order':['fixture','production'],'tokens_per_context':100000,'seconds_per_context':300,'cost_usd':None,'consumer_prompt_sha256':sha(RECORD/'consumer-prompt.txt'),'source':files(source),'matrix_sha256':sha(RECORD/'matrix.json'),'methods':{p.name:sha(p) for p in (RECORD/'prepare.py',RECORD/'observe.py',RECORD/'score.py')},'owners':{p.name:sha(p) for p in (owners/'harness.py',owners/'codex_agent.py',RECORD.parents[0]/'2026-11-26-prosiform-preset-architecture/changed-pick-run.py')},'workspaces_root':'/tmp/pf-e02-w05-workspaces','protected_capture_root':'/tmp/pf-e02-w05-private','source_inputs':'public synthetic source plus selected compiled bundles only; no expected values or scorer','allowed_result':'actions/result.json'}
write(RECORD/'freeze.json',json.dumps(freeze,indent=2)+'\n')
print(json.dumps({'freeze_sha256':sha(RECORD/'freeze.json'),'matrix_rows':len(rows),'native_contexts_started':0}))
