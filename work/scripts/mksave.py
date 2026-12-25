# edits a save of the port: mksave.py in out field=value ... (lists: name=v*n or name=a,b,c)
import sys,struct
b=open(sys.argv[1],'rb').read(); assert b[:8]==b'NTRV0001'; p=8; n,=struct.unpack_from('<I',b,p); p+=4; f=[]
def rs():
    global p
    l,=struct.unpack_from('<I',b,p); p+=4; s=b[p:p+l]; p+=l; return s
for i in range(n):
    nm=rs().decode(); k,e=b[p],b[p+1]; p+=2; f.append([nm,k,e,rs()])
if len(sys.argv)==3:
    for x in f: print(x[0],x[1],x[2],x[3][:60])
    sys.exit()
for a in sys.argv[3:]:
    nm,v=a.split('='); x=[q for q in f if q[0]==nm][0]; old=x[3]
    if v[:1]=='@': w=v[1:].split(','); x[3]=struct.pack('<I',len(w))+b''.join(struct.pack('<I',len(q))+q.encode() for q in w); continue
    if x[2]==25:
        x[3]=struct.pack('<f',float(v)) if x[1]==8 else (bytes([int(v)]) if len(old)==1 else struct.pack('<i',int(v)))
    else:
        c,=struct.unpack_from('<I',old); sz=(len(old)-4)//max(c,1); vals=[int(v.split('*')[0])]*int(v.split('*')[1]) if '*' in v else [int(q) for q in v.split(',')]; x[3]=struct.pack('<I',len(vals))+b''.join(int(q).to_bytes(sz,'little') for q in vals)
o=b'NTRV0001'+struct.pack('<I',n)
for nm,k,e,v in f: o+=struct.pack('<I',len(nm))+nm.encode()+bytes([k,e])+struct.pack('<I',len(v))+v
open(sys.argv[2],'wb').write(o)
