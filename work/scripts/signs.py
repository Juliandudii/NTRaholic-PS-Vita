# all SpriteRenderers with a given sprite: path, scale of the object and texts beside it
import sys, UnityPy
G, files, want = sys.argv[1], sys.argv[2].split(','), int(sys.argv[3])
for f in files:
    e = UnityPy.load(G + '/' + f); src = None
    for a in e.files.values():
        ob = a.objects
        for o in ob.values():
            if o.type.name != 'SpriteRenderer': continue
            t = o.read_typetree(); s = t['m_Sprite']
            if s['m_PathID'] != want: continue
            go = ob[t['m_GameObject']['m_PathID']].read_typetree(); path = []; sx = 1; tr = None
            g = go; first = None
            while True:
                tr = next(ob[c['component']['m_PathID']] for c in g['m_Component'] if ob[c['component']['m_PathID']].type.name in ('Transform', 'RectTransform')).read_typetree()
                first = first or tr; path.append(g['m_Name']); sx *= tr['m_LocalScale']['x']; p = tr['m_Father']['m_PathID']
                if not p: break
                g = ob[ob[p].read_typetree()['m_GameObject']['m_PathID']].read_typetree()
            par = ob[first['m_Father']['m_PathID']].read_typetree() if first['m_Father']['m_PathID'] else None
            sib = []
            if par:
                for k in par['m_Children']:
                    kg = ob[ob[k['m_PathID']].read_typetree()['m_GameObject']['m_PathID']].read_typetree(); sib.append(kg['m_Name'])
            print(f, '/'.join(reversed(path)), 'flip', t['m_FlipX'], 'scale %.3f' % sx, 'own', {k: round(v, 3) for k, v in first['m_LocalScale'].items()}, 'colour a %.2f' % t['m_Color']['a'], 'beside', sib[:8])
