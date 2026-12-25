import sys,glob,re
from PIL import Image
S='/tmp/claude-0/s/686048721286/scratchpad/'
for r in sys.argv[1:]:
    for f in sorted(glob.glob(S+'simg/%s/shot-*.ppm'%r),key=lambda f:int(re.search(r'(\d+)\.ppm',f)[1])):
        x=Image.open(f).convert('RGB').resize((480,272)); p=x.tobytes(); print(r,re.search(r'(\d+)\.ppm',f)[1],round(sum(p)/len(p),1),x.getpixel((60,136)),x.getpixel((420,136)))
