# which parameters drive given parts of a moc3: mocpar.py file part...
import sys,struct
b=open(sys.argv[1],'rb').read(); b=b[b.index(b'MOC3'):]; off=struct.unpack_from('<160I',b,64); cnt=struct.unpack_from('<23i',b,off[0])
def I(s,i): return struct.unpack_from('<i',b,off[s]+4*i)[0]
def F(s,i): return struct.unpack_from('<f',b,off[s]+4*i)[0]
def N(s,i): return b[off[s]+64*i:off[s]+64*i+64].split(b'\0')[0].decode()
names=sys.argv[3].split(',') if len(sys.argv)>3 else None
print('counts',cnt)
# find the section numbers from the evaluator
import re
src=open('/home/user/ntraholic-vita-port/port/engine/moc3.cpp').read(); en=re.findall(r'enum \{(.*?)\};',src,re.S)[0]; cur=-1; E={}
for t in en.replace('\n',' ').split(','):
    t=t.strip()
    if not t: continue
    if '=' in t: n,v=t.split('='); cur=int(v); E[n.strip()]=cur
    else: cur+=1; E[t]=cur
par={}
for p in range(cnt[5]):
    f,n=I(E['S_PAR_PB'],p),I(E['S_PAR_PN'],p)
    for q in range(f,f+n): par[q]=p
for m in map(int,sys.argv[2].split(',')):
    kb=I(E['S_MESH_KB'],m); f,n=I(E['S_KB_FIRST'],kb),I(E['S_KB_N'],kb); s=[]
    for j in range(n):
        pb=I(E['S_PBIDX'],f+j); p=par[pb]; k0,kn=I(E['S_PB_KEY'],pb),I(E['S_PB_N'],pb); s.append((N(E['S_PAR_ID'],p),'def',F(E['S_PAR_DEF'],p),'min',F(E['S_PAR_MIN'],p),'max',F(E['S_PAR_MAX'],p),'keys',[round(F(E['S_KEYS'],k0+z),3) for z in range(kn)]))
    kf,knn=I(E['S_MESH_KF'],m),I(E['S_MESH_KN'],m); print('part',m,N(33,m),'keyforms',knn,'opacity',[round(F(E['S_KMESH_OP'],kf+z),2) for z in range(knn)] if 'S_KMESH_OP' in E else '',s)
print({k:v for k,v in E.items() if 'KMESH' in k or 'KEYS' in k})
def binds(kb):
    f,n=I(E['S_KB_FIRST'],kb),I(E['S_KB_N'],kb); s=[]
    for j in range(n):
        pb=I(E['S_PBIDX'],f+j); p=par[pb]; k0,kn=I(E['S_PB_KEY'],pb),I(E['S_PB_N'],pb); s.append((N(E['S_PAR_ID'],p),[round(F(E['S_KEYS'],k0+z),3) for z in range(kn)]))
    return s
seen=set()
for m in map(int,sys.argv[2].split(',')):
    d=I(E['S_MESH_PARENT'],m); print('part',m,'parent',d,'vis',I(E['S_MESH_VIS'],m),'enabled',I(E['S_MESH_EN'],m))
    while d>=0:
        t=I(E['S_DEF_TYPE'],d); sp=I(E['S_DEF_SPEC'],d); kb=I(E['S_DEF_KB'],d)
        if t==0: kf,kn=I(E['S_WARP_KF'],sp),I(E['S_WARP_KN'],sp); op=[round(F(E['S_KWARP_OP'],kf+z),2) for z in range(kn)]
        else: kf,kn=I(E['S_ROT_KF'],sp),I(E['S_ROT_KN'],sp); op=[round(F(E['S_KROT_OP'],kf+z),2) for z in range(kn)]
        print('   deformer',d,N(E['S_DEF_ID'],d),'rot' if t else 'warp','vis',I(E['S_DEF_VIS'],d),'en',I(E['S_DEF_EN'],d),'part',I(E['S_DEF_PART'],d),'opacity',op,binds(kb)); d=I(E['S_DEF_PARENT'],d)
