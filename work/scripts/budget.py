# Vita texture budget from measured pixel facts. Conversion rule per texture is explicit below; sizes are exact for that rule.
import sys,json,math,glob
from collections import Counter,defaultdict
S=sys.argv[1]
T={(t['file'].lower(),t['pid']):t for t in json.load(open(S+'/textures.json'))}
st={}
for f in glob.glob(S+'/texstat_*.jsonl'):
    for l in open(f):
        r=json.loads(l); st[(r['file'].lower(),r['pid'])]=r
print('textures',len(T),'with stats',len(st),'errors',sum('err' in r for r in st.values()),Counter(r.get('skip') for r in st.values() if r.get('skip')))
for k,r in st.items():
    if 'err' in r: print('ERR',k,r['err'])
def pot(v,cap): return max(4,min(cap,2**round(math.log2(max(v,1)))))
def conv(k,scale,cap=2048):
    t=T[k]; r=st.get(k,{}); W,H=t['w'],t['h']
    if r.get('alpha8'):                       # font/SDF atlases stay A8, NPOT is fine
        return W*H,'A8',W,H
    if t['filt']==0:                          # point-filtered art keeps its size
        c=r.get('colours',99999)
        if c<=16: return ((W+7)//8*8)*H//2+64,'P4',W,H
        if c<=256: return ((W+7)//8*8)*H+1024,'P8',W,H
        return ((W+7)//8*8)*H*4,'RGBA8',W,H
    s=scale
    if max(W,H)>4096: s=min(scale,0.25)
    if max(W,H)<=128: s=1                     # tiny icons are not worth shrinking
    w,h=pot(W*s,cap),pot(H*s,cap)
    if w*h<=64*64 and not r.get('opaque'): return w*h*4,'RGBA8',w,h
    return (w*h//2,'DXT1',w,h) if r.get('opaque') else (w*h,'DXT5',w,h)
def rgba_half(k):
    t=T[k]; return max(1,t['w']//2)*max(1,t['h']//2)*4
tot=defaultdict(float); fm=defaultdict(lambda:[0,0.0])
for k in T:
    for n,s in(('full',1),('half',.5),('quarter',.25)): tot[n]+=conv(k,s)[0]
    b,f,_,_=conv(k,.5); fm[f][0]+=1; fm[f][1]+=b/1e6; tot['orig']+=T[k]['bytes']; tot['rgba_half']+=rgba_half(k)
print('ALL TEXTURES MB:',{k:round(v/1e6,1) for k,v in tot.items()}); print('half-res formats:',{k:(v[0],round(v[1],1)) for k,v in fm.items()})
op=[r for r in st.values() if 'opaque' in r]; print('opaque',sum(r['opaque'] for r in op),'1-bit alpha',sum(r['bin'] and not r['opaque'] for r in op),'>=50% fully clear pixels',sum(r['clear']>=.5 for r in op),'fully empty',sum(r.get('empty',False) for r in op),'<=256 colours',sum(r['colours']<=256 for r in op))
q=sorted((r['psnr'],r) for r in st.values() if 'psnr' in r) if False else sorted(r['psnr'] for r in st.values() if 'psnr' in r)
if q: 
    print(f'DXT quality on {len(q)} samples: min {q[0]} p10 {q[len(q)//10]} median {q[len(q)//2]} p90 {q[len(q)*9//10]} dB')
    d=[(r['dxt'],r['lz4']) for r in st.values() if 'lz4' in r]; print('LZ4 ratio on DXT data',round(sum(b for a,b in d)/sum(a for a,b in d),3))
    low=sorted([(r['psnr'],r['w'],r['h'],r['opaque']) for r in st.values() if 'psnr' in r])[:12]; print('lowest',low)
names='menu nightmarket home balcony switch_scene delivery galaxy_battle hot_spring'.split()
def mb(keys,s): return sum(conv(k,s)[0] for k in keys if k in T)/1e6
def omb(keys): return sum(T[k]['bytes'] for k in keys if k in T)/1e6
rows=[]
print(f"{'scene':14s}{'':>4s}{'loaded PC MB':>13s}{'active n':>9s}{'PC MB':>8s}{'half':>7s}{'+anim half':>11s}{'any-rend half':>14s}{'preload half':>13s}{'full DXT':>9s}")
for i,n in enumerate(names):
    w=json.load(open(f'{S}/ws_{i}.json')); K=lambda x:{(a.lower(),b) for a,b in w[x]}
    act=K('active'); an=K('anim_active'); ren=K('rendered'); 
    try: pre={(a.lower(),b) for a,b in json.load(open(f'{S}/preload_{i}.json'))}
    except Exception: pre=set()
    pre={k for k in pre if k in T}
    r=dict(scene=n,gos=w['gos'],active_gos=w['active_gos'],preload_n=len(pre),preload_pc=omb(pre),active_n=len(act&set(T)),active_pc=omb(act),active_half=mb(act,.5),anim_half=mb(act|an,.5),render_half=mb(ren,.5),preload_half=mb(pre,.5),preload_full=mb(pre,1),active_full=mb(act|an,1))
    rows.append(r)
    print(f"{n:14s}{i:4d}{r['preload_pc']:13.1f}{r['active_n']:9d}{r['active_pc']:8.1f}{r['active_half']:7.1f}{r['anim_half']:11.1f}{r['render_half']:14.1f}{r['preload_half']:13.1f}{r['active_full']:9.1f}")
json.dump(rows,open(S+'/budget.json','w'))
