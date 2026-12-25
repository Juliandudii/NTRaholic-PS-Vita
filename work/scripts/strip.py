import sys
from PIL import Image
d,out,box=sys.argv[1:4]; x,y,w,h=map(int,box.split(',')); names=sys.argv[4:]; s=Image.new('RGB',(w*len(names),h))
for i,n in enumerate(names): s.paste(Image.open(f'{d}/{n}.png').convert('RGB').crop((x,y,x+w,y+h)),(i*w,0))
s.save(f'{d}/{out}.png'); print(s.size)
