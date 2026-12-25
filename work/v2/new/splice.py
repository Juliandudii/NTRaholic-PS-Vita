D='/home/user/ntraholic-vita-port/port/engine/phone.cpp'; N='/tmp/claude-0/s/686048721286/scratchpad/v2/new/'
l=open(D).read().split('\n'); f=lambda s:next(i for i,x in enumerate(l) if x.startswith(s))
a,b,c=f('// ---- what to do with a visitor'),f('// ---- messages'),f('// ---- guide')
open(N+'phone_before.cpp','w').write('\n'.join(l))
out=l[:a]+open(N+'a.cpp').read().rstrip('\n').split('\n')+['']+l[b:c]+open(N+'b.cpp').read().rstrip('\n').split('\n')
open(D,'w').write('\n'.join(out)+'\n')
