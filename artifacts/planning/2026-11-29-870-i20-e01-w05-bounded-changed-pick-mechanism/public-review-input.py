from pathlib import Path
import hashlib
import json
import subprocess
from urllib.parse import quote

inventory = json.loads(Path('/tmp/pf-i20-w05-review-files.json').read_text())
revision = inventory['revision']
folder = Path('/tmp/pf-i20-w05-static-public-' + revision[:12])
folder.mkdir(exist_ok=False)
packet = ['Review this complete public-only I20 E01 W05 protocol, scenario, thin adapters and calibration. This is static scrutiny, not a claim that a native observation has run. The delivering agent is OpenAI; this is the different-family review. Find concrete correctness/evidence defects in binding, source/cwd/bytes/model/effort/lineage/status receipts, bounds, stop-after-invalid-control, successful writes, generic fixture validity and claims. Existing product harness/runner/scorer are reused unchanged. The monitor detects observed extra child-start calls and kills the arm process group; it does not prevent native creation. Concurrency is not a lifetime cap. Root requested/default child effort must not be represented as proof of a separate child effort readback. Exactly one bounded pair (one fresh caller and child each arm) is planned at the final W04 integrated source after separate coordinator release. No private classifier trials are resumed. All file bytes below were fetched anonymously from immutable public GitHub URLs and verified against committed bytes. Return PASS or REQUEST CHANGES with concrete findings, file/function pointers and minimal fixes; distinguish static limits from actual runtime findings. No tools, searches or side effects.']
proof = []
for index, row in enumerate(inventory['files']):
    url = 'https://raw.githubusercontent.com/m2ux/prosiform/' + revision + '/' + quote(row['path'], safe='/')
    target = folder / str(index)
    subprocess.run(['curl', '-q', '--fail', '--silent', '--show-error', url, '-o', str(target)], check=True)
    content = target.read_bytes()
    assert hashlib.sha256(content).hexdigest() == row['sha256']
    proof.append({**row, 'url': url, 'anonymous_verified': True})
    packet.append('\n===== ' + row['path'] + ' =====\n' + content.decode())
text = '\n'.join(packet)
Path('/tmp/pf-i20-w05-static-input.txt').write_text(text)
Path('/tmp/pf-i20-w05-static-proof.json').write_text(json.dumps({'revision':revision,'files':proof,'input_sha256':hashlib.sha256(text.encode()).hexdigest(),'input_bytes':len(text.encode())},indent=2)+'\n')
print(json.dumps({'anonymous_public_files':len(proof),'input_bytes':len(text.encode()),'input_sha256':hashlib.sha256(text.encode()).hexdigest()}))
