# like stitchm.py, for the inn: five views of it. stitchi.py write|join <folder> <views>
import sys
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True
import numpy as np
B='Sprite/background/'; M=B+'pixel_background_MC/'; W_=M+'Ryunosuke_side/group/03'
OFF=['hide '+M+'Ryunosuke_side']
VIEWS={'a':['hide '+M+'Ryunosuke_side/group/01/arrows'],
       'b':['hide '+M+'Ryunosuke_side/group/01/arrows','show '+M+'Chiho_side','show '+M+'corridor','hide '+M+'corridor/exit_mc_corridor','hide '+M+'corridor/18'],
       'h':OFF+['show '+M+'Chiho_side'],
       'k':OFF+['show '+B+'pixel_background_neighbour/corridor','hide '+B+'pixel_background_neighbour/corridor/arrows'],
       'p':OFF+['show '+B+'onsen1+2/onsen_male','show '+B+'onsen1+2/onsen_female']}
xs=[-26.4+9.6*i for i in range(6)]; ys=[12.6-5.4*i for i in range(8)]; unit=.01; size=2.7; what,d=sys.argv[1:3]; views=sys.argv[3]
for v in views:
    if what=='write' or what=='right':
        for c in ('000000','ffffff'):
            o=['20 load 2','470 scene 7']; f=750
            for h in ['hide All UI','hide Sprite/people','hide live2d','hide spine','hide FX','hide Storyies','hide timeline']+VIEWS[v]: o.append(f'{f} {h}'); f+=1
            f=800
            for j,y in enumerate(ys):
                for i,x in enumerate(xs):
                    if what=='right' and i<5: continue
                    o+=[f'{f} cam {x:.4f} {y:.4f} {size:.4f}',f'{f+5} shot {v}_{c[0]}_{j}{i}']; f+=7
            o.append(f'{f+4} quit'); open(f"{d}/{'r' if what=='right' else ''}{v}{c[0]}.txt",'w').write('\n'.join(o)+'\n')
    else:
        W,H=960,540; a=[]
        for c in '0f':
            im=np.zeros((H*len(ys),W*len(xs),3),np.float32)
            for j in range(len(ys)):
                for i in range(len(xs)): im[j*H:(j+1)*H,i*W:(i+1)*W]=np.asarray(Image.open(f'{d}/{v}_{c}_{j}{i}.png').convert('RGB'),np.float32)[2:542]
            a.append(im)
        al=np.clip(1-(a[1]-a[0]).mean(2)/255,0,1); rgb=np.where(al[...,None]>.004,a[0]/np.maximum(al[...,None],.004),0); o=np.dstack([np.clip(rgb+.5,0,255),np.round(al*255)]).astype(np.uint8); Image.fromarray(o).save(f'{d}/{v}_cut.png')
        q=np.argwhere(al>.5); print(v,o.shape,'left upper corner in pixels of the place (y downwards)',round(xs[0]/unit-W/2,2),round(-ys[0]/unit-H/2,2),'solid',round((al>.99).mean(),3),'half',round(((al>.01)&(al<.99)).mean(),3),'from',q.min(0) if len(q) else None,'to',q.max(0) if len(q) else None)
