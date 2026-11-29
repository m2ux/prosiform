from pathlib import Path
import argparse
import hashlib
import json
import os
import signal
import subprocess
import time

parser=argparse.ArgumentParser()
parser.add_argument('--prefix',default='/tmp/pf-i20-w05-static')
prefix=parser.parse_args().prefix
source = Path(prefix+'-input.txt').read_bytes()
proof = json.loads(Path(prefix+'-proof.json').read_text())
assert hashlib.sha256(source).hexdigest() == proof['input_sha256']
assert all(row['anonymous_verified'] for row in proof['files'])
cwd = Path(prefix+'-empty')
cwd.mkdir(exist_ok=False)
mcp = Path('/tmp/pf-i20-w05-empty-mcp.json')
mcp.write_text('{"mcpServers":{}}\n')
argv = ['claude','--safe-mode','--restricted','--tools','','--mcp-config',str(mcp),'--strict-mcp-config','--no-session-persistence','--disable-slash-commands','--permission-mode','dontAsk','--output-format','json','--model','claude-sonnet-5-5','--effort','low','--max-budget-usd','3','--system-prompt','Review only the complete public input supplied. No tools or external data. Give concrete static correctness findings; do not claim runtime execution.','-p']
env = {name:value for name,value in os.environ.items() if not name.startswith('ANTHROPIC_') and name not in {'CLAUDE_CODE_USE_BEDROCK','CLAUDE_CODE_USE_VERTEX','CLAUDE_CODE_USE_FOUNDRY','CLAUDE_CODE_OAUTH_TOKEN'}}
began = time.monotonic()
process = subprocess.Popen(argv,cwd=cwd,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
try:
    stdout,stderr=process.communicate(source,timeout=600)
    status=process.returncode
except subprocess.TimeoutExpired:
    os.killpg(process.pid,signal.SIGKILL)
    stdout,stderr=process.communicate()
    status='timeout'
Path(prefix+'-review.json').write_bytes(stdout)
Path(prefix+'-review.stderr').write_bytes(stderr)
record={'exit_status':status,'duration_seconds':round(time.monotonic()-began,3),'model':'claude-sonnet-5-5','effort':'low','max_budget_usd':3,'limit_seconds':600,'input_sha256':proof['input_sha256'],'input_bytes':len(source),'input_revision':proof['revision'],'tool_access':False,'fresh_empty_cwd':True}
Path(prefix+'-attempt.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record))
if status != 0:
    raise SystemExit(1)
