# How many distinct characters each language of the I2 localisation tables needs (counts only).
import sys,os,json,struct,UnityPy
from collections import defaultdict
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
G,S=sys.argv[1:3]; ms=json.load(open(S+'/monoscripts.json'))
gen=TypeTreeGenerator("2020.3.25f1"); gen.load_local_dll_folder(os.path.join(G,"Managed"))
env=UnityPy.load(os.path.join(G,'resources.assets')); env.typetree_generator=gen; sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
allc=defaultdict(set); n=0
for o in sf.objects.values():
    if o.type.name!='MonoBehaviour': continue
    raw=o.get_raw_data(); k=ms.get(str(struct.unpack_from('<iq',raw,16)[1]),['','',''])
    if 'LanguageSource' in k[2]:
        try: d=o.read_typetree()
        except Exception as e: print(k[2],'unreadable',len(raw),repr(e)[:80]); continue
        m=d.get('mSource',d); langs=[l['Name']+'/'+l['Code'] for l in m['mLanguages']]; T=m['mTerms']; n+=1
        per=defaultdict(set); filled=defaultdict(int); chars=defaultdict(int)
        for t in T:
            for i,v in enumerate(t['Languages']):
                if v and i<len(langs): per[langs[i]]|=set(v); filled[langs[i]]+=1; chars[langs[i]]+=len(v)
        print(k[2],d.get('m_Name'),'terms',len(T),'asset bytes',len(raw))
        for l in langs: print('   ',l,'filled',filled[l],'characters',chars[l],'distinct',len(per[l]),'CJK',sum(0x4e00<=ord(c)<=0x9fff for c in per[l]),'kana',sum(0x3040<=ord(c)<=0x30ff for c in per[l]),'hangul',sum(0xac00<=ord(c)<=0xd7a3 for c in per[l])); allc[l]|=per[l]
u=set().union(*allc.values()) if allc else set(); print('all languages together: distinct characters',len(u),'non-Latin',sum(ord(c)>0x24f for c in u))
json.dump({l:''.join(sorted(s)) for l,s in allc.items()},open(S+'/glyphs.json','w'),ensure_ascii=False)
