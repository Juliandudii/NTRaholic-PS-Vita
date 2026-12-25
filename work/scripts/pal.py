# main colours of pictures: pal.py <dir> <n> names...
import sys, collections
from PIL import Image
d,k,*n=sys.argv[1:]
for x in n:
    im=Image.open(f'{d}/{x}.png').convert('RGBA'); c=collections.Counter(p for p in im.getdata() if p[3]>40); t=sum(c.values())
    print(x, im.size, ' '.join('%02X%02X%02X%s:%d%%'%(p[0],p[1],p[2],'' if p[3]==255 else '/%d'%p[3],round(100*v/t)) for p,v in c.most_common(int(k))))
