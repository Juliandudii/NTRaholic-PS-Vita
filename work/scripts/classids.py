# which Unity class ids does each data file declare in its type table (328 VideoPlayer, 329 VideoClip, 114 MonoBehaviour)
import sys,os,UnityPy
G,f=sys.argv[1:3]; env=UnityPy.load(os.path.join(G,f)); sf=[x for x in env.files.values() if hasattr(x,'objects')][0]
ids={t.class_id for t in sf.types}; print(f,'video' if ids&{328,329,152} else 'no video','| object types',len(ids))
