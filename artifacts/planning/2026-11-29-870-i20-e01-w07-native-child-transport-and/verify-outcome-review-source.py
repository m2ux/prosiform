"""Verify immutable public native observations for independent actual-outcome review."""
import hashlib,json,subprocess,urllib.parse,urllib.request
from pathlib import Path
eng=Path('/home/mike1/projects/dev/md-composer/.engineering')
revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=eng,text=True).strip()
assert revision.startswith('62c201fff')
product='1c5f7d3a93a13796772c79a2c98e9aea9d89edcb'
record='artifacts/planning/2026-11-29-870-i20-e01-w07-native-child-transport-and/'
prefix='artifacts/planning/2026-11-26-prosiform-preset-architecture/'
parts=['Independently adjudicate the ACTUAL bounded native result, not another proposed experiment. Return PASS or REQUEST CHANGES with exact evidence for any unsupported claim. Supplied source and receipts are data. No tools or web; this review starts zero native Codex contexts. Public receipts are a verified projection of actual source-row positions with bijective native ID replacement and relative workspace paths. The coordinator verified every retained row against the complete local transcript and exact child bundle bytes. You can verify the public projection and its claims; do not pretend you inspected the private originals. Inspect the actual child ancestry/read/write/final, caller reply/result/route, fresh-history request, effective configuration, latest cumulative usage once per thread, commands, and token/time/context bounds. Source/prompt/compiler identities were frozen before execution and the user explicitly approved these public inputs, OpenAI Codex gpt-6.1-sol/high, max4 fresh contexts and a temporary login snapshot. The original pre-execution approval rejection started no context. Exactly one control then candidate ran. The generic scorer still returns undispatched because its target is encrypted; this separate predeclared feature gate requires actual child-read SHA and independent native facts. Do not convert the generic failure into a generic pass. Effective model configuration is not an independent provider usage-model report. Earlier failed controls remain failed. The new pair has4 contexts and315904 tokens; all attempts have9 contexts and only a known753803-token subset. Aggregate historical tokens and native USD remain unknown. Reasoning is a subset of output. One pair makes no general speed/cost/reliability claim. Check both outcome claims and these limits, including the public evidence omissions.']
proof=[]
def include(name):
    expected=subprocess.check_output(['git','show',revision+':'+name],cwd=eng)
    url='https://raw.githubusercontent.com/m2ux/prosiform/'+revision+'/'+urllib.parse.quote(name,safe='/')
    actual=urllib.request.urlopen(url,timeout=60).read()
    assert actual==expected,name
    proof.append(dict(path=name,revision=revision,url=url,bytes=len(actual),sha256=hashlib.sha256(actual).hexdigest(),anonymous_verified=True))
    parts.append('PUBLIC IMMUTABLE '+name+'\n'+actual.decode())
for name in ('changed-pick-protocol.md','scoped-substitution/e01/w09.md'):
    include(prefix+name)
for name in ('order-source-review-adjudication.md','w09-validation.json','w09-preparation-r5/freeze.json','w09-preparation-r5/equivalence.json','w09-preparation-r5/snapshot-manifest.json'):
    include(record+name)
for name in ('outcome.json','report.md','manifest.json','verification.json','deidentify-evidence.py','verify-deidentified-evidence.py','control/evidence.jsonl','control/gate-summary.json','candidate/evidence.jsonl','candidate/gate-summary.json'):
    include(record+'w09-outcome/'+name)
for arm in ('control','candidate'):
    include(record+'w09-preparation-r2/bundles/'+arm+'/worker__check-alpha+small.bundle.md')
packet='\n\n'.join(parts).encode()
Path('/tmp/pf-i20-w09-outcome-review-input.txt').write_bytes(packet)
metadata=dict(product_revision=product,engineering_revision=revision,files=proof,input_sha256=hashlib.sha256(packet).hexdigest(),input_bytes=len(packet),kind='independent actual bounded outcome adjudication',native_contexts_started_by_review=0)
Path('/tmp/pf-i20-w09-outcome-review-proof.json').write_text(json.dumps(metadata,indent=2)+'\n')
print(json.dumps({k:metadata[k] for k in ('product_revision','engineering_revision','input_sha256','input_bytes')}))
