import sys, os, UnityPy
G=open('/tmp/claude-0/s/686048721286/scratchpad/G.txt').read().strip()
env=UnityPy.load(os.path.join(G,'level0')); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
gen=TypeTreeGenerator("2020.3.25f1"); gen.load_local_dll_folder(os.path.join(G,"Managed")); env.typetree_generator=gen
go={}; tr={}; comp={}
for o in sf.objects.values():
    t=o.type.name
    if t=='GameObject': d=o.read_typetree(); go[o.path_id]=d
    elif t in('Transform','RectTransform'): d=o.read_typetree(); tr[o.path_id]=d; comp[d['m_GameObject']['m_PathID']]=o.path_id
def path(g):
    out=[]; t=comp.get(g)
    while t:
        d=tr[t]; q=go[d['m_GameObject']['m_PathID']]; out.append(q['m_Name']+('' if q['m_IsActive'] else '(off)')); t=d['m_Father']['m_PathID']
    return '/'.join(reversed(out))
for o in sf.objects.values():
    if o.type.name!='MonoBehaviour': continue
    try: d=o.read_typetree()
    except Exception: continue
    if 'inputField' in d and 'login' in d and 'black' in d: print('login_button on',path(d['m_GameObject']['m_PathID'])); print('panel it hides:',path(d['login']['m_PathID']) if d['login']['m_FileID']==0 and d['login']['m_PathID'] else d['login'])
    if 'm_CharacterLimit' in d: print('input field on',path(d['m_GameObject']['m_PathID']))
roots=[ (go[d['m_GameObject']['m_PathID']]['m_Name'], go[d['m_GameObject']['m_PathID']]['m_IsActive']) for d in tr.values() if not d['m_Father']['m_PathID']]
print(roots)
