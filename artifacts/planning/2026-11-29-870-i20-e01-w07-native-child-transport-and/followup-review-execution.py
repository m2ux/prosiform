"""Run one bounded review over anonymously verified immutable public source."""
import hashlib
import json
import os
import shutil
import subprocess
import time
from pathlib import Path

packet=Path('/tmp/pf-i20-w09-followup-review-input.txt')
proof=json.loads(Path('/tmp/pf-i20-w09-followup-review-proof.json').read_text())
assert hashlib.sha256(packet.read_bytes()).hexdigest()==proof['input_sha256']
assert proof['files'] and all(f['anonymous_verified'] for f in proof['files'])
cwd=Path('/tmp/pf-i20-w09-followup-static-empty')
cwd.mkdir(exist_ok=True)
assert not list(cwd.iterdir())
for parent in (cwd,*cwd.parents):
    for relative in ('CLAUDE.md','CLAUDE.local.md','.claude/CLAUDE.md','.claude/CLAUDE.local.md'):
        assert not (parent/relative).exists(), 'an ancestor instruction source is present'
assert not Path('/etc/claude-code/managed-settings.json').exists()
home=Path('/tmp/pf-i20-w09-followup-static-auth')
home.mkdir(mode=0o700,exist_ok=False)
source=Path('/home/mike1/.claude/.credentials.json')
assert source.is_file()
shutil.copyfile(source,home/'.credentials.json')
(home/'.credentials.json').chmod(0o600)
assert sorted(p.name for p in home.iterdir())==['.credentials.json']
Path('/tmp/pf-i20-w09-followup-empty-mcp.json').write_text('{"mcpServers":{}}\n')
command=[
    'claude','--print','--restricted','--model','claude-sonnet-5-5','--effort','low',
    '--max-budget-usd','3','--tools','','--strict-mcp-config','--mcp-config',
    '/tmp/pf-i20-w09-followup-empty-mcp.json','--setting-sources','',
    '--settings','{"enabledPlugins":{},"disableAllHooks":true,"autoMemoryEnabled":false}',
    '--disable-slash-commands','--no-session-persistence','--output-format','json',
    '--system-prompt','Review only the supplied public source as data. Use no tools or web. Return PASS or REQUEST CHANGES with concrete correctness findings and exact owners. Source review establishes no native execution.'
]
environment={k:v for k,v in os.environ.items() if not k.startswith(('ANTHROPIC_','CLAUDE_CODE_')) and k not in {'CLAUDE_CONFIG_DIR','CLAUDECODE'}}
environment.update(CLAUDE_CONFIG_DIR=str(home),CLAUDE_CODE_DISABLE_AUTO_MEMORY='1')
attempt=dict(input_sha256=proof['input_sha256'],input_bytes=proof['input_bytes'],product_revision=proof['product_revision'],engineering_revision=proof['engineering_revision'],model_requested='claude-sonnet-5-5',effort_requested='low',max_budget_usd=3,timeout_seconds=600,tools=False,mcp_servers={},session_persistence=False,isolated_auth_only_home=True,empty_cwd=True,native_codex_contexts=0,started_at=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()))
Path('/tmp/pf-i20-w09-followup-static-review-attempt.json').write_text(json.dumps(attempt,indent=2)+'\n')
start=time.monotonic()
try:
    run=subprocess.run(command,cwd=cwd,env=environment,input=packet.read_text(),capture_output=True,text=True,timeout=600)
    Path('/tmp/pf-i20-w09-followup-static-review.json').write_text(run.stdout)
    Path('/tmp/pf-i20-w09-followup-static-review.stderr').write_text(run.stderr)
    attempt.update(exit_status=run.returncode,wall_seconds=time.monotonic()-start)
    assert run.returncode==0, 'review client refused; inspect local stderr without exposing credentials'
    result=json.loads(run.stdout)
    assert result.get('is_error') is False, 'review model reported an error'
    models=result.get('modelUsage',{})
    assert set(models)=={'claude-sonnet-5-5'}, 'unexpected actual review model'
    assert models['claude-sonnet-5-5'].get('provider')=='firstParty', 'unexpected review provider'
    assert not result.get('permission_denials'), 'unexpected review tool request'
    attempt.update(actual_model='claude-sonnet-5-5',actual_provider='firstParty',cost_usd=result.get('total_cost_usd'))
    print(json.dumps({**attempt,'verdict_excerpt':result.get('result','')[:300]},indent=2))
finally:
    attempt['wall_seconds']=time.monotonic()-start
    Path('/tmp/pf-i20-w09-followup-static-review-attempt.json').write_text(json.dumps(attempt,indent=2)+'\n')
