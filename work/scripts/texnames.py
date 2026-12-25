# names of all textures and sprites: file, path id, name, size
import UnityPy,sys,os,csv
from concurrent.futures import ProcessPoolExecutor
G=sys.argv[1]; out=sys.argv[2]
def one(f):
    r=[]; e=UnityPy.load(os.path.join(G,f))
    for o in e.objects:
        if o.type.name in('Texture2D','Sprite'):
            try: d=o.read(); w=(d.m_Width,d.m_Height) if o.type.name=='Texture2D' else (round(d.m_Rect.width),round(d.m_Rect.height)); t='' if o.type.name=='Texture2D' else d.m_RD.texture.path_id; r.append((f,o.type.name,o.path_id,d.m_Name,w[0],w[1],t))
            except Exception as x: r.append((f,o.type.name,o.path_id,'?'+str(x)[:40],0,0,''))
    return r
if __name__=='__main__':
    fs=[f for f in os.listdir(G) if (f.endswith('.assets') or f.startswith('level')) and '.' not in f.replace('.assets','')]
    with ProcessPoolExecutor(4) as p: rows=[r for l in p.map(one,fs) for r in l]
    csv.writer(open(out,'w')).writerows(rows); print(len(rows))
