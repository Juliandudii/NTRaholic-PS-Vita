# spritelist.py <Ntraholic_Data> <file> <out.tsv>: all sprites of a data file with their pictures
import sys, os
import UnityPy
G, name, out = sys.argv[1:4]
env = UnityPy.load(os.path.join(G, name)); f = open(out, 'w', encoding='utf-8'); tex = {}
for o in env.objects:
    if o.type.name == 'Texture2D':
        t = o.read(check_read=False); tex[o.path_id] = (t.m_Name, t.m_Width, t.m_Height)
        f.write('T\t%s\t%d\t%s\t%d\t%d\n' % (name, o.path_id, t.m_Name, t.m_Width, t.m_Height))
for o in env.objects:
    if o.type.name == 'Sprite':
        s = o.read(check_read=False); r = s.m_Rect; p = s.m_RD.texture
        f.write('S\t%s\t%d\t%s\t%d\t%d\t%.0f\t%.0f\t%.0f\t%.0f\t%.2f\n' % (name, o.path_id, s.m_Name, p.m_FileID, p.m_PathID, r.x, r.y, r.width, r.height, s.m_PixelsToUnits))
