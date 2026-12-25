# Fonts: names, sizes, who uses them; characters each language needs and whether the bundled fonts contain them. Prints counts only.
import sys,os,json,struct,io,UnityPy
from collections import Counter,defaultdict
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
G,S,part=sys.argv[1:4]; ms=json.load(open(S+'/monoscripts.json'))
def load(f): 
    env=UnityPy.load(os.path.join(G,f)); return [x for x in env.files.values() if hasattr(x,'objects')][0],env
if part=='fonts':
    from fontTools.ttLib import TTFont
    out={}
    for f in sorted(os.listdir(G)):
        if not f.endswith('.assets'): continue
        sf,_=load(f)
        for o in sf.objects.values():
            if o.type.name!='Font': continue
            d=o.read_typetree(); b=bytes(d['m_FontData']); info=dict(name=d['m_Name'],bytes=len(b),size=d['m_FontSize'],render=d['m_FontRenderingMode'],names=d['m_FontNames'][:3],fallback=len(d['m_FallbackFonts']))
            try:
                t=TTFont(io.BytesIO(b),fontNumber=0,lazy=True); cm=t.getBestCmap(); info['glyphs']=len(cm); info['cjk']=sum(1 for c in cm if 0x4e00<=c<=0x9fff); info['kana']=sum(1 for c in cm if 0x3040<=c<=0x30ff); info['hangul']=sum(1 for c in cm if 0xac00<=c<=0xd7a3)
                info['lic']=(t['name'].getDebugName(13) or '')[:70].replace('\n',' ')
            except Exception as e: info['err']=repr(e)[:60]
            out[f"{f.lower()}|{o.path_id}"]=info
    json.dump(out,open(S+'/fonts.json','w'),ensure_ascii=False)
    for k,v in out.items(): print(k,v)
elif part.startswith('use'):
    f=part.split(':')[1]; gen=TypeTreeGenerator("2020.3.25f1"); gen.load_local_dll_folder(os.path.join(G,"Managed")); sf,env=load(f); env.typetree_generator=gen; c=Counter(); sizes=Counter(); bf=0; rich=0; n=0
    for o in sf.objects.values():
        if o.type.name!='MonoBehaviour': continue
        k=ms.get(str(struct.unpack_from('<iq',o.get_raw_data(),16)[1]),['','',''])[2]
        if k!='Text': continue
        d=o.read_typetree(); fd=d['m_FontData']; p=fd['m_Font']; key=f if p['m_FileID']==0 else os.path.basename(sf.externals[p['m_FileID']-1].path); c[f"{key.lower()}|{p['m_PathID']}"]+=1; sizes[fd['m_FontSize']]+=1; bf+=fd['m_BestFit']; rich+=fd['m_RichText']; n+=1
    print(json.dumps(dict(file=f,n=n,fonts=dict(c),bestfit=bf,rich=rich,sizes=sizes.most_common(12))))
