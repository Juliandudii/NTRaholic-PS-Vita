import collections,glob,re
S='/tmp/claude-0/s/686048721286/scratchpad/'
import zlib
FILES=None
src=open('/home/user/ntraholic-vita-port/port/assets/picture_sizes.py').read(); ns={}
i=src.index('FILES'); 
exec('\n'.join(l for l in src.split('\n') if l.startswith('FILES')),ns); FILES=ns['FILES']; name={zlib.crc32(f.lower().encode()):f for f in FILES}
fl={}
for l in open('/home/user/ntraholic-vita-port/converter/pictures.tsv'):
    c=l.rstrip('\n').split('\t')
    if c[0]=='T': fl[FILES[int(c[1])],int(c[2])]=(int(c[4]),c[3])
    elif c[0]=='S': fl[FILES[int(c[1])],int(c[2])]=(int(c[10]),c[5])
who=collections.defaultdict(list); scene={}
for p in glob.glob(S+'v2/measure/world/*.tsv'):
    for l in open(p):
        c=l.rstrip('\n').split('\t')
        if c[0]=='world': k=(name.get(int(c[1])),int(c[2])); who[k].append(c[8]); scene[k]=p[-6:-4]
n=collections.Counter(); ex={}
for k,v in who.items():
    f=fl.get(k,(0,''))
    q='/'.join(v[0].split('/')[:5]) if not v[0].startswith('model') else 'model'
    n[q,'person' if f[0]&8 else 'room' if f[0]&4 else '-']+=1; ex.setdefault((q,f[0]&12),k)
for (q,t),m in sorted(n.items(),key=lambda e:(e[0][1],-e[1])): print(t,m,q[:110])
