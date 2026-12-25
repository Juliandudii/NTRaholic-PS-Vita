# like stitch.py, for the street (four views of it): one screen pixel per sprite pixel, on black and on white, joined to a picture with transparency. The colours are those of the sprites (run with NOGRADE=1)
import sys
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True
import numpy as np
N='sprite/out_buildings/night/'; M='sprite/out_buildings/midnight/'
VIEWS={'e':(2,['hide '+N+'arrows','hide '+N+'hints']),                                                   # the evening
       'n':(3,['hide '+M+'mask','hide '+M+'arrows','hide '+M+'hints']),                                    # after midnight
       'r':(2,['hide '+N+x for x in ('arrows','hints','izakaya','5','6','9','1 (3)','blockers')]+['show sprite/izakaya','hide sprite/izakaya/ppl','hide sprite/izakaya/sitdown','hide sprite/izakaya/exit_izakaya']),   # inside the bar
       'a':(2,['hide '+N+'arrows','hide '+N+'hints','hide '+N+'blockers','show '+N+'fake_wall'])}          # the alley
xs=[-39.4+9.6*i for i in range(7)]; ys=[35.3-5.4*i for i in range(8)]; unit=.01; size=2.7; what,d=sys.argv[1:3]; views=sys.argv[3]
for v in views:
    if what=='write':
        t,extra=VIEWS[v]
        for c in ('000000','ffffff'):
            o=['20 load 2','453 state nm_first 1',f'454 state time {t}','470 scene 1']; f=750
            for h in ['hide UI/Canvas','hide UI/All UI','hide sprite/out_buildings/ppl','hide sprite/events','hide FX']+extra: o.append(f'{f} {h}'); f+=1
            f=800
            for j,y in enumerate(ys):
                for i,x in enumerate(xs): o+=[f'{f} cam {x:.4f} {y:.4f} {size:.4f}',f'{f+5} shot {v}_{c[0]}_{j}{i}']; f+=7
            o.append(f'{f+4} quit'); open(f'{d}/{v}{c[0]}.txt','w').write('\n'.join(o)+'\n')
    else:
        W,H=960,540; a=[]
        for c in '0f':
            im=np.zeros((H*len(ys),W*len(xs),3),np.float32)
            for j in range(len(ys)):
                for i in range(len(xs)): im[j*H:(j+1)*H,i*W:(i+1)*W]=np.asarray(Image.open(f'{d}/{v}_{c}_{j}{i}.png').convert('RGB'),np.float32)[2:542]
            a.append(im)
        al=np.clip(1-(a[1]-a[0]).mean(2)/255,0,1); rgb=np.where(al[...,None]>.004,a[0]/np.maximum(al[...,None],.004),0); o=np.dstack([np.clip(rgb+.5,0,255),np.round(al*255)]).astype(np.uint8); Image.fromarray(o).save(f'{d}/{v}_cut.png')
        print(v,o.shape,'left upper corner in pixels of the place (y downwards)',round(xs[0]/unit-W/2,2),round(-ys[0]/unit-H/2,2),'solid',round((al>.99).mean(),3),'half',round(((al>.01)&(al<.99)).mean(),3))
