# saves chosen sprites (file:id) on one sheet, each scaled into a box; only used for pictures that have been checked by numbers
import UnityPy,os,sys
from PIL import Image
G=open('/tmp/claude-0/s/686048721286/scratchpad/G.txt').read().strip(); out=sys.argv[1]; A={}; l=[]
for a in sys.argv[2:]:
    f,i=a.rsplit(':',1)
    if f not in A: A[f]={o.path_id:o for o in UnityPy.load(os.path.join(G,f)).objects if o.type.name=='Sprite'}
    im=A[f][int(i)].read().image.convert('RGBA'); k=min(1,460/im.width,300/im.height); l.append(im.resize((max(1,int(im.width*k)),max(1,int(im.height*k))),Image.LANCZOS))
o=Image.new('RGB',(4*480,((len(l)+3)//4)*320),(70,70,90))
for n,i in enumerate(l): o.paste(i,(n%4*480+10,n//4*320+10),i)
o.save(out)
