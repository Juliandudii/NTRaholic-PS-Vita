import sys,struct,re
b=open(sys.argv[1],'rb').read(); off=struct.unpack_from('<160I',b,64); cnt=struct.unpack_from('<23i',b,off[0])
src=open('/home/user/ntraholic-vita-port/port/engine/moc3.cpp').read(); en=re.findall(r'enum \{(.*?)\};',src,re.S)[0]; cur=-1; E={}
for t in en.replace('\n',' ').split(','):
    t=t.strip()
    if not t: continue
    if '=' in t: n,v=t.split('='); cur=int(v); E[n.strip()]=cur
    else: cur+=1; E[t]=cur
I=lambda s,i: struct.unpack_from('<i',b,off[E[s]]+4*i)[0]
print({k:v for k,v in E.items() if v<33})
for p in range(cnt[0]): print(p,b[off[E['S_PART_ID']]+64*p:][:64].split(b'\0')[0].decode() if 'S_PART_ID' in E else '',{k:I(k,p) for k in E if k.startswith('S_PART_') and k!='S_PART_ID'})
