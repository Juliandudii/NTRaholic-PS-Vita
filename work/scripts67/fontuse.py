"""fontuse.py <Ntraholic_Data> <scratch> <level>...: which font each text of a scene uses"""
import sys,os,json,struct,collections,UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
G,S=sys.argv[1:3]; ms=json.load(open(S+'/monoscripts.json')); gen=TypeTreeGenerator("2020.3.25f1"); gen.load_local_dll_folder(os.path.join(G,"Managed"))
fn={}
for f in ('resources.assets','sharedassets0.assets','sharedassets2.assets'):
    env=UnityPy.load(os.path.join(G,f))
    for o in env.objects:
        if o.type.name=='Font' and o.assets_file.name==f: fn[f,o.path_id]=o.read(check_read=False).m_Name
for lv in sys.argv[3:]:
    env=UnityPy.load(os.path.join(G,lv)); env.typetree_generator=gen; sf=[x for x in env.files.values() if hasattr(x,'objects')][0]; ext=[e.path for e in sf.externals]; c=collections.Counter(); ex=collections.defaultdict(list); names={}
    for o in sf.objects.values():
        if o.type.name=='GameObject': names[o.path_id]=o.read(check_read=False).m_Name
    for o in sf.objects.values():
        if o.type.name!='MonoBehaviour': continue
        k=ms.get(str(struct.unpack_from('<iq',o.get_raw_data(),16)[1]),['','',''])[2]
        if k=='Text':
            t=o.read_typetree(); q=t['m_FontData']['m_Font']; f=ext[q['m_FileID']-1].split('/')[-1] if q['m_FileID'] else lv; n=fn.get((f,q['m_PathID']),f+':'+str(q['m_PathID'])); c['Text',n]+=1; ex['Text',n].append((names.get(t['m_GameObject']['m_PathID'],'?'),t['m_FontData']['m_FontSize']))
        elif k in('TextMeshProUGUI','TextMeshPro'):
            t=o.read_typetree(); q=t['m_fontAsset']; f=ext[q['m_FileID']-1].split('/')[-1] if q['m_FileID'] else lv; c['TMP',f+':'+str(q['m_PathID'])]+=1; ex['TMP',f+':'+str(q['m_PathID'])].append((names.get(t['m_GameObject']['m_PathID'],'?'),t.get('m_fontSize')))
    print('==',lv)
    for k,v in c.most_common(): print('  ',v,k,ex[k][:5])
