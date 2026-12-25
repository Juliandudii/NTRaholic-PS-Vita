import csv,struct,zlib,os,sys
D='/home/user/ntraholic-vita-port/data/'; V=sys.argv[1]
f=open(V+'/textures.pack','rb'); magic,ver,n,start=struct.unpack('<4sIII',f.read(16)); K={0:'RGBA8',1:'DXT1',3:'DXT5',4:'A8'}; raw={}
R=struct.calcsize('<qIHHHHBBBBIIQ'); idx={}
for i in range(n):
    pid,crc,w,h,vw,vh,kind,filt,wrap,_,c,m,o=struct.unpack('<qIHHHHBBBBIIQ',f.read(R)); idx[(crc,pid)]=(w,h,vw,vh,K[kind],c,m)
rows=list(csv.reader(open(D+'textures.csv',encoding='utf-8'))); h=rows[0]; keep=[i for i,c in enumerate(h) if not c.startswith('vita_')]
def crcs(name): return [zlib.crc32(name.encode()),zlib.crc32(name.lower().encode())]
out=[[h[i] for i in keep]+['port_format','port_width','port_height','port_bytes','port_packed_bytes']]; miss=0; tot=pk=0; st={}
for r in rows[1:]:
    k=None
    for c in crcs(r[0]):
        if (c,int(r[1])) in idx: k=idx[(c,int(r[1]))]
    if not k: miss+=1; out.append([r[i] for i in keep]+['']*5); continue
    a,b=k[5],k[6]; big,small=max(a,b),min(a,b); tot+=big; pk+=small; st.setdefault(k[4],[0,0]); st[k[4]][0]+=1; st[k[4]][1]+=big
    out.append([r[i] for i in keep]+[k[4],k[2],k[3],big,small])
print('entries',n,'rows',len(rows)-1,'missing',miss,'raw MB',tot/1e6,'packed MB',pk/1e6,st)
if len(sys.argv)>2: csv.writer(open(D+'textures.csv','w',encoding='utf-8',newline=''),lineterminator='\n').writerows(out)
