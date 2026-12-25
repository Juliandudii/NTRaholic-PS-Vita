import sys,os,UnityPy
from collections import Counter
data=sys.argv[1]; which=sys.argv[2]
env=UnityPy.load(os.path.join(data,which))
sf=[x for x in env.files.values() if hasattr(x,"objects")][0]
dm=Counter();mi=Counter();mat=Counter();q=Counter();rm=Counter();cam=[];tr=Counter()
def key(p):
    if p.path_id==0: return "null"
    f=sf.externals[p.file_id-1].name if p.file_id else which
    return f"{os.path.basename(f)}:{p.path_id}"
for o in sf.objects.values():
    t=o.type.name
    if t=="SpriteRenderer":
        d=o.read_typetree(); dm[d["m_DrawMode"]]+=1; mi[d["m_MaskInteraction"]]+=1; q[d["m_SpriteSortPoint"]]+=1
        for m in d["m_Materials"]:
            f=sf.externals[m["m_FileID"]-1].name if m["m_FileID"] else which
            mat["SR "+os.path.basename(f)+":"+str(m["m_PathID"])]+=1
    elif t in("MeshRenderer","TrailRenderer","ParticleSystemRenderer","SpriteMask"):
        d=o.read_typetree()
        for m in d["m_Materials"]:
            f=sf.externals[m["m_FileID"]-1].name if m["m_FileID"] else which
            mat[t+" "+os.path.basename(f)+":"+str(m["m_PathID"])]+=1
    elif t=="Material":
        d=o.read_typetree(); sh=d["m_Shader"]; f=sf.externals[sh["m_FileID"]-1].name if sh["m_FileID"] else which
        print("MAT",which,o.path_id,d["m_Name"],"shader",os.path.basename(f)+":"+str(sh["m_PathID"]),"kw",d["m_ShaderKeywords"],"q",d["m_CustomRenderQueue"],"tex",[(k,v["m_Texture"]["m_PathID"],v["m_Scale"],v["m_Offset"]) for k,v in d["m_SavedProperties"]["m_TexEnvs"] if v["m_Texture"]["m_PathID"]],"f",{k:round(v,3) for k,v in d["m_SavedProperties"]["m_Floats"]} if len(d["m_SavedProperties"]["m_Floats"])<14 else "many")
    elif t=="Shader":
        d=o.read(); print("SHADER",which,o.path_id,d.m_ParsedForm.m_Name)
print(which,"drawmode",dict(dm),"maskint",dict(mi),"sortpoint",dict(q)); print(dict(mat))
