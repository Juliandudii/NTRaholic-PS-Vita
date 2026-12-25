# script class behind some objects of a file
import sys,os,json,struct,UnityPy
G,S,fn=sys.argv[1:4]; ms=json.load(open(S+'/monoscripts.json')); e=UnityPy.load(os.path.join(G,fn)); f=[x for x in e.files.values() if hasattr(x,'objects')][0]
for i in sys.argv[4:]:
    o=f.objects[int(i)]; r=o.get_raw_data(); fid,pid=struct.unpack_from('<iq',r,16); print(i,o.type.name,ms.get(str(pid)),'script file',fid,pid,'size',len(r))
