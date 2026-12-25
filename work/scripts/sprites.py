# lists every sprite with its picture and the part it uses -> sprites.json
import sys,os,json,collections,UnityPy
S='/tmp/claude-0/s/686048721286/scratchpad/'; G=open(S+'G.txt').read().strip(); out=[]
files=['resources.assets']+['sharedassets%d.assets'%i for i in range(8)]+['level%d'%i for i in range(8)]+['globalgamemanagers.assets']
n=sys.argv[1]
env=UnityPy.load(os.path.join(G,n)); f=[x for p,x in list(env.files.items()) if os.path.basename(p)==n][0]
ext=[os.path.basename(e.path) for e in f.externals]
for o in f.objects.values():
    if o.type.name=='Sprite':
        t=o.read_typetree(); rd=t['m_RD']; p=rd['texture']; r=rd['textureRect']; full=t['m_Rect']
        out.append([n,o.path_id,t['m_Name'],(n if p['m_FileID']==0 else ext[p['m_FileID']-1]),p['m_PathID'],[r['x'],r['y'],r['width'],r['height']],[full['x'],full['y'],full['width'],full['height']],t['m_PixelsToUnits'],rd['settingsRaw']])
json.dump(out,open(S+'v2/spr_'+n+'.json','w'))
