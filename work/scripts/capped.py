import sys,re
sys.path.insert(0,'/home/user/ntraholic-vita-port/port/assets')
src=open('/home/user/ntraholic-vita-port/port/assets/picture_sizes.py').read()
src=src.replace("        s = SHARP / p\n","        s = SHARP / p; WANT.append((k, spr, w, h, p, s))\n").replace("if __name__","if 0 and __name__")
WANT=[]; g={'WANT':WANT,'__name__':'x'}; exec(compile(src,'ps','exec'),g); g['main'](sys.argv[1],'/tmp/claude-0/s/686048721286/scratchpad/v2/pt_test.tsv')
import json
names={(t['file'],t['pid']):t['name'] for t in json.load(open('/tmp/claude-0/s/686048721286/scratchpad/textures.json'))}
n=0
for k,spr,w,h,p,s in WANT:
    s0=1. if .88<s<1.18 else s; s1=min(s0,2.5,4096/max(w,h),(5e6/(w*h))**.5)
    if s1<s0*.98 and p*s1<1.1: n+=1; print(k,names.get(k,'?')[:30],w,h,'orig px/screen px %.2f'%p,'want %.2f'%s0,'get %.2f'%s1,'density %.2f'%(p*s1), 'possible %.2f'%(p*min(s0,4096/max(w,h))))
print(n,len(WANT))
