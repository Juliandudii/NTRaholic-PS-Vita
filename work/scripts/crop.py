import sys; from PIL import Image
f,x0,y0,x1,y1=sys.argv[1],*map(float,sys.argv[2:6]); i=Image.open(f); w,h=i.size; i.crop((int(w*x0),int(h*y0),int(w*x1),int(h*y1))).save(f)
