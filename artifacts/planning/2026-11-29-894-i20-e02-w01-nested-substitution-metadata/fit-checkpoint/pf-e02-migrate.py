from pathlib import Path
import json,re
root=Path('/home/mike1/projects/dev/ghsa-classifier/.worktrees/prosiform/i20/e02/w01-nested-substitution-metadata')
eng=Path('/home/mike1/projects/dev/md-composer/.engineering')
inventory=json.loads((eng/'artifacts/planning/2026-11-29-894-i20-e02-w01-nested-substitution-metadata/source-inventory.json').read_text())
paths=set(inventory['before'])
for name in sorted(paths):
    if '/expected/' in name or name.startswith('src/prosiform/') or name.endswith('.svg'):
        continue
    path=root/name
    s=path.read_text()
    changes=[]
    for match in re.finditer(r'subst: \[',s):
        opening=match.end()-1
        depth=0
        for at in range(opening,len(s)):
            if s[at]=='[': depth+=1
            if s[at]==']':
                depth-=1
                if depth==0:
                    break
        else:
            raise ValueError((name,match.start()))
        before=s[:match.start()]
        context=before[max(before.rfind('prosiform:'),before.rfind('\ndef ')):]
        presets=list(re.finditer(r'(?:\\n|\n)  [^ \n:][^:\n]*:',context))
        if presets:
            context=context[presets[-1].start():]
        trial='stub:' in context
        changes.extend([(at+1,'}'),(opening,'{'+('scope: run, ' if trial else '')+'pairs: ')])
    for at,value in sorted(changes,reverse=True):
        s=s[:at]+value+s[at:]
    if s!=path.read_text():path.write_text(s)
    # Block lists use the existing pair indentation beneath their owner.
    s=path.read_text()
    lines=s.splitlines(keepends=True)
    out=[]
    index=0
    while index<len(lines):
        line=lines[index]
        match=re.match(r'(\s*)subst:\s*\n',line)
        if match and index+1<len(lines) and lines[index+1].lstrip().startswith('- '):
            indent=match[1]
            out.append(line)
            context=''.join(out[max(0,len(out)-5):])
            if 'stub:' in context:out.append(indent+'  scope: run\n')
            out.append(indent+'  pairs:\n')
            index+=1
            while index<len(lines) and (len(lines[index])-len(lines[index].lstrip()))>len(indent):
                out.append('  '+lines[index]);index+=1
            continue
        out.append(line);index+=1
    path.write_text(''.join(out))
print('Converted maintained source declarations')
