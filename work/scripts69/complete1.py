# complete1.py: is every byte of the game's own data files in objects.pack? Prints numbers only
import struct,sys,os,zlib,collections
sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import lz4.block, convert
S='/tmp/claude-0/s/686048721286/scratchpad'; G=open(S+'/G.txt').read().strip()
f=open(S+'/vnew/objects.pack','rb'); m,v,nf,np_=struct.unpack('<4sIII',f.read(16)); files=[struct.unpack('<48sII',f.read(56)) for _ in range(nf)]; pieces=[struct.unpack('<II',f.read(8)) for _ in range(np_)]
paths={os.path.basename(n).lower():n for n in convert.FILES+convert.EXTRA}; print('files in the pack',nf,'known to the converter',len(paths)); tot=0; bad=collections.Counter(); classes=collections.Counter(); changed=collections.Counter()
seen=set()
for name,size,first in files:
    name=name.rstrip(b'\0').decode(); seen.add(name); raw=bytearray(); i=first
    while len(raw)<size:
        at,n=pieces[i]; f.seek(at); d=f.read(n); want=min(convert.PIECE,size-len(raw)); raw+=d if n==want else lz4.block.decompress(d,uncompressed_size=want); i+=1
    o=open(os.path.join(G,paths[name]),'rb').read(); tot+=len(o)
    if len(o)!=len(raw): print(name,'other length',len(o),len(raw)); continue
    a=convert.Asset(os.path.join(G,paths[name])); same=0
    for pid,(cls,start,sz,_) in a.objects.items():
        classes[cls]+=1; b=a.base+start
        if raw[b:b+sz]!=o[b:b+sz]: changed[(cls,name)]+=1
        else: same+=1
    if o==bytes(raw): same_all=True
    else: same_all=False
    print(f'{name}: {len(o)} bytes, {len(a.objects)} objects, {same} byte for byte the same'+('' if same_all else f', others {len(a.objects)-same}'))
print('bytes',tot); print('changed objects by class and file',dict(changed)); print('files of the game not in the pack',[n for n in sorted(os.listdir(G)) if n.lower() not in seen and os.path.isfile(os.path.join(G,n))]); print('classes',dict(sorted(classes.items())))
print('texts put right in the files (name: how many)',{k:len(v) for k,v in convert.FIXES.items()})
