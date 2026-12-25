# checks the converter on some textures: header parsing against UnityPy, colour order, error after compression
import sys, os, importlib.util, random, numpy as np, UnityPy, lz4.block, texture2ddecoder as t2d
spec=importlib.util.spec_from_file_location("convert",sys.argv[1]); c=importlib.util.module_from_spec(spec); sys.modules["convert"]=c; spec.loader.exec_module(c)
data=sys.argv[2]; bad=0; n=0; worst=[]
for name in ("sharedassets0.assets","sharedassets2.assets","resources.assets"):
    a=c.Asset(os.path.join(data,name)); env=UnityPy.load(os.path.join(data,name)); sf=[x for x in env.files.values() if hasattr(x,"objects")][0]
    ids=[p for p,o in a.objects.items() if o[0]==28]; random.seed(1); random.shuffle(ids)
    assert set(a.objects)==set(sf.objects)
    for pid in ids[:40]:
        d=sf.objects[pid].read_typetree(); w,h,fmt,filt,wrap,inl,off,size,src=c.texture_info(a.read(pid)); s=d["m_StreamData"]; ts=d["m_TextureSettings"]
        ok=(w,h,fmt,filt,wrap)==(d["m_Width"],d["m_Height"],d["m_TextureFormat"],ts["m_FilterMode"],ts["m_WrapU"]) and (src==s["path"] and off==s["offset"] and size==s["size"]) and len(inl)==len(d["image data"])
        bad+=not ok; n+=1
        if not w: continue
        r=c.convert((data,name,pid,()))
        _,_,ow,oh,vw,vh,kind,_,_,un,z=r; out=lz4.block.decompress(z,uncompressed_size=un)
        if kind in(1,3):
            raw=inl or open(os.path.join(data,os.path.basename(src)),"rb").read()[off:off+size] if False else None
            f=open(os.path.join(data,os.path.basename(src)),"rb") if src else None
            if f: f.seek(off); raw=f.read(size)
            else: raw=inl
            px=c.decode(raw,fmt,w,h); ref=c.resize(px,vw,vh,bool(px[:,:,3].min()==255)).astype(float)
            dec=np.frombuffer((t2d.decode_bc1 if kind==1 else t2d.decode_bc3)(out,vw,vh),np.uint8).reshape(vh,vw,4)[:,:,[2,1,0,3]].astype(float)
            al=ref[:,:,3:4]/255; e=np.sqrt((((ref-dec)[:,:,:3]*al)**2).mean()); ea=np.sqrt(((ref-dec)[:,:,3]**2).mean()); worst.append((round(e,2),round(ea,2),name,pid,w,h,vw,vh))
print("checked",n,"header mismatches",bad); worst.sort(reverse=True); print(worst[:5]); print("median rgb error",worst[len(worst)//2])
