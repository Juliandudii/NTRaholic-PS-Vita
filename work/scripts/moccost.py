# Static cost model for Live2D models, from the moc3 tables only (no third-party runtime).
import sys,struct,glob,os,json
def sec(b,off,fmt,n): return struct.unpack_from('<%d%s'%(n,fmt),b,off) if n else ()
rows=[]
for p in sorted(glob.glob(sys.argv[1]+'/*.moc3')):
    b=open(p,'rb').read(); o=struct.unpack_from('<101I',b,0x40)
    c=struct.unpack_from('<23i',b,o[0])
    nm='parts deformers warp rot mesh params partKF warpKF rotKF meshKF kfpos pbidx kfb pb keys uvs posidx masks dog dogo glue glueinfo gluekf'.split(); c=dict(zip(nm,c))
    canvas=struct.unpack_from('<5f',b,o[1])
    M=c['mesh'];W=c['warp'];D=c['deformers'];R=c['rot']
    vc=sec(b,o[43],'i',M); pic=sec(b,o[46],'i',M); mc=sec(b,o[48],'i',M); par=sec(b,o[40],'i',M); kfb=sec(b,o[34],'i',M); tex=sec(b,o[41],'i',M)
    assert sum(vc)*2==c['uvs'] and sum(pic)==c['posidx'] and sum(mc)==c['masks'], p   # layout check
    dtype=sec(b,o[17],'i',D); dspec=sec(b,o[18],'i',D); dpar=sec(b,o[16],'i',D)
    wkfb=sec(b,o[19],'i',W); wv=sec(b,o[22],'i',W); wr=sec(b,o[23],'i',W); wc=sec(b,o[24],'i',W)
    assert all((r+1)*(q+1)==v for r,q,v in zip(wr,wc,wv)), p
    kb=sec(b,o[73],'i',c['kfb']); kn=sec(b,o[74],'i',c['kfb']); pbi=sec(b,o[72],'i',c['pbidx']); kc=sec(b,o[76],'i',c['pb'])
    def blend(k): # keyforms mixed when every bound parameter sits between two keys
        n=1
        for j in range(kb[k],kb[k]+kn[k]):
            if kc[pbi[j]]>1: n*=2
        return n
    # floats blended (2 per vertex per keyform); points pushed through a warp or rotation deformer
    fb=sum(2*v*blend(k) for v,k in zip(vc,kfb))+sum(2*v*blend(k) for v,k in zip(wv,wkfb))
    warp=rot=0
    for v,q in zip(vc,par):
        if q>=0:
            if dtype[q]==0: warp+=v
            else: rot+=v
    for i in range(D):
        q=dpar[i]; pts=wv[dspec[i]] if dtype[i]==0 else 2
        if q>=0:
            if dtype[q]==0: warp+=pts
            else: rot+=pts
    masked=sum(1 for m in mc if m)
    # Cortex-A9 cycles: blend ~0.75 (NEON) .. 2 (scalar) per float; warp point ~45..90; rotation ~10..20; per object overhead ~300
    ov=300*(M+D)
    lo=fb*0.75+warp*45+rot*10+ov+c['glueinfo']*8; hi=fb*2+warp*90+rot*20+ov*2+c['glueinfo']*20
    rows.append(dict(file=os.path.basename(p),canvas=[round(canvas[3]),round(canvas[4])],ppu=canvas[0],meshes=M,verts=sum(vc),tris=sum(pic)//3,masked=masked,params=c['params'],deformers=D,textures=max(tex)+1,floats_blended=fb,warp_pts=warp,rot_pts=rot,ms_lo=round(lo/444e3,2),ms_hi=round(hi/444e3,2)))
json.dump(rows,open(sys.argv[2],'w'),ensure_ascii=False,indent=0)
print(f"{'model':28s}{'canvas':>12s}{'tex':>4s}{'mesh':>5s}{'verts':>7s}{'tris':>7s}{'mask':>5s}{'par':>4s}{'def':>4s}{'floats':>9s}{'warp':>7s}{'rot':>6s}{'ms lo':>7s}{'ms hi':>7s}")
for r in rows: print(f"{r['file'][:27]:28s}{r['canvas'][0]:>6d}x{r['canvas'][1]:<5d}{r['textures']:>4d}{r['meshes']:>5d}{r['verts']:>7d}{r['tris']:>7d}{r['masked']:>5d}{r['params']:>4d}{r['deformers']:>4d}{r['floats_blended']:>9d}{r['warp_pts']:>7d}{r['rot_pts']:>6d}{r['ms_lo']:>7.2f}{r['ms_hi']:>7.2f}")
