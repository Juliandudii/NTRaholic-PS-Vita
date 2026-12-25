from PIL import Image
T='/tmp/claude-0/s/686048721286/scratchpad/v2/67/p21/'
n=[('d0_far',96),('d1_cat',96),('r4_b',0),('f0_w1',74),('f6_b2',74),('g1_a',60),('f8_g',30),('f9_c',66),('g3_b',18)]; W,H,G=650,402,10
o=Image.new('RGB',(3*W+4*G,3*H+4*G),(27,10,24))
for i,(k,x0) in enumerate(n):
    im=Image.open(T+k+'.png').convert('RGB'); im=im.crop((x0,2,960,546)); s=min(W/im.width,H/im.height); im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS); o.paste(im,(G+i%3*(W+G)+(W-im.width)//2,G+i//3*(H+G)+(H-im.height)//2))
o.save('/home/user/progress/21_version3.png'); print(o.size)
