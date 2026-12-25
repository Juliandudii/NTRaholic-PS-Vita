# four.py <folder> <names...>: pictures side by side, two in a row
import sys
from PIL import Image
d=sys.argv[1]; im=[Image.open(d+'/'+n+'.png').convert('RGB') for n in sys.argv[2:]]; w,h=im[0].size; o=Image.new('RGB',(w*2+8,(h+8)*((len(im)+1)//2)-8))
for i,x in enumerate(im): o.paste(x,((i&1)*(w+8),(i>>1)*(h+8)))
o.save(d+'/sheet.png'); print(d+'/sheet.png')
