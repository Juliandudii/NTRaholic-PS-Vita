# Heuristic: game scripts whose Update/LateUpdate changes a value by a constant with no deltaTime in the method (would run at a different speed at 30 fps).
import sys,os,re
R=sys.argv[1]; att=set(l.strip() for l in open(sys.argv[2])); hits=[]; fixed=0; inv=0; upd=0
for f in sorted(os.listdir(R)):
    if not f.endswith('.cs') or f[:-3] not in att: continue
    s=open(os.path.join(R,f),encoding='utf-8',errors='replace').read()
    fixed+=bool(re.search(r'void FixedUpdate\(',s)); inv+=len(re.findall(r'WaitForSeconds\(',s))
    for m in re.finditer(r'void (Update|LateUpdate)\(\)\s*\{',s):
        upd+=1; i=m.end(); d=1
        while d and i<len(s): d+=(s[i]=='{')-(s[i]=='}'); i+=1
        b=s[m.end():i]
        if 'deltaTime' in b: continue
        c=re.findall(r'[^;\n{}]*(?:\+=|-=|\+\+|--|Lerp\(|MoveTowards\()[^;\n]*;',b)
        c=[x.strip() for x in c if not re.search(r'for \(|\bi\+\+|\bj\+\+|index\+\+',x)]
        if c: hits.append((f,m.group(1),c[:2]))
print('attached scripts with Update/LateUpdate:',upd,'| with FixedUpdate:',fixed,'| WaitForSeconds sites:',inv,'| suspicious frame-dependent:',len(hits))
for h in hits: print('  ',h[0],h[1],' || '.join(x[:85] for x in h[2]))
