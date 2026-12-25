import os,struct,sys
from PIL import Image, ImageChops
S='/tmp/claude-0/s/686048721286/scratchpad/v2/64/'
def pics(n):
    d=open(S+'as_'+n).read().strip(); out={}
    for f in sorted(os.listdir(d)):
        b=open(os.path.join(d,f),'rb').read()
        if b[:4]==b'NTSP':
            h=struct.unpack_from('<4siiiqq',b); o=struct.calcsize('<4siiiqq'); print(n,f,len(b),h[:4],o)
            out[f]=(Image.frombytes('RGB',(92,52),b[o:o+92*52*3]),Image.frombytes('RGB',(384,216),b[o+92*52*3:o+92*52*3+384*216*3]))
    return out
a,b=pics(sys.argv[1]),pics(sys.argv[2])
for f in a:
    if f in b:
        for i,w in enumerate(('small','shot')):
            v=list(ImageChops.difference(a[f][i],b[f][i]).getdata()); m=sum(sum(p) for p in v)/(3*len(v)); print(f,w,'mean difference of 255: %.2f, most %d'%(m,max(max(p) for p in v)))
        for n,x in ((sys.argv[1],a),(sys.argv[2],b)): x[f][1].crop((60,20,250,130)).resize((760,440),Image.NEAREST).save(S+'as_%s.png'%n)
